from pathlib import Path
import sys
import math
HERE = Path(__file__).parent

def str_length(n, c):
    return c + ((n*(n+1))//2) - 1

def reverse_map(n, L, i):
    return int(n - 1 + (L - i))

def step(i, c):
    return int(math.floor(math.isqrt(1 + 8*(i -c))/2 - .5)) + 1

def get_original_letter(i, seed):
    n = step(i, len(seed))
    L = str_length(n, len(seed))
    old_index = reverse_map(n, L, i)
    if old_index < len(seed):
        return seed[old_index]
    else:
        return get_original_letter(old_index, seed)


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
    parameters = data.split("\n")

    seed = parameters[0].replace("Seed: ", "")
    start = int(parameters[1].replace("Password start: ", ""))
    length = int(parameters[2].replace("Password length: ", ""))

    # Part 1
    print(seed, start, length)
    extended_seed_string = seed
    step_count = 0
    while len(extended_seed_string) < start + length:
        extra_str = extended_seed_string[step_count:step_count*2 + 1]
        extended_seed_string += extra_str[::-1]
        step_count += 1
    
    password = extended_seed_string[start - 1:start + length - 1]
    print(password)

    # Part 2
    extended_start = start + 100000000000000
    password = ""
    for i in range(extended_start - 1, extended_start + length - 1):
        password += get_original_letter(i, seed)
    print(password)        
