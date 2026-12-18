# trame

[trame](https://trame.readthedocs.io/) lets you build an interactive web application for a VTK pipeline in Python alone. You write the pipeline and the interface in one script, and trame serves it to a browser. There is no JavaScript to write and no separate front end to maintain.

[trame documentation](https://trame.readthedocs.io/) · [trame on GitHub](https://github.com/Kitware/trame) · [Examples](https://github.com/Kitware/trame/tree/master/examples)

Explore airflow and medical imaging applications in the [VTK and trame gallery](/gallery/trame).

## How it works

The VTK pipeline runs in the Python process. trame keeps the application’s state in Python and synchronizes it with the browser: move a slider and the Python variable changes; change the variable and the page updates. The view can show the scene in two ways:

- **Server rendering.** VTK renders on the machine that holds the data and streams images. Use it when the data is large or must stay where it is.
- **Client rendering.** The scene is sent to the browser and drawn there with vtk.js or, through `trame-vtklocal`, with VTK.wasm. Interaction stays smooth on a slow connection.

The same application runs as a desktop-style app on a laptop, as a service on a remote machine, or inside a Jupyter notebook. Interface components come from Vue.js libraries such as Vuetify.

## Render the knee scan in a notebook

The Learn VTK lesson extracts a surface from a knee scan, shows it in a notebook cell, and updates it when you change the isovalue.

[Render a VTK pipeline in Jupyter](/learn/jupyter)

```bash
pip install trame trame-vtk trame-vuetify
```
