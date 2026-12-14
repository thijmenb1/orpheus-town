import time
import psutil
import pythoncom
import wmi
import win32pdh
import gc

_process_cache = {}
_gpu_static_cache = []
_pdh_query = None
_gpu_vram_counter = None
_gpu_util_counter = None

def get_system_stats() -> dict:
    cpu_percent = psutil.cpu_percent()
    cpu_freq = psutil.cpu_freq()
    ram_percent = psutil.virtual_memory().percent
    ram_total = psutil.virtual_memory().total
    ram_used = psutil.virtual_memory().used
    disk_percent = psutil.disk_usage('/').percent
    net_io = psutil.net_io_counters()

    return {
        "cpu_percent": cpu_percent,
        "cpu_freq": cpu_freq,
        "ram_percent": ram_percent,
        "ram_total": ram_total,
        "ram_used": ram_used,
        "disk_percent": disk_percent,
        "net_io": net_io
    }

def get_system_processes() -> list:
    processes = []
    grouped_apps = {}
    for p in psutil.process_iter(['pid', 'name', 'num_threads', 'memory_info', 'io_counters', 'create_time', 'exe']):
        try: 
            if p.info['pid'] == 0:
                continue

            stripped_name = p.info['name'].removesuffix('.exe').split('.')[0]

            pid = p.info['pid']
            if pid not in _process_cache:
                _process_cache[pid] = p
            cpu = _process_cache[pid].cpu_percent() / psutil.cpu_count()
            if stripped_name not in grouped_apps:
                info = p.info
                grouped_apps[stripped_name] = {
                    'pids': [info['pid']],
                    'name': stripped_name,
                    'exe': info['exe'],
                    'uptime': time.time() - info['create_time'],
                    'num_threads': info['num_threads'],
                    'cpu_percent': cpu,
                    'memory_info': round(info['memory_info'].rss / (1024 * 1024), 1),
                    'read_bytes': info['io_counters'].read_bytes if info['io_counters'] else 0,
                    'write_bytes': info['io_counters'].write_bytes if info['io_counters'] else 0,
                }
            else:
                grouped_apps[stripped_name]['pids'].append(p.info['pid'])
                grouped_apps[stripped_name]['num_threads'] += p.info['num_threads']
                grouped_apps[stripped_name]['cpu_percent'] = round(grouped_apps[stripped_name]['cpu_percent'] + cpu, 1)
                grouped_apps[stripped_name]['memory_info'] = round(grouped_apps[stripped_name]['memory_info'] + round(p.info['memory_info'].rss / (1024 * 1024), 1), 1)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    processes = list(grouped_apps.values())
    
    processes.sort(key=lambda item: item['num_threads'], reverse=True)

    districts = classify_district(processes)
    
    return districts

def classify_district(processes: list) -> dict:
    districts = {
        "downtown": [],
        "industrial": [],
        "utilities": [],
        "suburbs": [],
    }

    system_processes = ["system", "svchost", "csrss", "wininit", "winlogon", "lsass", "smss", "services", "dwm", "registry", "fontdrvhost", "sihost", "ctfmon", "runtimebroker", "searchhost"]


    for p in processes:
        house_variation = (sum(ord(c) for c in p['name']) % 3) + 1

        if p['name'].lower() in system_processes:
            p['building_type'] = 'power_plant' + str(house_variation)
            districts['utilities'].append(p)
            continue

        elif p['memory_info'] < 50 and p['cpu_percent'] <1:
            p['building_type'] = 'residential' + str(house_variation)
            districts['suburbs'].append(p)
            continue

        elif p['memory_info'] > 400 or p['cpu_percent'] > 15:
            p['building_type'] = 'industrial' + str(house_variation)
            districts['industrial'].append(p)
            continue

        else:
            p['building_type'] = 'downtown' + str(house_variation)
            districts['downtown'].append(p)
            continue

    return districts


def get_gpu_stats():
    global _gpu_static_cache
    if _gpu_static_cache == []:
        pythoncom.CoInitialize()
        c = None
        gpu = None
        try:
            c = wmi.WMI()
            for gpu in c.Win32_VideoController():                
                _gpu_static_cache.append({"name": gpu.Name, "driver": gpu.DriverVersion, "vram_total_gb": max(0.0, round((gpu.AdapterRAM or 0) / (1024**3), 1))})

        except Exception:
            _gpu_static_cache.append({"name": "Unknown GPU", "driver": "N/A", "vram_total_gb": 0.0})

        finally:
            c = None
            gpu = None
            gc.collect()
            pythoncom.CoUninitialize()

    global _pdh_query, _gpu_util_counter, _gpu_vram_counter
    if _pdh_query is None:
        try:
            _pdh_query = win32pdh.OpenQuery()
            _gpu_util_counter = win32pdh.AddEnglishCounter(_pdh_query, r"\GPU Engine(*)\Utilization Percentage")
            _gpu_vram_counter = win32pdh.AddEnglishCounter(_pdh_query, r"\GPU Adapter Memory(*)\Dedicated Usage")
            win32pdh.CollectQueryData(_pdh_query)
            
        except Exception:
            _pdh_query = None

    gpu_percent = 0.0
    vram_used_gb = 0.0

    if _pdh_query is not None:
        try:
            win32pdh.CollectQueryData(_pdh_query)

            util_values = win32pdh.GetFormattedCounterArray(
                _gpu_util_counter, win32pdh.PDH_FMT_DOUBLE
            )
            gpu_percent = min(100.0, round(sum(util_values.values()), 1))

            vram_values = win32pdh.GetFormattedCounterArray(
                _gpu_vram_counter, win32pdh.PDH_FMT_DOUBLE
            )
            vram_used_gb = round(sum(vram_values.values()) / (1024**3), 2)
        except Exception:
            pass

    return {"gpus": _gpu_static_cache, "gpu_percent": gpu_percent, "vram_used_gb": vram_used_gb}
