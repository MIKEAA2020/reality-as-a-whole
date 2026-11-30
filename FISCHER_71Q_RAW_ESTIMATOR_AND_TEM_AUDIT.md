# Fischer 71q: raw-shot estimator, readout control, and TEM dependence

## Scope and main result

For the shared 71-qubit, paper-`h=0.05`, `b=π/4` dataset, I computed **candidate local-X unmitigated estimates from the raw shots** and a separate **candidate single-qubit readout-only TREX correction**. These are not the paper's TEM gate-mitigated values, not a reproduction of Fig. S15, and not proof that my estimator precisely matches the authors' implementation. They provide a concrete cross-check and expose what is still needed. See the [complete numerical output](verification/fischer_71q_candidate_estimates.json) and [CSV table](verification/fischer_71q_candidate_estimates.csv); the TEM column is intentionally blank.

The authors' Methods and Supplementary §III D, Eqs. S33–S37 specify X-basis probability **0.8** at the signal qubit and 1/3 on other qubits, not 1/3 everywhere. The paper identifies the light-cone target as `n=t`; the observed X-basis frequencies are highest at indices `0,7,14,21,28,35` respectively, consistent with that identification. Their Supplementary §II C describes single-qubit TREX calibration by division by the corresponding twirled `⟨0|Z|0⟩`. It explicitly discusses this correction for the TEM result; whether and exactly how the authors applied it to every *unmitigated* Fig. S15 point remains unverified, so both candidate variants are shown below.

| t | X settings out of 256 | U: raw local-X | calibration k | U/k: readout-only candidate | N: noisy TN | (U/k−N)/N | E: exact |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0  | 207 | 0.953226 | 0.960602 | 0.992322 | 0.984217 | +0.82% | 1.000000 |
| 7  | 191 | 0.433073 | 0.960678 | 0.450799 | 0.511862 | −11.93% | 0.965549 |
| 14 | 211 | 0.278349 | 0.823959 | 0.337819 | 0.344778 | −2.02% | 0.932285 |
| 21 | 201 | 0.226183 | 0.979790 | 0.230848 | 0.264946 | −12.87% | 0.900167 |
| 28 | 210 | 0.159273 | 0.954178 | 0.166922 | 0.194152 | −14.03% | 0.869155 |
| 35 | 197 | 0.097637 | 0.800194 | 0.122017 | 0.146442 | −16.68% | 0.839212 |

`N` is a precomputed user-supplied noisy Heisenberg TN value at stored `h=0.1`, rounded CSV `b=0.7854`; it is neither a hardware measurement nor a rerun of the noise model. `E=cos(0.1)^t` is the authors' dual-unitary reference under their conventions. These finite data show a negative candidate U/k−N discrepancy at five nonzero depths, but **do not establish its cause or a total model-error significance**. In particular, statistical intervals below omit model calibration, possible convention mismatch, drift, TN approximation and uncertainty in the author implementation. The unmitigated quantity used in S15 may have a different readout convention.

## How the data are decoded and checked

The shared notebook describes the stored informationally complete (IC) labels as 0/1 = Z, 2/3 = X and 4/5 = Y outcomes. A narrowly scoped parser used `pickletools` to examine the **full serialized `IC_shots` section without executing or unpickling it**, then compared every IC dictionary entry and count against the separately exported raw count dictionary and basis at the same row and configuration. All 13 rows, 3,328 configurations, **3,333,534 distinct outcomes**, and **3,407,872 shots** matched. The empirically matched encoding is: IC-axis sequence equals the basis-string sequence, and the IC outcome bit equals the raw bitstring in reverse order XOR `basis[q].islower()`. This is an observed data encoding, not a claim that the notebook's description of upper/lower case alone completely specifies its sign convention. See [cross-check receipt](verification/fischer_ic_crosscheck.json) and `verification/fischer_ic_crosscheck.py`.

The comparison validates the raw-to-IC pairing **within this file** and catches a simple endianness/sign error. It does not independently authenticate the data, show how original circuits were constructed, validate the author implementation, or prove the physical qubit order. Row labels/metadata are read from the serialized pandas layout and notebook rather than from a conventional DataFrame load. Input SHA-256, export-file hashes and the IC cross-check are checked by the estimation script.

For each circuit `c`, let `s_c` be the corrected mean of ±1 X outcomes on its target qubit, if that qubit was measured in X. Following the POVM-dual weighting in S35–S36, I calculate

`U = (1/256) Σ_c 1[basis_c = X] s_c / 0.8`.

