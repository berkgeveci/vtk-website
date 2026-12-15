<script setup>
import { withBase } from 'vitepress'
</script>

# See a protein as atoms and ribbons

Which parts of a protein fold back alongside one another? A point at every atom gives a sense of how tightly packed the structure is. A ribbon follows the chain through the same space, so you can trace a strand even where its neighbors lie close by.

![Atom positions and a yellow-and-magenta protein ribbon seen from the same angle.](/learn/figures/protein-ribbons.webp)

## Run it

The Express version requires a VTK build with `vtkmodules.express`.

Save the script and the PDB file in one directory. Close the first window before starting the second command. The December 6, 2026 nightly wheel lacks the representation’s named color-array property. [Python setup](/getting-started/python#installation) · <a :href="withBase('/learn/examples/express/protein-ribbons-express.py')" download>Download protein-ribbons-express.py</a> · <a :href="withBase('/learn/examples/protein-ribbons.py')" download>Download protein-ribbons.py</a> · [Download 2j6g.pdb (199 KiB)](https://gitlab.kitware.com/vtk/vtk-examples/-/raw/0d392f8f7ae714190bba2b787b1a63319892695e/src/Testing/Data/2j6g.pdb?inline=false)

::: code-group

```sh [VTK Express]
python protein-ribbons-express.py --atoms
python protein-ribbons-express.py
```

```sh [VTK pipeline]
python protein-ribbons.py --atoms
python protein-ribbons.py
```

:::

::: code-group

<<< @/public/learn/examples/express/protein-ribbons-express.py{python} [VTK Express]

<<< @/public/learn/examples/protein-ribbons.py{python} [VTK pipeline]

:::

## Follow the fold

The reader has two outputs. Its first contains **2,130 atom positions** and arrays that describe them. The second contains a molecule with atoms and bonds. The pipeline connects the first output to `vtkProteinRibbonFilter`. In Express, `vx.read()` returns both outputs and `atoms.protein_ribbon()` uses the first. The filter uses the chain and secondary-structure information to build **12,480 ribbon cells**.

The point view colors atoms with the reader’s `rgb_colors` array. The ribbon uses the filter’s own `RGB` array. Both hold RGB triplets, so the representation can draw those colors directly. The camera frames the atom bounds in both views.

**Try following a yellow arrow.** Rotate the ribbon until you can see where a strand turns and runs alongside the next one. Switch to the atom view and locate the same region by its outline. [PDB structure 2J6G](https://www.rcsb.org/structure/2J6G) · [VTK Examples protein ribbons](https://examples.vtk.org/site/PythonicAPI/Visualization/ProteinRibbons/)
