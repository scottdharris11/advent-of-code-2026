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
    for loc in locs.values():
        if loc.point is None:
            depends = []
            for l in loc.linked_to:
                depends.append((l, locs[l].point))
            print("*"*20)
            print(f"point not found for {loc.name}, depends: {depends}")
            print(f"instructions: {loc.instructions}")
            print("*"*20)
    return str(locs["X"].point)

class Instruction:
    """represents instruction rules to get to a point"""
    def __init__(self):
        self.depends = []
        self.offset = None
        self.rel_type = None

    def __repr__(self):
        return str((self.depends, self.offset, self.rel_type))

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
        if self.rel_type == "between":
            return ((dpoint1[0]+dpoint2[0])//2,(dpoint1[1]+dpoint2[1])//2)
        if self.rel_type == "bottom":
            return (dpoint1[0]-(dpoint2[0]-dpoint1[0]), dpoint1[1]-(dpoint2[1]-dpoint1[1]))
        return (dpoint2[0]+(dpoint2[0]-dpoint1[0]), dpoint2[1]+(dpoint2[1]-dpoint1[1]))

class Location:
    """represents an instruction location"""
    def __init__(self, name: str):
        self.name = name
        self.point = None
        self.instructions = []
        self.linked_to = set()

    def __repr__(self):
        return str((self.name, self.point, self.linked_to, self.instructions))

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
                bd = pieces[3]
                td = pieces[5]
                instruction.rel_type = "between"
                instruction.depends.append(bd)
                instruction.depends.append(td)
                loc.linked_to.add(bd)
                loc.linked_to.add(td)

                dl = get_create_location(locs, bd)
                dl.linked_to.add(name)
                dl.linked_to.add(td)
                di = Instruction()
                di.rel_type = "bottom"
                di.depends.append(name)
                di.depends.append(td)
                dl.instructions.append(di)

                dl = get_create_location(locs, td)
                dl.linked_to.add(bd)
                dl.linked_to.add(name)
                di = Instruction()
                di.rel_type = "top"
                di.depends.append(bd)
                di.depends.append(name)
                dl.instructions.append(di)
            else:
                lo = pieces[2].split(",")
                dname = pieces[4]
                instruction.offset = (int(lo[0]),int(lo[1]))
                instruction.depends.append(dname)
                dl = get_create_location(locs, dname)
                dl.linked_to.add(name)
                di = Instruction()
                di.depends.append(name)
                di.offset = (-1*instruction.offset[0],-1*instruction.offset[1])
                dl.instructions.append(di)
                loc.linked_to.add(dname)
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
    queue = set()
    for loc in locs.values():
        if loc.point is not None:
            queue.update(loc.linked_to)
    while len(queue) > 0:
        loc = locs[queue.pop()]
        if loc.point is None:
            if loc.compute_point(locs):
                queue.update(loc.linked_to)
    return locs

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
