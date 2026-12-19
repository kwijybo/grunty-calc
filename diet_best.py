#!/usr/bin/python3
import sys
from math import gcd
from typing import NamedTuple, Tuple
from yaml import safe_load
from functools import lru_cache


class Traits(NamedTuple):
    body_odor:    int
    rebel:        int
    brutality:    int
    intelligence: int
    purity:       int


def add(old: Traits, other: Traits) -> Traits:
    return Traits(
        old.body_odor    + other.body_odor,
        old.rebel        + other.rebel,
        old.brutality    + other.brutality,
        old.intelligence + other.intelligence,
        old.purity       + other.purity
    )


class Server(NamedTuple):
    ''' Tracks stat thresholds for a given server '''
    bounds:    Traits
    primary:   str
    secondary: str
    size:      int = 40
    range:     int = 20


@lru_cache
def getType(traits: Traits, server: Server) -> str:
    other = server.bounds
    normals = []
    normals.append(traits.body_odor    - other.body_odor)
    normals.append(traits.rebel        - other.rebel)
    normals.append(traits.brutality    - other.brutality)
    normals.append(traits.intelligence - other.intelligence)
    normals.append(traits.purity       - other.purity)
    for i in normals:
        if i < 0 or i > server.range:
            return "noble"
    for i in normals:
        if i < 3 or i > (server.range - 3):
            return server.secondary
    return server.primary


servers = {
    "theta": Server(Traits(  0, -5, 10,  5, -5), "iron",   "poison", 30),
    "lambda": Server(Traits( 10,  0,  5,  5, -5), "bony",   "snakey"),
    "sigma": Server(Traits(  5,  5, -5, 10,  0), "aqua",   "milky"),
    "omega": Server(Traits(  0,  5, -5,  5, 10), "rocker", "woody"),
    }


class Food(NamedTuple):
    size: int
    traits: Traits


class Grunty(NamedTuple):
    size: int
    traits: Traits


@lru_cache
def eat(grunty: Grunty, food: Food) -> Grunty:
    return Grunty(grunty.size + food.size, add(grunty.traits, food.traits))


class Shelf(NamedTuple):
    name:     str
    total:    int
    consumed: int
    food:     Food


Pantry = Tuple[Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf, Shelf]


def stock(counts) -> Pantry:
    return tuple([
        Shelf("golden_egg",     counts["golden_egg"],     0, Food(2, Traits( 0,  0,  0,  0,  0))),
        Shelf("grunt_mints",    counts["grunt_mints"],    0, Food(1, Traits( 0,  4, -4, -2, -1))),
        Shelf("twilight_onion", counts["twilight_onion"], 0, Food(1, Traits( 4,  3, -3,  0,  1))),
        Shelf("snaky_cactus",   counts["snaky_cactus"],   0, Food(1, Traits( 1,  5, -2, -1,  2))),
        Shelf("oh_no_melon",    counts["oh_no_melon"],    0, Food(1, Traits( 3,  1, -1,  1,  0))),
        Shelf("cordyceps",      counts["cordyceps"],      0, Food(1, Traits( 2,  2,  0,  2,  4))),
        Shelf("white_cherry",   counts["white_cherry"],   0, Food(1, Traits(-1,  0,  1,  3,  5))),
        Shelf("root_vegetable", counts["root_vegetable"], 0, Food(1, Traits(-2, -1,  2,  0,  3))),
        Shelf("la_pumpkin",     counts["la_pumpkin"],     0, Food(1, Traits(-3, -2,  3,  5,  0))),
        Shelf("mushroom",       counts["mushroom"],       0, Food(1, Traits(-4, -3,  0, -3, -3))),
        Shelf("mandragora",     counts["mandragora"],     0, Food(1, Traits( 5,  0,  4, -4, -4))),
        Shelf("piney_apple",    counts["piney_apple"],    0, Food(1, Traits( 0, -4,  5,  4, -2))),
        Shelf("immature_egg",   counts["immature_egg"],   0, Food(2, Traits(-3, -1,  3,  2,  1))),
        Shelf("bear_cat_egg",   counts["bear_cat_egg"],   0, Food(2, Traits(-1, -3,  1,  2,  3))),
        Shelf("invisible_egg",  counts["invisible_egg"],  0, Food(2, Traits( 3,  1,  0, -1, -3))),
        Shelf("bloody_egg",     counts["bloody_egg"],     0, Food(2, Traits( 1,  3,  0, -3, -1))),
    ])


