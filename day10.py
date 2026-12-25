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
    for region in regions:
        rm = region.minimum_broadcast_moves()
        cost *= rm
    return cost

class Region:
    """structure representing a robot region"""
    def __init__(self, lines: list):
        self.spaces = set()
        self.shelters = []
        self.robots = []
        self.shortest_paths = []
        for y, row in enumerate(lines):
            for x, c in enumerate(row):
                if c == '#':
                    continue
                self.spaces.add((x,y))
                if c == '@':
                    self.robots.append((x,y))
                    self.shortest_paths.append({})
                elif c == 'S':
                    self.shelters.append((x,y))

    def minimum_moves(self) -> int:
        """determine the minimum moves for a region"""
        moves = 0
        for i, r in enumerate(self.robots):
            moves += self.shortest_from(i, r)
        return moves

    def shortest_from(self, ridx: int, loc: tuple[int,int]) -> int:
        """determine the shortest path from a location"""
        if loc in self.shortest_paths[ridx]:
            return self.shortest_paths[ridx][loc]
        searcher = RegionSearcher(self, ridx, loc, self.shelters[ridx])
        solution = Search(searcher).best(SearchMove(0,loc))
        for co in range(0, solution.cost+1):
            if co == len(solution.path)-1:
                break # jumping out early since we skipped on path based on previous knowledge
            self.shortest_paths[ridx][solution.path[co]] = solution.cost - co
        return solution.cost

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
    def __init__(self, region: Region, ridx: int, start: tuple[int,int], goal: tuple[int,int]):
        self.region = region
        self.ridx = ridx
        self.start = start
        self.goal = goal

    def is_goal(self, state) -> bool:
        """returns True when goal of search is met"""
        return state == self.goal

    def possible_moves(self, state) -> list[SearchMove]:
        """returns the possible moves from the current state"""
        if state in self.region.shortest_paths[self.ridx]:
            return [SearchMove(self.region.shortest_paths[self.ridx][state], self.goal)]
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
            distance = max(distance, self.region.shortest_from(i, s))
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
assert solve_part2(data) == 866455425
