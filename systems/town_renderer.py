from assets.sprites import buildings

building_width = 16

def render_buildings(processes: list, selected_index: int = 0, max_visible: int = 5) -> str:
    if not processes:
            return "This district is empty. No processes are running."

    all_buildings = []
    max_threads = max(p["num_threads"] for p in processes)
    start = max(0, min(selected_index - max_visible // 2, len(processes) - max_visible))
    visible_processes = processes[start:start + max_visible]

    for i, p in enumerate(visible_processes):
        if p["building_type"] not in buildings:
            continue

        building = []
        p["height"] = max(2, min(10, round((p["num_threads"] / max_threads) * 10)))

        if start + i == selected_index:
            building.append("       \\/       ")
            building.append(" " * building_width)

        sprite = buildings[p["building_type"]]
        building.append(sprite["roof"])
        for _ in range(p["height"] - 2):
            building.append(sprite["floor"])
        building.append(sprite["ground"])

        all_buildings.append(building)

    max_length = max(len(b) for b in all_buildings)
    for b in all_buildings:
        while len(b) < max_length:
            b.insert(0, " " * building_width)

    skyline_rows = ["  ".join(row) for row in zip(*all_buildings)]
    sidewalk = "=" * len(skyline_rows[0])
    building_names = "  ".join(p["name"][:14].center(building_width) for p in visible_processes)

    return "\n".join(skyline_rows) + "\n" + sidewalk + "\n" + building_names
