"""Custom VTK source implemented in Python using VTKPythonAlgorithmBase."""
import sys

import numpy as np
from vtkmodules.util.vtkAlgorithm import VTKPythonAlgorithmBase
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData
from vtkmodules.vtkViewsScivis import vtkScivisView


class SpiralSource(VTKPythonAlgorithmBase):
    """Generate a polyline with a normalized parameter at each point."""

    def __init__(self, number_of_points=200, number_of_turns=5):
        super().__init__(nInputPorts=0, nOutputPorts=1, outputType="vtkPolyData")
        self.number_of_points = number_of_points
        self.number_of_turns = number_of_turns

    @property
    def number_of_points(self):
        return self._number_of_points

    @number_of_points.setter
    def number_of_points(self, count):
        if count < 2:
            raise ValueError("A spiral needs at least two points")
        self._number_of_points = count
        self.Modified()

    @property
    def number_of_turns(self):
        return self._number_of_turns

    @number_of_turns.setter
    def number_of_turns(self, turns):
        self._number_of_turns = turns
        self.Modified()

    def RequestData(self, request, in_info, out_info):
        output = vtkPolyData.GetData(out_info)
        count = self.number_of_points
        t = np.linspace(0, 1, count)
        angle = 2 * np.pi * self.number_of_turns * t
        radius = 0.5 * t
        xyz = np.column_stack((radius * np.cos(angle), radius * np.sin(angle), t))
        output.points = xyz.astype(np.float32)
        output.lines = vtkCellArray(offsets=[0, count], connectivity=np.arange(count))
        output.point_data["ArcLength"] = t.astype(np.float32)
        return 1


# Use the custom source in a pipeline.
source = SpiralSource(number_of_points=500, number_of_turns=8)

view = vtkScivisView(window_title="Spiral", size=(400, 400), background=(0.2, 0.3, 0.4),
                     gradient_background=False)
view.show(source, color_array_name="ArcLength", line_width=3)
if "--non-interactive" in sys.argv:
    view.Render()
else:
    view.Start()
