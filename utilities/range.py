"""Module providing implementation of an ordered set of numbered ranges"""
import dataclasses

@dataclasses.dataclass
class Range:
    """represents a range of numbers that can be linked for a set"""
    def __init__(self, low: int, high: int):
        self.low = low
        self.high = high
        self.next = None

    def as_tuple(self) -> tuple[int,int]:
        """return range as tuple"""
        return (self.low, self.high)

class RangeSet:
    """represents an ordered set of number ranges"""
    def __init__(self, initial: tuple[int,int]=None):
        self.first = None
        self.last = None
        self.count = 0
        if initial is not None:
            r = Range(initial[0], initial[1])
            self.first = r
            self.last = r
            self.count = 1

    def __str__(self):
        return ", ".join(map(str, self))

    def __iter__(self):
        current = self.first
        while current is not None:
            yield current.as_tuple()
            current = current.next

    def add_range(self, r: tuple[int,int]):
        """add the range to the set"""
        low, high = r
        robj = Range(low, high)

        # if both first and last are None, just add
        if self.first is None and self.last is None:
            self.first = robj
            self.last = robj
            self.count = 1
            return

        # short cut and look at last item to see if it is after
        if low >= self.last.high:
            if low == self.last.high + 1:
                self.last.high = high
            else:
                self.last.next = robj
                self.last = robj
                self.count += 1
            return

        # find position in linked list
        before = None
        before_found = False
        after = None
        work = self.first
        skipped = 0
        while work is not None:
            if low >= work.low and high <= work.high:
                # in an existing range completely, just return
                return
            if high <= work.high:
                after = work
                break
            if not before_found:
                before = work
            else:
                skipped += 1
            if not before_found and low <= before.high:
                before_found = True
            work = work.next

        # no before, either merge with first range or append before
        if before is None:
            if high == after.low - 1:
                after.low = low
            else:
                robj.next = after
                self.first = robj
                self.count += 1
            return

        # before and after scenarios
        ab = low <= before.high + 1
        aa = after is not None and high >= after.low - 1
        if ab and aa:
            # adjancent to both, merge all
            before.high = after.high
            before.next = after.next
            if after.next is None:
                self.last = before
            self.count -= 1 + skipped
        elif ab:
            # adjancent before, merge with before
            before.high = high
            before.low = min(low, before.low)
            before.next = after
            if after is None:
                self.last = before
            self.count -= skipped
        elif aa:
            # adjancent after, merge with after
            after.low = low
        else:
            robj.next = after
            before.next = robj
            self.count += 1

    def range_count(self) -> int:
        """provides the number of ranges being tracked"""
        return self.count

    def number_count(self) -> int:
        """computes the amount of numbers covered by the ranges"""
        count = 0
        r = self.first
        while r is not None:
            count += (r.high-r.low) + 1
            r = r.next
        return count

# test initial as None
rs = RangeSet()
rs.add_range((1000,1000))
assert rs.first.as_tuple() == (1000, 1000)
assert rs.first.next is None
assert rs.last.as_tuple() == (1000, 1000)
assert rs.range_count() == 1
assert rs.number_count() == 1

# test initial (1000, 1000)
rs = RangeSet((1000, 1000))
assert rs.first.as_tuple() == (1000, 1000)
assert rs.first.next is None
assert rs.last.as_tuple() == (1000, 1000)
assert rs.range_count() == 1
assert rs.number_count() == 1

# after last (1000, 1000) -> (2000, 2100)
rs.add_range((2000, 2100))
assert rs.first.as_tuple() == (1000, 1000)
assert rs.first.next.as_tuple() == (2000, 2100)
assert rs.last.as_tuple() == (2000, 2100)
assert rs.range_count() == 2
assert rs.number_count() == 102

# adjacent after last (1000, 1000) -> (2000, 2200)
rs.add_range((2101, 2200))
assert rs.first.as_tuple() == (1000, 1000)
assert rs.first.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 2
assert rs.number_count() == 202

# before first (-100, 0) -> (1000, 1000) -> (2000, 2200)
rs.add_range((-100, 0))
assert rs.first.as_tuple() == (-100, 0)
assert rs.first.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 3
assert rs.number_count() == 303

# adjacent before first (-200, 0) -> (1000, 1000) -> (2000, 2200)
rs.add_range((-200, -101))
assert rs.first.as_tuple() == (-200, 0)
assert rs.first.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 3
assert rs.number_count() == 403

# middle, new range (-200, 0) -> (50, 100) -> (1000, 1000) -> (2000, 2200)
rs.add_range((50, 100))
assert rs.first.as_tuple() == (-200, 0)
assert rs.first.next.as_tuple() == (50, 100)
assert rs.first.next.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 4
assert rs.number_count() == 454

