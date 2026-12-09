"""Render the iron protein volume using color and opacity transfer functions."""
from pathlib import Path

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkIOLegacy import vtkStructuredPointsReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView

data_dir = Path(__file__).resolve().parents[1] / "data"
reader = vtkStructuredPointsReader(file_name=str(data_dir / "ironProt.vtk"))

# region volume
opacity = vtkPiecewiseFunction()
opacity.AddPoint(20, 0.0)
opacity.AddPoint(255, 0.2)

color = vtkColorTransferFunction()
color.AddRGBPoint(0,   0, 0, 0)
color.AddRGBPoint(64,  1, 0, 0)
color.AddRGBPoint(128, 0, 0, 1)
color.AddRGBPoint(192, 0, 1, 0)
color.AddRGBPoint(255, 0, 0.2, 0)

view = vtkScivisView(window_title="Iron protein", size=(800, 800),
                     background=(0.2, 0.2, 0.2), gradient_background=False)
volume = view.show(reader, "volume", color_transfer_function=color, scalar_opacity=opacity)
view.Start()
# endregion volume
