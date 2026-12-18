import base64
from io import BytesIO

import numpy as np
import vtk
from PIL import Image
from trame.widgets import html
from vtk.util.numpy_support import vtk_to_numpy

from scene import AMBER, BG, DATA, IVORY, MINT, Scene, actor, choices, slider, viewport


class Vessel:
    title = "How much mesh can you remove?"
    discipline = "Surface analysis"
    description = "Compare a blood-vessel wall with its simplified mesh from exactly the same angle."
    instruction = "Rotate either side, then increase the reduction. Switch to surface error to see where the approximation moves away from the original wall."
    source = "PyVista example data · blood vessels"

    def __init__(self, app):
        self.app, self.scene = app, Scene()
        self.original = vtk.vtkXMLPolyDataReader(file_name=str(DATA / "vessel.vtp"))()
        self.reduce = vtk.vtkQuadricDecimation(input_data=self.original)
        self.distance = vtk.vtkDistancePolyDataFilter(
            signed_distance=False, compute_second_distance=False
        )
        # Sample on the original vertices, including those discarded by decimation.
        self.distance.SetInputData(0, self.original)
        self.distance.SetInputConnection(1, self.reduce.GetOutputPort())
        self.scene.view.show(self.original, color=IVORY)
        left = self.scene.view.renderer
        left.SetViewport(0, 0, 0.5, 1)
        right = vtk.vtkRenderer(background=BG)
        right.SetViewport(0.5, 0, 1, 1)
        self.scene.window.AddRenderer(right)
        right.SetActiveCamera(left.GetActiveCamera())
        self.mapper = vtk.vtkPolyDataMapper()
        self.result = vtk.vtkActor(mapper=self.mapper)
        self.result.GetProperty().SetColor(*MINT)
        right.AddActor(self.result)
        self.scene.frame((1, -0.9, 0.4), (0, 0, 1))
        app.state.update(dict(reduction=80, vessel_mode="mesh"))
        app.state.change("reduction", "vessel_mode")(self.refresh)
        self.refresh(80, "mesh")

    def refresh(self, reduction, vessel_mode, **_):
        self.reduce.SetTargetReduction(float(reduction) / 100)
        self.reduce.Update()
        if vessel_mode == "error":
            self.distance.Update()
            errors = vtk_to_numpy(self.distance.GetOutput().GetPointData().GetScalars())
            high = max(float(np.percentile(errors, 98)), 1e-12)
            lut = vtk.vtkColorTransferFunction()
            for fraction, rgb in [
                (0, (0.14, 0.36, 0.44)),
                (0.4, MINT),
                (1, (1, 0.36, 0.12)),
            ]:
                lut.AddRGBPoint(high * fraction, *rgb)
            self.mapper.SetInputConnection(self.distance.GetOutputPort())
            self.mapper.SetLookupTable(lut)
            self.mapper.UseLookupTableScalarRangeOn()
            self.mapper.ScalarVisibilityOn()
            detail = f"Orange ≥ {high:.3g} distance units (98th percentile)"
        else:
            self.mapper.SetInputConnection(self.reduce.GetOutputPort())
            self.mapper.ScalarVisibilityOff()
            detail = f"Original wall · {self.original.GetNumberOfPolys():,} triangles"
        self.app.state.metric = (
            f"{self.reduce.GetOutput().GetNumberOfPolys():,} triangles"
        )
        self.app.state.detail = detail
        self.scene.update()

    def stage(self):
        viewport(self.scene, "Original", "vessel")
        html.Div(
            "{{ vessel_mode === 'mesh' ? 'Simplified' : 'Surface error' }}",
            classes="stage-label right",
        )

    def controls(self):
        slider("Target reduction", "reduction", 0, 99, 1, 80, "%")
        choices(
            "Right-hand view",
            "vessel_mode",
            [("mesh", "Mesh"), ("error", "Surface error")],
            "mesh",
        )


