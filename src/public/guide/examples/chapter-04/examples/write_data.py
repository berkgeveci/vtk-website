"""Demonstrate writing VTK data to several common file formats."""
import os
import sys
import tempfile

from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkIOGeometry import vtkSTLWriter
from vtkmodules.vtkIOLegacy import vtkPolyDataWriter
from vtkmodules.vtkIOXML import vtkXMLPolyDataWriter

# Generate a simple sphere dataset.
sphere = vtkSphereSource(theta_resolution=20, phi_resolution=20)
sphere.update()

output_dir = tempfile.mkdtemp(prefix="vtk_write_")

# --- XML format (.vtp) — preferred for VTK-to-VTK workflows ---
xml_writer = vtkXMLPolyDataWriter(file_name=os.path.join(output_dir, "sphere.vtp"))
sphere >> xml_writer
xml_writer.Write()
print(f"Wrote {xml_writer.file_name}")

# --- STL format — widely used for 3-D printing and CAD exchange ---
stl_writer = vtkSTLWriter(file_name=os.path.join(output_dir, "sphere.stl"))
sphere >> stl_writer
stl_writer.Write()
print(f"Wrote {stl_writer.file_name}")

# --- Legacy VTK format (.vtk) — simple, human-readable ---
legacy_writer = vtkPolyDataWriter(file_name=os.path.join(output_dir, "sphere.vtk"))
sphere >> legacy_writer
legacy_writer.Write()
print(f"Wrote {legacy_writer.file_name}")

print(f"\nAll files written to {output_dir}")
