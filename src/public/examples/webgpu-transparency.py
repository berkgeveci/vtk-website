"""Draw a translucent engine casing with WebGPU and check that no layer was dropped."""

from argparse import ArgumentParser
from pathlib import Path

from vtkmodules.vtkCommonCore import vtkObjectFactory

vtkObjectFactory.SetPreferences("RenderingBackend=WebGPU")

from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader
from vtkmodules.vtkRenderingCore import (
    vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow, vtkWindowToImageFilter,
)
import vtkmodules.vtkRenderingWebGPU  # noqa: F401


def render(casing, passages, output, size):
    renderer = vtkRenderer(background=(0.06, 0.08, 0.12))
    for path, color, opacity in [
        (casing, (0.58, 0.32, 0.78), 0.36),
        (passages, (0.62, 0.90, 0.68), 0.55),
    ]:
        mesh = vtkXMLPolyDataReader(file_name=str(path))()
        actor = vtkActor(mapper=vtkPolyDataMapper(input_data=mesh, scalar_visibility=False))
        actor.property.color = color
        actor.property.opacity = opacity
        actor.property.specular = 0.3
        actor.property.specular_power = 40
        renderer.AddActor(actor)

    window = vtkRenderWindow(size=size, off_screen_rendering=True)
    window.AddRenderer(renderer)
    camera = renderer.active_camera
    x, y, z = mesh.center
    camera.focal_point = (x, y, z)
    camera.position = (x + 230, y - 400, z - 90)
    camera.view_up = (0, 0, 1)
    renderer.ResetCamera()
    camera.Zoom(1.25)
    renderer.ResetCameraClippingRange()

    # region layers
    # Keep the nearest 4 fragments in each pixel, then more until none are dropped.
    for layers in (4, 8, 16, 32, 64):
        renderer.deep_framebuffer_maximum_layers_per_pixel = layers
        complete = window.RenderWithCheckedDeepFramebuffer()
        print(f"{layers:2} layers: {'complete' if complete else 'some fragments dropped'}")
        if complete:
            break
    # endregion layers

    picture = vtkWindowToImageFilter(input=window, read_front_buffer=False, should_rerender=False)()
    vtkPNGWriter(file_name=str(output), input_data=picture).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("casing", type=Path, help="path to engine-casing.vtp")
    p.add_argument("passages", type=Path, help="path to engine-passages.vtp")
    p.add_argument("--output", default="webgpu-transparency.png")
    a = p.parse_args()
    render(a.casing, a.passages, a.output, (1400, 1050))
