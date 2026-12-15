"""Extract and measure one surface for each material in a labeled image."""

import numpy as np
from vtkmodules import express as vx
from vtkmodules.vtkCommonDataModel import vtkImageData

# NumPy indexes the image in (z, y, x) order.
labels = np.zeros((6, 8, 12), dtype=np.uint8)
labels[1:4, 2:5, 1:4] = 1
labels[1:4, 2:5, 7:10] = 2
image = vtkImageData(
    dimensions=labels.shape[::-1], spacing=(1, 1, 1),
    point_data={"Label": labels.ravel()},
)

view = vx.view(
    window_title="Material boundaries", size=(800, 520),
    camera=dict(pose=dict(position=(11, -16, 12), focal_point=(5, 3, 2), view_up=(0, 0, 1))),
)
for label, color in [(1, "turquoise"), (2, "tomato")]:
    shell = image.discrete_flying_edges(
        contour_values=[label], input_arrays={"scalars": "Label"}, compute_scalars=False,
    )
    xmin, xmax = shell.bounds[:2]
    print(f"Label {label}: x from {xmin:g} to {xmax:g}")
    view.show(shell, color=color, representation="surfacewithedges")

view.ResetCamera()
view.Start()
