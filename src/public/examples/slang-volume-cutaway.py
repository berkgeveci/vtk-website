"""Carve a sphere out of a volume-rendered magnetic reconnection simulation with a Slang shader."""

from argparse import ArgumentParser
import gzip
import json
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
from vtkmodules.util.numpy_support import numpy_to_vtk
from vtkmodules.vtkCommonCore import vtkObjectFactory

vtkObjectFactory.SetPreferences("RenderingBackend=WebGPU")

from vtkmodules.vtkCommonDataModel import vtkImageData, vtkPiecewiseFunction
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkRenderingCore import (
    vtkColorTransferFunction, vtkRenderer, vtkRenderWindow, vtkVolume, vtkVolumeProperty,
    vtkWindowToImageFilter,
)
from vtkmodules.vtkRenderingVolume import vtkGPUVolumeRayCastMapper
import vtkmodules.vtkRenderingVolumeWebGPU  # noqa: F401
import vtkmodules.vtkRenderingWebGPU  # noqa: F401

# Magnetic Reconnection Simulation, Open SciVis Datasets. Bill Daughton (LANL) and Berk Geveci
# (Kitware); Guo et al. 2014, doi:10.1103/PhysRevLett.113.155005. 2.9 MB.
REVISION = "f9c816708ea4878656592c4cf3591e86e0617c85"
SOURCE = f"https://raw.githubusercontent.com/sankhesh/vtk-demo-images/{REVISION}/docs/live/data/"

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
        s.color = lerp(rim, s.color, smoothstep(0.f, 2.f, depth));
    }
};
// endregion shader
"""

BLUE_TO_GOLD = [
    (0, (0.03, 0.05, 0.20), 0), (60, (0.05, 0.14, 0.42), 0), (90, (0.08, 0.28, 0.68), 0.35),
    (135, (0.35, 0.68, 0.92), 0.6), (165, (0.93, 0.50, 0.14), 0.8), (200, (1, 0.76, 0.30), 0.95),
    (255, (1, 0.97, 0.85), 1),
]


def fetch(folder, name):
    path = folder / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urlretrieve(SOURCE + name, path)
    return path


def load(folder, name):
    info = json.loads(fetch(folder, "manifest.json").read_text())["volumes"][name]
    voxels = np.frombuffer(gzip.decompress(fetch(folder, info["file"]).read_bytes()), dtype=info["type"])
    image = vtkImageData(dimensions=info["dimensions"], spacing=info["spacing"], origin=info["origin"])
    image.GetPointData().SetScalars(numpy_to_vtk(voxels, deep=True))
    return image


def render(folder, output, size, radius):
    field = load(folder, "reconnection/field")
    colors, opacity = vtkColorTransferFunction(), vtkPiecewiseFunction()
    for value, rgb, alpha in BLUE_TO_GOLD:
        colors.AddRGBPoint(value, *rgb)
        opacity.AddPoint(value, alpha)
    look = vtkVolumeProperty(
        color=colors, scalar_opacity=opacity, scalar_opacity_unit_distance=3,
        shade=True, ambient=0.3, diffuse=0.75, specular=0.25, specular_power=30,
    )
    look.SetInterpolationTypeToLinear()
    mapper = vtkGPUVolumeRayCastMapper(
        input_data=field, use_jittering=True,
        auto_adjust_sample_distances=False, sample_distance=1,
    )
    volume = vtkVolume(mapper=mapper, property=look)
    x, y, z = field.center

    # region volume
    shader = volume.shader_property
    shader.SetSlangModule(SCOOP)
    shader.SetSlangSpecialization("IVolumeShaderHooks", "Scoop")
    values = shader.fragment_custom_uniforms
    values.SetUniform3f("hooks.center", (x - 150, y - 60, z + 70))
    values.SetUniformf("hooks.radius", radius)
    values.SetUniform3f("hooks.rim", (0.95, 0.98, 1))
    # endregion volume

    renderer = vtkRenderer(background=(0.03, 0.05, 0.08))
    renderer.AddVolume(volume)
    window = vtkRenderWindow(size=size, off_screen_rendering=True)
    window.AddRenderer(renderer)
    camera = renderer.active_camera
    camera.focal_point = (x + 15, y, z - 45)
    camera.position = (x + 1095, y - 780, z + 855)
    camera.view_up = (0, 0, 1)
    camera.view_angle = 24
    renderer.ResetCameraClippingRange()
    window.Render()
    picture = vtkWindowToImageFilter(input=window, read_front_buffer=False)()
    vtkPNGWriter(file_name=str(output), input_data=picture).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("reconnection"), help="folder for the downloaded volume")
    p.add_argument("--radius", type=float, default=100, help="radius of the cutaway, in grid cells")
    p.add_argument("--output", default="slang-volume-cutaway.png")
    a = p.parse_args()
    render(a.data, a.output, (1200, 1000), a.radius)
