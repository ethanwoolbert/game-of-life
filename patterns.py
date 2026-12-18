"""Well-known patterns, drawn as text: O is a live cell."""

PICTURES = {
    "Glider": """
        .O.
        ..O
        OOO
    """,
    "LWSS": """
        .O..O
        O....
        O...O
        OOOO.
    """,
    "Blinker": """
        OOO
    """,
    "Toad": """
        .OOO
        OOO.
    """,
    "Beacon": """
        OO..
        OO..
        ..OO
        ..OO
    """,
    "Pulsar": """
        ..OOO...OOO..
        .............
        O....O.O....O
        O....O.O....O
        O....O.O....O
        ..OOO...OOO..
        .............
        ..OOO...OOO..
        O....O.O....O
        O....O.O....O
        O....O.O....O
        .............
        ..OOO...OOO..
    """,
    "Pentadecathlon": """
        ..O....O..
        OO.OOOO.OO
        ..O....O..
    """,
    "Glider gun": """
        ........................O...........
        ......................O.O...........
        ............OO......OO............OO
        ...........O...O....OO............OO
        OO........O.....O...OO..............
        OO........O...O.OO....O.O...........
        ..........O.....O.......O...........
        ...........O...O....................
        ............OO......................
    """,
    "R-pentomino": """
        .OO
        OO.
        .O.
    """,
    "Acorn": """
        .O.....
        ...O...
        OO..OOO
    """,
}


def parse(picture):
    rows = [line.strip() for line in picture.strip().splitlines()]
    return frozenset((x, y) for y, row in enumerate(rows)
                     for x, char in enumerate(row) if char == "O")


PATTERNS = {name: parse(picture) for name, picture in PICTURES.items()}


def rotate(cells):
    """Turn a pattern 90 degrees clockwise, keeping its corner at (0, 0)."""
    height = max(y for _, y in cells)
    return frozenset((height - y, x) for x, y in cells)
