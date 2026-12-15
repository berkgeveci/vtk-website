"""Draw the active cells of two Tack datasets on the same 2D domain."""
import matplotlib.pyplot as plt
import numpy as np
import tack
import tack.dataset as td
from matplotlib.collections import PatchCollection
from matplotlib.patches import Rectangle

tack.set_default_device("cpu")
colors = ["#e0efe9", "#94cbb8", "#438e88", "#225779"]


def patch(offset, n, spacing):
    origin = tuple(i * spacing for i in offset)
    image = td.uniform_grid((n + 1, n + 1), origin=origin, spacing=(spacing,) * 2)
    topology = td.StructuredTopology((n + 1, n + 1), offset=offset)
    return td.DataSet(topology, image.geometry.values)


def block_cells():
    # Three nested square patches. Tack marks coarse cells covered by a finer box.
    boxes = [[patch((0, 0), 4, 0.25)], [patch((2, 2), 4, 0.125)],
             [patch((6, 6), 4, 0.0625)]]
    for level, box in td.AMRDataSet(boxes, ratios=[2, 2]):
        centers = td.cell_centers(box).values.numpy()
        active = (box.ghosts.cells.numpy() & td.Ghosts.REFINEDCELL) == 0
        side = 0.25 / 2**level
        for x, y, _ in centers[active]:
            yield (x - side / 2, y - side / 2), (side, side), level


def tree_cells():
    # In each root cell, refine the leaves crossed by a circular interface.
    nodes = []

    def visit(root, level, key, x, y, side):
        nodes.append((root, level, key))
        distance = np.hypot(x + side / 2 - 0.5, y + side / 2 - 0.5)
        if level < 3 and abs(distance - 0.28) <= side / np.sqrt(2):
            half = side / 2
            for child in range(4):
                visit(root, level + 1, key * 4 + child,
                      x + (child % 2) * half, y + (child // 2) * half, half)

    for root in range(16):
        visit(root, 0, 0, (root % 4) / 4, (root // 4) / 4, 0.25)
    roots = td.uniform_grid((5, 5), spacing=(0.25, 0.25))
    tree = td.OctreeDataSet(roots, *zip(*nodes))
    corners, sizes = tree.geometry()
    lower = corners.numpy()
    sides = sizes.numpy()
    levels = tree.level.numpy()
    for i in np.flatnonzero(tree.is_leaf):
        yield lower[i, :2], sides[i, :2], int(levels[i])


fig, axes = plt.subplots(1, 2, figsize=(8, 4), layout="constrained")
for ax, title, cells in zip(axes, ["Refined boxes", "Quadtree leaves"], [block_cells(), tree_cells()]):
    rectangles, facecolors = [], []
    for corner, (width, height), level in cells:
        rectangles.append(Rectangle(corner, width, height))
        facecolors.append(colors[level])
    ax.add_collection(PatchCollection(rectangles, facecolors=facecolors, edgecolors="#254c55", linewidths=0.55))
    ax.set(xlim=(-0.02, 1.02), ylim=(-0.02, 1.02), aspect="equal", title=title)
    ax.set_axis_off()
fig.savefig("adaptive-grids.png", dpi=150)
