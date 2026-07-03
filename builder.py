from PIL import Image
from colors import COLOR_RGB, WHITE, BLACK

CODES = {
    "lr": ("light", "red"), "r": ("normal", "red"), "dr": ("dark", "red"),
    "ly": ("light", "yellow"), "y": ("normal", "yellow"), "dy": ("dark", "yellow"),
    "lg": ("light", "green"), "g": ("normal", "green"), "dg": ("dark", "green"),
    "lc": ("light", "cyan"), "c": ("normal", "cyan"), "dc": ("dark", "cyan"),
    "lb": ("light", "blue"), "b": ("normal", "blue"), "db": ("dark", "blue"),
    "lm": ("light", "magenta"), "m": ("normal", "magenta"), "dm": ("dark", "magenta"),
    "w": "white", "k": "black",
}

def build_image(grid, codel_size=20, path="program.png"):
    rows = len(grid)
    cols = max(len(r) for r in grid)
    img = Image.new("RGB", (cols * codel_size, rows * codel_size), WHITE)
    px = img.load()
    for y, row in enumerate(grid):
        for x in range(cols):
            code = row[x] if x < len(row) else "w"
            key = CODES.get(code, code)
            if key == "white":
                rgb = WHITE
            elif key == "black":
                rgb = BLACK
            else:
                rgb = COLOR_RGB[key]
            for dy in range(codel_size):
                for dx in range(codel_size):
                    px[x * codel_size + dx, y * codel_size + dy] = rgb
    img.save(path)
    return path
