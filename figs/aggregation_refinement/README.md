# Effect of intermediate-path supervision across refinement steps

[Source tables A and B, rows 3–16](https://docs.google.com/spreadsheets/d/130sqiF9Ug4SrJjKQfMb6_QQlN1YzSRCv_nFpcKe46r8/edit#gid=920500625&range=A3:C16), read on 2026-11-30. The accompanying CSV files transcribe these tables.

Panel A shows the percentage of updates that lower geometric energy when both policies are given the same candidate paths. The renderer divides each recorded count by its denominator of 300. Step 1 is the update applied to the initial path.

Panel B shows endpoint distance remaining after each reported number of updates, starting at step 0. Each policy refines its own path from the shared initialization. Lines connect the reported medians. Shading spans the 25th to 75th percentiles across examples, as confirmed by the data provider. Markers indicate the steps present in each table.

Run `.venv/bin/python figs/aggregation_refinement/render.py` from the project root to regenerate the editable SVG, vector PDF and PNG preview.
