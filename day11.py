"""utility imports"""
from utilities.data import read_lines
from utilities.range import RangeSet
from utilities.runner import runner

@runner("Day 11", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    commands = parse_commands(lines, False)
    acc = 2026
    for c in commands:
        acc = c.execute(acc)
    return acc

@runner("Day 11", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    commands = parse_commands(lines, True)
    # compute the commands in reverse starting with the expected output
    # of 2026, working backwards.  In the real input (not sample), the
    # number of values gets way too high, so tracking ranges and testing
    # the edges of the range should save storage and calculations.  some
    # ranges may split on a step and some ranges can be merge/consolidated
    # as well to save along the way.
    commands.reverse()
    values = RangeSet((2026,2026))
    for i, c in enumerate(commands):
        print(f"evaluating reverse command {i+1} with {values.range_count()} ranges")
        print(values)
        nvalues = RangeSet()
        for v in values:
            reverse_range(v, c, nvalues)
        values = nvalues
    return values.number_count()

class Command:
    """represents structure of a computer command"""
    def __init__(self, line: str, reverse: bool):
        self.line = line
        self.exe = None
        self.constant = None
        self.condition = None
        self.condition_constant = None
        pieces = line.split(" ")
        if pieces[2] == "acc":
            self.exe = self.add
            if reverse:
                self.exe = self.add_reverse
            self.constant = int(pieces[4])
        else:
            self.exe = self.subtract
            self.constant = int(pieces[2])
        if len(pieces) > 5:
            self.condition_constant = int(pieces[8])
            if pieces[7] == ">":
                self.condition = self.greater_than
            else:
                self.condition = self.less_than

    def __repr__(self):
        return self.line

    def execute(self, acc: int) -> int:
        """execution command"""
        if self.condition is None:
            return self.exe(acc)
        if self.condition(acc):
            return self.exe(acc)
        return acc

    def add(self, acc: int) -> int:
        """add command"""
        return acc + self.constant

    def add_reverse(self, acc: int) -> int:
        """reverse the add operation"""
        return acc - self.constant

    def subtract(self, acc: int) -> int:
        """subtract command"""
        return self.constant - acc

    def less_than(self, acc: int) -> bool:
        """less than condition check"""
        return acc < self.condition_constant

    def greater_than(self, acc: int) -> bool:
        """greater than condition check"""
        return acc > self.condition_constant

def parse_commands(lines: list, reverse: bool) -> list[Command]:
    """parse commands from input"""
    return [Command(l, reverse) for l in lines]

def reverse_range(value: tuple[int,int], c: Command, values: RangeSet):
    """check range against reverse logic in command to determine potential inputs"""
    begin, end = value
    if c.condition is not None:
        begin_in_cond = c.condition(begin)
        end_in_cond = c.condition(end)
        if not begin_in_cond and not end_in_cond:
            # range is outside condition, so would expect that input in, add range
            values.add_range((begin, end))
        elif not begin_in_cond:
            # beginning outside range, but end not, add range based on condition constant
            values.add_range((begin, c.condition_constant))
        elif not end_in_cond:
            # ending outside range, but not beginning, add range based on condition constant
            values.add_range((c.condition_constant, end))

    # execute the command to see what input values would have to be to meet outputs
    # flip begin/end since some negative subtractions can flip them
    begin_in = c.exe(begin)
    end_in = c.exe(end)
    if end_in < begin_in:
        begin_in, end_in = end_in, begin_in

    if c.condition is None:
        # no condition, so no need to look for merges
        values.add_range((begin_in, end_in))
    else:
        begin_in_cond = c.condition(begin_in)
        end_in_cond = c.condition(end_in)
        if begin_in_cond and end_in_cond:
            # range is inside condition such that it would execute, add it all
            values.add_range((begin_in, end_in))
        elif begin_in_cond:
            # beginning inside range, but end not, add range based on condition constant
            values.add_range((begin_in, c.condition_constant-1))
        elif end_in_cond:
            # ending inside range, but not beginning, add range based on condition constant
            values.add_range((c.condition_constant+1, end_in))

# Data
data = read_lines("input/day11/input.txt")
sample = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385              
acc = acc + -359""".splitlines()

# Part 1
assert solve_part1(sample) == 3545
assert solve_part1(data) == 144239902

# Part 2
assert solve_part2(sample) == 40
#assert solve_part2(data) < 169467959849196
