from builder import build_image
from interpreter import PietMachine

grid = [
    ["lr", "lr", "lr", "r", "r", "r", "r", "dr", "dy", "lr", "k"],
    ["k", "k", "k", "k", "k", "k", "k", "k", "k", "w", "k"],
]

CODEL_SIZE = 20
image_path = build_image(grid, codel_size=CODEL_SIZE, path="demo_program.png")

machine = PietMachine(image_path, codel_size=CODEL_SIZE)
output = machine.run(max_steps=200000)
print("Program image:", image_path)
print("Program output:", repr(output))