@lru_cache
def consume(old: Pantry, food_name: str) -> Pantry:
    def map_shelf(shelf: Shelf) -> Shelf:
        if shelf.name == food_name:
            return Shelf(shelf.name, shelf.total, shelf.consumed + 1, shelf.food)
        else:
            return shelf
    return tuple(map(map_shelf, old))


def matches(traits, server, goal):
    other = server.bounds
    normals = (
        traits[0] - other[0],
        traits[1] - other[1],
        traits[2] - other[2],
        traits[3] - other[3],
        traits[4] - other[4],
    )
    for i in normals:
        if i < 0 or i > server.range:
            return goal == "noble"
    for i in normals:
        if i < 3 or i > (server.range - 3):
            return goal == server.secondary
    return goal == server.primary


def find_best(food_counts, server, goal):
    pantry = stock(food_counts)
    orig_names = [s.name for s in pantry]
    orig_sizes = [s.food.size for s in pantry]
    orig_traits = [s.food.traits for s in pantry]
    orig_totals = [s.total for s in pantry]
    n_all = len(pantry)
    cap = server.size
    bounds = server.bounds

    available_sizes = [orig_sizes[i] for i in range(n_all) if orig_totals[i] > 0]
    max_item_size = max(available_sizes) if available_sizes else 1
    total_hi = cap + max_item_size - 1
    truncated = [min(max(orig_totals[i], 0), total_hi // orig_sizes[i]) for i in range(n_all)]
    active = [i for i in range(n_all) if truncated[i] > 0]
    if not active:
        return None
    order = sorted(active, key=lambda i: (orig_totals[i], i))

    names = [orig_names[i] for i in order]
    sizes = [orig_sizes[i] for i in order]
    traits = [orig_traits[i] for i in order]
    totals = [orig_totals[i] for i in order]
    counts = [truncated[i] for i in order]
    n = len(order)

    scale = 1
    for t in totals:
        scale = scale // gcd(scale, t) * t
    weights = [scale // t for t in totals]

    min_suf = [None] * (n + 1)
    max_suf = [None] * (n + 1)
    cost_suf = [None] * (n + 1)
    base_min = [None] * (total_hi + 1)
    base_max = [None] * (total_hi + 1)
    base_cost = [None] * (total_hi + 1)
    base_min[0] = [0, 0, 0, 0, 0]
    base_max[0] = [0, 0, 0, 0, 0]
    base_cost[0] = 0
    min_suf[n] = base_min
    max_suf[n] = base_max
    cost_suf[n] = base_cost

    for i in range(n - 1, -1, -1):
        sz = sizes[i]
        tr = traits[i]
        maxc = counts[i]
        w = weights[i]
        next_min = min_suf[i + 1]
        next_max = max_suf[i + 1]
        next_cost = cost_suf[i + 1]
        cur_min = [None] * (total_hi + 1)
        cur_max = [None] * (total_hi + 1)
        cur_cost = [None] * (total_hi + 1)
        for s in range(total_hi + 1):
            minv = [None] * 5
            maxv = [None] * 5
            costv = None
            ok = False
            maxk = min(maxc, s // sz)
            for k in range(maxk + 1):
                ps = s - k * sz
                pmin = next_min[ps]
                if pmin is None:
                    continue
                pmax = next_max[ps]
                ok = True
                c = next_cost[ps] + k * w
                if costv is None or c < costv:
                    costv = c
                for d in range(5):
                    a = pmin[d] + k * tr[d]
                    b = pmax[d] + k * tr[d]
                    if minv[d] is None or a < minv[d]:
                        minv[d] = a
                    if maxv[d] is None or b > maxv[d]:
                        maxv[d] = b
            if ok:
                cur_min[s] = minv
                cur_max[s] = maxv
                cur_cost[s] = costv
        min_suf[i] = cur_min
        max_suf[i] = cur_max
        cost_suf[i] = cur_cost

    suffix_size2 = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        suffix_size2[i] = suffix_size2[i + 1] + (counts[i] if sizes[i] == 2 else 0)

    if goal == "noble":
        lows = None
        highs = None
    else:
        if goal == server.primary:
            lows = [bounds[d] + 3 for d in range(5)]
            highs = [bounds[d] + server.range - 3 for d in range(5)]
        else:
            lows = [bounds[d] for d in range(5)]
            highs = [bounds[d] + server.range for d in range(5)]

    chosen = [0] * n
    best_key = None
    best_counts = None

    def viable(i, z, t, has2):
        min_i = min_suf[i]
        max_i = max_suf[i]
        best_lb = None
        for total in (cap, cap + 1):
            if total > total_hi or total < z:
                continue
            r = total - z
            if r > total_hi:
                continue
            pmin = min_i[r]
            if pmin is None:
                continue
            if total > cap and not has2 and suffix_size2[i] == 0:
                continue
            pmax = max_i[r]
            if goal == "noble":
                possible = False
                for d in range(5):
                    if t[d] + pmin[d] <= bounds[d] - 1 or t[d] + pmax[d] >= bounds[d] + server.range + 1:
                        possible = True
                        break
                if not possible:
                    continue
            else:
                possible = True
                for d in range(5):
                    if t[d] + pmax[d] < lows[d] or t[d] + pmin[d] > highs[d]:
                        possible = False
                        break
                if not possible:
                    continue
            lb = cost_suf[i][r]
            if best_lb is None or lb < best_lb:
                best_lb = lb
        return best_lb

    def dfs(i, z, t, has2, cost):
        nonlocal best_key, best_counts
        lb = viable(i, z, t, has2)
        if lb is None:
            return
        if best_key is not None and cost + lb > best_key[0]:
            return
        if i == n:
            if (z == cap or (z == cap + 1 and has2)) and matches(t, server, goal):
                key = (cost, z, sum(chosen))
                if best_key is None or key < best_key:
                    best_key = key
                    best_counts = [0] * n_all
                    for j in range(n):
                        best_counts[order[j]] = chosen[j]
            return
        sz = sizes[i]
        tr = traits[i]
        maxk = min(counts[i], (total_hi - z) // sz)
        w = weights[i]
        for k in range(maxk + 1):
            chosen[i] = k
            nt = (
                t[0] + k * tr[0],
                t[1] + k * tr[1],
                t[2] + k * tr[2],
                t[3] + k * tr[3],
                t[4] + k * tr[4],
            )
            dfs(i + 1, z + k * sz, nt, has2 or (sz == 2 and k > 0), cost + k * w)
        chosen[i] = 0

    dfs(0, 0, (0, 0, 0, 0, 0), False, 0)
    return best_counts


def solve(config):
    food_counts = config["food"]
    all_mode = "--all" in sys.argv[1:]
    orig_names = [s.name for s in stock(food_counts)]
    if all_mode:
        combos = []
        for servername, server in servers.items():
            for goal in (server.primary, server.secondary, "noble"):
                combos.append((servername, server, goal))
    else:
        servername = config["server"].lower()
        if servername not in servers:
            print("Invalid server %s" % config["server"])
            exit(1)
        server = servers[servername]
        goal = config["goal"].lower()
        if goal not in [servers[x].primary for x in servers] + [servers[x].secondary for x in servers] + ["noble"]:
            print("Invalid grunty type %s" % config["goal"])
            exit(1)
        if goal not in (server.primary, server.secondary, "noble"):
            return
        combos = [(servername, server, goal)]

    out = sys.stdout.write
    for servername, server, goal in combos:
        best_counts = find_best(food_counts, server, goal)
        if best_counts is not None:
            header = (f"{servername} {goal}" if all_mode else goal).upper()
            lines = [header]
            for j in range(len(orig_names)):
                if best_counts[j]:
                    lines.append(f"{orig_names[j]}\t{best_counts[j]}")
            out("\n".join(lines) + "\n")


if __name__ == "__main__":
    with open("config.yml") as cfgfile:
        config = safe_load(cfgfile)
    solve(config)
