from pathlib import Path

import vtk
from trame.widgets import html, rca

DATA = Path(__file__).resolve().parent / "data"
BG = (0.052, 0.100, 0.125)
MINT = (0.39, 0.88, 0.76)
AMBER = (1.0, 0.64, 0.30)
IVORY = (0.90, 0.85, 0.73)


class Scene:
    def __init__(self):
        self.view = vtk.vtkScivisView(
            background=BG,
            gradient_background=False,
            orientation_axes_visibility=False,
        )
        self.view.scalar_bars.auto_visibility = False
        self.window = self.view.render_window
        self.window.SetOffScreenRendering(True)
        self.handler = None

    def frame(self, direction, up):
        camera = self.view.camera
        camera.SetPosition(*direction)
        camera.SetFocalPoint(0, 0, 0)
        camera.SetViewUp(*up)
        self.view.ResetCamera()
        self.view.Render()

    def mount(self, name):
        area = rca.RemoteControlledArea(name=name, display="image")
        self.handler = area.create_view_handler(self.window, encoder="jpeg")

    def update(self):
        self.view.Render()
        if self.handler:
            self.handler.update()


def actor(scene, mapper, color):
    item = vtk.vtkActor(mapper=mapper)
    item.GetProperty().SetColor(*color)
    scene.view.renderer.AddActor(item)
    return item


def slider(label, key, low, high, step, initial, suffix=""):
    with html.Label(classes="field"):
        with html.Div(classes="field-line"):
            html.Span(label)
            html.Output("{{ " + key + " }}" + suffix)
        html.Input(
            type="range",
            min=low,
            max=high,
            step=step,
            v_model_number=(key, initial),
            raw_attrs=[f'aria-label="{label}"'],
        )


def choices(label, key, options, initial):
    with html.Fieldset():
        html.Legend(label)
        with html.Div(classes="choices"):
            for value, title in options:
                with html.Label():
                    html.Input(
                        type="radio", name=key, value=value, v_model=(key, initial)
                    )
                    html.Span(title)


def viewport(scene, label, name):
    with html.Div(classes="stage"):
        scene.mount(name)
        html.Div(label, classes="stage-label")
