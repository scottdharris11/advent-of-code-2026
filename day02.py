"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 2", "Part 1")
def solve_part1(program: str) -> int:
    """part 1 solving function"""
    distances = instruction_distances("roygbv")
    travelled = 0
    curr_point = 'r'
    for next_point in program:
        travelled += distances[(curr_point,next_point)]
        curr_point = next_point
    return travelled

@runner("Day 2", "Part 2")
def solve_part2(program: str) -> int:
    """part 2 solving function"""
    return 0

def instruction_distances(path: str) -> dict[tuple[chr,chr],int]:
    """build dictionary of distances between points"""
    distances = {}
    for f in path:
        for t in path:
            distances[(f,t)] = distance_between(path, f, t)
    return distances

def distance_between(path: str, f: chr, t: chr) -> int:
    """calculate the distance between to points"""
    if f == t:
        return len(path)
    fi = path.find(str(f))
    ti = path.find(str(t))
    if fi > ti:
        return len(path) - fi + ti
    return ti - fi

# Data
data = read_lines("input/day02/input.txt")[0]
sample = """obbvb""".splitlines()[0]
sample2 = "roygbv".splitlines()[0]
sample3 = "vbgyor".splitlines()[0]
sample4 = "vvvvvv".splitlines()[0]

# Part 1
assert solve_part1(sample) == 16
assert solve_part1(sample2) == 11
assert solve_part1(sample3) == 30
assert solve_part1(sample4) == 35
assert solve_part1(data) == 0

# Part 2
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
