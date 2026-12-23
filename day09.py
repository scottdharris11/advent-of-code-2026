"""utility imports"""
import dataclasses
import time
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 9", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    grid = Grid(lines)
    g = grid.filled_grid({})
    #for row in g:
    #    print("".join(row))
    return print_cost(g)

@runner("Day 9", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    # looking at the filled grid of known things after part 1,
    # can see that many traces are filled and the ones not are
    # clustered together.  creating clusters of the traces that
    # need filled in and then looking for valid combinations within
    # the cluster to solve much smaller problems and then combine.
    grid = Grid(lines)
    groups = group_traces(grid)
    combo_groups = []
    for group in groups:
        valid_fills(grid, group, {}, group.traces)
        if len(group.fills) == 1:
            # just one valid option for cluster, apply it
            grid.apply_known(group.fills[0])
        else:
            # add to list we will need to iterate
            combo_groups.append(group)

    # check combinations, until one walks the entire tree properly
    # as each are joined we will test the edges of the filled
    # clusters still to see if they still work so that we can
    # fail fast to limit the depth of searches.
    filled = {}
    if len(combo_groups) > 0:
        filled = complete_fill(grid, combo_groups, 0, {}, {})
    g = grid.filled_grid(filled)
    #for row in g:
    #    print("".join(row))
    return print_cost(g)

@dataclasses.dataclass
class Trace:
    """represents a trace point"""
    def __init__(self, point: tuple[int,int], possible: set[chr]):
        self.point = point
        self.possible = possible
        self.possible_count = len(possible)

    def __lt__(self, other):
        return self.possible_count < other.possible_count

    def __repr__(self):
        return str((self.point, self.possible_count, self.possible))

class TraceGroup:
    """represents a group of traces"""
    def __init__(self):
        self.traces = {}
        self.fills = []
        self.min_x = None
        self.max_x = None
        self.min_y = None
        self.max_y = None
        self.edges = None

    def add_trace(self, trace: Trace):
        """add trace to group"""
        self.traces[trace.point] = trace
        x, y = trace.point
        if self.min_x is None or x < self.min_x:
            self.min_x = x
        if self.max_x is None or x > self.max_x:
            self.max_x = x
        if self.min_y is None or y < self.min_y:
            self.min_y = y
        if self.max_y is None or y > self.max_y:
            self.max_y = y
        self.__find_edges()

    def add_valid_fill(self, fill: dict[tuple[int,int],chr]):
        """add a valid fill set to the group"""
        self.fills.append(fill)

    def __find_edges(self):
        """determine the edge points for the group"""
        edges = {}
        # for each row between min and max, find the nearest and farthest
        # reset when trace not found, since that is a bump in the group
        # walk entire thing both directions to pick all true edges after
        # bumps in each direction.
        for y in range(self.min_y, self.max_y+1):
            for rm, rx, s, d in [(self.min_x, self.max_x+1, 1, RIGHT),
                                 (self.max_x, self.min_x-1, -1, LEFT)]:
                edge = True
                for x in range(rm, rx, s):
                    loc = (x,y)
                    if loc in self.traces:
                        if edge:
                            edge_dirs = edges.get(loc, set())
                            edge_dirs.add(d)
                            edges[loc] = edge_dirs
                            edge = False
                    else:
                        edge = True
        # for each column between min and max, find the top and bottom
        # reset when trace not found, since that is a bump in the group
        # walk entire thing both directions to pick all true edges after
        # bumps in each direction.
        for x in range(self.min_x, self.max_x+1):
            for rm, rx, s, d in [(self.min_y, self.max_y+1, 1, DOWN),
                                 (self.max_y, self.min_y-1, -1, UP)]:
                edge = True
                for y in range(rm, rx, s):
                    loc = (x,y)
                    if loc in self.traces:
                        if edge:
                            edge_dirs = edges.get(loc, set())
                            edge_dirs.add(d)
                            edges[loc] = edge_dirs
                            edge = False
                    else:
                        edge = True
        self.edges = edges

class Grid:
    """represents data for solving grid"""
    def __init__(self, lines: list[str]):
        self.known = []
        self.height = len(lines)
        self.width = len(lines[0])
        self.traces_needed = 0
        self.damaged = set()
        self.start = None
        self.possible = {}
        for y, row in enumerate(lines):
            self.known.append(list(row))
            for x, c in enumerate(row):
                if c != '#':
                    if self.start is None:
                        self.start = (x, y)
                    self.traces_needed += 1
                if c == '.':
                    self.damaged.add((x,y))

        # fill other possible traces than what was given
        trace_filled = True
        while trace_filled:
            trace_filled = False
            dr = set()
            for point in self.damaged:
                left = self.get_point(point, (-1,0), {})
                right = self.get_point(point, (1,0), {})
                top = self.get_point(point, (0,-1), {})
                bottom = self.get_point(point, (0,1), {})
                tp = traces_possible(left, right, top, bottom)
                if len(tp) == 1:
                    self.known[point[1]][point[0]] = tp.pop()
                    trace_filled = True
                    if point in self.possible:
                        del self.possible[point]
                else:
                    dr.add(point)
                    self.possible[point] = Trace(point, tp)
            self.damaged = dr

    def apply_known(self, filled: dict[tuple[int,int],chr]):
        """apply the filled items to the known values"""
        for loc, c in filled.items():
            self.known[loc[1]][loc[0]] = c

    def filled_grid(self, filled: dict[tuple[int,int],chr]) -> list[list[chr]]:
        """fill in version of grid based on additional filled locations"""
        grid = []
        for y, row in enumerate(self.known):
            nrow = []
            for x, col in enumerate(row):
                loc = (x, y)
                if loc in filled:
                    nrow.append(filled[loc])
                else:
                    nrow.append(col)
            grid.append(nrow)
        return grid

    def get_point(self, point, offset, filled) -> chr:
        """get value at grid point, including filled"""
        px = point[0] + offset[0]
        py = point[1] + offset[1]
        if px < 0 or px >= self.width:
            return '#' # assume off grid is a block
        if py < 0 or py >= self.height:
            return '#' # assume off grid is a block
        if (px, py) in filled:
            return filled[(px, py)]
        return self.known[py][px]

    def fill_additional(self, point: tuple[int,int], filled: dict, possible: dict) -> bool:
        """based on grid / currently filled, and recent point update, fill other possibilities"""
        queue = self.__queue_points(filled, point, [])
        while len(queue) > 0:
            p = queue.pop()
            left = self.get_point(p, (-1,0), filled)
            right = self.get_point(p, (1,0), filled)
            top = self.get_point(p, (0,-1), filled)
            bottom = self.get_point(p, (0,1), filled)
            tp = traces_possible(left, right, top, bottom)
            tpc = len(tp)
            if tpc == 0:
                # this is a bad path where this results in something that can't be filled
                return False
            if tpc == 1:
                filled[p] = tp.pop()
                queue = self.__queue_points(filled, p, queue)
                if p in possible:
                    del possible[p]
            else:
                possible[p] = Trace(p, tp)
        return True

    def __queue_points(self, filled: dict, point: tuple[int,int], queue: list) -> list:
        """queue surrounding points not already filled"""
        for offset in [(-1,0),(1,0),(0,-1),(0,1)]:
            np = (point[0]+offset[0], point[1]+offset[1])
            if np in queue or np in filled:
                continue
            p = self.get_point(point, offset, filled)
            if p == '.':
                queue.append(np)
        return queue

def traces_possible(left: tuple[int,int], right, top, bottom) -> list[chr]:
    """find the possible traces based on surrounding values"""
    possible = ['|','-','F','7','L','J']
    if left in ['#','|','7','J']:
        possible = [c for c in possible if c not in {'7','J','-'}]
    elif left in ['-','L','F']:
        possible = [c for c in possible if c not in {'|','L','F'}]
    if right in ['#','|','F','L']:
        possible = [c for c in possible if c not in {'F','L','-'}]
    elif right in ['-','J','7']:
        possible = [c for c in possible if c not in {'|','J','7'}]
    if top in ['#','-','L','J']:
        possible = [c for c in possible if c not in {'L','J','|'}]
    elif top in ['|','F','7']:
        possible = [c for c in possible if c not in {'-','7','F'}]
    if bottom in ['#','-','F','7']:
        possible = [c for c in possible if c not in {'F','7','|'}]
    elif bottom in ['|','L','J']:
        possible = [c for c in possible if c not in {'-','J','L'}]
    return possible

def print_cost(grid: list[list[chr]]) -> int:
    """calculate grid print cost"""
    costs = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
    cost = 0
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c in ['.', '#']:
                continue
            factor = 1 + y + (1000 * x)
            cost += factor * costs[c]
    return cost

def print_grid(grid: Grid, filled: dict, loc: tuple[int,int]):
    """print the grid for monitoring purposes"""
    time.sleep(0.5)
    print("".join(['*']*grid.width))
    print(f"loc: {loc}, filled count: {len(filled)}, to fill: {len(grid.possible) - len(filled)}")
    print("".join(['*']*grid.width))
    for y, row in enumerate(grid.known):
        nrow = ""
        for x, col in enumerate(row):
            loc = (x, y)
            if loc in filled:
                nrow += "\033[91m" + filled[loc] + "\033[0m"
            else:
                nrow += col
        print(nrow)
    print("".join(['*']*grid.width))
    print("")

UP = 'U'
DOWN = 'D'
LEFT = 'L'
RIGHT = 'R'
LOC_ADJUSTS = {
    "|U": ((0,-1),UP), "|D": ((0,1),DOWN), 
    "-L": ((-1,0),LEFT), "-R": ((1,0),RIGHT),
    "FL": ((0,1),DOWN), "FU": ((1,0),RIGHT),
    "7R": ((0,1),DOWN), "7U": ((-1,0),LEFT),
    "LL": ((0,-1),UP), "LD": ((1,0),RIGHT),
    "JR": ((0,-1),UP), "JD": ((-1,0),LEFT),
}
IN_DIRECTIONS = {
    'L': {DOWN,LEFT}, 
    'J': {DOWN,RIGHT}, 
    '7': {UP,RIGHT}, 
    'F': {UP,LEFT}, 
    '-': {LEFT,RIGHT}, 
    '|': {UP,DOWN}
}

def group_traces(grid: Grid) -> list[TraceGroup]:
    """group the unknown traces that touch each other"""
    to_group = set(grid.possible.keys())
    groups = []
    while len(to_group) > 0:
        point_queue = []
        point_queue.append(next(iter(to_group)))
        group = TraceGroup()
        while len(point_queue) > 0:
            point = point_queue.pop()
            if point in to_group:
                group.add_trace(grid.possible[point])
                to_group.remove(point)
                for offset in [(-1,0),(1,0),(0,-1),(0,1)]:
                    np = (point[0]+offset[0], point[1]+offset[1])
                    point_queue.append(np)
        groups.append(group)
    return groups

def valid_fills(grid: Grid, tg: TraceGroup, filled: dict, possible: dict[tuple[int,int],Trace]):
    """fill traces until full based on potential, looking for combo that completes board"""
    # once we have filled everything, check to see if the fills
    # result in complete valid paths
    if len(possible) == 0:
        if valid_edge_paths(grid, tg.edges, filled):
            tg.add_valid_fill(filled)
        return

    # find a fill point with the least amount of possibilities,
    # fill it with potential values, fill any additional traces
    # based on that value, and then make recursive call.
    to_fill = list(possible.values())
    to_fill.sort()
    trace = to_fill[0]
    for c in trace.possible:
        nfilled = filled.copy()
        npossible = possible.copy()
        nfilled[trace.point] = c
        del npossible[trace.point]
        if not grid.fill_additional(trace.point, nfilled, npossible):
            continue # invalid fills detected
        valid_fills(grid, tg, nfilled, npossible)

def valid_edge_paths(grid: Grid, edges: dict, filled: dict) -> bool:
    """walk paths through group points to determine if there are any closed loops"""
    # 1. track a visited set of points (starts empty)
    # 2. for each edge supplied:
    #    a. if edge in visited: continue (path already covered)
    #    b. find entry direction to edge based on fill type
    #    c. walk that path until:
    #       i. you hit a previously visited location (bad fill)
    #       ii. you hit an unfilled spot
    # 4. valid if got through all edges without visiting again AND
    #    all locations were visited (accounts for loops in center)
    visited = set()
    for edge, fdir in edges.items():
        if edge in visited:
            continue
        fill = filled[edge]
        for d in IN_DIRECTIONS[fill].intersection(fdir):
            if not valid_path(grid, filled, visited, edge, d):
                return False
    return len(visited) == len(filled)

def valid_path(grid: Grid, filled: dict, visited: set, loc: tuple[int,int], direction: chr) -> bool:
    """walk the grid to determine if all traces complete a circuit"""
    loop_check = set()
    while True:
        if loc in filled:
            visited.add(loc)
            loop_check.add(loc)
        c = grid.get_point(loc, (0,0), filled)
        if c == '.':
            return True
        loc, direction = next_location(loc, direction, c)
        if loc in loop_check:
            return len(loop_check) == len(filled) # handles case where loop is the entire board

def complete_fill(grid: Grid, groups: list, level: int, filled: dict, edges: dict) -> dict:
    """check combinations of group fills to find one to validate full board"""
    group = groups[level]
    nedges = edges | group.edges
    for fill in group.fills:
        nfilled = filled | fill
        if level == len(groups) - 1:
            # on last level, validate full path from start
            if complete_path(grid, nfilled):
                return nfilled
        else:
            # validate if path still good, and if so, continue to next level
            # trying to fail as fast as possible, to limit exploration.
            if valid_edge_paths(grid, nedges, nfilled):
                result = complete_fill(grid, groups, level+1, nfilled, nedges)
                if result is not None:
                    return result
    return None

def complete_path(grid: Grid, filled: dict) -> bool:
    """walk the grid to determine if all traces complete a circuit"""
    loc = grid.start
    locd = UP
    visited = set()
    visited.add(loc)
    while True:
        c = grid.get_point(loc, (0,0), filled)
        loc, locd = next_location(loc, locd, c)
        if loc in visited:
            break
        visited.add(loc)
    return len(visited) == grid.traces_needed

def next_location(loc: tuple[int,int], d: chr, trace: chr) -> tuple:
    """calculate next location based on the trace value and current location"""
    adjust = LOC_ADJUSTS[trace+d]
    nloc = (loc[0]+adjust[0][0], loc[1]+adjust[0][1])
    return (nloc, adjust[1])

# Data
data = read_lines("input/day09/input.txt")
sample = """...#..
......
F...F.
L..7..
......
...#..""".splitlines()
sample2 = """F-7
|#|
L-J""".splitlines()
sample3 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""".splitlines()

# Part 1
assert solve_part1(sample) == 290521
assert solve_part1(sample2) == 50104
assert solve_part1(sample3) == 1853455
assert solve_part1(data) == 7958330233

# Part 2
assert solve_part2(sample) == 662985
assert solve_part2(sample3) == 2663193
assert solve_part2(data) == 8738057346
