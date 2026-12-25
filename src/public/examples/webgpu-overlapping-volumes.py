"""Ray cast a CT scan, a heart and an aorta as three overlapping volumes with WebGPU."""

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

# TotalSegmentator 2.0.1, Wasserthal et al., CC BY 4.0. 7.8 MB in all.
REVISION = "f9c816708ea4878656592c4cf3591e86e0617c85"
SOURCE = f"https://raw.githubusercontent.com/sankhesh/vtk-demo-images/{REVISION}/docs/live/data/"

# (value, color, opacity). The CT is in Hounsfield units, the masks run from 0 to 255.
CT = [(-1000, (0.25, 0.21, 0.18), 0), (130, (0.52, 0.46, 0.39), 0), (220, (0.60, 0.54, 0.46), 0.04),
      (320, (0.73, 0.67, 0.58), 0.25), (520, (0.86, 0.81, 0.72), 0.7), (1200, (1, 0.96, 0.87), 0.9)]
HEART = [(0, (0.75, 0.08, 0.06), 0), (77, (0.82, 0.14, 0.11), 0), (128, (0.86, 0.19, 0.14), 0.35),
         (255, (0.98, 0.30, 0.22), 0.8)]
AORTA = [(0, (0.85, 0.55, 0.12), 0), (77, (0.89, 0.63, 0.19), 0), (128, (0.92, 0.69, 0.24), 0.45),
         (255, (1, 0.82, 0.35), 0.9)]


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


# region volumes
def volume(image, stops, unit_distance):
    colors, opacity = vtkColorTransferFunction(), vtkPiecewiseFunction()
    for value, rgb, alpha in stops:
        colors.AddRGBPoint(value, *rgb)
        opacity.AddPoint(value, alpha)
    look = vtkVolumeProperty(
        color=colors, scalar_opacity=opacity, scalar_opacity_unit_distance=unit_distance,
        shade=True, ambient=0.35, diffuse=0.75, specular=0.25, specular_power=30,
    )
    look.SetInterpolationTypeToLinear()
    mapper = vtkGPUVolumeRayCastMapper(
        input_data=image, use_jittering=True,
        auto_adjust_sample_distances=False, sample_distance=min(image.spacing) / 2,
    )
    return vtkVolume(mapper=mapper, property=look)


def add_volumes(renderer, folder, reverse):
    props = [
        volume(load(folder, "anatomy/ct"), CT, 3),
        volume(load(folder, "anatomy/heart"), HEART, 1.5),
        volume(load(folder, "anatomy/aorta"), AORTA, 1.5),
    ]
    for prop in reversed(props) if reverse else props:
        renderer.AddVolume(prop)
# endregion volumes


def render(folder, output, size, reverse):
    renderer = vtkRenderer(background=(0.02, 0.03, 0.05))
    add_volumes(renderer, folder, reverse)
    window = vtkRenderWindow(size=size, off_screen_rendering=True)
    window.AddRenderer(renderer)
    camera = renderer.active_camera
    camera.focal_point = (0, 0, 0)
    camera.position = (700, 1500, 450)
    camera.view_up = (0, 0, 1)
    camera.view_angle = 24
    renderer.ResetCamera()
    camera.Zoom(1.2)
    renderer.ResetCameraClippingRange()
    window.Render()
    picture = vtkWindowToImageFilter(input=window, read_front_buffer=False)()
    vtkPNGWriter(file_name=str(output), input_data=picture).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("torso"), help="folder for the downloaded volumes")
    p.add_argument("--reverse", action="store_true", help="add the volumes in the opposite order")
    p.add_argument("--output", default="webgpu-overlapping-volumes.png")
    a = p.parse_args()
    render(a.data, a.output, (1200, 1300), a.reverse)
