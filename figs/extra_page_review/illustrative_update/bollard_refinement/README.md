# Refining a path around a bollard

[Horizontal layout in Canva](https://www.canva.com/design/DAHcCMlYgkE/8oIsFPJLezKYKkZ62i_nJw/edit#6) · [Editable SVG](bollard_refinement.svg) · [Print PDF](bollard_refinement.pdf) · [Preview](bollard_refinement.png)

The camera and clearance panels use the recorded Amsterdam_3 frame 000657, sampled goal 1, bollard surface point, and 2 cm ESDF cells documented in the [scene record](../scene.json). The maps show robot forward to the right and camera right down the page. Clearance equals signed distance minus the 0.50 m robot radius. The four close-ups share the exact crop boxed in the overview.

The dashed straight candidate and four updates are authored illustrations. Each path contains 16 positions including the fixed origin and fixed endpoint. The renderer applies one quarter, one half, three quarters, and the full authored lateral displacement to the same candidate. Repeated yellow markers identify the same interior waypoints across the close-ups. The starting path, fixed endpoint, and four illustrated updates are specific to this drawing.

From the repository root, run `.venv/bin/python figs/extra_page_review/illustrative_update/bollard_refinement/render.py`. An optional `--canva-pdf PATH` outlines the serif lettering for Canva import. The SVG master keeps the text editable.

## Forward-up layout

[Forward-up figure in Canva](https://www.canva.com/design/DAHcCMlYgkE/8oIsFPJLezKYKkZ62i_nJw/edit#1) · [Editable SVG](forward_up.svg) · [Print PDF](forward_up.pdf) · [Preview](forward_up.png)

The portrait camera crop and the full path stand beside four equal-scale close-ups. All five maps use the same orientation, with robot forward pointing up and camera right pointing right. The outline in the full map marks the exact extent of each close-up. This layout uses the horizontal layout’s scene and goal. Its authored GEAR path follows the warmer part of the ESDF on approach before bending to camera right beside the bollard. The four close-ups use the same waypoint series as the overview. Add `--forward-up` to the render command to rebuild this layout.

### Editable Canva lettering

[Editable Canva source](https://www.canva.com/d/omDKbWUmSx8NtfS) · [PowerPoint import](forward_up_editable.pptx)

For Canva lettering, use the PowerPoint import. It creates an independent native text box for each of the 15 SVG labels, including the panel headings, update labels, and five legend entries. The panels are 346 px tall with 4 px gutters. The three headings sit immediately below their panels, followed by the five legend entries centered in one row. The [figure caption](forward_up_caption.txt) is also in the presentation notes. Typography follows [2 GEAR Pipeline](https://www.canva.com/design/DAHb5WouoYM/edit): Times New Roman with regular-weight titles and map labels, bold panel headings, and near-black ink. The maps share the pipeline’s orange current path, gold waypoints, and blue–red ESDF scale. Sand tags identify the four updates. The caption carries the figure title and identifies the paths as hand-drawn. After rendering the forward-up SVG, run `.venv/bin/python figs/extra_page_review/illustrative_update/bollard_refinement/editable_text.py` with `python-pptx` and `skia-pathops` available to the interpreter.
