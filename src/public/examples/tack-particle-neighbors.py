"""Find neighbors across a periodic boundary in a synthetic sheet of particles."""
import matplotlib.pyplot as plt
import numpy as np
import tack
import tack.dataset as td
from matplotlib.patches import Circle

tack.set_default_device("cpu")
rng = np.random.default_rng(19)
xy = rng.uniform(0, 1, size=(600, 2))
positions = np.column_stack((xy, np.zeros(len(xy))))
particles = td.point_cloud(positions)
locator = td.PointLocator(particles, periodic=1.0)
query = np.array([[0.04, 0.52, 0.0]])
radius = 0.16
offsets, indices = locator.neighbors(radius, points=query)
start, end = offsets.numpy()
neighbors = indices.numpy()[start:end]

fig, ax = plt.subplots(figsize=(5.4, 4.8), layout="constrained")
ax.scatter(*xy.T, s=9, color="#b8cbd0")
# The same search disk appears on both sides of the periodic boundary.
for x in (query[0, 0], query[0, 0] + 1):
    ax.add_patch(Circle((x, query[0, 1]), radius, facecolor="#d9f5ee",
                        edgecolor="#21746b", linewidth=1.2, zorder=0))
ax.scatter(*xy[neighbors].T, s=18, color="#076d68", label="Within radius")
ax.scatter(*query[0, :2], marker="*", s=155, color="#b64b20", label="Query point")
ax.set(xlim=(0, 1), ylim=(0, 1), aspect="equal")
ax.set_xticks([0, 0.5, 1])
ax.set_yticks([0, 0.5, 1])
ax.legend(loc="upper right", framealpha=0.95)
fig.savefig("periodic-neighbors.png", dpi=150)
