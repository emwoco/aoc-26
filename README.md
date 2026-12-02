# Advent of Code 2026

Each day lives in its own folder (`day01/`, `day02/`, …) with:

- `solution.py`: the solution
- `input.txt`: your puzzle input (git-ignored)
- `example.txt`: the example input from the puzzle text

```sh
uv run day01/solution.py               # runs against input.txt
uv run day01/solution.py example.txt   # runs against the example
cp -r day01 day02                      # start a new day
uv add numpy                           # add a dependency shared by all days
```
