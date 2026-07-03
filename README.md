# colorlang

this readme is ai but i actually made the code.

There are 6 hues × 3 brightness levels, plus white (does nothing) and black (blocks further steps).

hues: red -> yellow -> green -> cyan -> blue -> magenta -> (back to red)
lightness: light -> normal -> dark -> (back to light)

Every instruction is fired by moving from one coloured block into the
next one. How far the hue shifted (0-5 steps) and how far the lightness
shifted (0-2 steps) between the two blocks looks up the instruction:

| hue↓ / light→ | 0 | 1 | 2 |
|---|---|---|---|
| 0 | — | push | pop |
| 1 | add | subtract | multiply |
| 2 | divide | mod | not |
| 3 | greater | pointer | switch |
| 4 | duplicate | roll | in(number) |
| 5 | in(char) | out(number) | out(char) |

`push` pushes the size (number of codels) of the block you're
leaving onto the stack. `pointer` rotates the direction pointer by the popped value,
`switch` flips the codel-chooser side if the popped value is odd, `roll`
does a circular rotation of the top `depth` values by `rolls` steps.

- The pointer has a direction (DP): right / down / left / up.
- It also has a codel chooser (CC): left / right, used to pick which
  edge of a block to exit from when the block's edge is more than one
  pixel wide.
- Each step: find the block's edge furthest along DP, then the pixel on
  that edge furthest along the CC side, then try to step one pixel
  further in the DP direction.
- If that lands on black or off the image: the move failed. Toggle CC; if
  that still fails, rotate DP 90° clockwise; keep trying (up to 8
  combinations). If all 8 fail, the pointer is stuck at that pixel this
  step.
- Landing on white just slides the pointer through (no instruction);
  landing on another colour fires the instruction for that transition.

Because the direction the pointer came from is always a valid colour
(never black), a program can always eventually retreat back the way it
came. DP/CC cycle through all 8 combinations, and the previous one is one of them. 
So a linear program with nothing after its last instruction will get walked backwards and replay itself forever.

Entering a colour block via a white "slide" never fires an instruction
(only colour→colour transitions do). So if you route the final block
into a white codel with black walling off every other direction, the
pointer settles into a silent block ↔ white bounce forever, never
touching the rest of the program again, and never producing more output.

Without a trap like this, a program's output might repeat forever. 
Cap `max_steps` accordingly (the CLI defaults to 20000 for this reason).

The easiest way to write a program is `builder.build_image`, which takes a grid of short
codes (`r`=normal red, `lr`=light red, `dr`=dark red, similarly `y/g/c/b/m`
for yellow/green/cyan/blue/magenta, `w`=white, `k`=black) and renders it
as a PNG, each grid cell becoming a `codel_size × codel_size` block of
pixels.

See demo.py.

You can also point the interpreter at any PNG you've painted yourself, 
as long as its colours are close to the 18 standard ones and you tell it the pixel size of one codel:

```bash
python interpreter.py my_program.png 20
```

`codel_size=1` (the default) treats every single pixel as its own codel,
convenient for programmatically generated images like the ones
`builder.py` makes.

`in(number)`/`in(char)` don't block on the terminal by default. Pass values in up front:

```python
machine = PietMachine(path, codel_size=20, inputs=[5, "A"])
```

or pass `interactive=True` to fall back to real input() prompts once
the queue is empty.
