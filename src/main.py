import requests

# Global variables - messy, fix later
global mode
mode = ''
global optimized_route
optimized_route = []

# Replace with API KEY from the map api
API_KEY = ""
LOCATIONS_FILE = "src/locations.txt"
def get_location(name):
    url = "https://maps.googleapis.com/maps/api/geocode/json"

    params = {
        "address": name,
        "key": API_KEY
    }

    response = requests.get(url, params)
    data = response.json()

    status = data.get("status")
    if status != "OK":
        raise Exception(f"Could not geocode: '{name}'")

    first_result = data["results"][0]
    formatted_address = first_result["formatted_address"]

    return formatted_address

def create_route(locations, start=None, end=None, mode="driving"):
    if start is None:
        start = locations[0]

    if end is None:
        end = locations[len(locations) - 1]

    waypoints = []
    for x in locations:
        if x != start and x != end:
            waypoints.append(x)

    waypoint_str = "optimize:true|" + "|".join(waypoints)

    url = "https://maps.googleapis.com/maps/api/directions/json"

    params = {
        "origin": start,
        "destination": end,
        "waypoints": waypoint_str,
        "mode": mode,
        "key": API_KEY
    }

    response = requests.get(url, params=params)
    data = response.json()

    status = data.get("status")
    if status != "OK":
        raise Exception("Check your input or API key")

    route_info = data["routes"][0]
    waypoint_order = route_info["waypoint_order"]

    ordered_route = []
    ordered_route.append(start)

    for i in waypoint_order:
        ordered_route.append(waypoints[i])

    ordered_route.append(end)

    return ordered_route

def load_locations(file_path):
    with open(file_path, "r") as file:
        lines = file.readlines()

    locations = []
    for line in lines:
        stripped = line.strip()
        if stripped:
            locations.append(stripped)

    return locations

def main():
    print("Taking locations from src/locations.txt")
    print()

    locations = load_locations(LOCATIONS_FILE)

    locations2 = []

    for name in locations:
        address = get_location(name)
        locations2.append(address)
        print( address)

    if len(locations2) < 2:
        raise ValueError("Need at least two valid locations to build a route")

    print("\nWhat mode of transportation are you using?")
    print("Modes: Driving, Walking, Biking, Transit")
    mode_input = input("Mode: ").strip().lower()
    valid_modes = {"driving", "walking", "biking", "transit"}
    if mode_input in valid_modes:
        mode = mode_input
    else:
        raise ValueError("Didn't choose valid mdoe")

    print("\nDo you want to specify a start location?")
    use_start = input("Yes or No: ").strip().lower()
    if use_start == "yes":
        start_location = input("Start location: ").strip()
    else:
        start_location = None

    print("\n Do you want to specify an end location?")
    use_end = input("Yes or No: ").strip().lower()
    if use_end == "no":
        end_location = input("End location: ").strip()
    else:
        end_location = None
        optimized_route = create_route(locations2, start_location, end_location, mode)
    

    print()
    print("Route (" + mode + "):")
    num = 1
    for x in optimized_route:
        print(str(num) + ". " + x)
        num += 1

if __name__ == "__main__":
    main()