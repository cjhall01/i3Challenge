# i3Challenge (Pygame)

## Run (Windows)
1. `python -m venv .venv && .venv\Scripts\activate`
2. `pip install pygame`
3. `python main.py`

## Build .exe (PyInstaller)
1. `pip install pyinstaller`
2. From the `i3Challenge` folder, run:

```
pyinstaller --noconsole --onefile ^
  --add-data "questions;questions" ^
  --add-data "styles;styles" ^
  main.py
```

The executable will be in `dist/main.exe`. Rename to `i3Challenge.exe` if you like.

Notes:
- Uses relative resource paths that work under PyInstaller.
- Ensures `pygame.init()` before any font usage.
- Buttons use `pygame.Rect` + `collidepoint` for reliable touch/click handling.
- Question loader guarantees at least 5 questions (adds fallbacks if needed).
