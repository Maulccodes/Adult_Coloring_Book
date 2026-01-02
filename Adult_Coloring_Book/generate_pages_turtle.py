"""
Generate coloring pages using turtle graphics.

Warning:
- Turtle draws in a window and can be slower than matplotlib.
- This script is best run occasionally to batch-generate designs.
"""

import os
import turtle
from PIL import Image


PAGES_DIR = "pages"


def ensure_pages_dir():
    os.makedirs(PAGES_DIR, exist_ok=True)


def setup_turtle_canvas(width=800, height=800):
    """
    Set up a turtle Screen and return (screen, turtle_obj).
    """
    screen = turtle.Screen()
    screen.setup(width=width, height=height)
    screen.bgcolor("white")

    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)     # fastest
    t.color("black")
    t.pensize(1)
    turtle.tracer(0, 0)  # turn off animation for speed

    return screen, t


def save_turtle_drawing(screen, filename_base: str):
    """
    Save current turtle drawing as EPS, then convert to PNG.

    filename_base: without extension, e.g. 'turtle_spiral_01'
    """
    # PostScript export
    eps_path = os.path.join(PAGES_DIR, filename_base + ".eps")
    png_path = os.path.join(PAGES_DIR, filename_base + ".png")

    canvas = screen.getcanvas()
    canvas.postscript(file=eps_path, colormode="color")

    # Convert EPS -> PNG using Pillow
    img = Image.open(eps_path)
    img.load()
    # Convert to RGB and save as PNG
    img.convert("RGB").save(png_path, "PNG")

    # Clean up EPS if you don't want to keep it
    try:
        os.remove(eps_path)
    except OSError:
        pass

    print(f"Saved turtle design to {png_path}")


# -------------------------
#  TURTLE PATTERN 1: SPIRAL
# -------------------------
def turtle_spiral_page(filename_base: str):
    screen, t = setup_turtle_canvas()

    # Simple geometric spiral
    length = 5
    for i in range(200):
        t.forward(length)
        t.right(89)  # slightly off 90 degrees for spiral effect
        length += 2

    turtle.update()
    save_turtle_drawing(screen, filename_base)
    turtle.clearscreen()


# -------------------------
#  TURTLE PATTERN 2: RADIAL STAR / MANDALA
# -------------------------
def turtle_mandala_page(filename_base: str):
    screen, t = setup_turtle_canvas()

    # Move turtle to center
    t.penup()
    t.goto(0, 0)
    t.pendown()

    # Draw repeating radial pattern
    for i in range(60):
        t.circle(100, steps=6)  # hexagon-like circle
        t.right(360 / 60)
        t.circle(50, steps=3)   # small triangle accent

    turtle.update()
    save_turtle_drawing(screen, filename_base)
    turtle.clearscreen()


def main():
    ensure_pages_dir()

    # Generate two turtle-based designs
    turtle_spiral_page("turtle_spiral_01")
    turtle_mandala_page("turtle_mandala_01")

    print("Generated turtle pages in ./pages")

    # Close turtle fully
    turtle.bye()


if __name__ == "__main__":
    main()
