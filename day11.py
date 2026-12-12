"""utility imports"""
from utilities.data import read_lines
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
    values = {2026}
    for i, c in enumerate(commands):
        print(f"evaluating reverse command {i+1} with {len(values)} values/ranges")
        print(f"values: {values}")
        nvalues = set()
        for v in values:
            # range processing
            if isinstance(v, tuple):
                reverse_range(v, c, nvalues)
            else:
                reverse_value(v, c, nvalues)
        values = nvalues
    return count_numbers(values)

class Command:
    """represents structure of a computer command"""
    def __init__(self, line: str, reverse: bool):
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

def reverse_value(value: int, c: Command, values: set):
    """check value against reverse logic in command to determine potential inputs"""
    if c.condition is not None and not c.condition(value):
        add_value_to_set(values, value)
    nv = c.exe(value)
    if c.condition is None or c.condition(nv):
        add_value_to_set(values, nv)
    
def reverse_range(value: tuple[int,int], c: Command, values: set):
    """check range against reverse logic in command to determine potential inputs"""
    begin, end = value
    if c.condition is not None:
        begin_in_cond = c.condition(begin)
        end_in_cond = c.condition(end)
        if not begin_in_cond and not end_in_cond:
            # range is outside condition, so would expect that input in, add range
            add_range_to_set(values, (begin, end))
        elif not begin_in_cond:
            # beginning outside range, but end not, add range based on condition constant
            if c.condition_constant == begin:
                add_value_to_set(values, begin)
            else:
                add_range_to_set(values, (begin, c.condition_constant))
        elif not end_in_cond:
            # ending outside range, but not beginning, add range based on condition constant
            if c.condition_constant+1 == end:
                add_value_to_set(values, end)
            else:
                add_range_to_set(values, (c.condition_constant, end))
    begin_in = c.exe(begin)
    end_in = c.exe(end)
    if end_in < begin_in:
        begin_in, end_in = end_in, begin_in
    if c.condition is None:
        add_range_to_set(values, (begin_in, end_in))
    else:
        begin_in_cond = c.condition(begin_in)
        end_in_cond = c.condition(end_in)
        if begin_in_cond and end_in_cond:
            # range is inside condition, add it all
            add_range_to_set(values, (begin_in, end_in))
        elif begin_in_cond:
            # beginning inside range, but end not, add range based on condition constant
            if c.condition_constant == begin_in:
                add_value_to_set(values, begin_in)
            else:
                add_range_to_set(values, (begin_in, c.condition_constant))
        elif end_in_cond:
            # ending inside range, but not beginning, add range based on condition constant
            if c.condition_constant == end_in:
                add_value_to_set(values, end_in)
            else:
                add_range_to_set(values, (c.condition_constant, end_in))

def add_value_to_set(values: set[int], value: int):
    """add value to set if necessary based on set range contents"""
    if value in values:
        return
    adjacent_before = None
    adjacent_after = None
    for v in values:
        if isinstance(v, tuple):
            b, e = v
            if b <= value <= e:
                # in existing range, we are good
                return
            if b == value + 1:
                adjacent_after = v
            if e == value - 1:
                adjacent_before = v
        else:
            if v == value - 1:
                adjacent_before = v
            if v == value + 1:
                adjacent_after = v
    if adjacent_before is None and adjacent_after is None:
        # not adjancent or in a range, add the value
        values.add(value)
    elif adjacent_before is not None and adjacent_after is not None:
        # between two values, merge all three
        b = adjacent_before
        if isinstance(adjacent_before, tuple):
            b = adjacent_before[0]
        e = adjacent_after
        if isinstance(adjacent_after, tuple):
            e = adjacent_after[1]
        nr = (b, e)
        values.remove(adjacent_before)
        values.remove(adjacent_after)
        values.add(nr)
    elif adjacent_before is not None:
        # value before it, merge with it (range or not)
        b = adjacent_before
        if isinstance(adjacent_before, tuple):
            b = adjacent_before[0]
        nr = (b, value)
        values.remove(adjacent_before)
        values.add(nr)
    elif adjacent_after is not None:
        # value after it, merge with it (range or not)
        e = adjacent_after
        if isinstance(adjacent_after, tuple):
            e = adjacent_after[1]
        nr = (value, e)
        values.remove(adjacent_after)
        values.add(nr)

def add_range_to_set(values: set[int], value: tuple[int,int]):
    """add value to set if necessary based on set range contents"""
    if value in values:
        return
    begin, end = value
    adjacent_before = None
    adjacent_after = None
    remove = []
    for v in values:
        if isinstance(v, tuple):
            b, e = v
            if b <= begin and e >= end:
                # in existing range, we are good
                return
            if begin <= b and end >= e:
                # need to remove since new range swallows up old one
                remove.append(v)
            elif begin < b and (end >= b and end <= e):
                adjacent_after = v
            elif end > e and (begin >= b and begin <= e):
                adjacent_before = v
            elif e + 1 == begin:
                adjacent_before = v
            elif b - 1 == end:
                adjacent_after = v
        else:
            if v == begin - 1:
                adjacent_before = v
            if v == end + 1:
                adjacent_after = v
    for r in remove:
        values.remove(r)
    if adjacent_before is None and adjacent_after is None:
        # not adjancent or in a range, add the value
        values.add(value)
    elif adjacent_before is not None and adjacent_after is not None:
        # between two values, merge all three
        b = adjacent_before
        if isinstance(adjacent_before, tuple):
            b = adjacent_before[0]
        e = adjacent_after
        if isinstance(adjacent_after, tuple):
            e = adjacent_after[1]
        nr = (b, e)
        values.remove(adjacent_before)
        values.remove(adjacent_after)
        values.add(nr)
    elif adjacent_before is not None:
        # value before it, merge with it (range or not)
        b = adjacent_before
        if isinstance(adjacent_before, tuple):
            b = adjacent_before[0]
        nr = (b, end)
        values.remove(adjacent_before)
        values.add(nr)
    elif adjacent_after is not None:
        # value after it, merge with it (range or not)
        e = adjacent_after
        if isinstance(adjacent_after, tuple):
            e = adjacent_after[1]
        nr = (begin, e)
        values.remove(adjacent_after)
        values.add(nr)

def count_numbers(values: set) -> int:
    """count numbers including value ranges within the set"""
    count = 0
    for v in values:
        if not isinstance(v, tuple):
            count += 1
        else:
            begin, end = v
            count += (end-begin) + 1
    return count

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
#assert solve_part1(sample) == 3545
#assert solve_part1(data) == 144239902

# Part 2
assert solve_part2(sample) == 40
#assert solve_part2(data) < 169467959849196