# middle, adjancent before (-200, 0) -> (50, 105) -> (1000, 1000) -> (2000, 2200)
rs.add_range((101, 105))
assert rs.first.as_tuple() == (-200, 0)
assert rs.first.next.as_tuple() == (50, 105)
assert rs.first.next.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 4
assert rs.number_count() == 459

# middle, adjancent after (-200, 0) -> (40, 105) -> (1000, 1000) -> (2000, 2200)
rs.add_range((40, 49))
assert rs.first.as_tuple() == (-200, 0)
assert rs.first.next.as_tuple() == (40, 105)
assert rs.first.next.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 4
assert rs.number_count() == 469

# middle, overlap before (-200, 0) -> (40, 110) -> (1000, 1000) -> (2000, 2200)
rs.add_range((100, 110))
assert rs.first.as_tuple() == (-200, 0)
assert rs.first.next.as_tuple() == (40, 110)
assert rs.first.next.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 4
assert rs.number_count() == 474

# middle, overlap after (-200, 0) -> (30, 110) -> (1000, 1000) -> (2000, 2200)
rs.add_range((30, 50))
assert rs.first.as_tuple() == (-200, 0)
assert rs.first.next.as_tuple() == (30, 110)
assert rs.first.next.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 4
assert rs.number_count() == 484

# overlaps before and after (-200, 110) -> (1000, 1000) -> (2000, 2200)
rs.add_range((-30, 50))
assert rs.first.as_tuple() == (-200, 110)
assert rs.first.next.as_tuple() == (1000, 1000)
assert rs.first.next.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 3
assert rs.number_count() == 513

# overlaps multiple at beginning (-200, 1100) -> (2000, 2200)
rs.add_range((0, 1100))
assert rs.first.as_tuple() == (-200, 1100)
assert rs.first.next.as_tuple() == (2000, 2200)
assert rs.last.as_tuple() == (2000, 2200)
assert rs.range_count() == 2
assert rs.number_count() == 1502

# span whole range (-300, 3000)
rs.add_range((-300, 3000))
assert rs.first.as_tuple() == (-300, 3000)
assert rs.first.next is None
assert rs.last.as_tuple() == (-300, 3000)
assert rs.range_count() == 1
assert rs.number_count() == 3301

# add to end (-300, 3000) -> (3100, 3200)
rs.add_range((3100, 3200))
assert rs.first.as_tuple() == (-300, 3000)
assert rs.first.next.as_tuple() == (3100, 3200)
assert rs.last.as_tuple() == (3100, 3200)
assert rs.range_count() == 2
assert rs.number_count() == 3402

# add to end (-300, 3000) -> (3100, 3200) -> (3300, 3400)
rs.add_range((3300, 3400))
assert rs.first.as_tuple() == (-300, 3000)
assert rs.first.next.as_tuple() == (3100, 3200)
assert rs.first.next.next.as_tuple() == (3300, 3400)
assert rs.last.as_tuple() == (3300, 3400)
assert rs.range_count() == 3
assert rs.number_count() == 3503

# expand range in middle (-300, 3000) -> (3090, 3210) -> (3300, 3400)
rs.add_range((3090, 3210))
assert rs.first.as_tuple() == (-300, 3000)
assert rs.first.next.as_tuple() == (3090, 3210)
assert rs.first.next.next.as_tuple() == (3300, 3400)
assert rs.last.as_tuple() == (3300, 3400)
assert rs.range_count() == 3
assert rs.number_count() == 3523

# overlaps multiple at end (-300, 3000) -> (3050, 3500)
rs.add_range((3050, 3500))
assert rs.first.as_tuple() == (-300, 3000)
assert rs.first.next.as_tuple() == (3050, 3500)
assert rs.last.as_tuple() == (3050, 3500)
assert rs.range_count() == 2
assert rs.number_count() == 3752

# adjancent all (-300, 3500)
rs.add_range((3001, 3049))
assert rs.first.as_tuple() == (-300, 3500)
assert rs.first.next is None
assert rs.last.as_tuple() == (-300, 3500)
assert rs.range_count() == 1
assert rs.number_count() == 3801

# in middle, ignore (-300, 3500)
rs.add_range((-200, 3400))
assert rs.first.as_tuple() == (-300, 3500)
assert rs.first.next is None
assert rs.last.as_tuple() == (-300, 3500)
assert rs.range_count() == 1
assert rs.number_count() == 3801

# expand one (-400, 4000)
rs.add_range((-400, 4000))
assert rs.first.as_tuple() == (-400, 4000)
assert rs.first.next is None
assert rs.last.as_tuple() == (-400, 4000)
assert rs.range_count() == 1
assert rs.number_count() == 4401
