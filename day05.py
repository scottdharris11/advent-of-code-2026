"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 5", "Part 1")
def solve_part1(line: str) -> int:
    """part 1 solving function"""
    commands = [Button(s) for s in line.split(" ")]
    possible = set()
    for c1 in commands:
        for c2 in commands:
            for c3 in commands:
                possible.add(int(c3.apply(c2.apply(c1.apply("0")))))
    return sum(possible)

@runner("Day 5", "Part 2")
def solve_part2(line: str) -> int:
    """part 2 solving function"""
    commands = [Button(s) for s in line.split(" ")]
    # start with zero value and apply each command. for every
    # new number discovered, queue that value for command apply.
    # continue until all unique numbers found.
    unique = set()
    unique.add(0)
    queue = ["0"]
    while len(queue) > 0:
        val = queue.pop()
        for command in commands:
            v = command.apply(val)
            vi = int(v)
            if vi not in unique:
                unique.add(vi)
                queue.append(v)
    return sum(unique)

class Button:
    """represent a microwave button"""
    def __init__(self, s: str):
        self.type = None
        self.val1 = None
        self.val2 = None
        if len(s) == 3:
            self.type = self.append
            self.val1 = s[1]
        elif s[1] == '*':
            self.type = self.multiply
            self.val1 = s[2:-1]
        elif s[1] == '/':
            self.type = self.divide
            self.val1 = s[2:-1]
        elif s[1] == 'o':
            self.type = self.octal
        elif s[1] == 'b':
            self.type = self.backspace
        else:
            self.type = self.replace
            self.val1 = s[1:s.index('-')]
            self.val2 = s[s.index('>')+1:-1]

    def __repr__(self):
        """string representation"""
        return str((self.type.__name__,self.val1,self.val2))

    def apply(self, current: str) -> str:
        """apply the button command to the current value"""
        nval = self.type(current)
        if len(nval) > 4:
            return current
        return nval

    def append(self, current: str) -> str:
        """append value to current"""
        if current == '0':
            return self.val1
        return current + self.val1

    def multiply(self, current: str) -> str:
        """multiply current by value"""
        ci = int(current)
        mi = int(self.val1)
        return str(ci * mi)

    def divide(self, current: str) -> str:
        """multiply current by value"""
        ci = int(current)
        mi = int(self.val1)
        return str(ci // mi)

    def replace(self, current: str) -> str:
        """replace values in current with another"""
        return current.replace(self.val1, self.val2)

    def octal(self, current: str) -> str:
        """get octal representation of value"""
        return format(int(current), 'o')

    def backspace(self, current: str) -> str:
        """remove right value"""
        if len(current) == 1:
            return "0"
        return current[:-1]

# Data
data = read_lines("input/day05/input.txt")[0]
sample = """[9] [*9] [/2] [1->9] [oct] [bksp]""".splitlines()[0]

b = Button("[3]")
assert b.apply("0") == "3"
assert b.apply("3") == "33"

b = Button("[*11]")
assert b.apply("0") == "0"
assert b.apply("123") == "1353"

b = Button("[/7]")
assert b.apply("118") == "16"
assert b.apply("16") == "2"

b = Button("[1->8]")
assert b.apply("101") == "808"
assert b.apply("1") == "8"

b = Button("[oct]")
assert b.apply("123") == "173"
assert b.apply("173") == "255"

b = Button("[bksp]")
assert b.apply("26") == "2"
assert b.apply("2") == "0"

# Part 1
assert solve_part1(sample) == 4268
assert solve_part1(data) == 14771

# Part 2
assert solve_part2(sample) == 35332647
assert solve_part2(data) == 43203833
