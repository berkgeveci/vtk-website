"""Cut a spherical opening in a head CT and sample the scan on its wall."""

import argparse
import numpy as np
from vtkmodules.vtkCommonDataModel import vtkSphere
from vtkmodules.vtkFiltersCore import vtkClipPolyData, vtkFlyingEdges3D, vtkProbeFilter
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkIOXML import vtkXMLImageDataReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--position", type=int, choices=range(101), metavar="0..100", default=0)
args = parser.parse_args()

scan = vtkXMLImageDataReader(file_name="head-ct.vti")()
center = np.array([-73, 52, -15]) + args.position / 100 * np.array([-32, 0, -33])
radius = 50
surface = vtkFlyingEdges3D(contour_values=[500])(scan)
outside, _ = vtkClipPolyData(clip_function=vtkSphere(center=center, radius=radius))(surface)
shell = vtkSphereSource(center=center, radius=radius, theta_resolution=101, phi_resolution=201)
sampled = (shell >> vtkProbeFilter(source_data=scan))()
lens, _ = vtkClipPolyData(value=500)(sampled)
print(f"{outside.number_of_polys:,} exterior triangles · {lens.number_of_polys:,} lens triangles")

gray = vtkColorTransferFunction()
for value, shade in [(500, 0.18), (1100, 0.50), (1500, 0.83), (2350, 1)]:
    gray.AddRGBPoint(value, shade, shade, shade)
view = vtkScivisView(window_title="CT tissue lens", background=(0.06, 0.10, 0.15),
                     gradient_background=False, orientation_axes_visibility=False)
view.scalar_bars.auto_visibility = False
view.show(outside, color=(0.86, 0.74, 0.62))
view.show(lens, color_array_name="MetaImage", color_map=gray, lighting=False)
view.camera.position = (155, -400, 145)
view.camera.focal_point = scan.center
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
