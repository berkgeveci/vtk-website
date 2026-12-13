"""Select car records and draw them against the full table on four axes."""

import argparse
import json
from pathlib import Path

import numpy as np
import vtkmodules.vtkInteractionStyle
import vtkmodules.vtkRenderingContextOpenGL2
import vtkmodules.vtkRenderingFreeType
import vtkmodules.vtkRenderingOpenGL2
from vtkmodules.util.execution_model import select_ports
from vtkmodules.util.numpy_support import numpy_to_vtkIdTypeArray
from vtkmodules.vtkChartsCore import vtkChartParallelCoordinates
from vtkmodules.vtkCommonDataModel import vtkSelection, vtkTable
from vtkmodules.vtkFiltersExtraction import vtkExtractSelection
from vtkmodules.vtkViewsContext2D import vtkContextView

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--mpg", type=float, default=30)
parser.add_argument("--weight", type=float, default=2500, help="maximum weight in pounds")
args = parser.parse_args()

data = json.loads(Path("cars.json").read_text())
names = [row[0] for row in data["rows"]]
values = np.array([row[1:] for row in data["rows"]])
fields = data["columns"][1:]
table = vtkTable()
for j, name in enumerate(fields):
    table.row_data[name] = values[:, j].copy()

ids = np.flatnonzero((values[:, 0] >= args.mpg) & (values[:, 1] <= args.weight))
row_ids = numpy_to_vtkIdTypeArray(ids.astype(np.int64), deep=True)
selection = vtkSelection(field_type="ROW", content_type="INDICES", selection_list=row_ids)
extract = vtkExtractSelection()
selection >> select_ports(1, extract)
selected = extract(table)
rows = selected.row_data["vtkOriginalRowIds"] if selected.number_of_rows else []
print(f"{len(rows)} of {len(values)} cars")
for i in rows:
    print(names[i])

# The chart and the extraction use the same row selection.
chart = vtkChartParallelCoordinates()
plot = chart.GetPlot(0)
plot.input_data = table
plot.selection = row_ids
view = vtkContextView()
view.scene.AddItem(chart)
view.render_window.size = (900, 500)
view.render_window.window_name = "Car records in parallel coordinates"
view.renderer.background = (1, 1, 1)
view.render_window.Render()
view.interactor.Start()