For TREX, `k` is the equally weighted mean of corrected Z outcomes for the target qubit over the 256 calibration configurations, each with 1,024 shots; `U/k` is the stated readout-only candidate. This correction is **not** an inversion of gate noise and cannot be substituted for TEM. The output also records the conditional-X mean (divide by the number of selected X settings instead of the design probability); it is a sensitivity diagnostic, not the estimator specified in S36, and can differ when the realized basis frequency differs from 0.8.

## Uncertainty and limitations

The paper describes individual-shot one-standard-error bars for its unmitigated figures and separately supplies Eq. S37 for repeated settings. Here both the individual-shot calculation and a circuit-cluster standard error are reported, because 1,024 shots share a randomly selected basis/twirl. At t=35, for example, U is 0.097637 with naive individual-shot SE 0.00213, versus cluster SE 0.00545 and Eq. S37 value 0.00584. The difference is largely the finite random selection of 197 X settings, which treating all shots as independently randomized overlooks. These are sampling summaries, not a claim about which bars the authors actually plotted.

I also ran 5,000 reproducible bootstrap resamples (seed 2026) of the 256 circuit clusters for each time and the 256 TREX clusters. The same calibration-cluster draw is used for all six target qubits, preserving within-calibration cross-qubit correlation; experiment and calibration clusters are resampled independently. At t=35 the readout-only candidate is **0.1220**, bootstrap SE **0.0069**, and bootstrap 95% interval **[0.1089, 0.1357]**. This interval is conditional on the cluster exchangeability and independence assumptions: calibration and experiment are interleaved in time, their temporal association is unavailable, and the bootstrap does not capture drift, independent model uncertainty or approximation error. No held-out calibration is claimed. The interval is not a full uncertainty budget and does not independently validate the TREX convention.

## What the paper's actual TEM construction implies

The source itself resolves more of the previous methodological question than an assumed scalar model would. Supplementary Eqs. S41–S43 construct a nontrivial compressed inverse-noise/ideal-circuit tensor-network map. The authors explicitly filter the TEM-modified observable to low Pauli weight, and discuss components beyond the dominant rescaled original observable. Thus **actual TEM is not established to be simply `M=(E/N)U`**. On the other hand, the main text says the dominant term is `cO` with `c` roughly the ideal/noisy ratio, while Supplementary §III E explains when additional terms can or cannot be neglected. This makes some alignment of relative errors potentially estimator-driven, but its size is an empirical question.

To see the precise condition, write the TEM-modified observable as `O'=cO+Δ`, and suppose for this algebra that U and N are consistently defined expectation values of O on the experimental and model states. Let `d_exp=Tr(ρ_exp Δ)`, `d_model=Tr(ρ_model Δ)`, `M=cU+d_exp`, and `η=E−(cN+d_model)` (η includes any model-side residual from approximation/definition). For nonzero N and E,

`(M−E)/E − (U−N)/N = [d_exp − (U/N)(d_model+η)]/E`.

The two **signed** relative errors agree identically if the right-hand side vanishes, including in the purely multiplicative special case; no such equality follows in general. Fig. S15 plots **absolute** relative errors, losing sign, so apparent closeness alone cannot identify these terms. The paper's consistency claim is conditional on its estimated errors and noise model; our data do not yet quantify the additional TEM terms or reproduce the figure.

## What is actually needed next

The 71q raw shots, TREX row, noisy TN table and `noise_generators_71q.json` are already available. Other qubit counts are **not needed for this first test**. To reproduce the mitigated comparison and assess whether its alignment is independent or largely built into the estimator, the most useful remaining items in the main ZIP are:

1. The actual **TEM post-processing / estimator and plotting code**, and any processed 71q `h=0.1` (stored convention) unmitigated and TEM values with error bars or per-configuration contributions, if present.
2. The 71q circuit/layer data (the notebook suggests a name like `floquet_layers_71q.pkl`, but its exact filename and presence are not verified), plus any saved TEM-modified observables/maps, compression parameters and configuration/bit-order documentation.
3. A directory listing is enough first if the names are unclear. Do not send 51q or 91q raw files merely to fill this gap. Do not unpickle unknown files just to make a listing.

## Reproduction

`python verification/fischer_ic_crosscheck.py PATH_TO_RAW_PICKLE fischer_71q_export verification/fischer_ic_crosscheck.json` performs the full non-executing check; it takes minutes. `python verification/fischer_71q_candidate_estimates.py fischer_71q_export` calculates the six points and bootstrap. `python -m unittest verification.fischer_71q_candidate_estimates_test -v` tests selected arithmetic and decoding cases. These local computations and checks are not full physical validation. The input pickle and 38 MiB export are not committed; they can be regenerated from the user-supplied ZIP as described in the [export report](FISCHER_71Q_NONEXECUTING_SHOT_EXPORT.md).
