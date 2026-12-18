import numpy as np
import plotly.graph_objects as go
import vtk
from trame.widgets import html, plotly
from vtk.util.numpy_support import vtk_to_numpy

from scene import DATA, AMBER, Scene, actor, viewport


class Turbine:
    title = "Pressure on a turbine blade"
    discipline = "Turbomachinery"
    description = (
        "Trace the pressure drop across the first stator of the Aachen turbine."
    )
    instruction = "Click the blade to sample its pressure. Drag a box across the plot to mark the same samples on the blade."
    source = "SU2 · Aachen 1.5-stage turbine"

    def __init__(self, app):
        self.app = app
        self.scene = Scene()
        self.mesh = vtk.vtkXMLPolyDataReader(file_name=str(DATA / "blade.vtp"))()
        self.xyz = vtk_to_numpy(self.mesh.GetPoints().GetData())
        self.pressure = vtk_to_numpy(self.mesh.GetPointData().GetScalars())
        self.axial = (self.xyz[:, 2] - self.xyz[:, 2].min()) * 1000
        lut = vtk.vtkColorTransferFunction()
        for value, rgb in [
            (126, (0.11, 0.26, 0.54)),
            (136, (0.10, 0.60, 0.74)),
            (146, (0.63, 0.86, 0.72)),
            (154, (0.96, 0.77, 0.41)),
            (161, (0.91, 0.36, 0.24)),
        ]:
            lut.AddRGBPoint(value, *rgb)
        mapper = vtk.vtkPolyDataMapper(input_data=self.mesh, lookup_table=lut)
        mapper.UseLookupTableScalarRangeOn()
        self.blade = actor(self.scene, mapper, (1, 1, 1))
        self.overlay = vtk.vtkPolyDataMapper()
        self.overlay.ScalarVisibilityOff()
        self.markers = actor(self.scene, self.overlay, AMBER)
        self.markers.GetProperty().SetPointSize(8)
        self.markers.GetProperty().RenderPointsAsSpheresOn()
        self.markers.PickableOff()
        self.scene.frame((0.28, 1, 0.9), (1, 0, 0))
        self.picker = vtk.vtkPointPicker(tolerance=0.015)
        self.picker.PickFromListOn()
        self.picker.AddPickList(self.blade)
        self.scene.window.GetInteractor().AddObserver(
            "LeftButtonPressEvent", self.pick, 1
        )
        self.chart = None
        self.selection = []
        self.set_selection([])

    def pick(self, interactor, _):
        x, y = interactor.GetEventPosition()
        if self.picker.Pick(x, y, 0, self.scene.view.renderer):
            self.set_selection([self.picker.GetPointId()])

    def set_selection(self, ids):
        self.selection = np.asarray(ids, dtype=int)
        points, verts = vtk.vtkPoints(), vtk.vtkCellArray()
        for index in self.selection:
            i = points.InsertNextPoint(self.xyz[index])
            verts.InsertNextCell(1)
            verts.InsertCellPoint(i)
        mesh = vtk.vtkPolyData(points=points, verts=verts)
        self.overlay.SetInputData(mesh)
        count = len(self.selection)
        if count:
            values = self.pressure[self.selection]
            value = (
                f"{values[0]:.1f} kPa"
                if count == 1
                else f"{values.min():.1f}–{values.max():.1f} kPa"
            )
            note = f"{count:,} selected of {len(self.pressure):,} surface nodes"
        else:
            value, note = (
                f"{self.pressure.min():.1f}–{self.pressure.max():.1f} kPa",
                "Full blade pressure range",
            )
        with self.app.state as state:
            state.metric, state.detail = value, note
        if self.chart:
            self.chart.update(self.figure())
        self.scene.update()

    def brush(self, ids):
        # Plotly emits an empty selection as it redraws the selected markers.
        if ids:
            self.set_selection(ids)

    def figure(self):
        fig = go.Figure(
            go.Scattergl(
                x=self.axial.tolist(),
                y=self.pressure.tolist(),
                mode="markers",
                marker=dict(size=4, color="#238c8a", opacity=0.65),
                selectedpoints=self.selection.tolist() if len(self.selection) else None,
                selected=dict(marker=dict(color="#c45316", size=7)),
                unselected=dict(marker=dict(opacity=0.22)),
                hovertemplate="%{x:.1f} mm · %{y:.1f} kPa<extra></extra>",
            )
        )
        fig.update_layout(
            dragmode="select",
            selectdirection="any",
            height=242,
            margin=dict(l=46, r=14, b=44, t=10),
            paper_bgcolor="#faf9f5",
            plot_bgcolor="#faf9f5",
            font=dict(color="#304747", size=11),
            xaxis_title="Axial position (mm)",
            yaxis_title="Pressure (kPa)",
            xaxis_gridcolor="#dadfd7",
            yaxis_gridcolor="#dadfd7",
        )
        return fig

    def stage(self):
        viewport(self.scene, "First stator · pressure field", "blade")

    def controls(self):
        html.H3("Pressure profile")
        with html.Div(style="height:242px"):
            self.chart = plotly.Figure(
                self.figure(),
                display_mode_bar=False,
                responsive=True,
                selected=(self.brush, "[$event.points.map(p => p.pointNumber)]"),
                click=(self.set_selection, "[[$event.points[0].pointNumber]]"),
            )
        html.Button("Clear selection", click=lambda: self.set_selection([]))
