"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 7", "Part 1")
def solve_part1(lines: list) -> str:
    """part 1 solving function"""
    locs = parse_location_instructions(lines)
    shovel = find_shovel_point(locs)
    return str(shovel.point)

@runner("Day 7", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

class Location:
    """represents an instruction location"""
    def __init__(self, instruction: str):
        pieces = instruction.split(" ")
        self.name = pieces[0]
        self.point = None
        self.offset = None
        self.depends = []
        if pieces[2] == "at":
            lp = pieces[3].split(",")
            self.point = (int(lp[0]), int(lp[1]))
        elif pieces[2] == "between":
            self.depends.append(pieces[3])
            self.depends.append(pieces[5])
        else:
            lo = pieces[2].split(",")
            self.offset = (int(lo[0]),int(lo[1]))
            self.depends.append(pieces[4])

    def __repr__(self):
        return str((self.name, self.point, self.offset, self.depends))

    def dependencies_ready(self, locs: dict[str,"Location"]) -> bool:
        """determine if all dependencies are ready to fill point"""
        for d in self.depends:
            if d not in locs or locs[d].point is None:
                return False
        return True

    def compute_point_from_dependencies(self, locs: dict[str,"Location"]):
        """compute location point from dependencies"""
        if self.offset is not None:
            dpoint = locs[self.depends[0]].point
            self.point = (dpoint[0]+self.offset[0],dpoint[1]+self.offset[1])
        else:
            dpoint1 = locs[self.depends[0]].point
            dpoint2 = locs[self.depends[1]].point
            self.point = ((dpoint1[0]+dpoint2[0])//2,(dpoint1[1]+dpoint2[1])//2)

def parse_location_instructions(lines: list[str]) -> dict[str,Location]:
    """parse locations from input"""
    locs = {}
    for line in lines:
        loc = Location(line)
        locs[loc.name] = loc
    return locs

def find_shovel_point(locs: dict[str,Location]) -> Location:
    """fill points from rules until shovel location discovered"""
    while locs["SHOVEL"].point is None:
        for loc in locs.values():
            if loc.point is not None:
                continue
            if not loc.dependencies_ready(locs):
                continue
            loc.compute_point_from_dependencies(locs)
    return locs["SHOVEL"]

# Data
data = read_lines("input/day07/input.txt")
sample = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""".splitlines()

# Part 1
assert solve_part1(sample) == "(10185, 13797)"
assert solve_part1(data) == "(11063, 10112)"

# Part 2
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
