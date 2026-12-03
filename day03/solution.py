from pathlib import Path
import sys
from collections import Counter
from functools import reduce
import pandas as pd

HERE = Path(__file__).parent


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    raw_table = pd.read_table(HERE / name, header=None)
    full_table = raw_table[0].str.split("", expand=True).reset_index(drop=True).iloc[:, 1:-1]
    full_table.columns -=1
    print(full_table)
    print(full_table[1][0])
