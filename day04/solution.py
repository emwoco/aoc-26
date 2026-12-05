from pathlib import Path
import re
import sys
from itertools import product

HERE = Path(__file__).parent

COLORS = "roygbv"

def validate_strings(base_string, cand_string):
    if len(cand_string) < len(base_string):
        cand_string *= int(len(base_string) / len(cand_string)) + 1
    for i in range(0, len(base_string)):
        if base_string[i] != cand_string[i] and base_string[i] != "?" and cand_string[i] != "?":
            return False
    return True

#Never ended up using this, attempt to increase speed
def make_regex(seq: str) -> re.Pattern:
    if not seq:
        raise ValueError("seq must be non-empty")
    classes = [f"[{re.escape(c)}?]" for c in seq]
    full = "".join(classes)
    # Trailing partial: any proper prefix of seq, built inside-out
    tail = ""
    for cls in reversed(classes[:-1]):
        tail = f"(?:{cls}{tail})?"
    return re.compile(f"(?:{full})*{tail}")

def validate_strings_regex(base_string, cand_string):
    cand_regex = make_regex(cand_string)
    return cand_regex.fullmatch(base_string) is not None

def part1(barcodes):
    total_length = 0
    for barcode in barcodes:
        found_sol = False
        for length in range(1, len(barcode)+1):
            combs = product(COLORS, repeat=length)
            for comb in combs:
                if validate_strings(barcode, comb):
                    total_length += length
                    found_sol = True
                    break
            if found_sol:
                break
    
    print(f"Total length: {total_length}")

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
    barcodes = data.split()

    part1(barcodes)

    # Part 2
    giant_barcode = "".join(barcodes)
    giant_length = 0
    for length in range(1, len(giant_barcode)+1):
        cand_string = giant_barcode[:length]
        # little hacky - this only works because I know the string is long
        if cand_string == len(cand_string) * "?":
            continue
        if validate_strings(giant_barcode, cand_string):
            giant_length = length
            break

    print(f"Giant barcode length: {giant_length}")
