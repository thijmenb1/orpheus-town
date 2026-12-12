import psutil
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
from textual.containers import Horizontal
from textual import work
from rich.text import Text

from systems.town_renderer import render_buildings
from systems.telemetry import get_system_processes
class OrpheusTown(App):
    CSS_PATH = "town.tcss"
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("left", "move_left", "Move Left"),
        ("right", "move_right", "Move Right"),
        ("up", "change_district_up", "Change District Up"),
        ("down", "change_district_down", "Change District Down"),
    ]

    orpheus_x = 0
    frame = 0
    commits = 0
    selected_index = 0
    district = "downtown"
    districts = ["downtown", "industrial", "suburbs", "utilities"]
    all_districts = {"downtown": [], "industrial": [], "suburbs": [], "utilities": []}
    town = all_districts[district]

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield Static("Loading town...", id="town-canvas")
            yield Static("Loading stats...", id="sidebar")
        yield Footer()

    def on_mount(self) -> None:
        self.telemetry_tick()
        self.set_interval(2.0, self.telemetry_tick)
        self.set_interval(0.25, self.ui_tick)

    def ui_tick(self) -> None:
        self.town = self.all_districts[self.district]
        if self.town == []:
            self.query_one("#town-canvas", Static).update("This district is empty. No processes are running.")
            return

        self.selected_index = max(0, min(self.selected_index, len(self.town) - 1))

        rendered_town = render_buildings(self.town, selected_index=self.selected_index, max_visible= self.size.width // 30)
        self.query_one("#town-canvas", Static).update(rendered_town)

        sidebar = Text()
        sidebar.append(f"\nDistrict: \n", style="bold cyan")

        district_strings = []
        for dist in self.districts:
            num_processes = len(self.all_districts[dist])
            cpu_percent = sum(p['cpu_percent'] for p in self.all_districts[dist]) / psutil.cpu_count() if self.all_districts[dist] else 0
            total_memory = sum(p['memory_info'] for p in self.all_districts[dist]) / 1024 if self.all_districts[dist] else 0
            district_string = f"  {dist} ({num_processes}) - {cpu_percent:.1f}%, {total_memory:.2f} GB\n"
            district_strings.append(district_string)
           
        district_strings[self.districts.index(self.district)] = ">" + district_strings[self.districts.index(self.district)]
        districts = "".join(district_strings)
        sidebar.append(districts, style="bold green")

        if self.town and self.town != []:
            sidebar.append(f"\nSelected Process: \n", style="bold cyan")
            selected_process = self.town[self.selected_index]
            sidebar.append(f"  Name: {selected_process['name']}\n", style="bold yellow")
            sidebar.append(f"  PIDS: {str(len(selected_process['pids']))} active (main: {selected_process['pids'][0]})\n", style="bold yellow")
            sidebar.append(f"  Threads: {selected_process['num_threads']}\n", style="bold yellow")
            sidebar.append(f"  CPU%: {selected_process['cpu_percent']}\n", style="bold yellow")
            sidebar.append(f"  Memory (MB): {selected_process['memory_info']}\n", style="bold yellow")
        else:
            sidebar.append("  No processes running in this district.\n", style="bold red")

        self.query_one("#sidebar", Static).update(sidebar)

    @work(thread=True, exclusive=True)
    def telemetry_tick(self) -> None:
        self.all_districts = get_system_processes()
    
    def action_move_left(self) -> None:
        if self.selected_index > 0:
            self.selected_index -= 1
            self.ui_tick()

    def action_move_right(self) -> None:
        if self.town and self.selected_index < len(self.town) - 1:
            self.selected_index += 1
            self.ui_tick()

    def action_change_district_up(self) -> None:
        current_index = self.districts.index(self.district)
        if current_index > 0:
            self.district = self.districts[current_index - 1]
            self.selected_index = 0
            self.ui_tick()

    def action_change_district_down(self) -> None:
        current_index = self.districts.index(self.district)
        if current_index < len(self.districts) - 1:
            self.district = self.districts[current_index + 1]
            self.selected_index = 0
            self.ui_tick()

if __name__ == "__main__":
    OrpheusTown().run()