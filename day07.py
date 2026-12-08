"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 7", "Part 1")
def solve_part1(lines: list) -> str:
    """part 1 solving function"""
    locs = parse_location_instructions(lines)
    locs = compute_points(locs)
    return str(locs["SHOVEL"].point)

@runner("Day 7", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    locs = parse_location_instructions(lines)
    locs = compute_points(locs)
    missing = []
    for loc in locs.values():
        if loc.point is None:
            for i in loc.instructions:
                for d in i.depends:
                    if locs[d].point is not None:
                        print(f"needed point found but not applied: {loc}")
            missing.append(str(loc))
    missing.sort()
    for m in missing:
        print(m)
    return str(locs["X"].point)

class Instruction:
    """represents instruction rules to get to a point"""
    def __init__(self):
        self.offset = None
        self.depends = []

    def __repr__(self):
        return str((self.offset, self.depends))

    def dependencies_ready(self, locs: dict[str,"Location"]) -> bool:
        """determine if all dependencies are ready to fill point"""
        for d in self.depends:
            if d not in locs or locs[d].point is None:
                return False
        return True

    def compute_point_from_dependencies(self, locs: dict[str,"Location"]) -> tuple[int,int]:
        """compute location point from dependencies"""
        if self.offset is not None:
            dpoint = locs[self.depends[0]].point
            return (dpoint[0]+self.offset[0],dpoint[1]+self.offset[1])
        dpoint1 = locs[self.depends[0]].point
        dpoint2 = locs[self.depends[1]].point
        return ((dpoint1[0]+dpoint2[0])//2,(dpoint1[1]+dpoint2[1])//2)

class Location:
    """represents an instruction location"""
    def __init__(self, name: str):
        self.name = name
        self.point = None
        self.instructions = []

    def __repr__(self):
        return str((self.name, self.point, self.instructions))

    def compute_point(self, locs: dict[str,"Location"]) -> bool:
        """compute location from dependencies if possible"""
        for i in self.instructions:
            if i.dependencies_ready(locs):
                self.point = i.compute_point_from_dependencies(locs)
                return True
        return False

def parse_location_instructions(lines: list[str]) -> dict[str,Location]:
    """parse locations from input"""
    locs = {}
    for line in lines:
        pieces = line.split(" ")
        name = pieces[0]
        loc = get_create_location(locs, name)
        if pieces[2] == "at":
            lp = pieces[3].split(",")
            loc.point = (int(lp[0]), int(lp[1]))
        else:
            instruction = Instruction()
            if pieces[2] == "between":
                for d in [pieces[3],pieces[5]]:
                    instruction.depends.append(d)
                    get_create_location(locs, d)
            else:
                lo = pieces[2].split(",")
                instruction.offset = (int(lo[0]),int(lo[1]))
                instruction.depends.append(pieces[4])
                get_create_location(locs, pieces[4])
            loc.instructions.append(instruction)
    return locs

def get_create_location(locs: dict[str,Location], name: str) -> Location:
    """get (or create if not known) a location reference for supplied name"""
    loc = locs.get(name, Location(name))
    if name not in locs:
        locs[name] = loc
    return loc

def compute_points(locs: dict[str,Location]) -> dict[str,Location]:
    """fill points from rules until goal location discovered"""
    point_updated = True
    while point_updated:
        point_updated = False
        for loc in locs.values():
            if loc.point is None:
                if loc.compute_point(locs):
                    point_updated = True
            else:
                if check_reverse_rules(locs, loc):
                    point_updated = True
    return locs

def check_reverse_rules(locs: dict[str,Location], loc: Location) -> bool:
    """check if we can use reverse rules to fill other points based on between rule"""
    if loc.point is None:
        return False
    updated = False
    for i in loc.instructions:
        if i.offset is not None:
            loc1 = locs[i.depends[0]]
            if loc1.point is None:
                x = loc.point[0]-i.offset[0]
                y = loc.point[1]-i.offset[1]
                loc1.point = (x,y)
                updated = True
            continue
        loc1 = locs[i.depends[0]]
        loc2 = locs[i.depends[1]]
        if loc1.point is None and loc2.point is not None:
            x = (loc.point[0]*2) - loc2.point[0]
            y = (loc.point[1]*2) - loc2.point[1]
            loc1.point = (x,y)
            updated = True
        elif loc1.point is not None and loc2.point is None:
            x = (loc.point[0]*2) - loc1.point[0]
            y = (loc.point[1]*2) - loc1.point[1]
            loc2.point = (x,y)
            updated = True
    return updated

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
assert solve_part2(data) == ""
