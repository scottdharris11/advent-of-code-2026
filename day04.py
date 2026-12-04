"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 4", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    instructions = 0
    for line in lines:
        instructions += least_instr_count(line)
    return instructions

@runner("Day 4", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

def least_instr_count(label: str) -> int:
    """determine the least amount of instructions to fill lable"""
    if len(label) - label.count('?') <= 1:
        return 1
    p = find_pattern(label, "", 0, None)
    #print(f"len: {len(p)}, pattern: {p}")
    return len(p)

def find_pattern(label: str, pattern: str, i: int, best: str) -> str:
    """find the smallest pattern to meet the label"""
    if best is not None and len(pattern) >= len(best):
        return None
    if len(pattern) > 0 and pattern_match(label, pattern):
        return pattern
    if label[i] == '?':
        b = best
        for c in "roygbv":
            p = find_pattern(label, pattern + c, i + 1, b)
            if p is not None and (b is None or len(p) < len(b)):
                b = p
        return b
    return find_pattern(label, pattern + label[i], i + 1, best)

def pattern_match(label:str, pattern: str) -> bool:
    """determine if the repeating pattern supplied would match label"""
    pi = -1
    pl = len(pattern)
    for c in label:
        pi += 1
        if pi >= pl:
            pi = 0
        if c == '?':
            continue
        if pattern[pi] != c:
            return False
    return True

# Data
data = read_lines("input/day04/input.txt")
sample = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""".splitlines()

# Part 1
assert least_instr_count(sample[0]) == 3
assert least_instr_count(sample[1]) == 2
assert least_instr_count(sample[2]) == 5
assert least_instr_count(sample[3]) == 4
assert least_instr_count(sample[4]) == 1
assert least_instr_count(sample[5]) == 1
assert solve_part1(sample) == 16
assert solve_part1(data) == 7920

# Part 2
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
