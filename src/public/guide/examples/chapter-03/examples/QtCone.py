"""Display a VTK view in a PySide6 window."""
import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from vtkmodules.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor
from vtkmodules.vtkFiltersSources import vtkConeSource
from vtkmodules.vtkViewsScivis import vtkScivisView

app = QApplication(sys.argv)
window = QMainWindow()
window.setWindowTitle("VTK Qt cone")
window.resize(800, 600)
widget = QVTKRenderWindowInteractor(window)
window.setCentralWidget(widget)

view = vtkScivisView(render_window=widget.render_window)
view.show(vtkConeSource(height=3, radius=1, resolution=30), color="tomato")
view.ResetCamera()

window.show()
widget.Initialize()
view.Render()
sys.exit(app.exec())
