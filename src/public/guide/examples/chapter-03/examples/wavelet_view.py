"""Display an isosurface and the bounds of its source image in one view."""

from vtkmodules.vtkFiltersCore import vtkContourFilter
from vtkmodules.vtkImagingCore import vtkRTAnalyticSource
from vtkmodules.vtkViewsScivis import vtkScivisView

field = vtkRTAnalyticSource(whole_extent=(-20, 20, -20, 20, -20, 20))
contour = vtkContourFilter(contour_values=[200])
isosurface = field >> contour

view = vtkScivisView(
    window_title="Wavelet field", size=(640, 480),
    background=(0.055, 0.09, 0.13), gradient_background=False,
)
shell = view.show(isosurface, color="ivory")
outline = view.show(field, representation="outline", color="steel_blue")
view.ViewIsometric()
view.ResetCamera()
view.Start()
