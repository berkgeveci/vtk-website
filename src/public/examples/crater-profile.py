"""Plot an elevation profile or histogram for Mount St. Helens."""

from argparse import ArgumentParser

import numpy as np
from vtkmodules.vtkChartsCore import vtkAxis, vtkChart, vtkChartXY
from vtkmodules.vtkCommonDataModel import vtkTable
from vtkmodules.vtkFiltersCore import vtkProbeFilter
from vtkmodules.vtkFiltersSources import vtkLineSource
from vtkmodules.vtkFiltersStatistics import vtkExtractHistogram
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkIOXML import vtkXMLImageDataReader
from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
from vtkmodules.vtkViewsContext2D import vtkContextView
import vtkmodules.vtkInteractionStyle
import vtkmodules.vtkRenderingContextOpenGL2
import vtkmodules.vtkRenderingFreeType
import vtkmodules.vtkRenderingOpenGL2


def profile(grid, north):
    west, east, south, top, z, _ = grid.bounds
    if not 0 <= north <= top - south:
        raise ValueError(f"Choose a distance between 0 and {top - south:g} m north")
    intervals = grid.dimensions[0] - 1
    y = south + north
    line = vtkLineSource(point1=(west, y, z), point2=(east, y, z), resolution=intervals)
    samples = (line >> vtkProbeFilter(source_data=grid))()

    table = vtkTable()
    table.row_data["Distance east (m)"] = np.linspace(0, east - west, intervals + 1)
    table.row_data["Elevation"] = samples.point_data["Elevation"]
    return table


def chart_view(table):
    # region chart
    view = vtkContextView()
    chart = vtkChartXY()
    view.scene.AddItem(chart)

    curve = chart.AddPlot(vtkChart.LINE)
    curve.SetInputData(table, "Distance east (m)", "Elevation")
    curve.SetColor(18, 116, 127, 255)
    curve.width = 3
    chart.GetAxis(vtkAxis.BOTTOM).SetTitle("Distance east (m)")
    height = chart.GetAxis(vtkAxis.LEFT)
    height.SetTitle("Elevation (m)")
    height.SetBehavior(vtkAxis.FIXED)
    height.SetRange(1000, 2600)
    # endregion chart
    return view


def histogram_view(grid):
    bins = vtkExtractHistogram(
        bin_count=16, use_custom_bin_ranges=True, custom_bin_ranges=(1000, 2600),
        input_arrays={0: ("Elevation", "points")},
    )
    table = bins(grid)
    view = vtkContextView()
    chart = vtkChartXY(bar_width_fraction=1)
    view.scene.AddItem(chart)
    bars = chart.AddPlot(vtkChart.BAR)
    bars.SetInputData(table, "bin_extents", "bin_values")
    bars.SetColor(18, 116, 127, 255)
    chart.GetAxis(vtkAxis.BOTTOM).SetTitle("Elevation (m)")
    chart.GetAxis(vtkAxis.LEFT).SetTitle("Number of grid points")
    for side in (vtkAxis.BOTTOM, vtkAxis.LEFT):
        axis = chart.GetAxis(side)
        axis.GetLabelProperties().SetFontSize(15)
        axis.GetTitleProperties().SetFontSize(17)
    return view


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("grid", help="path to st-helens-crater.vti")
    parser.add_argument("--north", type=float, default=2400, help="meters from the southern edge")
    parser.add_argument("--histogram", action="store_true", help="count elevations over the full grid")
    parser.add_argument("--png", help="save the chart to a PNG file")
    args = parser.parse_args()
    grid = vtkXMLImageDataReader(file_name=args.grid)()
    if not grid.number_of_points:
        parser.error("could not read the elevation grid")
    view = histogram_view(grid) if args.histogram else chart_view(profile(grid, args.north))
    window = view.render_window
    window.size = (680, 360)
    window.window_name = "Mount St. Helens"
    if args.png:
        window.off_screen_rendering = True
    window.Render()
    if args.png:
        pixels = vtkWindowToImageFilter(input=window)
        vtkPNGWriter(file_name=args.png, input_connection=pixels.output_port).Write()
    else:
        view.interactor.Start()
