import vtk

from scene import DATA, Scene, actor, choices, viewport


class Shading:
    title = "What makes a cow look smooth?"
    discipline = "Rendering"
    description = (
        "Test whether a smooth silhouette and a smooth highlight tell the same story."
    )
    instruction = "Predict where the large triangles are. Rotate the cow under the light, switch to flat shading, then reveal the edges."
    source = "VTK User’s Guide · BYU cow mesh"

    def __init__(self, app):
        self.app, self.scene = app, Scene()
        cow = vtk.vtkBYUReader(geometry_file_name=str(DATA / "cow.g"))()
        mesh = vtk.vtkQuadricDecimation(target_reduction=0.82)(
            vtk.vtkTriangleFilter()(cow)
        )
        self.count = mesh.GetNumberOfPolys()
        normals = vtk.vtkPolyDataNormals(splitting=False)(mesh)
        mapper = vtk.vtkPolyDataMapper(input_data=normals, scalar_visibility=False)
        self.cow = actor(self.scene, mapper, (0.83, 0.47, 0.27))
        self.cow.GetProperty().SetSpecular(0.48)
        self.cow.GetProperty().SetSpecularPower(26)
        self.cow.GetProperty().SetEdgeColor(0.18, 0.12, 0.09)
        self.scene.frame((0.33, 0.18, 1), (0, 1, 0))
        app.state.update(dict(shading="smooth", edges="hidden", light="on"))
        app.state.change("shading", "edges", "light")(self.refresh)
        self.refresh("smooth", "hidden", "on")

    def refresh(self, shading, edges, light, **_):
        prop = self.cow.GetProperty()
        if shading == "smooth":
            prop.SetInterpolationToPhong()
        else:
            prop.SetInterpolationToFlat()
        prop.SetLighting(light == "on")
        prop.SetEdgeVisibility(edges == "shown")
        self.app.state.metric = f"{self.count:,} triangles"
        self.app.state.detail = "The mesh stays fixed through every lighting change."
        self.scene.update()

    def stage(self):
        viewport(self.scene, "Surface study", "cow")

    def controls(self):
        choices(
            "Normals", "shading", [("smooth", "Smooth"), ("flat", "Flat")], "smooth"
        )
        choices(
            "Triangle edges",
            "edges",
            [("hidden", "Hidden"), ("shown", "Reveal")],
            "hidden",
        )
        choices("Lighting", "light", [("on", "Lit"), ("off", "Unlit")], "on")
