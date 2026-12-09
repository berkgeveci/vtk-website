"""Display a VTK cone in the browser using trame's server-side rendering."""
from trame.app import get_server
from trame.ui.vuetify3 import SinglePageLayout
from trame.widgets import vtk as vtk_widgets, vuetify3 as vuetify
from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkViewsScivis import vtkScivisView

scene = vtkScivisView()
scene.show(vtkConeSource(resolution=30), color="tomato")
scene.ResetCamera()
server = get_server(client_type="vue3")

with SinglePageLayout(server) as layout:
    layout.title.set_text("VTK Cone")
    with layout.content:
        with vuetify.VContainer(fluid=True, classes="pa-0 fill-height"):
            vtk_widgets.VtkRemoteView(scene.render_window)

if __name__ == "__main__":
    server.start()
