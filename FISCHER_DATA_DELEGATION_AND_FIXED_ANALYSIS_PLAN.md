# Delegation: Fischer quantum-chaos data and code

## Objective and provenance

Inspect and, where feasible, independently reanalyse a small, predefined part of the data underlying Fischer et al., [*Dynamical simulations of many-body quantum chaos on a quantum computer*](https://doi.org/10.1038/s41567-025-03144-9). The [authors’ Figshare record](https://doi.org/10.6084/m9.figshare.29069759) describes raw measurement samples, calibration/noise models, circuit code, plotting and tensor-network simulation code. The user-provided [GitHub release](https://github.com/MIKEAA2020/reality-as-a-whole/releases/tag/paper_data) exposes `paper_data_and_code.zip` (1,454,244,072 bytes). GitHub reports SHA-256 `dc41c46631193e1d34c8bb7202dfa4a7dbc6867cec2e45578384da4cda3715bf`; Figshare reports MD5 `a98770285996bd1a549b954a2178b0d4` for its file with the same name and size. The current sandbox could not download either archive; the reported digests have **not** been checked on actual bytes and matching name/size is not proof of identity. See the [release access note](FISCHER_GITHUB_DATA_RELEASE_ACCESS_STATUS.md).

This plan is fixed **before** the archive is inspected in this session. If actual files do not support an item, report it as unavailable; do not substitute another experiment or tune the question after looking at the results. This is a bounded empirical control relevant to claimed physical structure, not evidence that a processor experiences anything or a proof of emergent time.

## 1. Inventory and safety

- Download the archive in an environment that can reach the release asset, and compute both SHA-256 and MD5. Compare against the two metadata values above; if either mismatches, stop the identity claim and report the computed values and actual source. Hashes are integrity checks, not by themselves proof of authorship. Note release metadata is future-dated relative to this session's trusted date, so do not assume it establishes availability by that date.
- List archive members and compressed/uncompressed sizes before extraction. Check absolute paths, `..` traversal, symlinks and excessive expansion; extract safely into a disposable directory. Read README, environment/dependency specs and relevant scripts before running anything. Do not execute arbitrary setup hooks, upload private data, or grant unnecessary credentials/network access.
- Provide a short index mapping original paths to README, measurements, calibration/noise-model files, plotting scripts and simulation outputs. Record dataset version, relevant per-file hashes, licence and software versions. Say clearly which items are absent.

## 2. First reproducibility check: restricted exact benchmark

Find the **71-qubit dual-unitary** setting at `h=0.05` discussed in Supplementary Fig. S15. Follow the authors' actual conventions for gate order, time index, observable, preparation, noise correction and error bars; do not assume the filenames or data column meanings. Compare the available unmitigated, mitigated, noisy-simulation and analytical reference values at each available time. On the stated dual-unitary range, the paper reports the benchmark `C_n(t)=[cos(2h)]^t` when `n=t`, zero otherwise, under its actual indexing/boundary convention. For `h=.05` and reported time points 0, 7, 14, 21, 28, 35, reference values in that convention are approximately `1, .96554894, .93228476, .90016656, .86915487, .83921156`; verify these against the scripts/paper rather than assuming their array labels align.

First reproduce **one existing plot/table** from the authors' supplied processed outputs. State precisely whether this is merely rerunning their plotting code or independently recomputing the values from raw samples and calibration. Do not claim a reanalysis of raw shots without actually performing it. Flag discrepancies, missing inputs, seeds and any unavailable software. Avoid running the full 91-qubit tensor-network simulations on limited hardware.

## 3. Noise-model discrepancy: distinguish evidence from algebra

If the requisite matched data exist, use the same `h=.05`, 71-qubit point and reported definitions in Supplementary §III G/Fig. S15. Write `U` for the authors-defined unmitigated estimate, `M` for mitigated estimate, `N` for the expected noisy simulation and `E` for the exact reference. Verify what readout corrections and uncertainty treatments each symbol actually contains, and check N and E are nonzero before using ratios. In addition to the authors' absolute relative errors, calculate the signed errors `(M−E)/E` and `(U−N)/N` and the diagnostic

```text
(M−E)/E − (U−N)/N = [M − (E/N)U]/E.
```

This identity is exact algebra. If mitigation were purely the multiplicative transformation `M=(E/N)U`, the two signed relative errors would agree automatically; agreement could then partly reflect the estimator's construction, rather than providing an independent validation. **Do not assume the actual mitigation is multiplicative**: inspect its code and measure the extra term. Unsigned absolute errors discard sign and cannot alone establish equality of signed errors. Report zero-denominator issues, shared-input covariance and whether N was itself calibrated on the same observations.

Where raw sample organization permits, quantify uncertainty preserving the 256 randomized circuit/measurement configurations and their 1,024 shots rather than treating all 262,144 as automatically independent. Use a justified cluster or hierarchical bootstrap, resampling U and M jointly when based on the same observations; note any temporal/drift assumptions. If necessary grouping or raw data are missing, say so and give only the supported processed-data check. Distinguish uncertainty of fit/noise calibration from measurement sampling, and do not claim a held-out test unless calibration and validation are genuinely separated.

## 4. Deliverables to return here

1. A concise **provenance and file inventory**, both computed hashes, exact commands and environment, plus explicit limitations/errors.
2. A small CSV with original paths/column meanings and columns `t, U, M, N, E`, uncertainty columns if supported, and signed/absolute residuals. Preserve units and conventions.
3. The short, inspected extraction/analysis script and a plot or table; indicate which files are from the authors and which you created. Include any license/attribution requirements. Do not add the 1.45 GB archive to Git.
4. A short conclusion distinguishing: paper's claim; what the provided data actually reproduce; independent checks; calibration dependence; and remaining uncertainty. Make no experiential-subject, universal-time, or gravity claim from circuit statistics alone.

Best transfer back: attach or put in the connected Dropbox the report, member listing, relevant README, short script, and small data extract (prefer individually readable files under 25 MB). The current sandbox cannot reach GitHub release-asset redirect hosts; posting another release ZIP will not solve that access restriction. Do not delete or overwrite the source data.

**Dropbox access update:** the shared 1.45 GB ZIP is visible as metadata, but exceeds the connector's 100 MiB download-file limit. Return extracted individual files or a small readable analysis package, not only a link to the ZIP. See [access status](FISCHER_GITHUB_DATA_RELEASE_ACCESS_STATUS.md).

**Shared-folder continuation:** the user-supplied README documents `h_stored=2h_paper`; partial precomputed simulation comparisons and exact remaining data needs are recorded in [the TN benchmark audit](FISCHER_SHARED_TN_BENCHMARK_AND_CONVENTION_AUDIT.md). The raw hardware and mitigation analysis has not yet been performed.

**Raw-file update:** the user shared `kicked_ising_h0.1_71q.pkl`, but at 743,766,875 bytes it exceeds the connector's 100 MiB transfer limit. Split byte-for-byte into 80 MiB parts and supply whole-file and per-part SHA-256s, or produce a small validated non-executable export in an appropriately isolated environment. The original file was not accessed or analyzed in this session.

**Compressed transfer continuation:** the new user-supplied ZIP was retrieved, CRC checked and hashed; the member was statically inspected only in part, not unpickled. See [raw access and safety report](FISCHER_71Q_COMPRESSED_RAW_ACCESS_AND_SAFETY.md). The raw-shot reanalysis and plot remain open.

**Shot-export continuation:** the supplied ZIP member was used directly; an independent original SHA is optional, not a prerequisite. A specialized non-executing static parser exported and structurally checked 13 rows including TREX; the 71-qubit noise generators were also supplied. See [export report](FISCHER_71Q_NONEXECUTING_SHOT_EXPORT.md). The U/M estimator, uncertainty and Fig. S15 reproduction remain open.

**Raw-estimator continuation:** candidate raw and readout-only U values and their statistical limitations are now documented in [the raw-estimator audit](FISCHER_71Q_RAW_ESTIMATOR_AND_TEM_AUDIT.md). The author TEM implementation or processed TEM values are still needed to complete the signed U/M diagnostic.
