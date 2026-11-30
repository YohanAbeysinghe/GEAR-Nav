# Effect of intermediate-path supervision across refinement steps

[Source tables A and B, rows 3–16](https://docs.google.com/spreadsheets/d/130sqiF9Ug4SrJjKQfMb6_QQlN1YzSRCv_nFpcKe46r8/edit#gid=920500625&range=A3:C16), read on 2026-11-30. The accompanying CSV files transcribe these tables.

Panel A shows the percentage of updates that lower geometric energy when both policies are given the same candidate paths. Each held-out frame–goal pair contributes one sampled initial path shared by both policies. At later depths, shared candidates come from a mixture of both policies' rollouts. Both policies update the same candidate, and the proposed paths' energies are scored offline. The renderer divides each recorded count by its denominator of 300. Step 1 is the update applied to the initial path.

Panel B shows endpoint distance remaining after each reported number of updates, starting at step 0. Each policy refines its own path from the shared initialization. Lines connect the reported medians. Shading spans the 25th to 75th percentiles across examples, as confirmed by the data provider. Markers indicate the steps present in each table.

The experiment author confirmed the candidate-path provenance and training protocol on 2026-11-30. Both policies trained for 57,500 optimizer steps from the same pretrained π₀.₅ weights, using matching frame–goal pairs, a global batch size of 16, the same learning-rate schedule, and identical geometric energy terms and weights. The control received labels on sampled initial paths throughout training. Full GEAR-Nav also received labels on intermediate paths. The same control checkpoint was used for paper Table IV and Figure 7. Table IV used 14 updates per plan and 100 trials per policy in each of three Isaac Sim scenarios, with goal reaching and collisions scored separately and minimum clearance averaged over collision-free trials within each scenario before averaging the scenario metrics.

Run `.venv/bin/python figs/aggregation_refinement/render.py` from the project root to regenerate the editable SVG, vector PDF and PNG preview.
