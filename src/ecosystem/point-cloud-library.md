# Point Cloud Library

Point Cloud Library (PCL) processes 3D point clouds from sensors such as depth cameras and laser scanners. Its visualization module uses VTK to display points, color them by a field, and compare results in multiple viewports.

[PCL visualization documentation](https://pcl.readthedocs.io/projects/tutorials/en/latest/visualization.html)

## Compare all laser returns with the ground reference

Buildings and vegetation can obscure the terrain in an airborne laser scan. Comparing the two views with the same camera and elevation colors makes it easier to see which parts of the scan are above ground.

![An all-returns airborne point cloud beside a reference cloud containing only ground points.](/ecosystem/pcl-terrain.webp)

*VTK render of ISPRS terrain sample 11 from PCL’s data repository. The ground-only view uses the benchmark’s reference points.*

Download the two PCD files and open them in PCL’s viewer to inspect the original samples. The ground-filtering tutorial shows how to derive a ground estimate from an input cloud.

[All returns](https://github.com/PointCloudLibrary/data/blob/master/terrain/samp11-utm.pcd) · [Reference ground returns](https://github.com/PointCloudLibrary/data/blob/master/terrain/samp11-utm-ground.pcd) · [PCL ground-filtering tutorial](https://pcl.readthedocs.io/projects/tutorials/en/latest/progressive_morphological_filtering.html)

[Dataset provenance](https://github.com/PointCloudLibrary/data/tree/master/terrain#readme) · [PCLVisualizer tutorial](https://pcl.readthedocs.io/projects/tutorials/en/latest/pcl_visualizer.html)
