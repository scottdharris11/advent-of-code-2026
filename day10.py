"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner
from utilities.search import Search, SearchMove

@runner("Day 10", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    regions = parse_regions(lines)
    cost = 1
    for region in regions:
        cost *= region.minimum_moves()
    return cost

@runner("Day 10", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    regions = parse_regions(lines)
    cost = 1
    for i, region in enumerate(regions):
        print(f"processing region {i+1}")
        rm = region.minimum_broadcast_moves()
        print(f"region {i+1} cost = {rm}")
        cost *= rm
    return cost

class Region:
    """structure representing a robot region"""
    def __init__(self, lines: list):
        self.spaces = set()
        self.shelters = []
        self.robots = []
        for y, row in enumerate(lines):
            for x, c in enumerate(row):
                if c == '#':
                    continue
                self.spaces.add((x,y))
                if c == '@':
                    self.robots.append((x,y))
                elif c == 'S':
                    self.shelters.append((x,y))

    def minimum_moves(self) -> int:
        """determine the minimum moves for a region"""
        moves = 0
        for i, r in enumerate(self.robots):
            searcher = RegionSearcher(self, r, self.shelters[i])
            solution = Search(searcher).best(SearchMove(0,r))
            moves += solution.cost
        return moves

    def moves_for_robot(self, pos: tuple[int,int], goal: tuple[int,int]) -> list[tuple[int,int]]:
        """determine moves for a robot"""
        if pos == goal:
            return []
        moves = []
        for offset in [(1,0),(-1,0),(0,1),(0,-1)]:
            np = (pos[0]+offset[0], pos[1]+offset[1])
            if np == goal:
                return [np]
            if np in self.spaces:
                moves.append(np)
        return moves

    def minimum_broadcast_moves(self) -> int:
        """determine the minimum moves for a region"""
        searcher = BroadcastSearcher(self)
        solution = Search(searcher).best(SearchMove(0,searcher.start))
        return len(solution.path)-1

    def loc_after_move(self, pos: tuple[int,int], move: tuple[int,int]) -> tuple[int,int]:
        """determine a location after a particular move (if can't move, same spot)"""
        np = (pos[0]+move[0], pos[1]+move[1])
        if np in self.spaces:
            return np
        return pos

class RegionSearcher:
    """structure for doing region searches"""
    def __init__(self, region: Region, start: tuple[int,int], goal: tuple[int,int]):
        self.region = region
        self.start = start
        self.goal = goal

    def is_goal(self, state) -> bool:
        """returns True when goal of search is met"""
        return state == self.goal

    def possible_moves(self, state) -> list[SearchMove]:
        """returns the possible moves from the current state"""
        moves = []
        for m in self.region.moves_for_robot(state, self.goal):
            moves.append(SearchMove(1,m))
        return moves

    def distance_from_goal(self, state) -> int:
        """returns a distance from current state to goal"""
        return abs(state[0]-self.goal[0]) + abs(state[1]-self.goal[1])

class BroadcastSearcher:
    """structure for doing region searches"""
    def __init__(self, region: Region):
        self.region = region
        self.start = tuple(region.robots)
        self.goal = tuple(region.shelters)
        self.robot_cnt = len(region.robots)

    def is_goal(self, state) -> bool:
        """returns True when goal of search is met"""
        return state == self.goal

    def possible_moves(self, state) -> list[SearchMove]:
        """returns the possible moves from the current state"""
        moves = []
        for m in [(1,0),(-1,0),(0,1),(0,-1)]:
            mstate = []
            for s in state:
                mstate.append(self.region.loc_after_move(s, m))
            nstate = tuple(mstate)
            if nstate != state:
                moves.append(SearchMove(1,nstate))
        return moves

    def distance_from_goal(self, state) -> int:
        """returns a distance from current state to goal"""
        distance = 0
        for i, s in enumerate(state):
            distance = max(distance, abs(s[0]-self.goal[i][0]) + abs(s[1]-self.goal[i][1]))
        return distance

def parse_regions(lines: list) -> list[Region]:
    """parse list of regions from input"""
    regions = []
    rl = []
    for line in lines:
        if line == "":
            regions.append(Region(rl))
            rl = []
            continue
        rl.append(line)
    regions.append(Region(rl))
    return regions

# Data
data = read_lines("input/day10/input.txt")
sample = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""".splitlines()

# Part 1
assert solve_part1(sample) == 48384
assert solve_part1(data) == 35880192000

# Part 2
assert solve_part2(sample) == 11424
assert solve_part2(data) == 0
