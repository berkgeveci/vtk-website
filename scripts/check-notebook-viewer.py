"""Check frame forwarding from a scientific view without starting JupyterLab."""

import asyncio
from pathlib import Path
from runpy import run_path
from unittest import IsolatedAsyncioTestCase, main
from unittest.mock import AsyncMock, patch

import vtkmodules.vtkRenderingOpenGL2
from trame.app import TrameApp
from trame.widgets.vtk import VtkRemoteView
from vtkmodules.vtkViewsScivis import vtkScivisView


class NotebookViewerTest(IsolatedAsyncioTestCase):
    async def test_render_and_redisplay(self):
        helper = Path(__file__).resolve().parents[1] / "src/public/learn/examples/vtk_view.py"
        Viewer = run_path(str(helper))["Viewer"]
        scene = vtkScivisView()
        window = scene.render_window
        self.addCleanup(window.Finalize)
        frames = []

        def capture(widget):
            frames.append(widget)
            window.Render()  # Trame can render again while capturing the frame.

        with (
            patch.object(TrameApp, "display_cell", new_callable=AsyncMock),
            patch.object(VtkRemoteView, "update", capture),
        ):
            first = Viewer(scene)
            await first.display_cell()
            scene.Render()
            scene.Render()
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            self.assertEqual(len(frames), 1)

            scene.Render()  # Leave a frame queued on the old observer.
            second = Viewer(render_window=window)
            await second.display_cell()
            second.update()
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            self.assertEqual(len(frames), 2)
            self.assertIsNot(frames[0], frames[1])


if __name__ == "__main__":
    main()
