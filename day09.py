"""utility imports"""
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
    grid = Grid(lines)
    filled = fill_path(grid, grid.start, UP, {}, set())
    g = grid.filled_grid(filled)
    #for row in g:
    #    print("".join(row))
    return print_cost(g)

class Grid:
    """represents data for solving grid"""
    def __init__(self, lines: list[str]):
        self.known = []
        self.height = len(lines)
        self.width = len(lines[0])
        self.traces_needed = 0
        self.damaged = set()
        self.start = None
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
                else:
                    dr.add(point)
            self.damaged = dr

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

    def fill_additional(self, filled: dict, point: tuple[int,int]) -> bool:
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
        return True

    def __queue_points(self, filled: dict, point: tuple[int,int], queue: list) -> list:
        """queue surrounding points not already filled"""
        for offset in [(-1,0),(1,0),(0,-1),(0,1)]:
            np = (point[0]+offset[0], point[1]+offset[1])
            if np in queue:
                continue
            p = self.get_point(point, offset, filled)
            if p == '.':
                queue.append(np)
        return queue

def traces_possible(left: tuple[int,int], right, top, bottom) -> set[chr]:
    """find the possible traces based on surrounding values"""
    possible = {'|','-','F','7','L','J'}
    if left in ['#','|','7','J']:
        remove(possible, ['7','J','-'])
    if left in ['-','L','F']:
        remove(possible, ['|','L','F'])
    if right in ['#','|','F','L']:
        remove(possible, ['F','L','-'])
    if right in ['-','J','7']:
        remove(possible, ['|','J','7'])
    if top in ['#','-','L','J']:
        remove(possible, ['L','J','|'])
    if top in ['|','F','7']:
        remove(possible, ['-','7','F'])
    if bottom in ['#','-','F','7']:
        remove(possible, ['F','7','|'])
    if bottom in ['|','L','J']:
        remove(possible, ['-','J','L'])
    return possible

def remove(possible: set[chr], r: list[chr]):
    """remove the values if present"""
    for c in r:
        if c in possible:
            possible.remove(c)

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

def fill_path(grid: Grid, loc: tuple[int,int], d: chr, filled, visited) -> dict:
    """fill all slots with valid path through traces"""
    if len(visited) == grid.traces_needed:
        # if we have filled all, check if we reached our goal
        if loc == grid.start:
            return filled # success: return filled group
        return None # didn't complete loop, return None to indicate failed path
    if loc in visited:
        return None
    nvisited = visited.copy()
    nvisited.add(loc)

    pv = grid.known[loc[1]][loc[0]]
    if loc in filled:
        pv = filled[loc]
    if pv == '.':
        # unknown trace, look at possible traces to fill
        left = grid.get_point(loc, (-1,0), filled)
        right = grid.get_point(loc, (1,0), filled)
        top = grid.get_point(loc, (0,-1), filled)
        bottom = grid.get_point(loc, (0,1), filled)
        tp = traces_possible(left, right, top, bottom)

        # for each possible fill
        #   - validate fill based on direction
        #   - create filled set with value for location
        #   - move to next position based on output direction
        #   - if value returned is not None, end (found solution), otherwise check next
        for c in tp:
            nloc, ndir = next_location(loc, d, c)
            nfilled = filled.copy()
            nfilled[loc] = c
            if not grid.fill_additional(nfilled, loc):
                continue
            result = fill_path(grid, nloc, ndir, nfilled, nvisited)
            if result is not None:
                return result
    else:
        # known trace, just follow it to next location
        nloc, ndir = next_location(loc, d, pv)
        pv = grid.known[nloc[1]][nloc[0]]
        while pv != '.' and nloc != grid.start:
            if nloc in visited:
                return None
            nvisited.add(nloc)
            nloc, ndir = next_location(nloc, ndir, pv)
            pv = grid.known[nloc[1]][nloc[0]]
            if nloc in filled:
                pv = filled[nloc]
        return fill_path(grid, nloc, ndir, filled, nvisited)
    return None # didn't find a solution with this iteration, return None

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
assert solve_part2(data) == 0
