"""Independently written flat-record model of the source's evidence operators."""
from functools import cache
from itertools import product

ABSENT, INT, BOOL = 1, 2, 4
UNIVERSE = tuple(product((ABSENT, INT, BOOL), repeat=3))
EMPTY_REL = (0,) * len(UNIVERSE)


def descriptor(tail, fields):
    return (tail, tuple((7 if tail else ABSENT) if f == 0 else f for f in fields))


DESCRIPTORS = tuple(descriptor(tail, fields) for tail in (False, True)
                    for fields in product((0, INT, BOOL), repeat=2))


def subtype(a, b):
    return all(y == ABSENT or x == y for x, y in zip(a, b))


@cache
def members(t):
    tail, fields = t
    return tuple(i for i, record in enumerate(UNIVERSE)
                 if all(record[j] & fields[j] for j in range(2))
                 and (tail or record[2] == ABSENT))


@cache
def gamma(evidence):
    if evidence is None:
        return EMPTY_REL
    left, right = map(members, evidence)
    targets = set(right)
    return tuple(sum(1 << j for j in targets if subtype(UNIVERSE[i], UNIVERSE[j]))
                 if i in left else 0 for i in range(27))


@cache
def relational(left, right):
    rows = []
    for row in left:
        result = 0
        while row:
            bit = row & -row
            result |= right[bit.bit_length()-1]
            row -= bit
        rows.append(result)
    return tuple(rows)


def any_pair(relation):
    return any(relation)


@cache
def abstract_old(indices):
    records = [UNIVERSE[i] for i in indices]
    domains = {tuple(j for j, state in enumerate(r) if state != ABSENT)
               for r in records}
    # Sentinel z records the possibility of other labels; it is never a source label.
    open_tail = len(domains) != 1 or any(r[2] != ABSENT for r in records)
    fields = []
    for j in range(2):
        states = {r[j] for r in records}
        fields.append((7 if open_tail else ABSENT) if ABSENT in states
                      else sum(states))
    return open_tail, tuple(fields)


@cache
def abstract_relation_old(relation):
    if not any_pair(relation):
        return None
    sources = tuple(i for i, row in enumerate(relation) if row)
    target_bits = 0
    for row in relation:
        target_bits |= row
    targets = tuple(j for j in range(27) if target_bits & (1 << j))
    return abstract_old(sources), abstract_old(targets)


@cache
def old_initial(a, b):
    return abstract_relation_old(gamma((a, b)))


@cache
def old_compose(e, f):
    return abstract_relation_old(relational(gamma(e), gamma(f)))


@cache
def brr_initial(a, b):
    """Fig19 mapping rules, written as allowed-state sets for the flat fragment."""
    left, right = [], []
    for aa, bb in zip(a[1], b[1]):
        if bb == ABSENT:
            x, y = aa, ABSENT
        elif not bb & ABSENT:
            present = aa & bb & (INT | BOOL)
            if not present:
                return None
            x = y = present
        else:
            present = aa & bb & (INT | BOOL)
            x, y = aa, present | ABSENT
        left.append(x)
        right.append(y)
    return ((a[0], tuple(left)), (a[0] and b[0], tuple(right)))


@cache
def meet(a, b):
    fields = tuple(x & y for x, y in zip(a[1], b[1]))
    if not all(fields):
        return None
    return a[0] and b[0], fields


@cache
def brr_compose(e, f):
    if e is None or f is None:
        return None
    middle = meet(e[1], f[0])
    if middle is None:
        return None
    first = brr_initial(e[0], middle)
    last = brr_initial(middle, f[1])
    if first is None or last is None:
        return None
    # Outermost normalization from corrected Prop3.3 is essential.
    return brr_initial(first[0], last[1])


def relation_size(r):
    return sum(row.bit_count() for row in r)


def first_pair(r):
    for i, row in enumerate(r):
        if row:
            return [i, (row & -row).bit_length()-1]
    return None


def difference(a, b):
    return tuple(x & ~y for x, y in zip(a, b))


def exact_path(initials):
    """Lexicographically first full witness, without changing the relation."""
    a, b, c = initials
    for i, row in enumerate(a):
        for j in range(27):
            if row & (1 << j):
                for k in range(27):
                    if b[j] & (1 << k) and c[k]:
                        return [i, j, k, (c[k] & -c[k]).bit_length()-1]
    return None
