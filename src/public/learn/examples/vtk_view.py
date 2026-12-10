"""Display a vtkScivisView or vtkRenderWindow in JupyterLab with trame."""

import asyncio
from weakref import WeakKeyDictionary, WeakMethod, finalize

from trame.app import TrameApp
from trame.ui.html import DivLayout
from trame.widgets.vtk import VtkRemoteView
from vtkmodules.vtkRenderingCore import vtkRenderWindow


class Viewer(TrameApp):
    """Display a VTK scene and forward subsequent renders to the same cell."""

    _subscriptions = WeakKeyDictionary()

    def __init__(self, view=None, *, render_window=None):
        if view is not None and render_window is not None:
            raise TypeError("Pass one VTK view or render window.")
        if view is None:
            view = render_window
        self._window = getattr(view, "render_window", view)
        if not isinstance(self._window, vtkRenderWindow):
            raise TypeError("Viewer needs a scientific view or a vtkRenderWindow.")
        self._scene = view
        super().__init__("vtk-notebook")
        with DivLayout(
            self.server, template_name=f"view_{id(self._window)}", style="height: 100vh"
        ) as self.ui:
            self._widget = VtkRemoteView(self._window)

    async def display_cell(self, *, height=450, width=None):
        self._window.off_screen_rendering = True
        self._scene.Render()
        self._connect()
        await super().display_cell(height=height, width=width)

    def _connect(self):
        window = self._window
        previous = self._subscriptions.get(window)
        if previous is not None:
            previous()

        loop = asyncio.get_running_loop()
        update = WeakMethod(self._widget.update)
        active = True
        pending = False

        def publish():
            nonlocal pending
            try:
                send = update() if active else None
                if send is not None:
                    send()
            finally:
                pending = False

        def rendered(caller, event):
            nonlocal pending
            # Keep the callback pending during capture: trame can render the window again.
            if not pending and not loop.is_closed():
                pending = True
                loop.call_soon_threadsafe(publish)

        tag = window.AddObserver("EndEvent", rendered)

        def disconnect():
            nonlocal active
            active = False
            window.RemoveObserver(tag)

        # A redisplay shares the same window stream. Keep one observer per window.
        self._subscriptions[window] = finalize(self._widget, disconnect)

    def update(self):
        """Redraw a displayed scene, including its scientific representations."""
        if self._window in self._subscriptions:
            self._scene.Render()
