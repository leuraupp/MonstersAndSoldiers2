"""Board frame behind the cells (GDD 9): a wooden game board with a dark felt inside.

    python Tools/art/board.py

Output (Assets/Art/Board/Original):
    BoardFrame.png   56x56, 9-slice with 14 px borders. A picture-frame rim of wood (grain runs
                     along each side, mitred corners with gold brackets) around a dark green felt.
                     Unity draws it Tiled, so every pattern repeats every 28 px (56 - 2 * 14)
                     and the edges and the felt tile without seams.
    ClueBadge.png    20x20, dark wooden plaque drawn behind each row/column clue number.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pixel import Canvas, color, save_sheet, preview, OUT_DIR, PREVIEW_DIR

BOARD_DIR = os.path.join(OUT_DIR, "Board", "Original")
SIZE = 56
BORDER = 14  # keep in sync with Phase4Setup.BoardFrameBorder
TILE = SIZE - 2 * BORDER  # 28: length of the repeating middle slice
BADGE = 20


# Long grain streaks per row across the rim: (row, start, length) in a 28 px period.
STREAKS = [(3, 2, 10), (4, 20, 3), (6, 14, 11), (8, 5, 8), (9, 23, 4)]
GLINTS = [(2, 9), (2, 24), (5, 4), (7, 18)]


def _grain(u: int, r: int) -> int:
    """Wood shade for a rim pixel. u runs along the side (period TILE), r across it (1..9)."""
    u %= TILE
    if r == 1:
        return 4                                  # sunlit edge of the board
    if r == 9:
        return 2                                  # rim falls towards the felt
    for row, start, length in STREAKS:
        if r == row and (u - start) % TILE < length:
            return 2
    if (r, u) in GLINTS:
        return 4
    return 3

def _felt(x: int, y: int):
    u, v = (x - BORDER) % TILE, (y - BORDER) % TILE
    if (u * 7 + v * 13) % 29 == 0:
        return color("grass", 1)                  # sparse fibres
    return color("grass", 0)


def frame() -> Canvas:
    cv = Canvas(SIZE, SIZE)
    last = SIZE - 1
    for y in range(SIZE):
        for x in range(SIZE):
            dl, dt, dr, db = x, y, last - x, last - y
            d = min(dl, dt, dr, db)
            if d >= BORDER:
                cv.set(x, y, _felt(x, y))
                continue
            if d == 0:
                cv.set(x, y, color("outline"))
                continue
            # Which side owns this pixel; on the corners the diagonal splits them (mitre).
            horizontal = min(dt, db) <= min(dl, dr)
            if horizontal:
                u, side_dark = x, db < dt
            else:
                u, side_dark = y, dr < dl
            if d <= 9:
                shade = _grain(u, d)
                if side_dark:                     # bottom and right sides sit in shadow
                    shade = max(1, shade - 1)
                cv.set(x, y, color("wood", shade))
            elif d == 10:
                cv.set(x, y, color("wood", 1))    # inner lip
            elif d == 11:
                cv.set(x, y, color("wood", 0))
            elif d == 12:
                cv.set(x, y, color("outline"))
            else:                                 # d == 13: felt, darker under the top/left lip
                cv.set(x, y, color("outline") if not side_dark else _felt(x, y))

    # Mitre seams and gold corner brackets.
    for cx, cy, sx, sy in ((0, 0, 1, 1), (last, 0, -1, 1), (0, last, 1, -1), (last, last, -1, -1)):
        for i in range(2, 11):
            cv.set(cx + sx * i, cy + sy * i, color("wood", 1))
        arm = 9
        for i in range(1, arm + 1):
            tip = i == arm
            cv.set(cx + sx * i, cy + sy * 1, color("gold", 3 if not tip else 1))
            cv.set(cx + sx * 1, cy + sy * i, color("gold", 3 if not tip else 1))
            cv.set(cx + sx * i, cy + sy * 2, color("gold", 2 if not tip else 1))
            cv.set(cx + sx * 2, cy + sy * i, color("gold", 2 if not tip else 1))
            cv.set(cx + sx * i, cy + sy * 3, color("gold", 0))
            cv.set(cx + sx * 3, cy + sy * i, color("gold", 0))
        for px, py in ((4, 4), (4, 5), (5, 4), (5, 5)):        # rivet
            cv.set(cx + sx * px, cy + sy * py, color("gold", 2))
        cv.set(cx + sx * 4, cy + sy * 4, color("gold", 3))
        cv.set(cx + sx * 6, cy + sy * 6, color("gold", 0))
        cv.px[cy][cx] = None                                   # softer silhouette
    return cv


def clue_badge() -> Canvas:
    cv = Canvas(BADGE, BADGE)
    last = BADGE - 1
    for y in range(BADGE):
        for x in range(BADGE):
            if x in (0, last) and y in (0, last):
                continue
            if x in (0, last) or y in (0, last):
                c = color("outline")
            elif y == 1:
                c = color("wood", 3)              # top bevel
            elif y == last - 1 or x == last - 1:
                c = color("wood", 0)
            elif x == 1:
                c = color("wood", 2)
            else:
                c = color("wood", 1 if (x + 3 * y) % 11 else 2)
            cv.set(x, y, c)
    for x, y in ((2, 2), (last - 2, 2)):          # nails
        cv.set(x, y, color("gold", 3))
    return cv


def main():
    f = frame()
    b = clue_badge()
    save_sheet([f], os.path.join(BOARD_DIR, "BoardFrame.png"))
    save_sheet([b], os.path.join(BOARD_DIR, "ClueBadge.png"))
    preview([("BoardFrame", [f])], os.path.join(PREVIEW_DIR, "BoardFrame_preview.png"), scale=6)
    preview([("ClueBadge", [b])], os.path.join(PREVIEW_DIR, "ClueBadge_preview.png"), scale=8)
    print("BoardFrame.png e ClueBadge.png ok")


if __name__ == "__main__":
    main()
