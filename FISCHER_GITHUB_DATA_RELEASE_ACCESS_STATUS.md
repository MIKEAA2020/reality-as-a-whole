# Fischer data and code: supplied GitHub release

## What the release identifies

The user provided the [GitHub release](https://github.com/MIKEAA2020/reality-as-a-whole/releases/tag/paper_data). GitHub's release API describes one ZIP asset, [`paper_data_and_code.zip`](https://github.com/MIKEAA2020/reality-as-a-whole/releases/download/paper_data/paper_data_and_code.zip), **1,454,244,072 bytes**, and reports SHA-256 `dc41c46631193e1d34c8bb7202dfa4a7dbc6867cec2e45578384da4cda3715bf`. This is GitHub's metadata, not a digest we computed from downloaded bytes.

The original authors' [Figshare dataset](https://doi.org/10.6084/m9.figshare.29069759) and its [public metadata API](https://api.figshare.com/v2/articles/29069759) describe a file of **exactly the same name and size**, with reported MD5 `a98770285996bd1a549b954a2178b0d4`. Their description says it includes raw measurements, calibration/noise models, main-figure plotting files, circuit construction and tensor-network simulation code. Those descriptions are metadata, not an inspection of the archive. The matching name and size make a connection plausible, but **do not prove byte identity**; the two published digests use different algorithms, and neither was verified against downloaded bytes here. The relevant paper DOI is [10.1038/s41567-025-03144-9](https://doi.org/10.1038/s41567-025-03144-9).

GitHub's API currently reports a 2026-11-28 release timestamp, later than the session's trusted 2026-10-31 date. The release and its metadata have been observed by the tool, but that timestamp does not establish publication as of the trusted date; do not silently use it as contemporaneous historical evidence.

## Extracted-folder continuation

The user subsequently shared an extracted Dropbox folder. Relevant small CSV tables, readmes and selected code were successfully transferred, and the 71-qubit precomputed TN output was compared with the analytic reference in [the shared-data audit](FISCHER_SHARED_TN_BENCHMARK_AND_CONVENTION_AUDIT.md). The folder did not list raw shots or experimental mitigation outputs; that experimental analysis remains open.

## Dropbox follow-up

The user supplied a Dropbox shared link to `paper_data_and_code.zip`. The enabled Dropbox connector successfully returned the filename and **1,454,244,072-byte** size, again matching both published archive listings. This share-link metadata did not include a content hash, so it still does not prove byte identity. The connector refused to read the ZIP because its limit for returned download files is **104,857,600 bytes (100 MiB)**; a temporary link could not be minted because the connected account was not the owner of that share. The Dropbox web preview said the file must be smaller to load there, and direct sandbox access to Dropbox failed. Thus the archive has still not been listed, downloaded, hashed or analyzed here. The tool reported a modification timestamp later than the session's trusted date; no chronology is inferred from it. The shared-link token is deliberately not copied into this public repository.

## What failed and what has not been done

`gh release view` and the public Figshare metadata/page succeeded. The sandbox's `gh release download` and a direct download attempt failed when GitHub redirected the asset to `release-assets.githubusercontent.com` / `objects.githubusercontent.com`, which are outside the available outbound hosts. The page-fetch tool separately returned HTTP 500 on the [GitHub ZIP URL](https://github.com/MIKEAA2020/reality-as-a-whole/releases/download/paper_data/paper_data_and_code.zip). These are access failures in this environment, not claims that the release is broken or unavailable to the user.

The enabled Dropbox search found no filenames matching `paper_data_and_code.zip`, `paper_data`, `29069759`, `Fischer` or `quantum chaos`. It was a filename search, not proof that no related material exists under another name. We could not inspect even the ZIP's member listing, compute an archive checksum, read its README or execute its code, and no data analysis or replication is claimed. The [supplied article and supplement review](FISCHER_2025_SUPPLIED_SUPPLEMENT_ACCESS_FOLLOWUP.md) remains as stated; this metadata discovery does not complete the empirical audit.

## Practical route forward

Extract the ZIP and place the **uncompressed README and a file listing** in a shared Dropbox folder or attach them here. The connected Dropbox tool can read supported text files under its documented limits, but this does not guarantee that large or binary data files can be transferred directly. Once those reveal exact paths and sizes, provide a small relevant analysis script and its corresponding data subset rather than the whole archive initially. Then validate provenance, dependencies and the checksum before running only selected code in an isolated workspace; distinguish plots reproduced from author-provided outputs from independent reanalysis of raw shots. Do not execute uninspected external code, and do not commit the 1.45 GB archive into the Git repository. Alternatively, the full ZIP may be attached if the upload interface accepts its size; access to it is still subject to environment limits.
