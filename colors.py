HUES = ["red", "yellow", "green", "cyan", "blue", "magenta"]
LIGHTNESS = ["light", "normal", "dark"]

COLOR_RGB = {
    ("light", "red"): (255, 192, 192),
    ("normal", "red"): (255, 0, 0),
    ("dark", "red"): (192, 0, 0),
    ("light", "yellow"): (255, 255, 192),
    ("normal", "yellow"): (255, 255, 0),
    ("dark", "yellow"): (192, 192, 0),
    ("light", "green"): (192, 255, 192),
    ("normal", "green"): (0, 255, 0),
    ("dark", "green"): (0, 192, 0),
    ("light", "cyan"): (192, 255, 255),
    ("normal", "cyan"): (0, 255, 255),
    ("dark", "cyan"): (0, 192, 192),
    ("light", "blue"): (192, 192, 255),
    ("normal", "blue"): (0, 0, 255),
    ("dark", "blue"): (0, 0, 192),
    ("light", "magenta"): (255, 192, 255),
    ("normal", "magenta"): (255, 0, 255),
    ("dark", "magenta"): (192, 0, 192),
}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

RGB_TO_COLOR = {v: k for k, v in COLOR_RGB.items()}
RGB_TO_COLOR[WHITE] = "white"
RGB_TO_COLOR[BLACK] = "black"

OPS = [
    [None,        "push",     "pop"],
    ["add",       "subtract", "multiply"],
    ["divide",    "mod",      "not"],
    ["greater",   "pointer",  "switch"],
    ["duplicate", "roll",     "in_num"],
    ["in_char",   "out_num",  "out_char"],
]

def classify(rgb):
    if rgb == WHITE:
        return "white"
    if rgb == BLACK:
        return "black"
    if rgb in RGB_TO_COLOR:
        return RGB_TO_COLOR[rgb]
    best_key, best_dist = None, None
    for key, val in COLOR_RGB.items():
        d = sum((a - b) ** 2 for a, b in zip(val, rgb))
        if best_dist is None or d < best_dist:
            best_dist, best_key = d, key
    return best_key

def transition(c1, c2):
    l1, h1 = c1
    l2, h2 = c2
    hue_steps = (HUES.index(h2) - HUES.index(h1)) % 6
    light_steps = (LIGHTNESS.index(l2) - LIGHTNESS.index(l1)) % 3
    return OPS[hue_steps][light_steps]
