---
aside: false
pageClass: charts-page
description: Move a transect across Mount St. Helens to plot elevation in VTK.wasm, compare it with a histogram of the same terrain, and reproduce both charts in Python.
---

<script setup>
import { withBase } from 'vitepress'
import CraterProfile from '../.vitepress/theme/CraterProfile.vue'
</script>

# 2D charts and plotting

A terrain map shows where a crater wall runs. A line chart tells you how high it rises above the crater floor. VTK can plot values sampled along a path, measurements recorded over time, or the distribution of a field across a mesh.

## Trace a profile across Mount St. Helens {#crater-profile}

Select **Explore profile**, then drag the gold line on the map or move the slider. At **2.40 km** from the southern edge, the profile crosses two steep walls with a lower floor between them. Move south to **1.65 km** to find where the ground between those walls rises to meet the southern rim.

<CraterProfile />

The map covers a 6 km by 4.8 km window of the Mount St. Helens elevation model. For each transect, VTK.wasm samples 201 points at 30 m intervals with `vtkProbeFilter`. A `vtkXYPlotActor` draws their elevation against distance along the line. [View the terrain in 3D](/showcases/st-helens) · [Source elevation model](https://github.com/pyvista/data/blob/master/Data/SainteHelens.dem) · [VTK profile plots](https://vtk.org/doc/nightly/html/classvtkXYPlotActor.html)

## Which elevations are most common?

To see the distribution across the whole map, count the grid points in each 100 m elevation band. The tallest bar contains **4,359 points** between 1,600 m and 1,700 m. Only **105 points** reach 2,500 m or higher. The histogram shows how frequent those high elevations are. The profile and map show where to find them.

<figure class="data-model-figure crater-histogram">
  <img :src="withBase('/capabilities/st-helens-histogram.webp')" width="680" height="360" loading="lazy" alt="Histogram of the crater grid. Counts peak in the 1,600 to 1,700 meter band and taper toward the highest elevations.">
  <figcaption>Each of the 32,361 grid points contributes to one bin. The horizontal axis gives elevation in meters and each bar gives a count of grid points.</figcaption>
</figure>

## Build the charts in Python {#features}

Download the cropped elevation grid and the script. The first command after installation opens the central profile in an interactive desktop chart. The second writes the histogram shown above. Change `--north` to sample another line, in meters from the map’s southern edge.

<a :href="withBase('/examples/crater-profile.py')" download>Download the Python script</a> · <a :href="withBase('/examples/st-helens-crater.vti')" download>Download the crater elevation grid (.vti)</a>

Run in a [VTK 10 Python environment](/getting-started/python#installation) with NumPy installed.

```bash
python crater-profile.py st-helens-crater.vti --north 2400
python crater-profile.py st-helens-crater.vti --histogram --png crater-histogram.png
```

The line plot reads two named columns from a `vtkTable`. Each row pairs a distance with the elevation measured there. A `vtkContextView` hosts the chart. Drag to pan, scroll to zoom, or hover over a sample to read its coordinates. [Tables](https://vtk.org/doc/nightly/html/classvtkTable.html) · [XY charts](https://vtk.org/doc/nightly/html/classvtkChartXY.html)

<<< @/public/examples/crater-profile.py#chart{python}

For the histogram, `vtkExtractHistogram` produces the table directly. The script passes its bin positions and counts to a bar plot. You can also export a desktop chart as SVG or PDF through VTK’s GL2PS exporter. [Histogram filter](https://vtk.org/doc/nightly/html/classvtkExtractHistogram.html) · [Vector export](https://vtk.org/doc/nightly/html/classvtkGL2PSExporter.html)

## Choose a plot for the question {#supported-chart-types}

| Question | Plot |
| --- | --- |
| How does a value change with distance or time? | Overlay **lines** for several profiles or time series. Use a legend to identify each one and a logarithmic axis for values spanning orders of magnitude. |
| Do two measurements vary together? | Plot paired observations as **scatter points**. A **bag plot** outlines the central part of a two-variable distribution. |
| How do groups differ? | Use **bars** for category counts and **box plots** to compare medians and quartiles across groups. |
| How do several parts contribute to a total? | Use a **pie chart** for a single breakdown or a **stacked plot** to follow the contributions over time. |
| Which variables distinguish a group of samples? | A **scatterplot matrix** shows pairs of variables. **Parallel coordinates** draw one line per sample across a sequence of variable axes. |

[Scatterplot matrix](https://vtk.org/doc/nightly/html/classvtkScatterPlotMatrix.html) · [Parallel coordinates](https://vtk.org/doc/nightly/html/classvtkChartParallelCoordinates.html) · [VTK chart examples](https://vtk.org/doc/nightly/html/classvtkContextView.html#details)

## Link a chart selection to geometry {#integration}

Suppose each row in a stress table represents a mesh cell. A reader can select high-stress points in a scatter plot and highlight the corresponding cells in a 3D view. Keep the original cell ID in each row so sorting or filtering the table preserves the correspondence. A shared `vtkAnnotationLink` carries the selection between views, and the application maps the selected rows back to cell IDs. [Linked selections](https://vtk.org/doc/nightly/html/classvtkAnnotationLink.html) · [Picking and selection in VTK](/features/interaction#picking)
