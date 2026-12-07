from pathlib import Path
import sys, re
from itertools import product
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent

COORD_RE = re.compile(r"([A-Z]+) is at (\d+),(\d+)")
FROM_RE = re.compile(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)")
BTW_RE = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")

# taken from stack overflower
def cart2pol(x, y):
    rho = np.sqrt(x**2 + y**2)
    phi = np.arctan2(y, x)
    return(rho, phi)

def update_value(inst, base_val):
    if inst[0] == "+":
        return base_val + int(inst[1:])
    else:
        return base_val - int(inst[1:])

def calculate_coordinate(location, loc_map, connections, current_checks, resolved):
    if location in resolved:
        return resolved[location]
    if location in current_checks:
        return None
    return_val = None
    current_checks.append(location)
    instructions = loc_map.get(location, None)
    for instruction in instructions:
        if isinstance(instruction[0], int):
            return_val = instruction
            resolved[location] = instruction
        elif instruction[0] == "f":
            base_coord = calculate_coordinate(instruction[2], loc_map, connections, current_checks, resolved)
            if base_coord is None:
                return_val = None
            else:
                x, y = instruction[1]
                new_x = update_value(x, base_coord[0])
                new_y = update_value(y, base_coord[1])
                connections.append(((new_x, new_y), base_coord))
                return_val = (new_x, new_y)
                resolved[location] = return_val
        elif instruction[0] == "b" or instruction[0] == "r":
            # Do some between math
            first_coord = calculate_coordinate(instruction[1], loc_map, connections, current_checks, resolved)
            second_coord = calculate_coordinate(instruction[2], loc_map, connections, current_checks, resolved) 
            if first_coord is None or second_coord is None:
                return_val = None
            elif instruction[0] == "b":
                midpoint = ((first_coord[0] + second_coord[0]) // 2, (first_coord[1] + second_coord[1]) // 2)
                connections.append((first_coord, midpoint))
                connections.append((midpoint, second_coord))
                return_val = midpoint
                resolved[location] = return_val
            else:
                new_point = ((2*first_coord[0] - second_coord[0]), (2*first_coord[1] - second_coord[1]))
                update_dict_arr(loc_map, location, new_point)
                connections.append((first_coord, new_point))
                connections.append((new_point, second_coord))
                return_val = new_point
                resolved[location] = return_val
        if return_val is None:
            continue
        else:
            break
    current_checks.remove(location)
    return return_val
        
def update_dict_arr(to_check, key, val):
    if to_check.get(key):
        to_check[key].append(val)
    else:
        to_check[key] = [val]

def reverse_val(val):
    if "-" in val:
        return val.replace("-", "+")
    else:
        return val.replace("+", "-")

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
    instructions = (data.split("\n"))
    
    loc_to_dir = {}
    resolved = {}
    connections = []
    # Part 1
    for inst in instructions:
        re_match = COORD_RE.fullmatch(inst)
        if re_match:
            update_dict_arr(loc_to_dir, re_match[1], (int(re_match[2]), int(re_match[3])))
            continue
    
        re_match = FROM_RE.fullmatch(inst)
        if re_match:
            update_dict_arr(loc_to_dir, re_match[1], ("f", (re_match[2], re_match[3]), re_match[4]))
            update_dict_arr(loc_to_dir, re_match[4], ("f", (reverse_val(re_match[2]), reverse_val(re_match[3])), re_match[1])), 
            continue

        re_match = BTW_RE.fullmatch(inst)
        if re_match:
            update_dict_arr(loc_to_dir, re_match[1],  ("b", re_match[2], re_match[3]))
            update_dict_arr(loc_to_dir, re_match[2],  ("r", re_match[1], re_match[3]))
            update_dict_arr(loc_to_dir, re_match[3],  ("r", re_match[1], re_match[2]))
            continue

    print(calculate_coordinate("SHOVEL", loc_to_dir, connections, [], resolved))
    # Part 2
    # There's no direct "X" in keys it turns out
    #print([x for x in loc_to_dir.keys() if "X" in x])
    # Get all the rest of the points on there in case it matters
    
    for key, item in loc_to_dir.items():
        if not key in resolved:
            ans = calculate_coordinate(key, loc_to_dir, connections, [], resolved)
            if ans is not None:
                resolved[key] = ans
    coords = [val for _, val in resolved.items() if isinstance(val[0], int)]
    # normal cartesian didn't work
    print(connections)
     
    plt.scatter(*zip(*coords))
    for connection in connections:
        plt.plot(*zip(*connection), color='k')
    plt.gca().set_aspect('equal')
    # Polar (lol) coords?
    #fig, ax = plt.subplots(subplot_kw={'projection': 'polar'})
    #rhos, phis = zip(*(cart2pol(x, y) for x, y in coords))
    #ax.scatter(phis, rhos)
    #ax.set_thetamin(0)
    #ax.set_thetamax(90)
    #ax.set_rlim(17000, 27000)...............l.l
    plt.show()

