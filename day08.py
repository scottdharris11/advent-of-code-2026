"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 8", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    seed, start, length = parse_input(lines)
    return find_password(seed, start, length)

@runner("Day 1", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

def parse_input(lines: list) -> tuple[str,int,int]:
    """parse input values from the lines"""
    seed = lines[0].split(": ")[1]
    start = int(lines[1].split(": ")[1])
    length = int(lines[2].split(": ")[1])
    return (seed, start, length)

def find_password(seed: str, start: int, length: int) -> str:
    """compute password from seed"""
    work = seed
    workl = len(work)
    itr = 1
    while workl < start + length:
        work += "".join(reversed(work[itr-1:itr-1+itr]))
        workl += itr
        itr += 1
    return work[start-1:start+length-1]

# Data
data = read_lines("input/day08/input.txt")
sample = """Seed: abcde
Password start: 60
Password length: 8""".splitlines()

# Part 1
assert solve_part1(sample) == "dceacbed"
assert solve_part1(data) == ""

# Part 2
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
