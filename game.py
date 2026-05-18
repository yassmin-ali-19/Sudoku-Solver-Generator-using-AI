import random
import time
from collections import deque

attempts=0
board = [
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0]
]

# ============================================================
# SUDOKU LOGIC (Generator, Validator, AC-3, Backtracking)
# ============================================================

def is_valid(board, r, c, k):
    """Check Sudoku constraints"""
    if k in board[r]:
        return False
    if any(board[i][c] == k for i in range(9)):
        return False
    br, bc = (r // 3) * 3, (c // 3) * 3
    for i in range(br, br + 3):
        for j in range(bc, bc + 3):
            if board[i][j] == k:
                return False
    return True

# ----------------------------
# Backtracking Solver
# ----------------------------
def solve_backtracking(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                for k in range(1, 10):
                    if is_valid(board, r, c, k):
                        board[r][c] = k
                        if solve_backtracking(board):
                            return True
                        board[r][c] = 0
                return False
    return True

# ----------------------------
# Board Generator
# ----------------------------
def fill_board(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                nums = list(range(1, 10))
                random.shuffle(nums)
                for k in nums:
                    if is_valid(board, r, c, k):
                        board[r][c] = k
                        if fill_board(board):
                            return True
                        board[r][c] = 0
                return False
    return True

def remove_numbers(board, removals): #as number of attempts increase the difficulty increase
    attempts = removals
    while attempts > 0:
        r = random.randint(0, 8)
        c = random.randint(0, 8)
        if board[r][c] != 0:
            backup = board[r][c]
            board[r][c] = 0
            test_board = [row[:] for row in board]
            if not solve_backtracking(test_board):
                board[r][c] = backup
            attempts -= 1

# ----------------------------
# CSP Utilities
# ----------------------------
def build_neighbors():
    """return dictionary of key: is the cell,
    value: is set of neighbours cells that should differ from the key"""
    """dict{cell:set(cells)}"""
    neighbors = {(r, c): set() for r in range(9) for c in range(9)}
    rows = [[(r, c) for c in range(9)] for r in range(9)]
    cols = [[(r, c) for r in range(9)] for c in range(9)]
    boxes = [[] for _ in range(9)]
    for r in range(9):
        for c in range(9):
            boxes[(r // 3) * 3 + (c // 3)].append((r, c))
    def add_all_diff(group):
        for i in range(len(group)):
            for j in range(len(group)):
                if i != j:
                    a, b = group[i], group[j]
                    neighbors[a].add(b)
    for g in rows + cols + boxes:
        add_all_diff(g)
    return neighbors

def initialize_domains(board):
    """return a dictionary of key: cell, and value: set of its domain"""
    domains = {}
    for r in range(9):
        for c in range(9):
            v = board[r][c]
            domains[(r, c)] = {v} if 1 <= v <= 9 else set(range(1, 10))
    return domains

def coord_to_var(coord):
    """Convert (row, col) → variable name like X5 or X14."""
    r, c = coord
    return f"X{r*9 + c + 1}"

# ----------------------------
# AC-3 Algorithm
# ----------------------------
def ac3(domains, neighbors, logger=None, stats=None):
     # Initialize queue with all arcs
    queue = deque((Xi, Xj) for Xi in neighbors for Xj in neighbors[Xi])

    def revise(Xi, Xj):
        """Remove values from Xi that conflict with Xj."""
        if logger:
            logger.log(f"Revising arc ({coord_to_var(Xi)}, {coord_to_var(Xj)})")
            logger.log(f"Current domain of {coord_to_var(Xi)}: {sorted(domains[Xi])}")
            logger.log(f"Domain of {coord_to_var(Xj)}: {sorted(domains[Xj])}")

        removed_values = []

        for x in list(domains[Xi]):
            supported = any(x != y for y in domains[Xj])
            if not supported:
                domains[Xi].remove(x)
                removed_values.append(x)
                if logger:
                    logger.log(f"Removed value {x} from {coord_to_var(Xi)} because no supporting value exists in {coord_to_var(Xj)}")

        if removed_values and logger:
            logger.log(f"Updated domain of {coord_to_var(Xi)}: {sorted(domains[Xi])}")

        if stats is not None:
            stats["arcs_revised"] += 1
            stats["values_pruned"] += len(removed_values)

        return removed_values

    while queue:
        Xi, Xj = queue.popleft()
        removed = revise(Xi, Xj)
        if removed:
            if not domains[Xi]:
                if logger:
                    logger.log(f"Domain wiped out at {coord_to_var(Xi)}.")
                return False
            for Xk in neighbors[Xi]:
                if Xk != Xj:
                    queue.append((Xk, Xi))
    return True

# ----------------------------
# Apply Singleton Domains to Board
# ----------------------------
def apply_domains_to_board(board, domains, logger=None, stats=None):
    changed = False
    for (r, c), D in domains.items():
        if board[r][c] == 0 and len(D) == 1:
            val = next(iter(D))
            board[r][c] = val
            changed = True
            if logger:
                logger.log(f"Variable {coord_to_var((r,c))} became singleton → assigned value {val}")
            if stats is not None:
                stats["singleton_assignments"] += 1
    return changed

# ----------------------------
# AC-3 + Backtracking Combined
# ----------------------------
def ac3_then_backtracking(board, logger=None, visualize=False):
    neighbors = build_neighbors()
    domains = initialize_domains(board)
    # Lightweight initial forward elimination: remove clue values from neighbors
    stats = {"arcs_revised": 0, "values_pruned": 0, "singleton_assignments": 0}

    # Initial pruning
    for (r, c), D in list(domains.items()):
        if len(D) == 1:
            v = next(iter(D))
            for (nr, nc) in neighbors[(r, c)]:
                if v in domains[(nr, nc)] and len(domains[(nr, nc)]) > 1:
                    domains[(nr, nc)].remove(v)
                    if logger:
                        logger.log(f"Initial elimination: removed {v} from {(nr,nc)}")
                    stats["values_pruned"] += 1

    if logger:
        logger.log("Starting AC-3 propagation...")

    ok = ac3(domains, neighbors, logger, stats)
    if not ok:
        return False

    if logger:
        logger.log("Applying singles from domains...")

    while apply_domains_to_board(board, domains, logger, stats):
        if logger:
            logger.log("Applied singleton values to the board, updating domains...")

    if logger:
        logger.log("Starting backtracking for remaining cells...")
    
    start_time = time.time()
    solved = solve_backtracking(board)
    end_time = time.time()


    if logger:
        logger.log("=== Summary ===")
        logger.log(f"Total arcs revised: {stats['arcs_revised']}")
        logger.log(f"Total values pruned: {stats['values_pruned']}")
        logger.log(f"Singleton assignments: {stats['singleton_assignments']}")
        logger.log(f"Solving time: {end_time - start_time:.4f} seconds")

    return solved
