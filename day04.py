"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 4", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    instructions = 0
    for line in lines:
        instructions += least_instructions(line)
    return instructions

@runner("Day 4", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    barcode = ''.join(lines)
    return least_instructions(barcode)

def least_instructions(label: str) -> int:
    """determine the least number of instructions that can be used to produce label"""
    for count in range(1, len(label)+1):
        if eval_pattern_count(label, count):
            return count
    return len(label)

def eval_pattern_count(label: str, count: int) -> bool:
    """determine if a pattern of supplied count can be used to produce label"""
    # start with a pattern of all wildcards. chunk the label up by the 
    # pattern length count.  then cycle through chunks looking to see
    # if characters in the chunk align with previous constant indexes
    pattern = ['?'] * count
    for begin in range(0, len(label), count):
        chunk = label[begin:begin+count]
        for i, c in enumerate(chunk):
            if c != '?':
                if pattern[i] not in ['?', c]:
                    return False
                pattern[i] = c
    return True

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
assert least_instructions(sample[0]) == 3
assert least_instructions(sample[1]) == 2
assert least_instructions(sample[2]) == 5
assert least_instructions(sample[3]) == 4
assert least_instructions(sample[4]) == 1
assert least_instructions(sample[5]) == 1
assert solve_part1(sample) == 16
assert solve_part1(data) == 7920

# Part 2
assert solve_part2(sample2) == 16
assert solve_part2(data) == 1912
