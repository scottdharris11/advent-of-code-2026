"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 8", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    seed, start, length = parse_input(lines)
    return find_password(seed, start, length)

@runner("Day 8", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    seed, start, length = parse_input(lines)
    start += 100000000000000
    return find_password(seed, start, length)

def parse_input(lines: list) -> tuple[str,int,int]:
    """parse input values from the lines"""
    seed = lines[0].split(": ")[1]
    start = int(lines[1].split(": ")[1])
    length = int(lines[2].split(": ")[1])
    return (seed, start, length)

def find_password(seed: str, start: int, length: int) -> str:
    """compute password from seed"""
    # 1. iteration count when given index would be reached
    # 2. index of the character within that iteration
    # 3. we can use the iteration value that arrived at that
    #    index to determine the original index it was pulled 
    #    from since each iteration adds the amount of characters
    #    at that iteration.
    # 4. continue till you reach the original seed idx
    # 5. that is the character at that index
    # 6. do that for each index in the password
    #    (skip original iteration count if previous calc covered)
    # 7. combine
    pwd = ""
    pl, pi, px = (None,None,None)
    for idx in range(start, start+length):
        if pl is not None and idx < pl:
            px = idx - (pl - pi)
            #print((pl,pi,px))
        else:
            pl, pi, px = iteration_and_index(seed, idx)
            #print((pl,pi,px))
        l, i, x = (pl, pi, px)
        while l > len(seed):
            # original index for value is iteration it was added plus
            # with the index in the iteration flipped since each one
            # is reversed (i.e. iteration 11, index 1, becomes 21 (end))
            oi = i + (i-x)
            l, i, x = iteration_and_index(seed, oi)
        pwd += seed[x-1]
    return pwd

def iteration_and_index(seed: str, goal_idx: int) -> tuple[int,int,int]:
    """determine the iteration to reach the index and the char index within that iteration"""
    workl = len(seed)
    itr = 0
    while workl < goal_idx:
        itr += 1
        workl += itr
    prev_itr_length = workl - itr
    cidx = goal_idx - prev_itr_length
    return (workl, itr, cidx)

# Data
data = read_lines("input/day08/input.txt")
sample = """Seed: abcde
Password start: 60
Password length: 8""".splitlines()

# Part 1
assert solve_part1(sample) == "dceacbed"
assert solve_part1(data) == "gvhjrvqpmrhjqpmg"

# Part 2
assert solve_part2(sample) == "edebcaac"
assert solve_part2(data) == "qvrmgjqpmgvhjqpr"
