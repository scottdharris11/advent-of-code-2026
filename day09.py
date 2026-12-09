"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 9", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    grid = convert_grid(lines)
    grid = fill_grid(grid)
    #for row in grid:
    #    print("".join(row))
    return print_cost(grid)

@runner("Day 9", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

def fill_grid(grid: list[list[chr]]) -> list[list[chr]]:
    """fill grid with known items"""
    height = len(grid)
    width = len(grid[0])
    damaged = find_damaged(grid)
    trace_filled = True
    while trace_filled:
        trace_filled = False
        dr = set()
        for point in damaged:
            possible = possible_traces(grid, point, height, width)
            if len(possible) == 1:
                grid[point[1]][point[0]] = possible[0]
                trace_filled = True
            else:
                dr.add(point)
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

def possible_traces(grid: list, point: tuple[int,int], h: int, w: int) -> list[chr]:
    """find the possible traces for the supplied point based on current grid"""
    left = get_point(grid, point, (-1,0), h, w)
    right = get_point(grid, point, (1,0), h, w)
    top = get_point(grid, point, (0,-1), h, w)
    bottom = get_point(grid, point, (0,1), h, w)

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
    if right in ['#','|','F','L']:
        remove(possible, ['F','L','-'])
    if top in ['#','-','L','J']:
        remove(possible, ['L','J','|'])
    if bottom in ['#','-','F','7']:
        remove(possible, ['F','7','|'])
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
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
