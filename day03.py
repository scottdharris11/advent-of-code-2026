"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner

@runner("Day 3", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    trees = tree_locations(lines)
    height = len(lines)
    width = len(lines[0])
    squares = 0
    for x, y in trees:
        orange = min(width-x,height-x)
        for o in range(1,orange):
            if (x+o,y) in trees and (x,y+o) in trees and (x+o,y+o) in trees:
                squares += 1
    return squares

@runner("Day 3", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    trees = tree_locations(lines)
    height = len(lines)
    width = len(lines[0])
    squares = 0
    for x, y in trees:
        # normal squares
        orange = min(width-x,height-x)
        for o in range(1,orange):
            if (x+o,y) in trees and (x,y+o) in trees and (x+o,y+o) in trees:
                squares += 1
        #skewed squares
        yrange = width-x
        xrange = (height-y) * -1
        for ox in range(-1,xrange,-1):
            for oy in range(1,yrange):
                if (x+ox,y+oy) in trees and (x+oy,y-ox) in trees and (x+ox+oy,y+oy-ox) in trees:
                    squares += 1
    return squares

def tree_locations(tree_map: list) -> set[tuple[int,int]]:
    """parse tree locations from the map"""
    trees = set()
    for y, row in enumerate(tree_map):
        for x, spot in enumerate(row):
            if spot == '#':
                trees.add((x,y))
    return trees

# Data
data = read_lines("input/day03/input.txt")
sample = """#.###
.##.#
##.##
.#.#.
.##.#""".splitlines()
sample2 = """#...#..
.......
..#...#
.......
#...#..
.......
..#...#""".splitlines()
sample3 = """#.#.#
.....
#.#.#
.....
#.#.#""".splitlines()
sample4 = """#####
#####
#####
#####
#####""".splitlines()
sample5 = """.#...
....#
.....
#....
...#.""".splitlines()
sample6 = """..#..
.....
#...#
.....
..#..""".splitlines()
sample7 = """..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""".splitlines()
sample8 = """#######
#######
#######
#######
#######
#######
#######""".splitlines()

# Part 1
assert solve_part1(sample) == 1
assert solve_part1(sample2) == 2
assert solve_part1(sample3) == 5
assert solve_part1(sample4) == 30
assert solve_part1(data) == 398

# Part 2
assert solve_part2(sample5) == 1
assert solve_part2(sample6) == 1
assert solve_part2(sample7) == 6
assert solve_part2(sample) == 5
assert solve_part2(sample8) == 196
assert solve_part2(data) == 2076
