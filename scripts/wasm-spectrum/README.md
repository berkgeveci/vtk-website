# Build the Fourier lesson

The lesson links the double-precision KissFFT target distributed with VTK. Use Emscripten and a matching WebAssembly build of VTK with `VTK::kissfft` enabled. The checked-in module was built with Emscripten 4.0.20 and VTK revision `81c89d7998`. From the website checkout, run

```sh
emcmake cmake -S scripts/wasm-spectrum -B build/learn-spectrum \
  -DVTK_DIR=/path/to/wasm-vtk/lib/cmake/vtk-9.7 -DCMAKE_BUILD_TYPE=Release
cmake --build build/learn-spectrum
cp build/learn-spectrum/spectrum.{mjs,wasm} src/public/learn/wasm/
```

To check the filter, build the site and run `scripts/check-learn-wasm.py` against its preview URL. The Python lesson uses the full 2D FFT as a reference.
