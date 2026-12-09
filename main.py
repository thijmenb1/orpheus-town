from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
from textual.containers import Horizontal

from systems.town_renderer import render_buildings
from systems.telemetry import get_system_processes

import psutil

class OrpheusTown(App):
    CSS_PATH = "town.tcss"
    BINDINGS = [
        ("b", "force_build", "Force Build (Demo)"),
        ("q", "quit", "Quit"),
    ]

    orpheus_x = 0
    frame = 0
    commits = 0

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield Static("Loading town...", id="town-canvas")
            yield Static("Loading stats...", id="sidebar")
        yield Footer()

    def on_mount(self) -> None:
        self.set_interval(0.25, self.game_tick)

    def game_tick(self) -> None:
        rendered_town = render_buildings(get_system_processes())
        self.query_one("#town-canvas", Static).update(rendered_town)

    def action_force_build(self) -> None:
        self.commits += 5

if __name__ == "__main__":
    OrpheusTown().run()