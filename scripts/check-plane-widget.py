"""Check that the knee widget moves the native plane and the displayed slice."""

from pathlib import Path
from runpy import run_path
from unittest import TestCase, main

from vtkmodules.vtkIOXML import vtkXMLImageDataReader
from vtkmodules.vtkRenderingCore import vtkImageSlice


class KneeWidgetTest(TestCase):
    def test_plane_tracks_widget(self):
        public = Path(__file__).resolve().parents[1] / "src/public"
        scan = vtkXMLImageDataReader(file_name=str(public / "whats-new/knee-scan.vti"))()
        self.assertGreater(scan.number_of_points, 0)
        example = run_path(str(public / "examples/knee-slice-widget.py"))
        view = example["create_view"](scan)
        self.addCleanup(view.render_window.Finalize)
        widget = view.widgets[0]
        plane = widget.GetRepresentation()
        self.assertTupleEqual(tuple(plane.origin), tuple(scan.center))
        self.assertFalse(plane.draw_plane)

        image = next(prop for prop in view.renderer.view_props if isinstance(prop, vtkImageSlice))
        widget.origin = (10, 20, 30)
        widget.normal = (0, 1, 0)
        widget.InvokeEvent("InteractionEvent")
        self.assertTupleEqual(tuple(plane.origin), (10, 20, 30))
        self.assertTupleEqual(tuple(plane.normal), (0, 1, 0))
        self.assertTupleEqual(tuple(image.mapper.slice_plane.origin), (10, 20, 30))
        self.assertTupleEqual(tuple(image.mapper.slice_plane.normal), (0, 1, 0))


if __name__ == "__main__":
    main()
