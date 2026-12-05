"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner
from utilities.search import PriorityQueue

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
    barcode = ''.join(lines)
    print(barcode)
    return least_instr_count(barcode)

def least_instr_count(label: str) -> int:
    """determine the least amount of instructions to fill lable"""
    if len(label) - label.count('?') <= 1:
        return 1
    q = PriorityQueue()
    queue_possible(label, "", q)
    p = find_pattern(label, q)
    if p is None:
        # no repeating pattern found, must give all instructions
        return len(label)
    return len(p)

def find_pattern(label: str, q: PriorityQueue) -> str:
    """find the smallest pattern to meet the label"""
    while not q.empty():
        # get next possiblity and check for match
        pattern = q.next()
        if pattern_match(label, pattern):
            return pattern
        queue_possible(label, pattern, q)
    return None

def queue_possible(label: str, pattern: str, q: PriorityQueue) -> None:
    """queue up possible pattern extensions"""
    i = len(pattern)
    if i >= len(label):
        return
    if label[i] == '?':
        for c in "roygbv":
            #if pattern_plausible(label[i+1:], pattern+c):
            q.queue(pattern + c, i)
    else:
        q.queue(pattern + label[i], i)

def pattern_match(label:str, pattern: str) -> bool:
    """determine if the repeating pattern supplied would match label"""
    pi = -1
    pl = len(pattern)
    if pl == 0:
        return False
    for c in label:
        pi += 1
        if pi >= pl:
            pi = 0
        if c == '?':
            continue
        if pattern[pi] != c:
            return False
    return True

def pattern_plausible(label:str, pattern: str) -> bool:
    """determine if the supplied pattern chunk is a fit in at least one spot"""
    ll = len(label)
    pl = len(pattern)
    if pl == 0:
        return True
    for li in range(ll):
        matched = True
        for pi in range(pl):
            if li + pi >= ll:
                break
            if label[li+pi] == '?':
                continue
            if pattern[pi] != label[li+pi]:
                matched = False
                break
        if matched is True:
            return True
    return False

# Data
data = read_lines("input/day04/input.txt")
sample = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""".splitlines()
sample2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r""".splitlines()

# Part 1
#assert least_instr_count(sample[0]) == 3
#assert least_instr_count(sample[1]) == 2
assert least_instr_count(sample[2]) == 5
#assert least_instr_count(sample[3]) == 4
#assert least_instr_count(sample[4]) == 1
#assert least_instr_count(sample[5]) == 1
#assert solve_part1(sample) == 16
#assert solve_part1(data) == 7920

# Part 2
#assert solve_part2(sample2) == 16
#assert solve_part2(data) == 0
