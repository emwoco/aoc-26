from pathlib import Path
import sys, math
from collections import Counter
from functools import reduce
import pandas as pd
import numpy as np
from itertools import combinations

HERE = Path(__file__).parent

def distance(p1, p2):
    denom = p2[0] - p1[0]
    if denom == 0:
        return 0
    return math.sqrt(((p2[1] - p1[1]) ** 2) + denom ** 2)

def slope(p1, p2):
    denom = p2[0] - p1[0]
    if denom == 0:
        return 0
    num = p2[1] - p1[1]
    return num / denom

def recip_points(p1, p2):
    p_dist = distance(p1, p2)
    if p_dist == 0:
        return []
    p_slope = slope(p1, p2)
    if p_slope == 0:
        return []
    dx = (p_dist / math.sqrt(1 + p_slope ** 2))
    dy = p_slope * dx
    print(dx, dy)
    if int(dx) != dx or int(dy) != dy:
        return []
    cand_1 = [(p1[0] + dx, p1[1] + dy), (p2[0] + dx, p2[1] + dy)]
    cand_2 = [(p1[0] - dx, p1[1] - dy), (p2[0] - dx, p2[1] - dy)]
    return [cand_1, cand_2]


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    raw_table = pd.read_table(HERE / name, header=None)
    # Why isn't there a function that just parses this into a dataframe!!!!!
    full_table = raw_table[0].str.split("", expand=True).reset_index(drop=True).iloc[:, 1:-1]
    full_table.columns -= 1
    
    # Part 1
    num_squares = 0
    all_points = []
    for i in range(0, len(full_table)):
        row = full_table.iloc[i]
        cols = list(np.where(row == "#")[0].flatten())
        for col in cols:
            all_points.append((i, col))
        for c in combinations(cols, 2):
            diff = c[1] - c[0]
            if i + diff <= len(full_table) - 1:
                if full_table[c[0]][i + diff] == "#" and full_table[c[1]][i + diff] == "#":
                    num_squares += 1
                    print(c)
    print(f"Number of squares: {num_squares}")

    # Part 2
    num_rotated_squares = 0
    for d in combinations(all_points, 2):
       point1 = d[0]
       point2 = d[1]
       print(d)
       cands = recip_points(d[0], d[1])
       for cand in cands:
           #print("cand", cand)
           cand_p1 = cand[0]
           cand_p2 = cand[1]
           try:
               #print(full_table[cand_p1[1]][cand_p1[0]], full_table[cand_p2[1]][cand_p2[0]])
               if full_table[cand_p1[1]][cand_p1[0]] == "#" and full_table[cand_p2[1]][cand_p2[0]] == "#":
                   num_rotated_squares += 1
           except Exception as e:
               print(e)
               continue

    print(num_squares + num_rotated_squares/4)