class CT:
    title = "Locate a slice in the skull"
    discipline = "Volume exploration"
    description = (
        "Follow one voxel from an axial CT slice into the three-dimensional scan."
    )
    instruction = "Click the slice to place the crosshair. Scroll over it or move the slice slider. Switch between the extracted bone surface and volume rendering."
    source = "VTK Examples · FullHead CT"

    def __init__(self, app):
        self.app, self.scene = app, Scene()
        self.image = vtk.vtkXMLImageDataReader(file_name=str(DATA / "head-ct.vti"))()
        self.nx, self.ny, self.nz = self.image.GetDimensions()
        self.values = vtk_to_numpy(self.image.GetPointData().GetScalars()).reshape(
            self.nz, self.ny, self.nx
        )
        self.ijk = [self.nx // 2, self.ny // 2, self.nz // 2]
        self.contour = vtk.vtkFlyingEdges3D(
            input_data=self.image, compute_scalars=False
        )
        self.contour.SetValue(0, 500)
        self.bone = self.scene.view.show(self.contour, color=IVORY, opacity=0.62)
        color, opacity = vtk.vtkColorTransferFunction(), vtk.vtkPiecewiseFunction()
        for v, rgb, a in [
            (-1000, (0, 0, 0), 0),
            (70, (0.58, 0.30, 0.25), 0),
            (300, (0.84, 0.55, 0.40), 0.025),
            (700, IVORY, 0.16),
            (2000, (1, 1, 1), 0.65),
        ]:
            color.AddRGBPoint(v, *rgb)
            opacity.AddPoint(v, a)
        prop = vtk.vtkVolumeProperty()
        prop.SetColor(color)
        prop.SetScalarOpacity(opacity)
        prop.SetInterpolationTypeToLinear()
        prop.ShadeOn()
        self.volume = vtk.vtkVolume(
            mapper=vtk.vtkSmartVolumeMapper(input_data=self.image), property=prop
        )
        self.scene.view.renderer.AddVolume(self.volume)
        self.volume.VisibilityOff()
        self.plane = vtk.vtkPlaneSource()
        plane = actor(
            self.scene,
            vtk.vtkPolyDataMapper(input_connection=self.plane.GetOutputPort()),
            MINT,
        )
        plane.GetProperty().SetOpacity(0.20)
        plane.GetProperty().LightingOff()
        plane.GetProperty().EdgeVisibilityOn()
        plane.GetProperty().SetEdgeColor(*MINT)
        # A screen-space glyph stays legible even when the selected voxel is
        # inside opaque bone. Its anchor follows the voxel in world space.
        marker = vtk.vtkRegularPolygonSource(number_of_sides=32, radius=7)
        marker.GeneratePolygonOff()
        marker.GeneratePolylineOn()
        mapper = vtk.vtkPolyDataMapper2D(input_connection=marker.GetOutputPort())
        self.marker = vtk.vtkActor2D(mapper=mapper)
        self.marker.GetPositionCoordinate().SetCoordinateSystemToWorld()
        self.marker.GetProperty().SetColor(*AMBER)
        self.marker.GetProperty().SetLineWidth(2.5)
        self.scene.view.renderer.AddViewProp(self.marker)
        self.app.state.update(
            dict(slice_index=self.ijk[2], threshold=1150, ct_mode="surface")
        )
        self.refresh(self.ijk[2], 1150, "surface")
        self.scene.frame((0.65, -1, 0.35), (0, 0, 1))
        self.scene.view.camera.Zoom(1.25)
        app.state.change("slice_index", "threshold", "ct_mode")(self.refresh)

    def world(self, i, j, k):
        xyz = [0.0, 0.0, 0.0]
        self.image.TransformContinuousIndexToPhysicalPoint((i, j, k), xyz)
        return xyz

    def crosshair(self, u, v):
        self.ijk[:2] = [
            round(np.clip(u, 0, 1) * (self.nx - 1)),
            round((1 - np.clip(v, 0, 1)) * (self.ny - 1)),
        ]
        self.refresh(
            self.app.state.slice_index, self.app.state.threshold, self.app.state.ct_mode
        )

    def refresh(self, slice_index, threshold, ct_mode, **_):
        k = self.ijk[2] = int(slice_index)
        i, j = self.ijk[:2]
        self.plane.SetOrigin(self.world(0, 0, k))
        self.plane.SetPoint1(self.world(self.nx - 1, 0, k))
        self.plane.SetPoint2(self.world(0, self.ny - 1, k))
        self.marker.GetPositionCoordinate().SetValue(self.world(i, j, k))
        self.contour.SetValue(0, float(threshold))
        self.bone.visibility = ct_mode == "surface"
        self.volume.SetVisibility(ct_mode == "volume")
        gray = np.clip(
            (self.values[k, ::-1, :].astype(float) + 100) / 1200 * 255, 0, 255
        ).astype("uint8")
        buf = BytesIO()
        Image.fromarray(gray).save(buf, format="PNG")
        with self.app.state as state:
            state.slice_src = (
                "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
            )
            state.cursor_x = 100 * i / (self.nx - 1)
            state.cursor_y = 100 * (1 - j / (self.ny - 1))
            state.metric = f"{int(self.values[k,j,i]):,} scan units"
            state.detail = f"Voxel ({i}, {j}, {k}) · slice {k+1} of {self.nz}"
        self.scene.update()

    def stage(self):
        viewport(self.scene, "3D reconstruction", "ct")

    def controls(self):
        html.H3("Axial slice")
        with html.Div(
            classes="slice",
            raw_attrs=[
                '@wheel.prevent="slice_index = Math.min('
                + str(self.nz - 1)
                + ', Math.max(0, slice_index + Math.sign($event.deltaY)))"'
            ],
        ):
            html.Img(
                src=("slice_src",),
                alt="Axial CT slice",
                draggable="false",
                click=(
                    self.crosshair,
                    "[$event.offsetX/$event.target.clientWidth, $event.offsetY/$event.target.clientHeight]",
                ),
            )
            html.Div(classes="hair hor", style=("({top: cursor_y+'%'})",))
            html.Div(classes="hair ver", style=("({left: cursor_x+'%'})",))
        slider("Slice index", "slice_index", 0, self.nz - 1, 1, self.ijk[2])
        choices(
            "3D representation",
            "ct_mode",
            [("surface", "Surface"), ("volume", "Volume")],
            "surface",
        )
        with html.Div(v_show="ct_mode === 'surface'"):
            slider("Surface isovalue", "threshold", 300, 1800, 25, 1150, " scan units")
