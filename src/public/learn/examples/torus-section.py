"""Cut a torus with a plane and write the section as polygonal lines."""

from vtkmodules.vtkCommonComputationalGeometry import vtkParametricTorus
from vtkmodules.vtkCommonDataModel import vtkPlane
from vtkmodules.vtkFiltersCore import vtkCutter
from vtkmodules.vtkFiltersSources import vtkParametricFunctionSource
from vtkmodules.vtkIOXML import vtkXMLPolyDataWriter
from vtkmodules.vtkViewsScivis import vtkScivisView

torus = vtkParametricFunctionSource(
    parametric_function=vtkParametricTorus(ring_radius=2, cross_section_radius=0.6),
    u_resolution=96, v_resolution=48,
)
plane = vtkPlane(origin=(0, 0, 0.15), normal=(0, 0, 1))
section = torus >> vtkCutter(cut_function=plane)

writer = vtkXMLPolyDataWriter(file_name="torus-section.vtp")
section >> writer
if writer.Write() != 1:
    raise OSError("Could not write torus-section.vtp")

view = vtkScivisView(
    window_title="Torus cross-section", size=(800, 520),
    background=(0.045, 0.09, 0.13), gradient_background=False,
)
view.show(torus, color="steel_blue", opacity=0.25)
view.show(section, color="tomato", line_width=4, lighting=False)
view.ViewIsometric()
view.camera.view_up = (0, 0, 1)
view.ResetCamera()
view.Start()
