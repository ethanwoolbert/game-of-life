# Conway's Game of Life

    pip install -r requirements.txt
    python main.py

The plane has no edges.

- Draw: click or drag with the left button
- Move: right-drag or scroll
- Zoom: Cmd/Ctrl + scroll, or `=` and `-`
- Paste a pattern: pick one from the second row and click; `Q` rotates, Esc finishes
- Space plays or pauses, Right steps, R fills the middle of the view randomly,
  C clears, F zooms to fit all live cells, Up and Down change the speed

- `life.py`: simulation engine (pure Python)
- `patterns.py`: the pasteable patterns
- `main.py`: pygame UI
- `test_life.py`, `test_patterns.py`: tests (`python -m unittest`)
