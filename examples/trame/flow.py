"""Trace two releases through a periodic, diverging velocity field."""
import asyncio

import numpy as np
import vtk
from trame.widgets import html

from scene import AMBER, MINT, Scene, actor, choices, slider, viewport


def trajectories(release, age, frozen=False):
    # dx/dt = 1. Around x=0 the flow deflects either side of the centreline.
    # A transverse, periodic inlet velocity changes which branch a pulse enters.
    y = np.linspace(-0.12, 0.12, 7)
    z = np.linspace(-0.16, 0.16, 7)
    times = np.linspace(0, age, max(2, int(age * 32) + 1))
    paths = np.empty((len(times), len(y), 3))

    def velocity(t, lateral):
        x = -2.4 + t
        phase = release if frozen else release + t
        return 0.85 * np.exp(-(((x + 0.7) / 0.8) ** 2)) * np.sin(
            2.4 * phase
        ) + 1.2 * np.exp(-(((x - 0.5) / 1.2) ** 2)) * np.tanh(3 * lateral)

    for i, t in enumerate(times):
        paths[i] = np.column_stack((np.full_like(y, t - 2.4), y, z))
        if i + 1 < len(times):
            dt = times[i + 1] - t
            mid = y + 0.5 * dt * velocity(t, y)
            y = y + dt * velocity(t + 0.5 * dt, mid)
    return paths


def tubes(paths, radius):
    points, lines = vtk.vtkPoints(), vtk.vtkCellArray()
    for path in paths.transpose(1, 0, 2):
        lines.InsertNextCell(len(path))
        for xyz in path:
            lines.InsertCellPoint(points.InsertNextPoint(xyz))
    data = vtk.vtkPolyData(points=points, lines=lines)
    return vtk.vtkTubeFilter(radius=radius, number_of_sides=10, capping=True)(data)


class Flow:
    title = "Two pulses, one inlet"
    discipline = "Unsteady flow"
    description = "Release the same seven seeds twice and follow them through a periodically deflected flow."
    instruction = "Play the release or scrub time. Mint leaves first, amber one second later. Compare their trails with streamlines traced through a single frozen velocity field."
    source = "Analytic velocity field · midpoint integration"

    def __init__(self, app):
        self.app, self.scene = app, Scene()
        self.playback_task = None
        self.mappers, self.heads = [], []
        for rgb in (MINT, AMBER, (0.64, 0.68, 0.72)):
            mapper = vtk.vtkPolyDataMapper()
            actor(self.scene, mapper, rgb)
            self.mappers.append(mapper)
            dots = vtk.vtkGlyph3DMapper()
            sphere = vtk.vtkSphereSource(radius=0.048)
            dots.SetSourceConnection(sphere.GetOutputPort())
            dots.ScalingOff()
            actor(self.scene, dots, rgb)
            self.heads.append(dots)
        self.app.state.update(dict(clock=4.6, flow_mode="paths", playing=False))
        self.refresh(4.6, "paths")
        cam = self.scene.view.camera
        cam.SetPosition(0.6, -1.1, 9)
        cam.SetFocalPoint(0.2, 0, 0)
        cam.SetViewUp(0, 1, 0)
        cam.ParallelProjectionOn()
        cam.SetParallelScale(3.2)
        self.scene.view.renderer.ResetCameraClippingRange()
        app.state.change("clock", "flow_mode")(self.refresh)

    def refresh(self, clock, flow_mode, **_):
        now = float(clock)
        for idx, release in enumerate((0.0, 1.0, now)):
            frozen = idx == 2
            age = 5.2 if frozen else min(5.2, max(0, now - release))
            visible = age > 0 and (not frozen or flow_mode == "both")
            head = vtk.vtkPolyData()
            if visible:
                path = trajectories(release, age, frozen)
                data = tubes(path, 0.011 if frozen else 0.025)
                if not frozen:
                    pts = vtk.vtkPoints()
                    for p in path[-1]:
                        pts.InsertNextPoint(p)
                    head.SetPoints(pts)
            else:
                data = vtk.vtkPolyData()
            self.mappers[idx].SetInputData(data)
            self.heads[idx].SetInputData(head)
        self.app.state.metric = f"{now:.1f} s"
        self.app.state.detail = "Mint release at 0 s · amber release at 1 s"
        self.scene.view.renderer.ResetCameraClippingRange()
        self.scene.update()

    async def animate(self):
        if self.playback_task:
            self.playback_task.cancel()
            self.playback_task = None
            with self.app.state as state:
                state.playing = False
            return
        task = self.playback_task = asyncio.current_task()
        with self.app.state as state:
            state.clock = 0.0
            state.playing = True
        try:
            for tick in range(1, 63):
                await asyncio.sleep(0.09)
                with self.app.state as state:
                    state.clock = tick / 10
        finally:
            if self.playback_task is task:
                self.playback_task = None
                with self.app.state as state:
                    state.playing = False

    def stage(self):
        viewport(self.scene, "Pulse trajectories", "flow")

    def controls(self):
        slider("Observation time", "clock", 0, 6.2, 0.1, 4.6, " s")
        html.Button("{{ playing ? 'Pause' : 'Play releases' }}", click=self.animate)
        choices(
            "Draw",
            "flow_mode",
            [("paths", "Pathlines"), ("both", "+ Streamlines")],
            "paths",
        )
        html.P(
            "Gray curves show the field frozen at the observation time.",
            v_show="flow_mode === 'both'",
        )
