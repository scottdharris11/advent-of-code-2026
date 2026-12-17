"""utility imports"""
import dataclasses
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
    for room in rooms.values():
        doors = []
        for y, row in enumerate(room.recursive):
            for d in rooms[row[0]].get_level(0).side_doors('L'):
                doors.append(Door('L',y,d))
            for d in rooms[row[-1]].get_level(0).side_doors('R'):
                doors.append(Door('R',y,d))
        for x, col in enumerate(room.recursive[0]):
            for d in rooms[col].get_level(0).side_doors('T'):
                doors.append(Door('T',x,d))
        for x, col in enumerate(room.recursive[-1]):
            for d in rooms[col].get_level(0).side_doors('B'):
                doors.append(Door('B',x,d))
        for i, s in enumerate(doors):
            for g in doors[i+1:]:
                rps = ReursivePathSearcher(room.recursive, rooms, 1, s, g)
                search = Search(rps)
                solution = search.best(SearchMove(0, rps.start))
                if solution is not None:
                    print(f"room {room.name} from {s} to {g}: {solution.cost}")
    return 0

@runner("Day 12", "Part 2")
def solve_part2(lines: list) -> int:
    """part 2 solving function"""
    return 0

@dataclasses.dataclass
class Door:
    """structure to represent a door"""
    def __init__(self, side: chr, offset: int, prev: "Door"):
        self.side = side
        self.offset = offset
        self.prev = prev

    def __repr__(self):
        return str((self.side, self.offset, self.prev))

    def __hash__(self):
        return hash((self.side, self.offset, self.prev))

    def __eq__(self, value):
        return self.side == value.side and self.offset == value.offset and self.prev == value.prev

    def to_location(self, size: int) -> tuple[int,int]:
        """convert door to a tuple"""
        if self.side == 'T':
            return (self.offset, 0)
        elif self.side == 'L':
            return (0, self.offset)
        elif self.side == 'B':
            return (self.offset, size-1)
        return (size-1, self.offset)

class RoomLevel:
    """structure to describe a room path"""
    def __init__(self):
        self.paths = {}
        self.doors_by_side = {}

    def add_path(self, a: Door, b: Door, cost: int):
        """add valid path bidirectionally"""
        p = self.paths.get(a, {})
        p[b] = cost
        self.paths[a] = p
        p = self.paths.get(b, {})
        p[a] = cost
        self.paths[b] = p
        d = self.doors_by_side.get(a.side, set())
        d.add(a)
        self.doors_by_side[a.side] = d
        d = self.doors_by_side.get(b.side, set())
        d.add(b)
        self.doors_by_side[b.side] = d

    def side_doors(self, side: chr) -> set[Door]:
        """get all entry points for a side"""
        return self.doors_by_side.get(side, set())

    def paths_for_door(self, door: Door) -> dict[Door,int]:
        """return the paths through room and costs for a door"""
        return self.paths.get(door)

    def valid_door(self, door: Door) -> bool:
        """determines if a door exists at this point on the level"""
        return door in self.paths

class Room:
    """describes structure of warehouse room"""
    def __init__(self, lines: list):
        self.name = lines[0].split("\"")[1]
        self.recursive = []
        i = self.__parse_recursive(lines)
        self.mundane = lines[i+1:]
        self.size = len(self.mundane)
        self.spaces = set()
        self.doors = set()
        self.__find_doors_and_spaces(self.mundane)
        self.level_paths = {}
        self.__mundane_paths()

    def get_level(self, level: int) -> RoomLevel:
        """get the level details for the room"""
        return self.level_paths[level]

    def __parse_recursive(self, lines: list) -> int:
        """populate recursive"""
        i = 2
        while True:
            if lines[i] == "":
                break
            self.recursive.append(lines[i])
            i += 1
        return i

    def __find_doors_and_spaces(self, layout: list):
        """find the doors in the layout"""
        for y, row in enumerate(layout):
            for x, c in enumerate(row):
                if y == 0 and c == '.':
                    self.doors.add(Door('T',x,None))
                if y == len(layout)-1 and c == '.':
                    self.doors.add(Door('B',x,None))
                if x == 0 and c == '.':
                    self.doors.add(Door('L',y,None))
                if x == len(row)-1 and c == ".":
                    self.doors.add(Door('R',y,None))
                if c == '.':
                    self.spaces.add((x,y))

    def __mundane_paths(self):
        """calculate the paths between entries and exits"""
        doorl = list(self.doors)
        rl = RoomLevel()
        for i, a in enumerate(doorl):
            for b in doorl[i+1:]:
                cost = self.__shortest_path(a, b)
                if cost is not None:
                    rl.add_path(a, b, cost)
        self.level_paths[0] = rl

    def __shortest_path(self, a: Door, b: Door) -> int:
        """shortest path between locations or None if not possible"""
        aloc = a.to_location(self.size)
        bloc = b.to_location(self.size)
        search = Search(RoomPathSearcher(self, aloc, bloc))
        solution = search.best(SearchMove(0, aloc))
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

OFFSETS = {'T': (0,-1,'B'), 'B': (0,1,'T'), 'L': (-1,0,'R'), 'R': (1,0,'L')}

class ReursivePathSearcher:
    """structure for searching recursive room paths"""
    def __init__(self, template: list, r: dict[chr,Room], l: int, s: Door, g: Door):
        self.rooms = r
        self.template = template
        self.size = len(self.template)
        self.level = l
        self.start = (s.to_location(self.size), s.prev)
        self.goal = (g.to_location(self.size), g.prev)

    def is_goal(self, state) -> bool:
        """returns True when goal of search is met"""
        return state == self.goal

    def possible_moves(self, state) -> list[SearchMove]:
        """returns the possible moves from the current state"""
        (x, y), d = state
        t = self.template[y][x]
        tconnects = self.rooms[t].get_level(self.level-1).paths_for_door(d)
        if tconnects is None:
            return []
        moves = []
        for vd, cost in tconnects.items():
            if ((x, y), vd) == self.goal:
                return [SearchMove(cost, ((x, y), vd))]
            ox, oy, od = OFFSETS[vd.side]
            nx, ny = (x+ox, y+oy)
            if nx < 0 or ny < 0 or nx >= self.size or ny >= self.size:
                continue
            ot = self.template[ny][nx]
            doors = self.rooms[ot].get_level(self.level-1).side_doors(od)
            ndoor = None
            for door in doors:
                if door.offset == vd.offset:
                    ndoor = door
                    break
            if ndoor is None:
                continue
            moves.append(SearchMove(cost+1, ((nx, ny), ndoor)))
        return moves

    def distance_from_goal(self, state) -> int:
        """returns a distance from current state to goal"""
        return abs(state[0][0]-self.goal[0][0]) + abs(state[0][1]-self.goal[0][1])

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
