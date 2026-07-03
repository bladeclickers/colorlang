import sys
from PIL import Image
from colors import classify, transition

DP_VECS = [(1, 0), (0, 1), (-1, 0), (0, -1)]

def _cc_vec(dp_index, cc):
    dx, dy = DP_VECS[dp_index]
    return (dy, -dx) if cc == 0 else (-dy, dx)


class PietMachine:
    def __init__(self, image_path, codel_size=1, inputs=None, interactive=False):
        self._input_queue = list(inputs) if inputs else []
        self._interactive = interactive
        img = Image.open(image_path).convert("RGB")
        w, h = img.size
        px = img.load()
        self.codel_size = codel_size
        self.cw = w // codel_size
        self.ch = h // codel_size

        self.grid = {}
        for cy in range(self.ch):
            for cx in range(self.cw):
                rgb = px[cx * codel_size, cy * codel_size]
                self.grid[(cx, cy)] = classify(rgb)

        self._block_cache = {}
        self.stack = []
        self.dp = 0
        self.cc = 0
        self.pos = self._start_pos()
        self.output = []
        self.halted = False
        self.steps_taken = 0

    def _start_pos(self):
        for cy in range(self.ch):
            for cx in range(self.cw):
                c = self.grid[(cx, cy)]
                if c not in ("white", "black"):
                    return (cx, cy)
        return (0, 0)

    def _in_bounds(self, pos):
        x, y = pos
        return 0 <= x < self.cw and 0 <= y < self.ch

    def _get_block(self, pos):
        if pos in self._block_cache:
            return self._block_cache[pos]
        color = self.grid.get(pos)
        block, stack, seen = [], [pos], {pos}
        while stack:
            p = stack.pop()
            block.append(p)
            x, y = p
            for dx, dy in DP_VECS:
                np_ = (x + dx, y + dy)
                if np_ in seen or not self._in_bounds(np_):
                    continue
                if self.grid.get(np_) == color:
                    seen.add(np_)
                    stack.append(np_)
        for p in block:
            self._block_cache[p] = block
        return block

    def _furthest_edge(self, block, dp_index):
        dx, dy = DP_VECS[dp_index]
        key = (lambda p: p[0] * dx) if dx else (lambda p: p[1] * dy)
        m = max(key(p) for p in block)
        return [p for p in block if key(p) == m]

    def _furthest_cc(self, edge, dp_index, cc):
        cdx, cdy = _cc_vec(dp_index, cc)
        key = (lambda p: p[0] * cdx) if cdx else (lambda p: p[1] * cdy)
        m = max(key(p) for p in edge)
        return [p for p in edge if key(p) == m][0]

    def run(self, max_steps=200000):
        while not self.halted and self.steps_taken < max_steps:
            self.step()
            self.steps_taken += 1
        return "".join(self.output)

    def step(self):
        color = self.grid.get(self.pos)
        if color in ("black", None):
            self.halted = True
            return
        if color == "white":
            self._slide_white()
            return

        block = self._get_block(self.pos)
        attempts = 0
        while attempts < 8:
            edge = self._furthest_edge(block, self.dp)
            exit_px = self._furthest_cc(edge, self.dp, self.cc)
            dx, dy = DP_VECS[self.dp]
            next_pos = (exit_px[0] + dx, exit_px[1] + dy)
            ncolor = self.grid.get(next_pos) if self._in_bounds(next_pos) else "black"

            if ncolor in ("black", None):
                attempts += 1
                if attempts % 2 == 1:
                    self.cc = 1 - self.cc
                else:
                    self.dp = (self.dp + 1) % 4
                continue

            if ncolor == "white":
                self.pos = next_pos
                return

            op = transition(color, ncolor)
            self._execute(op, len(block))
            self.pos = next_pos
            return
        self.halted = True

    def _slide_white(self):
        attempts, pos = 0, self.pos
        while attempts < 8:
            dx, dy = DP_VECS[self.dp]
            next_pos = (pos[0] + dx, pos[1] + dy)
            ncolor = self.grid.get(next_pos) if self._in_bounds(next_pos) else "black"
            if ncolor in ("black", None):
                attempts += 1
                if attempts % 2 == 1:
                    self.cc = 1 - self.cc
                else:
                    self.dp = (self.dp + 1) % 4
                continue
            if ncolor == "white":
                pos = next_pos
                continue
            self.pos = next_pos
            return
        self.halted = True

    def _next_input(self, as_char):
        if self._input_queue:
            v = self._input_queue.pop(0)
            return ord(v[0]) if (as_char and isinstance(v, str)) else v
        if self._interactive:
            try:
                prompt = "in(char)> " if as_char else "in(number)> "
                v = input(prompt)
                return ord(v[0]) if (as_char and v) else (int(v) if v else 0)
            except Exception:
                return 0
        return 0

    def _execute(self, op, block_size):
        s = self.stack
        try:
            if op == "push":
                s.append(block_size)
            elif op == "pop":
                if s:
                    s.pop()
            elif op == "add":
                if len(s) >= 2:
                    b, a = s.pop(), s.pop(); s.append(a + b)
            elif op == "subtract":
                if len(s) >= 2:
                    b, a = s.pop(), s.pop(); s.append(a - b)
            elif op == "multiply":
                if len(s) >= 2:
                    b, a = s.pop(), s.pop(); s.append(a * b)
            elif op == "divide":
                if len(s) >= 2:
                    b, a = s.pop(), s.pop(); s.append(a // b if b else 0)
            elif op == "mod":
                if len(s) >= 2:
                    b, a = s.pop(), s.pop(); s.append(a % b if b else 0)
            elif op == "not":
                if s:
                    s.append(1 if s.pop() == 0 else 0)
            elif op == "greater":
                if len(s) >= 2:
                    b, a = s.pop(), s.pop(); s.append(1 if a > b else 0)
            elif op == "pointer":
                if s:
                    self.dp = (self.dp + s.pop()) % 4
            elif op == "switch":
                if s and s.pop() % 2 != 0:
                    self.cc = 1 - self.cc
            elif op == "duplicate":
                if s:
                    s.append(s[-1])
            elif op == "roll":
                if len(s) >= 2:
                    rolls, depth = s.pop(), s.pop()
                    if depth > 0 and depth <= len(s):
                        depth = int(depth)
                        rolls = int(rolls) % depth
                        top = s[-depth:]
                        s[-depth:] = top[-rolls:] + top[:-rolls]
            elif op == "in_num":
                s.append(self._next_input(as_char=False))
            elif op == "in_char":
                s.append(self._next_input(as_char=True))
            elif op == "out_num":
                if s:
                    self.output.append(str(s.pop()))
            elif op == "out_char":
                if s:
                    self.output.append(chr(s.pop() % 1114112))
        except Exception:
            pass

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python interpreter.py <image.png> [codel_size] [max_steps]")
        sys.exit(1)
    path = sys.argv[1]
    codel_size = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    max_steps = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
    machine = PietMachine(path, codel_size=codel_size)
    result = machine.run(max_steps=max_steps)
    print(result, end="")
    if not machine.halted and machine.steps_taken >= max_steps:
        print(f"\n[stopped after {max_steps} steps]", file=sys.stderr)
