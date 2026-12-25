"""Carve a sphere out of a volume-rendered knee scan with a Slang shader."""

from argparse import ArgumentParser
from pathlib import Path

from vtkmodules.vtkCommonCore import vtkObjectFactory

vtkObjectFactory.SetPreferences("RenderingBackend=WebGPU")

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLImageDataReader
from vtkmodules.vtkRenderingCore import (
    vtkColorTransferFunction, vtkRenderer, vtkRenderWindow, vtkVolume, vtkVolumeProperty,
    vtkWindowToImageFilter,
)
from vtkmodules.vtkRenderingVolume import vtkGPUVolumeRayCastMapper
import vtkmodules.vtkRenderingVolumeWebGPU  # noqa: F401
import vtkmodules.vtkRenderingWebGPU  # noqa: F401

SCOOP = """
// region shader
module scoop;
import slangkit_volume;

public struct Scoop : IVolumeShaderHooks
{
    float3 center;
    float  radius;
    float3 rim;

    public override bool clip(VolumeSample s)
    {
        return distance(s.position, center) > radius;
    }

    public override void color(inout VolumeSample s)
    {
        float depth = distance(s.position, center) - radius;
        s.color = lerp(rim, s.color, smoothstep(0.f, 1.f, depth));
    }
};
// endregion shader
"""

SKIN_TO_BONE = [
    (0, (0, 0, 0), 0), (30, (0.55, 0.28, 0.20), 0), (45, (0.80, 0.48, 0.36), 0.05),
    (62, (0.87, 0.58, 0.42), 0.10), (77, (1, 0.79, 0.58), 0.25), (92, (1, 0.87, 0.72), 0.6),
    (130, (1, 0.96, 0.89), 0.95),
]


def render(path, output, size, radius):
    scan = vtkXMLImageDataReader(file_name=str(path))()
    colors, opacity = vtkColorTransferFunction(), vtkPiecewiseFunction()
    for value, rgb, alpha in SKIN_TO_BONE:
        colors.AddRGBPoint(value, *rgb)
        opacity.AddPoint(value, alpha)
    look = vtkVolumeProperty(
        color=colors, scalar_opacity=opacity, scalar_opacity_unit_distance=1,
        shade=True, ambient=0.3, diffuse=0.8, specular=0.2, specular_power=30,
    )
    look.SetInterpolationTypeToLinear()
    mapper = vtkGPUVolumeRayCastMapper(
        input_data=scan, use_jittering=True,
        auto_adjust_sample_distances=False, sample_distance=0.35,
    )
    volume = vtkVolume(mapper=mapper, property=look)
    x, y, z = scan.center

    # region volume
    shader = volume.shader_property
    shader.SetSlangModule(SCOOP)
    shader.SetSlangSpecialization("IVolumeShaderHooks", "Scoop")
    values = shader.fragment_custom_uniforms
    values.SetUniform3f("hooks.center", (x - 45, y - 40, z))
    values.SetUniformf("hooks.radius", radius)
    values.SetUniform3f("hooks.rim", (0.95, 0.50, 0.22))
    # endregion volume

    renderer = vtkRenderer(background=(0.03, 0.07, 0.11))
    renderer.AddVolume(volume)
    window = vtkRenderWindow(size=size, off_screen_rendering=True)
    window.AddRenderer(renderer)
    camera = renderer.active_camera
    camera.focal_point = (x, y, z)
    camera.position = (x - 330, y - 300, z + 90)
    camera.view_up = (0, 0, 1)
    renderer.ResetCamera()
    camera.Zoom(1.5)
    renderer.ResetCameraClippingRange()
    window.Render()
    picture = vtkWindowToImageFilter(input=window, read_front_buffer=False)()
    vtkPNGWriter(file_name=str(output), input_data=picture).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("scan", type=Path, help="path to knee-scan.vti")
    p.add_argument("--radius", type=float, default=55, help="radius of the cutaway in mm")
    p.add_argument("--output", default="slang-volume-cutaway.png")
    a = p.parse_args()
    render(a.scan, a.output, (1200, 1200), a.radius)
