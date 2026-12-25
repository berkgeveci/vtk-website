"""Draw elevation contours on Mount St. Helens in the fragment shader."""

from argparse import ArgumentParser
from pathlib import Path

from vtkmodules.vtkCommonCore import vtkObjectFactory

vtkObjectFactory.SetPreferences("RenderingBackend=WebGPU")

from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkFiltersGeneral import vtkWarpScalar
from vtkmodules.vtkFiltersGeometry import vtkImageDataGeometryFilter
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLImageDataReader
from vtkmodules.vtkRenderingCore import (
    vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter,
)
import vtkmodules.vtkRenderingWebGPU  # noqa: F401

CONTOURS = """
// region shader
module contours;
import slangkit_hooks;

public struct Contours : IShaderHooks
{
    float  interval;
    float3 ink;

    public override void color(inout FragmentContext f)
    {
        float level = f.positionMC.z / interval;
        float lines = abs(level - round(level)) / fwidth(level);
        f.diffuseColor = lerp(ink, f.diffuseColor, saturate(lines - 0.5f));
    }
};
// endregion shader
"""


def render(path, output, size, interval):
    grid = vtkXMLImageDataReader(file_name=str(path))()
    terrain = (vtkImageDataGeometryFilter() >> vtkWarpScalar() >> vtkPolyDataNormals(splitting=False))(grid)
    actor = vtkActor(mapper=vtkPolyDataMapper(input_data=terrain, scalar_visibility=False))
    actor.property.color = (0.78, 0.74, 0.66)

    # region actor
    shader = actor.shader_property
    shader.SetSlangModule(CONTOURS)
    shader.SetSlangSpecialization("IShaderHooks", "Contours")
    values = shader.fragment_custom_uniforms
    values.SetUniformf("hooks.interval", interval)
    values.SetUniform3f("hooks.ink", (0.35, 0.16, 0.08))
    # endregion actor

    renderer = vtkRenderer(background=(0.94, 0.95, 0.96))
    renderer.AddActor(actor)
    window = vtkRenderWindow(size=size, off_screen_rendering=True)
    window.AddRenderer(renderer)
    camera = renderer.active_camera
    x, y, z = terrain.center
    camera.focal_point = (x, y, z)
    camera.position = (x - 600, y + 5000, z + 4300)
    camera.view_up = (0, 0, 1)
    renderer.ResetCamera()
    camera.Zoom(1.45)
    camera.window_center = (0, -0.12)
    renderer.ResetCameraClippingRange()
    window.Render()
    picture = vtkWindowToImageFilter(input=window, read_front_buffer=False)()
    vtkPNGWriter(file_name=str(output), input_data=picture).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("terrain", type=Path, help="path to st-helens-crater.vti")
    p.add_argument("--interval", type=float, default=50, help="meters between contours")
    p.add_argument("--output", default="slang-contour-lines.png")
    a = p.parse_args()
    render(a.terrain, a.output, (1400, 1050), a.interval)
