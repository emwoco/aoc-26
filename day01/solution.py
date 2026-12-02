from pathlib import Path
import sys

HERE = Path(__file__).parent


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    data = (HERE / name).read_text().strip()
