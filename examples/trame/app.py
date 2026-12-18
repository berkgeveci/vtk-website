"""Run with uv run app.py <exhibit>. Each process serves one interactive session."""
import json
from importlib import import_module
from pathlib import Path

from trame.app import TrameApp
from trame.ui.html import DivLayout
from trame.widgets import html

EXHIBITS = json.loads(Path(__file__).with_name("exhibits.json").read_text())


class Gallery(TrameApp):
    def __init__(self, name=None, server=None):
        super().__init__(server)
        if name is None and len(EXHIBITS) == 1:
            name = next(iter(EXHIBITS))
        if name is None:
            self.server.cli.add_argument("exhibit", choices=EXHIBITS)
            name = self.server.cli.parse_known_args()[0].exhibit
        self.server.enable_module(
            dict(
                serve={"exhibit-style": str(Path(__file__).parent / "style")},
                styles=["exhibit-style/gallery.css"],
            )
        )
        spec = EXHIBITS[name]
        self.exhibit = getattr(import_module(spec["module"]), spec["class"])(self)
        ex = self.exhibit
        self.state.trame__title = ex.title
        with DivLayout(self.server, classes="app-shell") as self.ui:
            with html.Header(classes="mast"):
                html.Span("VTK", classes="wordmark")
                html.Span("trame gallery", classes="collection")
                html.Span(ex.discipline, classes="discipline")
            with html.Main():
                with html.Div(classes="intro"):
                    html.H1(ex.title)
                    html.P(ex.description)
                with html.Div(classes="workspace"):
                    with html.Section(classes="image-panel"):
                        with html.Div(classes="frame"):
                            ex.stage()
                        with html.Div(classes="caption"):
                            html.Span(ex.source)
                            html.Button("Reset camera", click=self.reset_camera)
                    with html.Aside():
                        with html.Div(classes="readout", aria_live="polite"):
                            html.Strong("{{ metric }}")
                            html.Small("{{ detail }}")
                        with html.Div(classes="controls"):
                            ex.controls()
                        html.P(ex.instruction, classes="tip")
        self.initial_camera = ex.scene.view.camera.NewInstance()
        self.initial_camera.DeepCopy(ex.scene.view.camera)

    def reset_camera(self):
        self.exhibit.scene.view.camera.DeepCopy(self.initial_camera)
        self.exhibit.scene.view.renderer.ResetCameraClippingRange()
        self.exhibit.scene.update()


if __name__ == "__main__":
    Gallery().server.start(host="127.0.0.1")
