from pathlib import Path
import sys
from collections import Counter
from functools import reduce

HERE = Path(__file__).parent


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
    vals = [int(x) for x in data.split()]
    counter = Counter(vals)
    mc = counter.most_common(n=3)
    print(f"Most common values: {[x[0] for x in mc]}")
    print(f"Result: {reduce(lambda a,b: a*b, [x[0] for x in mc])}")
    lc = counter.most_common()[-3:]
    print(f"Least common values: {[x[0] for x in lc]}")
    print(f"Result: {reduce(lambda a,b: a*b, [x[0] for x in lc])}")
