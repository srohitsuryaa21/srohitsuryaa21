"""Connect Four rules and a bot that looks six moves ahead (minimax with alpha-beta)."""
COLS, ROWS = 7, 6
VISITOR, BOT = "v", "b"
ORDER = (3, 2, 4, 1, 5, 0, 6)  # centre first: better moves early means more pruning
LINES = [[(c + i * dc, r + i * dr) for i in range(4)]
         for c in range(COLS) for r in range(ROWS) for dc, dr in ((1, 0), (0, 1), (1, 1), (1, -1))
         if c + 3 * dc < COLS and 0 <= r + 3 * dr < ROWS]
THROUGH = {(c, r): [line for line in LINES if (c, r) in line] for c in range(COLS) for r in range(ROWS)}
WIN = 10_000


def at(board, cell):
    c, r = cell
    return board[c][r] if r < len(board[c]) else None


def open_columns(board):
    return [c for c in ORDER if len(board[c]) < ROWS]


def winning_line(board, col):
    """The four cells completed by the newest disc in this column, if any."""
    cell = (col, len(board[col]) - 1)
    who = at(board, cell)
    return next((line for line in THROUGH[cell] if all(at(board, x) == who for x in line)), None)


def evaluate(board):
    score = 0
    for line in LINES:
        cells = [at(board, x) for x in line]
        mine, theirs = cells.count(BOT), cells.count(VISITOR)
        if mine and not theirs:
            score += (0, 1, 5, 20)[mine]
        elif theirs and not mine:
            score -= (0, 1, 5, 20)[theirs]
    return score


def search(board, who, depth, low, high):
    """Best score for the bot and the column that reaches it."""
    moves = open_columns(board)
    if not moves:
        return 0, None
    if depth == 0:
        return evaluate(board), None
    best, choice = (-WIN * 2, None) if who == BOT else (WIN * 2, None)
    for c in moves:
        board[c].append(who)
        if winning_line(board, c):
            score = (WIN + depth) * (1 if who == BOT else -1)  # win early, lose late
        else:
            score, _ = search(board, VISITOR if who == BOT else BOT, depth - 1, low, high)
        board[c].pop()
        if (score > best) if who == BOT else (score < best):
            best, choice = score, c
        if who == BOT:
            low = max(low, best)
        else:
            high = min(high, best)
        if low >= high:
            break
    return best, choice


def bot_move(board, depth=6):
    return search(board, BOT, depth, -WIN * 2, WIN * 2)[1]
