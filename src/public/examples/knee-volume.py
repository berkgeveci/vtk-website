"""Volume-render the Visible Woman knee scan and save a PNG."""

from argparse import ArgumentParser

from vtkmodules.vtkCommonDataModel import vtkPiecewiseFunction
from vtkmodules.vtkIOImage import vtkPNGWriter, vtkSLCReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkRenderingVolume import vtkGPUVolumeRayCastMapper
from vtkmodules.vtkViewsScivis import vtkScivisView
import vtkmodules.vtkRenderingVolumeOpenGL2  # Register the GPU volume mapper.


def render_scan(path, output):
    scan = vtkSLCReader(file_name=path)()
    colors = vtkColorTransferFunction()
    opacity = vtkPiecewiseFunction()
    for intensity, rgb, alpha in [
        (0, (0, 0, 0), 0),
        (45, (0.25, 0.13, 0.12), 0),
        (56, (0.65, 0.32, 0.19), 0.001),
        (68, (0.87, 0.58, 0.38), 0.014),
        (77, (1, 0.79, 0.58), 0.08),
        (92, (1, 0.87, 0.72), 0.29),
        (130, (1, 0.96, 0.89), 0.72),
        (174, (1, 1, 1), 1),
    ]:
        colors.AddRGBPoint(intensity, *rgb)
        opacity.AddPoint(intensity, alpha)

    view = vtkScivisView(
        size=(1100, 860), background=(0.031, 0.075, 0.11), gradient_background=False,
        orientation_axes_visibility=False,
    )
    view.render_window.off_screen_rendering = True
    view.scalar_bars.auto_visibility = False
    view.show(
        scan, "volume", color_transfer_function=colors, scalar_opacity=opacity,
        interpolation_type="linear", shade=True, ambient=0.25, diffuse=0.8, specular=0.16,
        mapper_delegate=vtkGPUVolumeRayCastMapper(sample_distance=0.35),
    )
    view.ResetCamera()
    x, y, z = scan.center
    camera = view.camera
    camera.focal_point = (x, y, z)
    camera.position = (x + 190, y - 360, z + 67)
    camera.view_up = (0, 0, 1)
    camera.parallel_projection = True
    camera.parallel_scale = 109
    view.renderer.ResetCameraClippingRange()
    writer = vtkPNGWriter(file_name=str(output), input_data=view.exporter.CaptureImage())
    writer.Write()
    view.render_window.Finalize()
    if writer.error_code:
        raise OSError(f"Could not write {output}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("scan", help="path to vw_knee.slc")
    parser.add_argument("--output", default="knee-volume.png")
    args = parser.parse_args()
    render_scan(args.scan, args.output)
