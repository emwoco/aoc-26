from pathlib import Path
import sys, re
from itertools import product
import matplotlib.pyplot as plt
import numpy as np
from sympy import symbols, linsolve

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

def calculate_coordinate(location, loc_map, connections):
    instruction = loc_map.get(location, None)
    if not instruction:
        return None
    if isinstance(instruction[0], int):
        return instruction
    elif instruction[0] == "f":
        base_coord = calculate_coordinate(instruction[2], loc_map, connections)
        if base_coord is None:
            return None
        x, y = instruction[1]
        new_x = update_value(x, base_coord[0])
        new_y = update_value(y, base_coord[1])
        connections.append(((new_x, new_y), base_coord))
        loc_map[location] = (new_x, new_y)
        return (new_x, new_y)
    else:
        # Do some between math
        first_coord = calculate_coordinate(instruction[1], loc_map, connections)
        second_coord = calculate_coordinate(instruction[2], loc_map, connections)
        if first_coord is None or second_coord is None:
            return None
        midpoint = ((first_coord[0] + second_coord[0]) // 2, (first_coord[1] + second_coord[1]) // 2)
        loc_map[location] = midpoint
        connections.append((first_coord, midpoint))
        connections.append((midpoint, second_coord))
        return midpoint
# Part 2 fns

def find_unresolved(loc, i_type, data,  resolved):
    if i_type == "f":
        coords = {loc, data[1]}
    else:
        coords = {loc, data[0], data[1]}
    return coords - set(resolved.keys())

def reverse_val(val):
    if "-" in val:
        return val.replace("-", "+")
    else:
        return val.replace("+", "-")

def find_all_points(resolved, instructions, connections):
    made_progress = True
    while made_progress:
        made_progress = False
        for i_type, i_loc, i_data in instructions:
            unresolved_locs = find_unresolved(i_loc, i_type, i_data, resolved)
            if len(unresolved_locs) == 1:
                if i_type == "f":
                    if i_loc not in resolved:
                        base_coord = resolved[i_data[1]]
                        x,y = i_data[0]
                        new_x = update_value(x, base_coord[0])
                        new_y = update_value(y, base_coord[1])
                        resolved[i_loc] = (new_x, new_y)
                        made_progress = True
                    else:
                        base_coord = resolved[i_loc]
                        x,y = i_data[0]
                        new_x = update_value(reverse_val(x), base_coord[0])
                        new_y = update_value(reverse_val(y), base_coord[1])
                        resolved[i_data[1]] = (new_x, new_y)
                        made_progress = True
                    connections.append((resolved[i_loc], resolved[i_data[1]]))
                else:
                    if i_loc not in resolved:
                        first_coord = resolved[i_data[0]]
                        second_coord = resolved[i_data[1]]
                        midpoint = ((first_coord[0] + second_coord[0]) // 2, (first_coord[1] + second_coord[1]) // 2)
                        resolved[i_loc] = midpoint
                        connections.append((first_coord, midpoint))
                        connections.append((midpoint, second_coord))
                        made_progress = True
                    else:
                        # Y = 2X - Z
                        if i_data[0] not in resolved:
                            y = i_data[0]
                            z = i_data[1]
                        else:
                            y = i_data[1]
                            z = i_data[0]
                        z_val = resolved[z]
                        loc_val = resolved[i_loc]
                        new_coord = ((2*loc_val[0] - z_val[0]), (2*loc_val[1] - z_val[1]))
                        resolved[y] = new_coord
                        connections.append((resolved[y], resolved[i_loc]))
                        connections.append((resolved[i_loc], resolved[z]))
                        made_progress = True

def term(name, axis, resolved):
    if name in resolved:
        return resolved[name][axis]
    return symbols(f"{name}_{'xy'[axis]}")

def convert_to_equation(inst, resolved):
    i_type, i_loc, i_data = inst
    if i_type == "f":
        offset, base = i_data
        x_eq = term(i_loc, 0, resolved) - term(base, 0, resolved) - int(offset[0])
        y_eq = term(i_loc, 1, resolved) - term(base, 1, resolved) - int(offset[1])
    else:
        first, second = i_data
        # midpoint written as 2*loc = first + second to keep everything integer
        x_eq = 2*term(i_loc, 0, resolved) - term(first, 0, resolved) - term(second, 0, resolved)
        y_eq = 2*term(i_loc, 1, resolved) - term(first, 1, resolved) - term(second, 1, resolved)
    return [x_eq], [y_eq]

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
    instructions = (data.split("\n"))
    
    loc_to_dir = {}
    connections = []
    parsed = []
    resolved = {}
    # Part 1
    for inst in instructions:
        re_match = COORD_RE.fullmatch(inst)
        if re_match:
            loc_to_dir[re_match[1]] = (int(re_match[2]), int(re_match[3]))
            if re_match[1] in resolved:
                print(f"double definition for {re_match[1]}: {resolved[re_match[1]]}, {(int(re_match[2]), int(re_match[3]))}")
            else:
                resolved[re_match[1]] = (int(re_match[2]), int(re_match[3]))
            continue
    
        re_match = FROM_RE.fullmatch(inst)
        if re_match:
            loc_to_dir[re_match[1]] = ("f", (re_match[2], re_match[3]), re_match[4])
            parsed.append(("f", re_match[1], ((re_match[2], re_match[3]), re_match[4])))
            continue

        re_match = BTW_RE.fullmatch(inst)
        if re_match:
            loc_to_dir[re_match[1]] = ("b", re_match[2], re_match[3])
            parsed.append(("b", re_match[1], (re_match[2], re_match[3])))
            continue

    print(calculate_coordinate("SHOVEL", loc_to_dir, connections))
    # Part 2
    new_connections = []
    # There's no direct "X" in keys it turns out
    #print([x for x in loc_to_dir.keys() if "X" in x])

    # Get all the rest of the points on there in case it matters
    # Well, not all the points, turns out there's a bunch that need an equation solver. 
    find_all_points(resolved, parsed, new_connections)
    coords = [val for _, val in resolved.items()]
    all_y_eq = []
    all_x_eq = []
    for i_type, i_loc, i_data in parsed:
        unresolved_locs = find_unresolved(i_loc, i_type, i_data, resolved)
        if len(unresolved_locs) > 1:
            x_eq, y_eq = convert_to_equation((i_type, i_loc, i_data), resolved)
            all_y_eq += y_eq
            all_x_eq += x_eq
    # normal cartesian didn't work
    print(new_connections)
    print(all_x_eq, all_y_eq)
    x_syms = sorted(set().union(*(eq.free_symbols for eq in all_x_eq)), key=str)
    y_syms = sorted(set().union(*(eq.free_symbols for eq in all_y_eq)), key=str)
    (x_sol,) = linsolve(all_x_eq, x_syms)
    (y_sol,) = linsolve(all_y_eq, y_syms)
    x_vals = dict(zip(x_syms, x_sol))
    y_vals = dict(zip(y_syms, y_sol))
    # Turns out there's an X in the values only present in equations, I just got X_x and X_y from these for Part 2
    #from pprint import pprint
    #pprint(x_vals, sort_dicts=False)
    p#print(y_vals, sort_dicts=False)
    print(x_vals[symbols("X_x")], y_vals[symbols("X_y")])

    # Don't need
    #plt.scatter(*zip(*coords))
    #for connection in new_connections:
     #   plt.plot(*zip(*connection), color='k')
    #plt.gca().set_aspect('equal')
    # Polar (lol) coords? nope
    #fig, ax = plt.subplots(subplot_kw={'projection': 'polar'})
    #rhos, phis = zip(*(cart2pol(x, y) for x, y in coords))
    #ax.scatter(phis, rhos)
    #ax.set_thetamin(0)
    #ax.set_thetamax(90)
    #ax.set_rlim(17000, 27000)...............l.l
    #plt.show()

