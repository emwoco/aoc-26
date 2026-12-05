from pathlib import Path
import sys
from itertools import product

HERE = Path(__file__).parent


def use_button(button, initial_val):
    # We always round down, so just truncate with int()
    val = initial_val
    if "/" in button:
        button_val = int(button.replace("/", ""))
        val = f"{int(int(val) / button_val)}"
    elif "*" in button:
        button_val = int(button.replace("*", ""))
        val = f"{int(int(val) * button_val)}"
    elif "->" in button:
        vals = button.split("->")
        val = val.replace(vals[0], vals[1])
    elif button == "oct":
        val = oct(int(val))[2:]
    elif button == "bksp":
        if len(val) == 1:
            val = "0"
        else:
            val = val[:-1]
    else:
        if val == "0":
            val = button
        else:
            val = val + button
    if len(val) > 4:
        return initial_val
    return val


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
    buttons = data.replace("[", "").replace("]", "").split(" ")
    
    # Part 1
    all_reachable = set()
    # This technically only counts exactly 3 instead of <=3 presses, but it ends up being identical in input cases
    for button_combo in product(buttons, repeat=3):
        starting_val = "0"
        for button in button_combo:
            starting_val = use_button(button, starting_val)
        all_reachable.add(int(starting_val))

    #print(sorted(all_reachable))
    print(f"Sum of exactly 3 button presses: {sum(all_reachable)}")
    
    # Part 2
    # We gotta do some dynamic programming shit here probably
    # e: no actually, just traversal, doesn't matter how we end up at a value
    all_reachable = set()
    value_map = {}
    working_vals = ["0"]

    while len(working_vals) > 0:
        next_val = working_vals.pop()
        # technically this messes up on leading zeroes but that's never relevant
        # (really just done to make the sum clean without messing with more int casting
        if int(next_val) in all_reachable:
            continue
        all_reachable.add(int(next_val))
        for button in buttons:
            cand_val = use_button(button, next_val)
            if int(cand_val) in all_reachable:
                continue
            working_vals.append(cand_val)


    #print(sorted(all_reachable))
    print(f"Sum of any # of button presses: {sum(all_reachable)}")
    
