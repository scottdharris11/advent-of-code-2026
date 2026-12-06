"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 6", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    lights = compute_depth_level(parse_lights(lines))
    max_depth = 0
    max_lid = None
    for light in lights.values():
        if light.depth > max_depth:
            max_depth = light.depth
            max_lid = light.lid
    return max_lid

@runner("Day 6", "Part 2")
def solve_part2(lines: list, known_locs: list[tuple[int,int]], goal: int) -> str:
    """part 2 solving function"""
    lights = parse_lights(lines)
    lights[1].coordinate = [known_locs[0]]
    lights[2].coordinate = [known_locs[1]]
    lights[3].coordinate = [known_locs[2]]
    lights = compute_coordinates(lights)
    return str(lights[goal].coordinate[0])

class Light:
    """represent a node in the light display"""
    def __init__(self, lid: int):
        self.lid = lid
        self.connected = []
        self.depth = None
        self.coordinate = None

    def __repr__(self):
        return str((self.lid, self.connected, self.depth, self.coordinate))

    def is_edge(self):
        """determine light is on an edge or not"""
        return len(self.connected) < 4

def parse_lights(lines: list[str]) -> dict[int,Light]:
    """parse nodes from list"""
    lights = {}
    for line in lines:
        s1 = line.split("-")
        lid = int(s1[0])
        light = lights.get(lid, Light(lid))
        for c in s1[1].split(","):
            cid = int(c)
            clight = lights.get(cid, Light(cid))
            if lid not in clight.connected:
                clight.connected.append(lid)
            if cid not in light.connected:
                light.connected.append(cid)
            lights[cid] = clight
        lights[lid] = light
    for light in lights.values():
        if light.is_edge():
            light.depth = 0
    return lights

def compute_depth_level(lights: dict[int,Light]) -> dict[int,Light]:
    """compute a depth level"""
    level = 0
    level_process = []
    # find all lights without a depth (not an edge)
    for light in lights.values():
        if light.depth is None:
            level_process.append(light)
    next_level = []
    while len(level_process) > 0:
        # set level value on each of remaining items
        level += 1
        next_level = []
        for light in level_process:
            light.depth = level
        # check all lights, if it is touching an outer level,
        # then we have found its level, otherwise pop in queue
        # to process on next level
        for light in level_process:
            nl = True
            for cid in light.connected:
                if lights[cid].depth < level:
                    nl = False
                    break
            if nl:
                next_level.append(light)
        level_process = next_level
    return lights

def compute_coordinates(lights: dict[int,Light]) -> dict[int,Light]:
    """compute coordinates for each light"""
    inqueue = set()
    queue = []
    assigned = set()
    # initial processing queue based on connections to lights 1,2,3
    for lid in [1,2,3]:
        light = lights[lid]
        assigned.add(light.coordinate[0])
        for cid in light.connected:
            if cid not in inqueue:
                inqueue.add(cid)
                queue.append(cid)
    # process each light in the queue, computing potential locations
    # based on the connected lights and their possible locations.
    # intersections of those possible locations will eventually drive
    # a single valid location for each light. everytime the possible
    # locations for a light change, add all connected lights back to
    # the queue.
    while len(queue) > 0:
        lid = queue.pop(0)
        inqueue.remove(lid)
        light = lights[lid]
        if light.coordinate is not None and len(light.coordinate) == 1:
            continue
        light.coordinate = possible_from_connections(light, lights, assigned)
        if len(light.coordinate) == 1:
            assigned.add(light.coordinate[0])
        for cid in light.connected:
            if cid not in inqueue:
                queue.append(cid)
                inqueue.add(cid)
    return lights

def possible_from_connections(l: Light, lights: dict[int,Light], asgn: set) -> list[tuple[int,int]]:
    """compute possible coordinates from connected lights that have coords assigned"""
    pcoords = None
    for cid in l.connected:
        clight = lights[cid]
        if clight.coordinate is not None:
            possible = possible_connect_coords(clight.coordinate, asgn)
            if pcoords is None:
                pcoords = possible
            else:
                pcoords = list(set(pcoords) & set(possible))
    return pcoords

def possible_connect_coords(locs: list[tuple[int,int]], assigned: set) -> list[tuple[int,int]]:
    """compute possible connect coordinates from a set of locations"""
    possible = set()
    for loc in locs:
        for y,x in [(1,0),(-1,0),(0,1),(0,-1)]:
            p = (loc[0]+y,loc[1]+x)
            if p not in assigned:
                possible.add(p)
    return list(possible)

# Data
data = read_lines("input/day06/input.txt")
sample = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""".splitlines()

# Part 1
assert solve_part1(sample) == 6
assert solve_part1(data) == 1327

# Part 2
assert solve_part2(sample, [(11,20),(10,22),(12,20)], 7) == "(12, 22)"
assert solve_part2(data, [(47,30),(29,59),(56,35)], 2026) == "(33, 54)"
