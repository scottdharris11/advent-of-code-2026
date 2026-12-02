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
    # get count of each instruction type in program
    instruction_counts = {}
    for i in program:
        instruction_counts[i] = instruction_counts.get(i,0) + 1

    # rearrange the program on the fly to execute each instruction
    # in a manner that will result in the longest travelled route.
    # to do this, we will find the instruction with the maximum
    # distance from the current location and execute it on each pass.
    # since we know that the longest distnance will always be between
    # an instruction and itself, we can use that to reduce loops.
    distances = instruction_distances("roygbv")
    travelled = 0
    curr_point = 'r'
    while True:
        next_point = None
        next_point_distance = 0
        next_point_count = 0
        for p,c in instruction_counts.items():
            d = distances[(curr_point,p)]
            if d > next_point_distance:
                next_point = p
                next_point_distance = d
                next_point_count = c
        if next_point is None:
            break
        del instruction_counts[next_point]
        p2p_distance = distances[(next_point,next_point)]
        travelled += next_point_distance + ((next_point_count-1) * p2p_distance)
        curr_point = next_point
    return travelled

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
sample5 = "rybryb".splitlines()[0]
sample6 = "vrvbvg".splitlines()[0]
sample7 = "groovyyoyo".splitlines()[0]
sample8 = "roygbvroygbvroygbv".splitlines()[0]

# Part 1
assert solve_part1(sample) == 16
assert solve_part1(sample2) == 11
assert solve_part1(sample3) == 30
assert solve_part1(sample4) == 35
assert solve_part1(data) == 3415

# Part 2
assert solve_part2(sample5) == 32
assert solve_part2(sample6) == 33
assert solve_part2(sample7) == 55
assert solve_part2(sample8) == 103
assert solve_part2(data) == 5467
