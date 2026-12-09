"""Extract an isosurface one slab per MPI rank and report the triangle counts."""

from argparse import ArgumentParser

from mpi4py import MPI
from vtkmodules.vtkCommonExecutionModel import vtkStreamingDemandDrivenPipeline
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D
from vtkmodules.vtkIOXML import vtkXMLImageDataReader


def read_slab(reader, extent, first, last):
    # The upper point plane of this slab is the lower point plane of the next.
    request = (*extent[:4], first, last)
    if not reader.UpdateExtent(request) or reader.output.extent != request:
        raise RuntimeError(f"Could not read image extent {request}")
    return reader.output


def contour(image):
    surface = vtkFlyingEdges3D(contour_values=[77.5], input_arrays={"scalars": "Intensity"},
                              compute_scalars=False, compute_normals=False)
    return surface(image)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("scan", help="path to knee-scan.vti")
    parser.add_argument("--cuts", nargs="+", type=int, help="interior z-plane indices, in order")
    args = parser.parse_args()
    comm = MPI.COMM_WORLD
    reader = vtkXMLImageDataReader(file_name=args.scan)
    reader.UpdateInformation()
    extent = reader.GetOutputInformation(0).Get(vtkStreamingDemandDrivenPipeline.WHOLE_EXTENT())
    if not extent or extent[5] <= extent[4]:
        parser.error("could not read a 3D image")
    zmin, zmax = extent[4:]
    if args.cuts is None:
        edges = [zmin + i * (zmax - zmin) // comm.size for i in range(comm.size + 1)]
    else:
        edges = [zmin, *args.cuts, zmax]
    if len(edges) != comm.size + 1 or any(a >= b for a, b in zip(edges, edges[1:])):
        parser.error("each rank needs one nonempty slab, with cuts strictly inside the image")

    # region parallel
    first, last = edges[comm.rank : comm.rank + 2]
    slab = read_slab(reader, extent, first, last)
    triangles = contour(slab).number_of_polys
    counts = comm.gather(triangles, root=0)
    if comm.rank == 0:
        for rank, count in enumerate(counts):
            print(f"Rank {rank}, z planes {edges[rank]}–{edges[rank + 1]}: {count:,} triangles")
        print(f"Total: {sum(counts):,} triangles")
    # endregion parallel


if __name__ == "__main__":
    main()
