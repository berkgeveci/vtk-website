"""Color a sphere by Euclidean distance to a reference point (Figure 5-18)."""
import sys
import numpy as np

from vtkmodules.util.vtkAlgorithm import VTKPythonAlgorithmBase
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkViewsScivis import vtkScivisView


# region filter
class DistanceToPointFilter(VTKPythonAlgorithmBase):
    def __init__(self, reference_point=(0.0, 0.0, 0.0)):
        super().__init__(nInputPorts=1, inputType="vtkPolyData",
                         nOutputPorts=1, outputType="vtkPolyData")
        self._reference_point = tuple(reference_point)

    @property
    def reference_point(self):
        return self._reference_point

    @reference_point.setter
    def reference_point(self, value):
        value = tuple(value)
        if self._reference_point != value:
            self._reference_point = value
            self.Modified()

    def RequestData(self, request, in_info, out_info):
        mesh = vtkPolyData.GetData(in_info[0])
        output = vtkPolyData.GetData(out_info)
        output.ShallowCopy(mesh)
        xyz = np.asarray(mesh.points.data) if mesh.points is not None else np.empty((0, 3))
        output.point_data["Distance"] = np.linalg.norm(xyz - self.reference_point, axis=1)
        return 1
# endregion filter


# region scene
sphere = vtkSphereSource(theta_resolution=30, phi_resolution=30)
distance = DistanceToPointFilter(reference_point=(1, 0, 0))
view = vtkScivisView(window_title="Distance to a point", size=(400, 400))
view.show(sphere >> distance, color_array_name="Distance")
# endregion scene
if "--non-interactive" in sys.argv:
    view.Render()
else:
    view.Start()
