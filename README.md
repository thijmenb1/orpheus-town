# OrpheusTown

A terminal-based system monitor that turns your running Windows processes into an interactive ASCII city skyline.

<img width="2541" height="870" alt="{33111553-A1FE-4B75-80E8-247824B25AA2}" src="https://github.com/user-attachments/assets/d8133ac5-01f6-40ea-aad8-9d601508c038" />

## Features

- **Process City Skyline:** Groups running applications and renders each one as an ASCII building scaled by thread count.
- **Four City Districts:** Automatically sorts processes by behavior and resource usage:
  - **Downtown:** General active applications
  - **Industrial:** Heavy workloads using `> 400 MB` RAM or `> 15%` CPU
  - **Suburbs:** Lightweight background apps using `< 50 MB` RAM and `< 1%` CPU
  - **Utilities:** Core Windows system processes (`svchost`, `dwm`, `csrss`, etc.)
- **Live Hardware Telemetry:** Displays real-time CPU usage and clock speed, RAM usage, disk usage, network I/O (`IN`/`OUT` traffic, packets, errors, and drops), and multi-GPU details (adapter names, drivers, GPU utilization, and dedicated VRAM usage).

## Controls

| Key | Action |
| :--- | :--- |
| `Left` / `Right` | Select the previous or next building in the current district |
| `Up` / `Down` | Switch between districts (`downtown`, `industrial`, `suburbs`, `utilities`) |
| `q` | Quit OrpheusTown |

## Requirements

- **OS:** Windows 10 / 11
- **Python:** Python 3.10 or newer

## Quick Start

Download it from release: https://github.com/thijmenb1/orpheus-town/releases/tag/v1.0.0
