# 3D Slicer

3D Slicer uses VTK to display slices, volumes, and surface models in the same scene. Its Segment Editor lets you label regions in a scan and view them in 3D.

[Get 3D Slicer](https://download.slicer.org/) · [See how Slicer uses VTK](https://slicer.readthedocs.io/en/latest/developer_guide/displayable_managers_overview.html)

## Inspect a knee in slices and in 3D

Moving through the slices shows how the bones change shape across the joint. A 3D view makes it easier to see how the surfaces fit together.

![A VTK rendering of the Visible Woman knee volume with dense structures highlighted in ivory.](/showcase/knee.webp)

*VTK volume rendering of the Visible Woman knee scan. The downloadable volume is the browser demo’s resampled scan in NRRD format.*

<script setup>
import { withBase } from 'vitepress'
</script>

<a :href="withBase('/ecosystem/visible-woman-knee.nrrd')" download>Download the knee scan (.nrrd)</a>

1. Open **Add Data**, select the NRRD file, and load it as a volume.
2. Scroll through the slice views to locate the joint.
3. In **Segment Editor**, add a segment and select **Threshold**. Try a lower bound of **90** with the upper bound at the dataset maximum. The values are the sample’s stored intensities.
4. Click **Apply**, then **Show 3D** to see the selected structures as a surface. Adjust the threshold to see how the choice changes the result.

[Read the Segment Editor guide](https://slicer.readthedocs.io/en/latest/user_guide/modules/segmenteditor.html) · [Explore the same scan in the browser](/whats-new/#knee-scan) · [View the source dataset](https://github.com/pyvista/data/blob/master/Data/vw_knee.slc)
