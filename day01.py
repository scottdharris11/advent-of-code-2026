"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 1", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    counts_by_id = {}
    for line in lines:
        i = int(line)
        counts_by_id[i] = counts_by_id.get(i,0) + 1
    pairs = sorted(counts_by_id.items(), key=lambda item:item[1], reverse=True)
    return pairs[0][0] * pairs[1][0] * pairs[2][0]

@runner("Day 1", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

# Data
data = read_lines("input/day01/input.txt")
sample = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76""".splitlines()

# Part 1
assert solve_part1(sample) == 186276
assert solve_part1(data) == 134626765

# Part 2
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
