# ParaView

ParaView uses VTK to read, process, and render scientific data. Its graphical interface lets you build a pipeline, inspect the result as you change it, and run the same workflow in batch or on a remote compute server.

[Get ParaView](https://www.paraview.org/download/) · [Read the ParaView user guide](https://docs.paraview.org/en/latest/UsersGuide/)

## Find reverse flow ahead of a blunt fin

Water approaching a blunt fin rolls back along the plate and forms a horseshoe vortex. A center section through the simulation shows where the streamwise velocity changes sign.

![A cross section of water approaching the fin, with a gold line tracing the boundary of reverse flow.](/whats-new/blunt-fin-flow.webp)

*VTK rendering of the OpenFOAM center section. Color encodes vorticity, white lines trace the flow, and gold marks where the streamwise velocity crosses zero.*

<script setup>
import { withBase } from 'vitepress'
</script>

<a :href="withBase('/ecosystem/blunt-fin-section.vtu')" download>Download the center-section mesh (.vtu)</a>

1. Open the mesh in ParaView and click **Apply**. Rotate the view until you are looking straight at the section.
2. Color the mesh by **Vorticity**.
3. Select the mesh in the Pipeline Browser and add **Contour**. Set **Contour By** to **Streamwise velocity** and the contour value to **0**. Click **Apply**.
4. Turn the source mesh’s visibility back on so the contour and the vorticity field appear together.

[See the vortex in 3D](/showcases/fin) · [Reproduce the full analysis in Python](/whats-new/#blunt-fin-python)

## Scale up the same workflow

Use ParaView’s client–server mode to work with data on a remote system. ParaView Catalyst can run analysis as a simulation advances, so selected results can be analyzed or written without saving every field at every time step.

[Client–server visualization](https://docs.paraview.org/en/latest/Tutorials/SelfDirectedTutorial/visualizingLargeModels.html) · [ParaView Catalyst](https://docs.paraview.org/en/latest/Catalyst/introduction.html)
