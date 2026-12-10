from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
from textual.containers import Horizontal
from textual import work

from systems.town_renderer import render_buildings
from systems.telemetry import get_system_processes
class OrpheusTown(App):
    CSS_PATH = "town.tcss"
    BINDINGS = [
        ("b", "force_build", "Force Build (Demo)"),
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

        rendered_town = render_buildings(self.town, selected_index=self.selected_index)
        self.query_one("#town-canvas", Static).update(rendered_town)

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