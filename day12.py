"""utility imports"""
from utilities.data import read_lines
from utilities.runner import runner
from utilities.search import Search, SearchMove

@runner("Day 12", "Part 1")
def solve_part1(lines: list) -> int:
    """part 1 solving function"""
    # 1. for each mundane room, find fewest steps between different entrances/exits combinations
    # from the room. some will not be possible.
    #
    # 2. apply that knowledge to plot the possible paths across the template version of each room.
    #
    # 3. apply that in bigger chunks across the recursions????
    rooms = parse_rooms(lines)
    return 0

@runner("Day 12", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

class Room:
    """describes structure of warehouse room"""
    def __init__(self, lines: list):
        self.name = lines[0].split("\"")[1]
        self.recursive = []
        i = 2
        while True:
            if lines[i] == "":
                break
            self.recursive.append(lines[i])
            i += 1
        self.mudane = lines[i+1:]
        self.spaces = set()
        self.doors = {}
        self.__find_doors_and_spaces(self.mudane)
        self.paths = {}
        self.__entry_exit_paths()

    def __find_doors_and_spaces(self, layout: list):
        """find the doors in the layout"""
        for y, row in enumerate(layout):
            for x, c in enumerate(row):
                if y == 0 and c == '.':
                    self.doors['T'] = (x, y)
                if y == len(layout)-1 and c == '.':
                    self.doors['B'] = (x, y)
                if x == 0 and c == '.':
                    self.doors['L'] = (x, y)
                if x == len(row)-1 and c == ".":
                    self.doors['R'] = (x, y)
                if c == '.':
                    self.spaces.add((x,y))

    def __entry_exit_paths(self):
        """calculate the paths between entries and exits"""
        doorl = list(self.doors.items())
        for i, a in enumerate(doorl):
            for b in doorl[i+1:]:
                path = self.__shortest_path(a[1], b[1])
                if path is not None:
                    p = self.paths.get(a[0], [])
                    p.append((b[0],path))
                    self.paths[a[0]] = p
                    p = self.paths.get(b[0], [])
                    p.append((a[0],path))
                    self.paths[b[0]] = p

    def __shortest_path(self, a: tuple[int,int], b: tuple[int,int]) -> int:
        """shortest path between locations or None if not possible"""
        search = Search(RoomPathSearcher(self, a, b))
        solution = search.best(SearchMove(0, a))
        if solution is None:
            return None
        return solution.cost

class RoomPathSearcher:
    """searcher for paths through rooms"""
    def __init__(self, room: Room, start: tuple[int,int], goal: tuple[int,int]):
        self.room = room
        self.start = start
        self.goal = goal

    def is_goal(self, state) -> bool:
        """returns True when goal of search is met"""
        return state == self.goal

    def possible_moves(self, state) -> list[SearchMove]:
        """returns the possible moves from the current state"""
        moves = []
        for o in [(1,0),(-1,0),(0,1),(0,-1)]:
            np = (state[0]+o[0], state[1]+o[1])
            if np in self.room.spaces:
                moves.append(SearchMove(1,np))
        return moves

    def distance_from_goal(self, state) -> int:
        """returns a distance from current state to goal"""
        return abs(state[0]-self.goal[0]) + abs(state[1]-self.goal[1])

def parse_rooms(lines: list) -> dict[str:Room]:
    """parse room definitions from input"""
    rooms = {}
    room_begin = 0
    empty_lines = 0
    for i, line in enumerate(lines):
        if line == "":
            empty_lines += 1
            if empty_lines == 4:
                room = Room(lines[room_begin:i-1])
                rooms[room.name] = room
                room_begin = i + 1
                empty_lines = 0
    room = Room(lines[room_begin:])
    rooms[room.name] = room
    return rooms

# Data
data = read_lines("input/day12/input.txt")
sample = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##""".splitlines()

# Part 1
assert solve_part1(sample) == 19472200
assert solve_part1(data) == 0

# Part 2
assert solve_part2(sample) == 0
assert solve_part2(data) == 0
