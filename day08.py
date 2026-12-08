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
    # 3. map backwards each iteration (flipping the index to where it would have been previously)
    # 4. continue till you reach the original seed
    # 5. that is the character at that index
    # 6. do that for each index in the password
    # 7. combine
    pwd = ""
    for idx in range(start, start+length):
        l, i, x = iteration_and_index(seed, idx)
        #print((l,i,x))
        while l > len(seed):
            l, i, x = prev_iteration_index(l, i, x)
            #print((l,i,x))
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

def prev_iteration_index(length: int, itr: int, idx: int) -> tuple[int,int,int]:
    """determine the iteration and index that resulted in the supplied iteration and idx"""
    orig_idx = itr + (itr-idx)
    workl = length
    while workl >= orig_idx:
        if itr == 0:
            return (workl, 0, orig_idx)
        workl -= itr
        itr -= 1
    return (workl + itr + 1, itr + 1, orig_idx-workl)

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
