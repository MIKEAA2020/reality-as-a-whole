# Fischer 71-qubit raw-file access: compressed transfer and static prefix

**Superseded continuation:** the full static scan and non-executing shot export have now been completed; the separately supplied standalone hash is not required to proceed. See [export report](FISCHER_71Q_NONEXECUTING_SHOT_EXPORT.md). The account below records the earlier state.

## Result and integrity limits

The user supplied a Dropbox ZIP named `kicked_ising_h0.1_71q.pkl.zip`. The Dropbox connector reported 98,568,430 bytes and delivered the ZIP (below its 104,857,600-byte per-file limit). The downloaded ZIP's SHA-256 is `0d004dcfb98cb3ad8b359cee3386a51536d69ef3dd1f0865125e5e6bcae86b18`. Its sole listed member is `kicked_ising_h0.1_71q.pkl`, compressed size 98,568,246 bytes, uncompressed size 743,766,875 bytes, method DEFLATE, CRC-32 `f6557524`. Its member name is a simple relative filename; no paths from the archive were blindly extracted. We streamed that specific member to a fixed disposable path; Python's ZIP reader checked its CRC while reading to EOF. The resulting member's SHA-256 is `e602c8e7df54d9d84c81897476e7a9bebcca9389101bedcb4d719657c57fdd93`.

The byte count agrees with metadata for the previously shared standalone pickle, but **does not establish identical bytes**. No independent SHA-256 for that standalone file, for the original Figshare archive member, or for the ZIP has been supplied. Neither these hashes nor CRC establish authorship. The large raw file is not committed; its local copy is in transient `.arena/fischer_raw/` and may not persist between sessions. The original 1.45 GB archive has still not been downloaded or verified.

## What was actually inspected

No pickle was loaded or executed. `pickletools.genops` was used on a **prefix only**; it parses opcode representations without resolving their referenced objects. The prefix starts with protocol 5 and references pandas `DataFrame`, pandas `BlockManager` and `_unpickle_block`, NumPy `_reconstruct`, `ndarray`, and `dtype`; it contains `STACK_GLOBAL`, `REDUCE`, `NEWOBJ`, and `BUILD` operations. This makes normal unpickling an execution risk, not just a data read. A full-stream static inventory was attempted but stopped after over three minutes as its unique-string counting consumed about 550 MB and continued to grow; it produced no full-file verdict. The bounded prefix results are not a safety certification.

The early serialized data include a 13-element sequence `0, 7, 14, 21, 28, 35, 35, 35, 35, 35, 35, 35, 'n/a'`, 13 occurrences of 256, and floating-point runs including six π/4 values, six offsets from π/4, and twelve values 0.1. Their positions are **consistent with** the fields described in the shared notebook, but have not been reconstructed into a dataframe or independently mapped to rows. The notebook describes `num_steps`, `num_randomizations`, `b_val`, `h_val`, `measurement_bases`, `raw_shots` and `IC_shots`, with a final TREX calibration row in its example. It specifies that stored h is twice the paper h. The notebook example is for 51 qubits, so it alone cannot verify every detail of this file.

## What remains and next steps

No raw-shot estimates, experimental plot, mitigation comparison, confidence intervals or independent reanalysis have been produced. Prefix parsing does not establish correctness or completeness of the file. The available sandbox did not provide `bwrap` or Docker, and `unshare -Urn` was denied, so an isolated deserialization environment has not been established. Full-object unpickling is also likely memory-intensive. Do not run the pickle merely because it came through ZIP or its own checksum matches.

For reliable continuation, obtain (1) the original standalone pickle's SHA-256, so the new member can be compared byte-for-byte with the previously shared file; (2) the 71-qubit `noise_generators_71q.json`, circuit/layer files if required, and the actual estimator/plotting/mitigation code or processed U/M outputs, if present; (3) a safe, validated export preserving step, field, randomization/circuit identifier, basis/twirl, shot counts and calibration, preferably in per-step non-executable files with schema and hashes. Any external conversion of a pickle must itself occur only in an appropriately isolated environment. Even with the shots, reconstruction of the exact estimator and calibration remains a separate task. See [fixed plan](FISCHER_DATA_DELEGATION_AND_FIXED_ANALYSIS_PLAN.md) and [TN comparison](FISCHER_SHARED_TN_BENCHMARK_AND_CONVENTION_AUDIT.md).

## Correction to prior summary

The earlier conversational summary described the Heisenberg–Schrödinger difference as consistent with the supplement's convergence warning. That was only a plausible interpretation, not an established cause for these table entries. The cause, intended estimator equivalence and source-code execution remain unverified; neither a numerical discrepancy nor that wording establishes experimental failure.
