#!/usr/bin/env python3
"""Gaussian splatting of multivariate financial data.

Reads financial.txt containing 3188 loan records, selects three
variables (monthly payment, interest rate, loan amount) as spatial
axes and TIME_LATE as the scalar, then uses vtkGaussianSplatter
to visualize both the full population and delinquent loans.
"""

import os

from vtkmodules.vtkCommonCore import vtkFloatArray, vtkPoints
from vtkmodules.vtkCommonDataModel import vtkUnstructuredGrid
from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkImagingHybrid import vtkGaussianSplatter
from vtkmodules.vtkRenderingCore import (
    vtkProperty,
    vtkActor, vtkPolyDataMapper, vtkRenderer,
    vtkRenderWindow, vtkRenderWindowInteractor,
)
from vtkmodules.vtkRenderingAnnotation import vtkAxesActor
import vtkmodules.vtkInteractionStyle  # noqa: F401
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def read_financial_data(filename, x_name, y_name, z_name, s_name):
    """Read financial data file and return an unstructured grid.

    Selects four named columns: three for spatial coordinates and
    one for the splat weight. All four columns are normalized to [0, 1].
    """
    with open(filename) as f:
        lines = f.read().split("\n")

    # First line: NUMBER_POINTS <n>
    npts = int(lines[0].split()[1])

    # Parse all columns
    columns = {}
    current_tag = None
    current_data = []
    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        tokens = line.split()
        # Check if this is a tag line (single non-numeric token)
        try:
            float(tokens[0])
            is_data = True
        except ValueError:
            is_data = False

        if not is_data:
            if current_tag is not None:
                columns[current_tag] = current_data
            current_tag = tokens[0]
            current_data = []
        else:
            current_data.extend(float(t) for t in tokens)

    if current_tag is not None:
        columns[current_tag] = current_data

    # Normalize the selected columns.
    def normalize(data):
        lo = min(data)
        hi = max(data)
        rng = hi - lo if hi != lo else 1.0
        return [(v - lo) / rng for v in data]

    xv = normalize(columns[x_name])
    yv = normalize(columns[y_name])
    zv = normalize(columns[z_name])
    weights = normalize(columns[s_name])

    # Build unstructured grid
    points = vtkPoints()
    scalars = vtkFloatArray(name=s_name)
    for i in range(npts):
        points.InsertPoint(i, xv[i], yv[i], zv[i])
        scalars.InsertValue(i, weights[i])

    dataset = vtkUnstructuredGrid(points=points)
    dataset.point_data[s_name] = scalars
    return dataset


dataset = read_financial_data(
    os.path.join(data_dir, "financial.txt"),
    "MONTHLY_PAYMENT", "INTEREST_RATE", "LOAN_AMOUNT", "TIME_LATE",
)

# Pipeline for original population (all loans)
pop_splatter = vtkGaussianSplatter(
    sample_dimensions=(50, 50, 50), radius=0.05, scalar_warping=False,
)
dataset >> pop_splatter

pop_surface = vtkContourFilter(contour_values=[0.01], input_arrays={"scalars": "SplatterValues"})
pop_splatter >> pop_surface

pop_mapper = vtkPolyDataMapper(scalar_visibility=False)
pop_surface >> pop_mapper

pop_actor = vtkActor(
    mapper=pop_mapper, property=vtkProperty(opacity=0.3, color=(0.9, 0.9, 0.9)),
)

# Pipeline for delinquent population (scaled by TIME_LATE)
late_splatter = vtkGaussianSplatter(
    input_arrays={0: ("TIME_LATE", "points")}, sample_dimensions=(50, 50, 50), radius=0.05,
    scale_factor=0.005,
)
dataset >> late_splatter

# The normalized weights are scaled by 0.005. Contour within that range.
late_surface = vtkContourFilter(contour_values=[0.001], input_arrays={"scalars": "SplatterValues"})
late_splatter >> late_surface

late_mapper = vtkPolyDataMapper(scalar_visibility=False)
late_surface >> late_mapper

late_actor = vtkActor(mapper=late_mapper, property=vtkProperty(color=(1.0, 0.0, 0.0)))

# Axes
axes = vtkAxesActor(total_length=(0.15, 0.15, 0.15))

# Rendering
renderer = vtkRenderer(background=(1, 1, 1))
render_window = vtkRenderWindow(size=(800, 800))
render_window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=render_window)

renderer.AddActor(late_actor)
renderer.AddActor(axes)
renderer.AddActor(pop_actor)

renderer.ResetCamera()
render_window.Render()
interactor.Start()
