"""Volume-render a whole-body CT and draw its segmented organs in the same view."""

from argparse import ArgumentParser
from pathlib import Path

from vtkmodules.vtkCommonDataModel import vtkMultiBlockDataSet, vtkPiecewiseFunction
from vtkmodules.vtkFiltersCore import vtkSurfaceNets3D
from vtkmodules.vtkImagingCore import vtkExtractVOI
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLMultiBlockDataReader
from vtkmodules.vtkRenderingCore import vtkColorTransferFunction
from vtkmodules.vtkViewsScivis import vtkScivisView
import vtkmodules.vtkRenderingWebGPU  # noqa: F401
import vtkmodules.vtkRenderingVolumeWebGPU  # noqa: F401

ORGANS = {
    "heart": (206, 110, 84), "aorta": (224, 97, 76), "inferior_vena_cava": (0, 151, 206),
    "liver": (221, 130, 101), "spleen": (157, 108, 162), "stomach": (216, 132, 105),
    "kidney_left": (185, 102, 83), "kidney_right": (185, 102, 83),
    "pancreas": (249, 180, 111), "gallbladder": (139, 150, 98),
    "urinary_bladder": (222, 154, 132),
    "portal_vein_and_splenic_vein": (0, 151, 206), "superior_vena_cava": (0, 141, 226),
    "pulmonary_vein": (0, 122, 171), "trachea": (182, 228, 255), "esophagus": (211, 171, 143),
}
LUNGS = ["lung_upper_lobe_left", "lung_lower_lobe_left", "lung_upper_lobe_right",
         "lung_middle_lobe_right", "lung_lower_lobe_right"]


def render(path, output, size):
    scan = vtkXMLMultiBlockDataReader(file_name=str(path))()
    # Drop the columns at the sides of the field of view, where the scanner bed shows.
    ct = vtkExtractVOI(voi=(14, 145, 0, 159, 0, 270))(scan.GetBlock(0))
    labels = scan.GetBlock(1)
    names = [labels.GetMetaData(i).Get(vtkMultiBlockDataSet.NAME())
             for i in range(labels.GetNumberOfBlocks())]

    def surfaces(selected):
        """One block per label, each a smoothed surface around its voxels."""
        blocks = vtkMultiBlockDataSet()
        for index, name in enumerate(selected):
            nets = vtkSurfaceNets3D(label_values=[1], smoothing=True, number_of_iterations=40,
                                    output_mesh_type="triangles")
            blocks.SetBlock(index, nets(labels.GetBlock(names.index(name))))
            blocks.GetMetaData(index).Set(vtkMultiBlockDataSet.NAME(), name)
        return blocks

    organs = surfaces(ORGANS)
    lungs = surfaces(LUNGS)

    colors = vtkColorTransferFunction()
    opacity = vtkPiecewiseFunction()
    for hu, rgb, alpha in [(-1000, (0, 0, 0), 0), (120, (0.55, 0.35, 0.25), 0),
                           (220, (0.9, 0.8, 0.65), 0.1), (500, (1, 0.96, 0.88), 0.5),
                           (1500, (1, 1, 1), 0.9)]:
        colors.AddRGBPoint(hu, *rgb)
        opacity.AddPoint(hu, alpha)

    # region view
    view = vtkScivisView(size=size, background=(0.03, 0.05, 0.08), gradient_background=False,
                         orientation_axes_visibility=False)
    view.show(ct, "volume", color_transfer_function=colors, scalar_opacity=opacity,
              interpolation_type="linear", shade=True, ambient=0.3, diffuse=0.7, specular=0.2)
    body = view.show(organs, specular=0.3, specular_power=20)
    for index, rgb in enumerate(ORGANS.values()):
        body.blocks[index + 1].color = tuple(c / 255 for c in rgb)  # flat index 0 is the root
    view.show(lungs, color=(0.80, 0.60, 0.55), opacity=0.35, specular=0.2)
    # endregion view

    # For the picture: draw off screen, with no scalar bars.
    view.render_window.off_screen_rendering = True
    view.scalar_bars.auto_visibility = False

    view.ResetCamera()
    x, y, z = ct.center
    cam = view.camera
    cam.focal_point = (x, y, z)
    cam.position = (x, y + 1500, z)
    cam.view_up = (-1, 0, 0)
    cam.Azimuth(28)
    cam.Elevation(12)
    view.ResetCamera()
    cam.Zoom(1.75)
    view.renderer.ResetCameraClippingRange()
    vtkPNGWriter(file_name=str(output), input_data=view.exporter.CaptureImage()).Write()


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("scan", type=Path)
    p.add_argument("--output", default="whole-body.png")
    a = p.parse_args()
    render(a.scan, a.output, (1600, 800))
