# Documentation revisions to Nakano Papers V and VII

Both requested reproducibility revisions were supplied in v1.7.2 on 23 December 2026 and checked on 24 December. The papers remain Journal preprints. Independent expert reports and an editorial decision are pending.

This editorial check used Codex to inspect the revised documents, validate their manifests and compare file bytes. It does not replace either independent expert report. The release resolves to commit [`a04f99336927357a2d22ade6ea7c2fddf12efcf2`](https://github.com/konoha-ily2/packing-optimality-certificates/tree/a04f99336927357a2d22ade6ea7c2fddf12efcf2).

## Paper V: reproducibility guidance

The [technical review](https://github.com/alejandrozu/platonic-packing/issues/252#issuecomment-7981204380) requested a tested fresh-build command with platform and memory guidance. The [author's response](https://github.com/alejandrozu/platonic-packing/issues/252#issuecomment-7988717083) identifies the tested configurations and their measurement limits.

The revised companion provides explicit memory settings and platform notes. It distinguishes measured tests from the untested 16 GB RAM suggestion and qualifies the swap measurements. The platform benchmarks are the author's reported tests; this documentation check did not repeat them.

Exactly four packet members changed: the packet README, the Lean README and their two manifest files. Both updated manifests pass with complete file coverage. All 64 Lean sources, the replay driver, dependency pins, manuscript formats and inner pyramid evidence are byte-identical to the previously reviewed packet. The PDF remains the v1.7.1 manuscript.

| Resource | SHA-256 |
|---|---|
| v1.7.2 companion ZIP | `836be3f6e08515a6976c8fb210301364ed6e978fdae2951e821c72e4536e9033` |
| Unchanged manuscript PDF | `9712b540042dadb7a3b27573a223983224ed94eba39cf1de28aa8879dc8ae720` |
| Unchanged inner pyramid ZIP | `0075fc03a1859bbcb77f0af7b55592e1136629f65349165fc274b4b99b0f46b8` |

The documentation request is addressed. The [completed independent source replay](https://github.com/alejandrozu/platonic-packing/actions/runs/51242873775) and [exact arithmetic replay](https://github.com/alejandrozu/platonic-packing/actions/runs/51240202046) remain applicable to those unchanged inputs.

## Paper VII: executable command formatting

The [technical review](https://github.com/alejandrozu/platonic-packing/issues/254#issuecomment-7981206278) requested literal ASCII hyphens in the executable commands, with matching TeX, PDF and packet hashes. The [author's response](https://github.com/alejandrozu/platonic-packing/issues/254#issuecomment-7988717042) links the revised files.

The TeX difference is confined to putting the two reproducibility commands in a verbatim block. The rendered commands and extracted PDF text preserve the literal `--manifest-only` option. The revised packet manifests match its contents. The inner equality archive is byte-identical to the previously replayed version, and the mathematical TeX is unchanged.

| Resource | SHA-256 |
|---|---|
| v1.7.2 manuscript PDF | `b40957f168a3b5060ccb20e5caaf56643bbb839facd83fe8fe6696c4e3fdb50d` |
| v1.7.2 companion ZIP | `2de75fa5ab8ee8e5c1c88c7f71050a1c6adc546b6a716178ebb4fd3762d84aa4` |
| Unchanged inner equality ZIP | `034673cf9edc8a05810df9a730a6a73a1370d2653ad27863545de7ef325223a0` |

The formatting request is addressed. The [completed equality replay](https://github.com/alejandrozu/platonic-packing/actions/runs/51240202046) remains applicable to the unchanged finite evidence. The equality classification and stability estimates remain analytic arguments, as stated in the manuscript and technical review.
