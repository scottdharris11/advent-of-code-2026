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
    commands.reverse()
    values = {2026}
    for c in commands:
        nvalues = set()
        for v in values:
            if c.condition is not None and not c.condition(v):
                nvalues.add(v)
            nv = c.exe(v)
            if c.condition is None or c.condition(nv):
                nvalues.add(nv)
        print(values)
        values = nvalues
    return len(values)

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
acc = acc + -359""".splitlines() # 2026 - -359   [2385]

# Part 1
assert solve_part1(sample) == 3545
assert solve_part1(data) == 144239902

# Part 2
assert solve_part2(sample) == 40
#assert solve_part2(data) == 0
