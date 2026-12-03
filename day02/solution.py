from pathlib import Path
import sys
from collections import Counter

HERE = Path(__file__).parent

def get_data():
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
    return data

waypoint_str = "roygbv"

def compute_distance(curr_pos, next_pos):
    curr_idx = waypoint_str.index(curr_pos)
    new_idx = waypoint_str.index(next_pos)
    if new_idx <= curr_idx:
        longer_waypoint_str = waypoint_str*2
        new_idx = longer_waypoint_str.index(next_pos, curr_idx + 1)
    return new_idx - curr_idx
    

if __name__ == "__main__":
    data = get_data()

    # Part 1
    distance_traveled = 0
    curr_pos = "r"
    for waypoint in data:
        distance_traveled += compute_distance(curr_pos, waypoint)
        curr_pos = waypoint

    print(f"Distance traveled with base program: {distance_traveled}")

    # Part 2
    counter = Counter(data)
    max_distance = counter["r"] * 6
    del counter["r"]
    curr_pos = "r"
    while counter.total() > 0:
        next_waypoint = ""
        next_distance = 0
        for potential_waypoint in counter.keys():
            potential_distance = compute_distance(curr_pos, potential_waypoint)
            if potential_distance > next_distance:
                next_distance = potential_distance
                next_waypoint = potential_waypoint
        # Now that we have the best option, it's always correct to do it as many times as possible
        max_distance += next_distance
        max_distance += 6 * (counter[next_waypoint] - 1)
        del counter[next_waypoint]
        curr_pos = next_waypoint
    print(f"Max distance with new program: {max_distance}")
