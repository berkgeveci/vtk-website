"""Fit a rigid registration and check it against a held-out landmark."""

import numpy as np
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonTransforms import vtkLandmarkTransform

# Each row is the same landmark measured in two coordinate systems.
source = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
target = np.array([[2, 3, 4], [2, 4, 4], [1, 3, 4], [2, 3, 5]], dtype=float)
registration = vtkLandmarkTransform(
    source_landmarks=vtkPoints(data=source), target_landmarks=vtkPoints(data=target),
    mode="rigidbody",
)

checkpoint = (1, 2, 3)
measured = np.array([0, 4, 7])
predicted = np.array(registration.TransformPoint(checkpoint))
print("Predicted target:", np.round(predicted, 6).tolist())
print(f"Distance to measured target: {np.linalg.norm(predicted - measured):.6f}")
