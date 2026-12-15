<script setup>
import { withBase } from 'vitepress'
import LearnChartExample from '../.vitepress/theme/LearnChartExample.vue'
</script>

# Remove periodic stripes with a Fourier transform

Add a vertical stripe every 16 pixels to a 1,024-pixel-wide photograph. That gives 64 cycles across the image. A real cosine produces two peaks in the horizontal frequency spectrum, at +64 and −64.

<LearnChartExample kind="spectrum" image="/learn/figures/image-spectrum.webp" alt="The same patch of brickwork before and after removing a pair of Fourier coefficients." />

**Try it in the browser.** Turn the notch off. The resulting stripes give a root-mean-square (RMS) error of **28.284** grayscale units against the original. Remove the ±64 pair and the error falls to **0.040**. Now change the period to 8 pixels. Which frequency pair removes the stripes? The blue curve is the input spectrum’s horizontal centerline on a log scale. Orange marks the selected notch.

## Run it in Python

The Express version requires a VTK build with `vtkmodules.express`.

Save the script and data in the same directory. Install Matplotlib with `python -m pip install matplotlib`. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/image-spectrum-express.py')" download>Download image-spectrum-express.py</a> · <a :href="withBase('/learn/examples/image-spectrum.py')" download>Download image-spectrum.py</a> · <a :href="withBase('/learn/data/masonry.png')" download>Download masonry.png (174 KiB)</a>

::: code-group

```sh [VTK Express]
python image-spectrum-express.py
python image-spectrum-express.py --period 8 --notch 128
```

```sh [VTK pipeline]
python image-spectrum.py
python image-spectrum.py --period 8 --notch 128
```

:::

::: code-group

<<< @/public/learn/examples/express/image-spectrum-express.py{python} [VTK Express]

<<< @/public/learn/examples/image-spectrum.py{python} [VTK pipeline]

:::

## Why a pair?

The real and imaginary components at opposite frequencies are complex conjugates. Zeroing both preserves a real-valued inverse transform. The residual error comes from removing a little of the photograph’s own signal at the same frequency.

Python computes a full 2D transform with `vtkImageFFT` and reconstructs the image with `vtkImageRFFT`. A vertical stripe has zero vertical frequency. The browser computes just that row by transforming the column means with VTK’s KissFFT library in WebAssembly. Subtracting the inverse of the selected pair from each image row gives the same filtered pixels before display rounding.

The input is a lossless grayscale conversion of the masonry photograph. [Source photograph](https://gitlab.kitware.com/vtk/vtk-examples/-/blob/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/masonry-wide.jpg) · [VTK Examples image spectrum](https://examples.vtk.org/site/PythonicAPI/ImageProcessing/VTKSpectrum/)
