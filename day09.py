"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 9", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    grid = convert_grid(lines)
    grid = fill_grid(grid, {})
    #for row in grid:
    #    print("".join(row))
    return print_cost(grid)

@runner("Day 9", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    grid = convert_grid(lines)
    possible = {}
    grid = fill_grid(grid, possible)
    start = None # real input starts with a # at 0,0 so need to adjust
    for x, c in enumerate(grid[0]):
        if c != '#':
            start = (x,0)
            break
    placed = fill_path(GridSolve(grid, possible, start), start, UP, {}, set())
    for p, v in placed.items():
        grid[p[1]][p[0]] = v
    #for row in grid:
    #    print("".join(row))
    return print_cost(grid)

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

class GridSolve:
    """represents data for solving grid"""
    def __init__(self, known: list[list[chr]], possible: dict, start):
        self.known = known
        self.possible = possible
        self.start = start
        self.height = len(known)
        self.width = len(known[0])
        self.traces_needed = 0
        for row in self.known:
            for c in row:
                if c != '#':
                    self.traces_needed += 1

def fill_grid(grid: list[list[chr]], possible: dict) -> list[list[chr]]:
    """fill grid with known items"""
    height = len(grid)
    width = len(grid[0])
    damaged = find_damaged(grid)
    trace_filled = True
    while trace_filled:
        trace_filled = False
        dr = set()
        for point in damaged:
            left = get_point(grid, point, (-1,0), height, width)
            right = get_point(grid, point, (1,0), height, width)
            top = get_point(grid, point, (0,-1), height, width)
            bottom = get_point(grid, point, (0,1), height, width)
            tp = traces_possible(left, right, top, bottom)
            if len(tp) == 1:
                grid[point[1]][point[0]] = tp[0]
                trace_filled = True
                if point in possible:
                    del possible[point]
            else:
                dr.add(point)
                possible[point] = tp
        damaged = dr
    return grid

def convert_grid(lines: list[str]) -> list[list[chr]]:
    """convert lines into grid"""
    grid = []
    for row in lines:
        grid.append(list(row))
    return grid

def find_damaged(grid: list[list[chr]]) -> set[tuple[int,int]]:
    """find damaged points"""
    damaged = set()
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == '.':
                damaged.add((x,y))
    return damaged

def traces_possible(left: tuple[int,int], right, top, bottom) -> list[chr]:
    """find the possible traces based on surrounding values"""
    # attempt via absolute rules
    if left in ['-','L','F'] and right in ['-','7','J']:
        return ['-']
    if top in ['|','7','F'] and bottom in ['|','L','J']:
        return ['|']
    if left in ['-','L','F'] and top in ['|','7','F']:
        return ['J']
    if left in ['-','L','F'] and bottom in ['|','L','J']:
        return ['7']
    if right in ['-','7','J'] and top in ['|','7','F']:
        return ['L']
    if right in ['-','7','J'] and bottom in ['|','L','J']:
        return ['F']

    # attempt by removing not possible solutions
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
    if left in ['-','L','F'] and right in ['-','7','J']:
        remove(possible, ['L','F','7','J'])
    if top in ['|','7','F'] and bottom in ['|','L','J']:
        remove(possible, ['7','F','L','J'])
    return list(possible)

def get_point(grid: list, point: tuple[int,int], offset: tuple[int,int], h: int, w: int) -> chr:
    """get point from grid at supplied offset to point"""
    px = point[0] + offset[0]
    py = point[1] + offset[1]
    if px < 0 or px >= w:
        return '#' # assume off grid is a block
    if py < 0 or py >= h:
        return '#' # assume off grid is a block
    return grid[py][px]

def remove(possible: set[chr], r: list[chr]):
    """remove the values if present"""
    for c in r:
        if c in possible:
            possible.remove(c)

def fill_path(grid: GridSolve, loc: tuple[int,int], d: chr, filled, visited) -> dict:
    """fill all slots with valid path through traces"""
    if len(visited) == grid.traces_needed:
        # if we have filled all, check if we reached our goal
        if loc == (0,0):
            return filled # success: return filled group
        return None # didn't complete loop, return None to indicate failed path
    if loc in visited:
        return None
    nvisited = visited.copy()
    nvisited.add(loc)

    pv = grid.known[loc[1]][loc[0]]
    if pv == '.':
        # unknown trace, look at possible traces to fill
        left = get_point_with_filled(grid, loc, (-1,0), filled)
        right = get_point_with_filled(grid, loc, (1,0), filled)
        top = get_point_with_filled(grid, loc, (0,-1), filled)
        bottom = get_point_with_filled(grid, loc, (0,1), filled)
        tp = traces_possible(left, right, top, bottom)

        # for each possible fill
        #   - validate fill based on direction
        #   - create filled set with value for location
        #   - move to next position based on output direction
        #   - if value returned is not None, end (found solution), otherwise check next
        for c in tp:
            if c+d not in LOC_ADJUSTS:
                continue
            nfilled = filled.copy()
            nfilled[loc] = c
            nloc, ndir = next_location(loc, d, c)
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
        return fill_path(grid, nloc, ndir, filled, nvisited)
    return None # didn't find a solution with this iteration, return None

def get_point_with_filled(grid: GridSolve, loc, offset, filled) -> chr:
    """get value at grid point, including filled"""
    nloc = (loc[0]+offset[0], loc[1]+offset[1])
    if nloc in filled:
        return filled[nloc]
    return get_point(grid.known, loc, offset, grid.height, grid.width)

def next_location(loc: tuple[int,int], d: chr, trace: chr) -> tuple:
    """calculate next location based on the trace value and current location"""
    if trace+d not in LOC_ADJUSTS:
        return
    adjust = LOC_ADJUSTS[trace+d]
    nloc = (loc[0]+adjust[0][0], loc[1]+adjust[0][1])
    return (nloc, adjust[1])

COSTS = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
def print_cost(grid: list[list[chr]]) -> int:
    """calculate grid print cost"""
    cost = 0
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c in ['.', '#']:
                continue
            factor = 1 + y + (1000 * x)
            cost += factor * COSTS[c]
    return cost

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
#assert solve_part2(sample) == 662985
#assert solve_part2(sample3) == 2663193
assert solve_part2(data) == 0
