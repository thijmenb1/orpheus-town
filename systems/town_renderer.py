from assets.sprites import buildings
from systems.telemetry import get_system_processes

building_width = 16

def render_buildings(processes: list) -> str:
    all_buildings = []
    max_threads = max(p["num_threads"] for p in processes)

    for p in processes:
        if p["building_type"] not in buildings:
            continue
        
        building = []
        p["height"] = max(2, min(10, round((p["num_threads"] / max_threads) * 10)))

        
        if p["building_type"] in buildings:
            sprite = buildings[p["building_type"]]

            building.append(sprite["roof"])
            for i in range(p["height"] - 2):
                building.append(sprite["floor"])
            building.append(sprite["ground"])

        all_buildings.append(building)

    max_length = max(len(b) for b in all_buildings)
    for b in all_buildings:
        while len(b) < max_length:
            b.insert(0, " " * building_width)

    skyline_rows = ["  ".join(row) for row in zip(*all_buildings)]
    sidewalk = "=" * len(skyline_rows[0])
    building_names = "  ".join(p["name"].center(building_width) for p in processes)

    return "\n".join(skyline_rows) + "\n" + sidewalk + "\n" + building_names

if __name__ == "__main__":
    print(render_buildings(get_system_processes()))