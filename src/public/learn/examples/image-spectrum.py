"""Remove a periodic stripe pattern by zeroing a conjugate pair in the 2D FFT."""

import argparse
import matplotlib.pyplot as plt
import numpy as np
from vtkmodules.util.vtkConstants import VTK_DOUBLE
from vtkmodules.vtkImagingCore import vtkImageCast
from vtkmodules.vtkIOImage import vtkPNGReader
from vtkmodules.vtkImagingFourier import vtkImageFFT, vtkImageRFFT

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--period", type=int, choices=(8, 16, 32), default=16)
parser.add_argument("--notch", type=int, choices=(0, 32, 64, 128), default=64, help="cycles across image, 0 disables")
args = parser.parse_args()

image = vtkPNGReader(file_name="masonry.png")()
width, height, _ = image.dimensions
original = np.asarray(image.point_data.scalars).reshape(height, width)
striped = original + 40 * np.cos(2 * np.pi * np.arange(width) / args.period)
signal = vtkImageCast(output_scalar_type=VTK_DOUBLE)(image)
np.asarray(signal.point_data.scalars)[:] = striped.ravel()
spectrum = vtkImageFFT()(signal)
coefficients = np.asarray(spectrum.point_data.scalars).reshape(height, width, 2)
log_amplitude = np.log1p(np.linalg.norm(coefficients, axis=2))
if args.notch:
    coefficients[0, [args.notch, -args.notch]] = 0
    spectrum.point_data.scalars.Modified()
inverse = vtkImageRFFT()(spectrum)
restored = np.asarray(inverse.point_data.scalars)[:, 0].reshape(height, width)
error = np.sqrt(np.mean((restored - original) ** 2))
print(f"Stripe peaks at ±{width // args.period} cycles · RMS error {error:.3f}")

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
axes[0].imshow(striped, cmap="gray", origin="lower", vmin=0, vmax=255)
axes[1].imshow(np.fft.fftshift(log_amplitude), cmap="gray", origin="lower")
axes[2].imshow(restored, cmap="gray", origin="lower", vmin=0, vmax=255)
for ax, title in zip(axes, ["Added stripes", "Log spectrum", "After notch"]):
    ax.set_title(title)
    ax.axis("off")
fig.tight_layout()
plt.show()
