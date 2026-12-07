from pathlib import Path
import sys, math
import numpy as np
import pandas as pd
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
HERE = Path(__file__).parent

def next_coord_side(coord, max_len, grid):
    if coord[0] in [1, max_len]:
        if grid.loc[coord[0], coord[1]+1] == 0:
            return (coord[0], coord[1]+1)
        else:
            return (coord[0], coord[1]-1)
    else:
        if grid.loc[coord[0]+1, coord[1]] == 0:
            return (coord[0]+1, coord[1])
        else:
            return (coord[0]-1, coord[1])


def next_coord_side_4(coord, max_len, grid):
    if coord[0] == 1:
        return (2, coord[1])
    elif coord[1] == 1:
        return (coord[0], 2)
    elif coord[0] == max_len:
        return (max_len-1, coord[1])
    else:
        return (coord[0], max_len-1)

def next_coord_middle_2(coord, intersect, light_to_coords, full_grid):
    first_coord = light_to_coords[intersect.pop()]
    second_coord = light_to_coords[intersect.pop()]
    if first_coord[0] == second_coord[0]:
        return (first_coord[0], max(second_coord[1], first_coord[1]) - 1)
    elif first_coord[1] == second_coord[1]:
        return (max(first_coord[0], second_coord[0])-1, first_coord[1])
    elif full_grid.loc[first_coord[0], second_coord[1]] == 0:
        return (first_coord[0], second_coord[1])
    else:
        return (second_coord[0], first_coord[1])

def next_coord_middle_4(coord, intersect, light_to_coords, full_grid):
    first_coord = light_to_coords[intersect.pop()]
    print(first_coord)
    next_coord = [-1, -1]
    while next_coord[0] != first_coord[0] and next_coord[1] != first_coord[1]:
        next_coord = light_to_coords[intersect.pop()]
        print(next_coord)
    if first_coord[0] == next_coord[0]:
        return (first_coord[0], max(next_coord[1], first_coord[1]) - 1)
    elif first_coord[1] == next_coord[1]:
        return (max(first_coord[0], next_coord[0])-1, first_coord[1])

def next_coord_corner(coord, max_len):
    if coord == (1, max_len):
        return (1, max_len-1)
    elif coord == (max_len, max_len):
        return (max_len - 1, max_len)
    else:
        return (max_len, 2)

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip().split()
    
    connections = {}
    # Part 1
    for instruction in data:
        start, end = instruction.split('-')
        start = int(start)
        end = [int(x) for x in end.split(',')]
        if start not in connections:
            connections[start] = []
        for light in end:
            connections[start].append(light)
            if light not in connections:
                connections[light] = []
            connections[light].append(start)
    from pprint import pprint
    pprint(connections)
    side_length = int(math.sqrt(len(connections.keys())))
    full_grid = pd.DataFrame(0, index=range(1,side_length+1), columns=range(1,side_length+1))
    corners = {key: value for key, value in connections.items() if len(value) == 2}
    # this is yucky i could probably make it a base case in the loop or something
    first_corner = list(corners.keys())[0]
    full_grid.loc[1,1] = first_corner
    full_grid.loc[1,2] = connections[first_corner][0]
    full_grid.loc[2,1] = connections[first_corner][1]
    light_to_coords = {
                first_corner: (1, 1),
                connections[first_corner][0]: (1,2),
                connections[first_corner][1]: (2,1)
            }
    to_place = [(connections[first_corner][0], (1,2)), (connections[first_corner][1], (2,1))]
    visited_lights = {first_corner, connections[first_corner][0], connections[first_corner][1]}
    while len(to_place) > 0:
        #print(full_grid)
        next_val, next_coord = to_place.pop(0)
        print("Next visit: ",next_val, next_coord)

        for light in connections[next_val]:
            print(f"Checking light: {light}")
            if light in visited_lights:
                continue
            
            #print(connections[light])
            light_coord = None
            # corner
            if next_coord[0] in [1,side_length] and next_coord[1] in [1,side_length]:
                #print("corner")
                light_coord = next_coord_corner(next_coord, side_length)
            # we're on the edge
            elif next_coord[0] in [1,side_length] or next_coord[1] in [1,side_length]:
                #print("edge")
                if len(connections[light]) in [2,3]:
                    light_coord = next_coord_side(next_coord, side_length, full_grid)
                else:
                    light_coord = next_coord_side_4(next_coord, side_length, full_grid)
            # we're in the middle
            else:
                intersect = set(connections[light]) & visited_lights
                print(len(intersect))
                if len(intersect) == 2:
                    light_coord = next_coord_middle_2(next_coord, intersect, light_to_coords, full_grid)
                elif len(intersect) == 4:
                    light_coord = next_coord_middle_4(next_coord, intersect, light_to_coords, full_grid)
                else:
                    print(intersect)
            if light_coord:
                full_grid.loc[light_coord[0], light_coord[1]] = light
                to_place.append((light, light_coord))
                light_to_coords[light] = light_coord
                visited_lights.add(light)

    print(full_grid)
    middle = (side_length // 2 ) + 1
    print(full_grid.loc[middle, middle])

    # Part 2
    def where(a, light_id):
        r, c = np.argwhere(a == light_id)[0]
        return int(r), int(c)

    def check(a):
        print(f"1 is at row, col: {where(a, 1)}")
        print(f"2 is at row, col: {where(a, 2)}")
        print(f"3 is at row, col: {where(a, 3)}")

    
    arr = full_grid.to_numpy()
    orientations = []
    # this is from claude, i don't know np/pd that well
    for k in range(4):
        orientations.append(np.rot90(arr, k))
        orientations.append(np.fliplr(np.rot90(arr, k)))
    for o in orientations:
        check(o)
    # Manual check shows this is the right orientation (with an offset of +20, +26 LMAOOOOOOOO)
    print(where(orientations[-2], 2026))





