"""
Generate geometric black-and-white coloring pages using matplotlib.

Each function below creates one style of pattern:
  - grid of circles
  - triangle mesh
  - hexagon tiling
  - warped lines

You can add more pattern functions over time.
All images are saved into the ./pages folder as PNGs.
"""

import os
import math
import numpy as np
import matplotlib.pyplot as plt


# Where to save images
PAGES_DIR = "pages"


def ensure_pages_dir():
    """Make sure the output folder exists."""
    os.makedirs(PAGES_DIR, exist_ok=True)


def create_figure(width_px=2048, height_px=2732, dpi=300):
    """
    Create a matplotlib figure sized for high-res tablet coloring.

    width_px, height_px: target pixel dimensions
    dpi: dots per inch (resolution)
    """
    fig_width_in = width_px / dpi
    fig_height_in = height_px / dpi
    fig, ax = plt.subplots(figsize=(fig_width_in, fig_height_in), dpi=dpi)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


# -------------------------
#  PATTERN 1: CIRCLE GRID
# -------------------------
def page_circle_grid(filename: str):
    """
    Draw a grid of circles with varying sizes.
    Looks like bubbles / orbs pattern.
    """
    fig, ax = create_figure()

    cols = 12
    rows = 18
    spacing_x = 1
    spacing_y = 1

    for i in range(cols):
        for j in range(rows):
            x = i * spacing_x
            y = j * spacing_y

            # Vary radius to add interest
            r = 0.4 + 0.15 * math.sin(i * 0.7) * math.cos(j * 0.5)

            circle = plt.Circle(
                (x, y),
                r,
                edgecolor="black",
                facecolor="none",
                linewidth=1.0,
            )
            ax.add_patch(circle)

    ax.autoscale_view()
    fig.tight_layout(pad=0)
    fig.savefig(os.path.join(PAGES_DIR, filename), dpi=300, bbox_inches="tight", pad_inches=0)
    plt.close(fig)


# -------------------------
#  PATTERN 2: TRIANGLE MESH
# -------------------------
def page_triangle_mesh(filename: str):
    """
    Randomized triangle mesh pattern using lines.
    Great for angular coloring.
    """
    fig, ax = create_figure()

    cols = 16
    rows = 24
    spacing = 1

    # Generate grid points
    xs = np.arange(cols) * spacing
    ys = np.arange(rows) * spacing

    for i in range(cols - 1):
        for j in range(rows - 1):
            x0, y0 = xs[i], ys[j]
            x1, y1 = xs[i + 1], ys[j]
            x2, y2 = xs[i], ys[j + 1]
            x3, y3 = xs[i + 1], ys[j + 1]

            # Randomly choose one of two diagonal splits
            if (i + j) % 2 == 0:
                tri1 = [(x0, y0), (x1, y1), (x3, y3)]
                tri2 = [(x0, y0), (x2, y2), (x3, y3)]
            else:
                tri1 = [(x0, y0), (x1, y1), (x2, y2)]
                tri2 = [(x1, y1), (x2, y2), (x3, y3)]

            for tri in (tri1, tri2):
                xs_tri, ys_tri = zip(*tri)
                # Close the triangle by returning to first point
                xs_tri = list(xs_tri) + [xs_tri[0]]
                ys_tri = list(ys_tri) + [ys_tri[0]]
                ax.plot(xs_tri, ys_tri, color="black", linewidth=0.7)

    ax.autoscale_view()
    fig.tight_layout(pad=0)
    fig.savefig(os.path.join(PAGES_DIR, filename), dpi=300, bbox_inches="tight", pad_inches=0)
    plt.close(fig)


# -------------------------
#  PATTERN 3: HEXAGON TILING
# -------------------------
def page_hex_tiling(filename: str):
    """
    Regular hexagon tiling pattern.
    Classic for geometric coloring.
    """
    fig, ax = create_figure()

    r = 0.5  # hexagon radius
    dx = 3 / 2 * r
    dy = math.sqrt(3) * r

    cols = 20
    rows = 30

    for i in range(cols):
        for j in range(rows):
            x = i * dx
            y = j * dy + (i % 2) * dy / 2

            # Compute hexagon vertices
            verts = [
                (x + r * math.cos(theta), y + r * math.sin(theta))
                for theta in np.linspace(0, 2 * math.pi, 7)
            ]
            xs_hex, ys_hex = zip(*verts)
            ax.plot(xs_hex, ys_hex, color="black", linewidth=0.7)

    ax.autoscale_view()
    fig.tight_layout(pad=0)
    fig.savefig(os.path.join(PAGES_DIR, filename), dpi=300, bbox_inches="tight", pad_inches=0)
    plt.close(fig)


# -------------------------
#  PATTERN 4: WARPED LINES
# -------------------------
def page_warped_lines(filename: str):
    """
    Warped horizontal lines to give an optical-illusion feel.
    """
    fig, ax = create_figure()

    cols = 80
    rows = 40

    xs = np.linspace(0, 10, cols)

    for j in range(rows):
        # Base y
        y0 = j * 0.3

        # Warp the line using sine
        ys = y0 + 0.5 * np.sin(xs * 1.5 + j * 0.3)

        ax.plot(xs, ys, color="black", linewidth=0.7)

    ax.autoscale_view()
    fig.tight_layout(pad=0)
    fig.savefig(os.path.join(PAGES_DIR, filename), dpi=300, bbox_inches="tight", pad_inches=0)
    plt.close(fig)


# -------------------------
#  RUN GENERATOR
# -------------------------
def main():
    ensure_pages_dir()

    # Call each pattern generator with different filenames.
    # You can expand this loop or add variations (e.g. using indices).
    page_circle_grid("matplot_page_circle_grid.png")
    page_triangle_mesh("matplot_page_triangle_mesh.png")
    page_hex_tiling("matplot_page_hex_tiling.png")
    page_warped_lines("matplot_page_warped_lines.png")

    print("Generated matplotlib pages in ./pages")


if __name__ == "__main__":
    main()
