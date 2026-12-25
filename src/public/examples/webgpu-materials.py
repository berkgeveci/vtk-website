"""Cut an engine casting open and give its parts metal and enamel materials with WebGPU."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from vtkmodules.util.numpy_support import numpy_to_vtk
from vtkmodules.vtkCommonCore import vtkObjectFactory

vtkObjectFactory.SetPreferences("RenderingBackend=WebGPU")

from vtkmodules.vtkCommonDataModel import vtkImageData, vtkPlane, vtkPlaneCollection
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from vtkmodules.vtkFiltersGeneral import vtkClipClosedSurface
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader
from vtkmodules.vtkRenderingCore import (
    vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkTexture, vtkWindowToImageFilter,
)
import vtkmodules.vtkRenderingWebGPU  # noqa: F401


# region studio
def studio(width=512, height=256):
    """An environment image with three soft boxes in a dim room."""
    longitude, latitude = np.meshgrid(np.linspace(-180, 180, width), np.linspace(-90, 90, height))
    light = np.full((height, width, 4), (0.06, 0.07, 0.08, 1), dtype=np.float32)
    for lon, lat, half_width, half_height, color in [
        (-60, 35, 38, 22, (1.6, 1.5, 1.35)),
        (75, 20, 22, 40, (0.9, 1.1, 1.4)),
        (170, 60, 60, 14, (1.2, 1.2, 1.2)),
    ]:
        across = np.abs((longitude - lon + 180) % 360 - 180) / half_width
        up = np.abs(latitude - lat) / half_height
        box = np.clip((1.15 - np.maximum(across, up)) / 0.3, 0, 1)[..., None]
        light[..., :3] += box * np.array(color, dtype=np.float32)
    image = vtkImageData(dimensions=(width, height, 1))
    image.GetPointData().SetScalars(numpy_to_vtk(light.reshape(-1, 4), deep=True))
    texture = vtkTexture(input_data=image, interpolate=True, mipmap=True)
    texture.SetColorModeToDirectScalars()
    return texture
# endregion studio


def load(path):
    return vtkXMLPolyDataReader(file_name=str(path))()


def cut(mesh, origin, normal):
    """Clip a closed surface and cap the opening."""
    planes = vtkPlaneCollection()
    planes.AddItem(vtkPlane(origin=origin, normal=normal))
    clipped, _ = vtkClipClosedSurface(clipping_planes=planes)(mesh)
    return vtkPolyDataNormals(splitting=True, feature_angle=40)(clipped)


def render(casing, passages, output, size):
    x, y, z = casing.center
    renderer = vtkRenderer(background=(0.05, 0.06, 0.08))

    # region materials
    def add(mesh, color, **material):
        actor = vtkActor(mapper=vtkPolyDataMapper(input_data=mesh, scalar_visibility=False))
        actor.property.SetInterpolationToPBR()
        actor.property.color = color
        for name, value in material.items():
            setattr(actor.property, name, value)
        renderer.AddActor(actor)

    # Cast aluminum: a rough metal.
    add(cut(casing, (x, y, z), (0, 1, 0)), (0.80, 0.81, 0.83), metallic=1.0, roughness=0.5)
    # Enamel: a colored base under a smooth clear coat.
    # Leave off the flat passage under the top face, which would hide the rest.
    add(cut(passages, (x, y, z + 38), (0, 0, -1)), (0.02, 0.36, 0.28),
        metallic=0.0, roughness=0.55, coat_strength=1.0, coat_roughness=0.06)

    renderer.SetEnvironmentTexture(studio())
    renderer.use_image_based_lighting = True
    renderer.SetEnvironmentUp(0, 0, 1)
    renderer.SetEnvironmentRight(1, 0, 0)
    renderer.automatic_light_creation = False
    # endregion materials

    window = vtkRenderWindow(size=size, off_screen_rendering=True)
    window.AddRenderer(renderer)
    camera = renderer.active_camera
    camera.focal_point = (x, y, z)
    camera.position = (x + 230, y - 400, z - 90)
    camera.view_up = (0, 0, 1)
    renderer.ResetCamera()
    camera.Zoom(1.5)
    camera.window_center = (0.1, 0)
    renderer.ResetCameraClippingRange()
    window.Render()
    picture = vtkWindowToImageFilter(input=window, read_front_buffer=False)()
    vtkPNGWriter(file_name=str(output), input_data=picture).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("casing", type=Path, help="path to engine-casing.vtp")
    p.add_argument("passages", type=Path, help="path to engine-passages.vtp")
    p.add_argument("--output", default="webgpu-materials.png")
    a = p.parse_args()
    render(load(a.casing), load(a.passages), a.output, (1400, 1050))
