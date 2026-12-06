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
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

class Light:
    """represent a node in the light display"""
    def __init__(self, lid: int):
        self.lid = lid
        self.connected = []
        self.depth = None

    def __repr__(self):
        return str((self.lid, self.connected, self.depth))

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
    for light in lights.values():
        if light.depth is None:
            level_process.append(light)
    next_level = []
    while len(level_process) > 0:
        level += 1
        next_level = []
        for light in level_process:
            light.depth = level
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
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
