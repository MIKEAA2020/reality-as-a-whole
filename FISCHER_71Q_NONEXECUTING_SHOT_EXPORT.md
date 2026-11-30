# Fischer 71q: non-executing raw-shot export

**Continuation:** the IC section has subsequently been checked against every exported raw dictionary, and candidate local-X/readout-only estimates have been calculated; see [the estimator audit](FISCHER_71Q_RAW_ESTIMATOR_AND_TEM_AUDIT.md). The statements below describe the original export stage.

## Result

The user-supplied ZIP was retrieved again. I extracted its sole member and made a **non-executing** export from the pickle's serialized data opcodes: no `pickle.load`, no source-provided code or imports, and no pickle-defined global/function/class was executed. Unlike general unpickling, this is a narrowly written, hash-pinned reader for the specific observed format. The user confirmed that the compressed file came directly from the original; an independently supplied original-file SHA-256 is **not necessary to use it**. The computed hashes identify the bytes we processed and support repeatability; they do not authenticate the original authors.

The export succeeded for **13 rows**, each with **256 ordered randomizations of 1,024 shots**: 3,328 configurations and 3,407,872 total shots, including the `trex` row. Six rows (`depth_0`, `depth_7`, `depth_14`, `depth_21`, `depth_28`, `depth_35`) have `b=π/4`; the next six have the specified `b` offsets at step 35; the last is labeled `trex`. Stored `h=0.1` corresponds to paper `h=0.05` for the twelve experiment rows. The calibration row is not assigned a step or fields in the export; the source prefix uses `n/a`. This is an export and structural consistency check, **not an estimator calculation, a physics validation or a plot reproduction**.

Files are under `fischer_71q_export/` in the workspace (38 MiB total, generated data deliberately excluded from Git). There is one `row_XX.jsonl.gz` per original row and `manifest.json`. Each JSONL line contains a **zero-based list position** `circuit_index`, the 71-character `measurement_basis` including case, and a `counts` dictionary mapping 71-bit strings to positive counts. The position preserves pairing/order; it is not claimed to be an independently documented circuit ID. According to the supplied notebook, basis capitalization indicates twirling. `row_12` contains the TREX-labeled counts and bases, **not a computed calibration correction**. The 13 files' hashes and row metadata are also retained in the small committed [export manifest](verification/fischer_raw_export_manifest.json). IC_shots are **not** exported or validated; no conventions for qubit/bit order, twirl inversion or shadow weights should be inferred from serialization alone.

## Input and method

- Downloaded ZIP: 98,568,430 bytes, SHA-256 `0d004dcfb98cb3ad8b359cee3386a51536d69ef3dd1f0865125e5e6bcae86b18`.
- Pickle member: 743,766,875 bytes, SHA-256 `e602c8e7df54d9d84c81897476e7a9bebcca9389101bedcb4d719657c57fdd93`; ZIP CRC verified by reading the member to EOF. ZIP has one simple relative filename and we wrote to a fixed local destination.
- After a prior memory-growing inspection was stopped, a streaming **full opcode inventory** completed without executing objects. It is a structural inventory, not a safety certification. The export reader processes the raw-data portion only and rejects mismatched input hash, unrecognized grammar, wrong shapes, invalid character sets, duplicate outcomes or a shot total other than 1,024.
- `verification/fischer_raw_static_export.py` uses Python `pickletools.genops`, not unpickling; parses the measurement-basis and raw-shots blocks and emits gzip JSONL in source order. Metadata/row labels are mapped from the inspected pandas serialization and the accompanying notebook, not by reconstructing an actual DataFrame. This mapping and its field/bit-order interpretations have not been cross-checked by an independent deserializer. The parser is specialized to this hash and must not be treated as a general-purpose safe pickle reader.
- An independent **post-export** pass `verification/fischer_raw_export_validate.py` reread each gzip, checked its recorded hash, JSON structure, basis/bit widths, positions, counts and totals. It verifies internal consistency, not that the source-to-row mapping or physics meaning is right. [Validation summary](verification/fischer_raw_export_validation.json); five focused synthetic parser tests passed. These tests do not establish the complete correctness of the source dataset.

Reproduce when the original file is available (run in an empty output directory):

```sh
python verification/fischer_raw_static_export.py PATH/TO/kicked_ising_h0.1_71q.pkl EMPTY_OUTPUT_DIRECTORY
python verification/fischer_raw_export_validate.py EMPTY_OUTPUT_DIRECTORY validation.json
python -m unittest verification.fischer_raw_static_export_test -v
```

The large source pickle resides in transient `.arena/fischer_raw/` and may not persist; the compressed Dropbox source can be re-fetched if needed. The generated export is not committed in order to avoid putting a large dataset into Git. Absence of an independently supplied original hash does not block this analysis.

## Newly supplied attachments

`noise_generators_71q.json` is preserved at `sources/external/fischer_2026_share/attachments/noise_generators_71q.json`, SHA-256 `b959851e1d6d03485b6003cf7d477ababeb0e7203b5251c77991e3666f275c49`. It has `even` and `odd` mappings, each with 843 equal-length 71-character Pauli-string keys; all values inspected are finite and nonnegative. This structural observation does **not** establish how the model is calibrated, which qubit ordering is used, or how to apply mitigation. Three supplied `Project*.toml` files are preserved beside it; they identify Julia tensor-network dependencies, not a mitigation estimator. The supplied three CSVs and README are byte-identical to the copies already retained and are not duplicated. None of these attachments is an identified experimental U/M plotting or mitigation implementation.

## Next analytical work

Inspect the supplement and available code for the exact randomized-measurement estimator, bit/qubit order, twirl treatment and TREX calibration, then calculate an unmitigated estimate if those definitions are sufficient. The existing noisy TN data can be compared at matching settings, subject to definitions. A defensible mitigated-versus-exact Fig. S15 reproduction still requires the actual mitigation construction or sufficient documented inputs; do not infer it from the noise coefficients alone. A joint circuit-level uncertainty analysis remains to be done.
