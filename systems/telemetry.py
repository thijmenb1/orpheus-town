import psutil

_process_cache = {}

def get_system_stats() -> dict:
    cpu_percent = psutil.cpu_percent()
    ram_percent = psutil.virtual_memory().percent
    ram_total = psutil.virtual_memory().total
    ram_used = psutil.virtual_memory().used
    disk_percent = psutil.disk_usage('/').percent

    return {
        "cpu_percent": cpu_percent,
        "ram_percent": ram_percent,
        "ram_total": ram_total,
        "ram_used": ram_used,
        "disk_percent": disk_percent
    }

def get_system_processes() -> list:
    processes = []
    grouped_apps = {}
    for p in psutil.process_iter(['pid', 'name', 'num_threads', 'memory_info']):
        try: 
            if p.info['pid'] == 0:
                continue

            stripped_name = p.info['name'].removesuffix('.exe').split('.')[0]

            if stripped_name not in grouped_apps:
                info = p.info
                grouped_apps[stripped_name] = {
                    'pids': [info['pid']],
                    'name': stripped_name,
                    'num_threads': info['num_threads'],
                    'memory_info': round(info['memory_info'].rss / (1024 * 1024), 1),
                    'building_type': 'power_plant' if info['pid'] == 4 else 'office'
                }
            else:
                grouped_apps[stripped_name]['pids'].append(p.info['pid'])
                grouped_apps[stripped_name]['num_threads'] += p.info['num_threads']
                grouped_apps[stripped_name]['memory_info'] = round(grouped_apps[stripped_name]['memory_info'] + round(p.info['memory_info'].rss / (1024 * 1024), 1), 1)

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    processes = list(grouped_apps.values())
    
    processes.sort(key=lambda item: item['num_threads'], reverse=True)
    
    return processes[:5]

if __name__ == "__main__":
    print(get_system_processes())