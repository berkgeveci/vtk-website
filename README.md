# VTK Website

Welcome to the VTK Website repository! This project contains the source code and assets for the official website of the [Visualization Toolkit (VTK)](https://vtk.org/). **NOT YET PUBLISHED**

## Overview

This repository powers the public-facing website for VTK, an open-source software system for 3D computer graphics, image processing, and visualization. The website provides documentation, downloads, community resources, and news about VTK.

## Features

- Project documentation and guides
- Download links for VTK releases
- Community and support resources
- News and updates about VTK

## Getting Started

1. **Clone the repository:**
    ```sh
    git clone --recurse-submodules https://github.com/Kitware/vtk-website.git
    cd vtk-website
    ```

2. **Install dependencies:**  
    (See `CONTRIBUTING.md` or project-specific instructions.)

3. **Run the development server:**  
    `npm run dev`

## Contributing

Contributions are welcome! Please see the [CONTRIBUTING.md](CONTRIBUTING.md) file for guidelines.

The January 2027 publication tracker records which Python examples work with the public nightly wheels and the local development build. [Python compatibility tracker](qa/january-2027.md)

## VTK and trame gallery

The site build uses Python 3 to bundle the five [trame exhibits](examples/trame/README.md), their data and the turbine notebook. Recordings play on a static deployment. To add live launch buttons, set `VITE_TRAME_EXHIBIT_URLS` at build time to a JSON object mapping exhibit keys (`turbine`, `vessel`, `pulses`, `ct`, `shading`) to their running trame URLs.

## VTK Hall of Fame

The entries are in `src/about/hall-of-fame.md`, with the newest year first. To add a year, put a `## <year> Inductees {#inductees-<year>}` heading above the previous one, then add an entry for each person:

```md
<div class="inductee">

![Photo of First Last](/hall-of-fame/first-last.webp)

### First Last {#first-last}

Role, organization

What they contributed to VTK, with links to the work.

> A quote from them. The page adds the quotation marks.

</div>
```

Save a 4:5 portrait, at least 560 by 700 pixels, as `src/public/hall-of-fame/first-last.webp`. The page shows it in black and white. The photo and the quote are optional. Before publishing, ask each person to approve their photo, blurb and quote. Keep the `{#first-last}` anchor once an entry is published, because other sites may link to it.

`scripts/hall-of-fame-engraving.py` draws the header artwork with VTK.

## License

This repository is licensed under the [Apache-2.0 License](LICENSE).

## Contact

For questions or support, visit the [VTK Discourse forum](https://discourse.vtk.org/) or open an issue.
