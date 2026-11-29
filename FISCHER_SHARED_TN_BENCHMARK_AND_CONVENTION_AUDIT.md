# Fischer shared tensor-network data: first bounded check

## What the shared folder supplied

The user shared an extracted folder. We successfully listed it and retrieved the notebook `README_raw_data.ipynb`, the tensor-network package README, selected Julia source files, and the three small precomputed TN tables `51q_h600_s1500.csv`, `71q_h600_s1500.csv`, and `91q_h600_s1500.csv`. The user's supplied copies and inspected source snippets are retained under [sources/external/fischer_2026_share](sources/external/fischer_2026_share/). The folder root listed **no raw-shot directory**, processed experimental measurement table, or separate mitigation output. Folder visibility is scoped to what was shared, not proof that those files do not exist elsewhere.

For each of the three CSVs and both readmes, the downloaded file's Dropbox block-content hash was calculated and matched the value returned by the folder listing. This checks transfer consistency with that listing, **not** authorship or byte identity with the inaccessible full [Figshare dataset](https://doi.org/10.6084/m9.figshare.29069759). The corresponding SHA-256 hashes used by the executable checks are `23422a7939482b77c1d69fb8a986da7f7a83112f0f69e2b46697f43a7f5d1151` (51q), `cb0d4b749bb65d5d684bf7552201f66a7b92c546b2a85648958a8826cd9f91a6` (71q), `1e25c4855190c2260f68aaf5605f1b50d5cf5161fb01195b838bcc5627807474` (91q), and `de5ae2eba294151ed0de9d3fd0f1f3224381935551b791f4d6371292e5534d23` (raw-data notebook). The original Figshare metadata identifies the dataset as CC BY 4.0 and attributes it to Fischer et al.; the shared copies' identity with that original has not been cryptographically established. The Dropbox modification dates supplied by the tool are later than the session's trusted date, so no claim about availability as of that date follows from those dates.

We read the two README files, selected `heisenberg_noiseless.jl`, `heisenberg_noisy.jl`, `schroedinger_noiseless.jl`, `simulation.jl`, and relevant matching lines of `get_circuit.jl`. We did **not** install Julia packages, execute the supplied code, reconstruct the circuits, read raw shots, reproduce a published experimental plot, or compute calibrated mitigation. The calculation below recomputes a known analytic reference and compares it with **precomputed** supplied simulation output.

## 1. The important factor-of-two convention

The supplied raw-data notebook explicitly says its `h` values are twice the parameter used in the paper: stored `.1,.2,.3` correspond respectively to paper `.05,.10,.15`. The simulation package README lists the same stored h values and identifies b as the X-gate coefficient and h as the Z-gate coefficient. The supplied CSV has columns `type,b,h,steps,bdim,cutoff,val,eentropy,eentropy_IZfilter`. The `0.7854` b label is rounded; we interpret it as the intended dual-unitary `π/4` row from the README's specified grid, but **cannot prove the unrounded generator input from this output alone**. Exact comparison uses the paper's analytic `b=π/4` result. A discrepancy at very small scale can reflect numerical truncation, rounding, conventions or output provenance; it should not be attributed to one cause without the full inputs.

For the paper's dual-unitary case and the stated light-cone range, use its previously described analytic reference `E(t)=cos(2h_paper)^t=cos(h_stored)^t`. For the requested 71-qubit case at paper `h=.05`, the stored h label is `.1` and the deepest table row has `t=35`:

| Quantity | Value |
|---|---:|
| Analytic reference `cos(.1)^35` | 0.8392115601 |
| Precomputed Heisenberg-picture, bond dimension 600 | 0.8392116393 |
| Precomputed Schrödinger-picture, bond dimension 1500 | 0.9822400835 |
| Precomputed noisy Heisenberg value | 0.1464421329 |

The noiseless Heisenberg value differs from the analytic reference by about `7.92×10⁻⁸`; the Schrödinger value differs by about `0.1430`. The noisy value is a *noisy-model simulation*, not an experimental measurement or an ideally expected value; it must not be compared as if it were noiseless. The latter noiseless discrepancy illustrates the supplement's warning that a high bond dimension alone is not a convergence certificate. It is **not** an experimental failure, a result of rerunning the tensor-network code, or a proof of why the approximation differs.

The small shared tables allow 12 analogous deepest-step comparisons (three system sizes × four fields), reproduced in [the generated CSV](verification/fischer_shared_tn_benchmark.csv) by [the independent arithmetic script](verification/fischer_shared_tn_benchmark.py). In this finite table the noiseless Heisenberg values differ from the analytic reference by at most about `1.79×10⁻⁴`; no global error bound or off-dual-unitary convergence is implied. The 91-qubit table's noisy rows for stored `h=.1` end at t=36 rather than t=45; **do not invent the missing t=45 noisy point**.

## 2. What is needed for the planned S15 data check

Supplementary Fig. S15 compares the experimental unmitigated and mitigated estimates with both the simulated noisy and exact references. This shared folder gives us the **two reference kinds**, but not the experimental U and M estimates or per-randomization measurements. The same notebook describes raw inputs patterned like `71_qubits/kicked_ising_h0.1_71q.pkl`, `71_qubits/noise_generators_71q.json`, and `71_qubits/floquet_layers_71q.pkl`. These names are **inferred from its 51-qubit examples**, not verified members of the original ZIP. A listing of the 71-qubit raw-data directory, its sizes and any relevant plotting/mitigation files would let us specify exactly what to transfer.

If the actual 71-qubit pickle is too large for this connection, a trusted independent environment could inspect it and export the relevant stored-h `.1` and `b=π/4` rows, preserving `num_steps`, `num_randomizations`, per-randomization basis strings and count dictionaries, and the TREX calibration rows, to a non-executable JSON or CSV with provenance and hashes. **Pickle deserialization can execute code**: do not load a supplied pickle until its origin and safety are assessed and it can be isolated. Do not invent bootstrap grouping or claim raw-shot replication from the already computed TN table.

The intended signed-error diagnostic in [the fixed delegation plan](FISCHER_DATA_DELEGATION_AND_FIXED_ANALYSIS_PLAN.md) still requires experimental U and M and a convention-matched N and E. We cannot decide whether their observed agreement is substantive or estimator-driven from N and E alone. The current shared files also do not independently verify a measurement, identify subjects or derive felt qualities, and remain an effective-model check rather than a solution to the problem of time.

## 3. Verification

The standard-library [test module](verification/fischer_shared_tn_benchmark_test.py) checks input SHA-256s, the notebook's documented factor-of-two statement, row counts, unique row selection, the 12 analytic comparisons, the 71-qubit numbers and the absent noisy 91-qubit endpoint. Six tests pass. The tests verify this arithmetic and file selection, not the correctness or provenance of the authors' simulations, the source's analytic derivation, or the physics of the wider programme.
