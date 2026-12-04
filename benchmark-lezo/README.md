# Benchmark Lezo

[Українською](README.uk.md) · [All contributions](../README.md) · [Chronology](CHRONOLOGY.md) · [Direct merges](MERGED.md)

Lezo records an open-source engineering marathon. The public trace starts in October, before the two timed submission series in November. The timeline continues through review, revised tests, closures, merges and follow-up work. Each public PR is one entry, even when it took several revisions to reach a decision.

## The public record

| Period | What the record shows |
| --- | --- |
| **20 October–3 November** | Earlier submissions establish the starting point. The [chronology](CHRONOLOGY.md#october-2026) begins on 20 October, followed by the early [November](CHRONOLOGY.md#november-2026) entries. |
| **4 November · first series** | 20 submissions across 18 projects. **4 h 57 min 10 s** between the first and last GitHub creation times. |
| **4–5 November · second series** | 35 submissions across 24 projects. **17 h 42 min 49 s** between the first and last creation times. 34 remain present in both published snapshots. |
| **5–26 November · review and follow-up** | Maintainers merged changes, requested smaller tests, and chose alternative implementations in some cases. The original snapshot has **153** public PRs in **91** repositories, including **29** direct merges. |
| **26 November–4 December · refreshed outcomes** | The archive reconciles to **170** visible PRs and **47** direct merges. Five later Warrant submissions merged. POT #909 and Nevergrad #1728 moved from open to merged. Qdrant #1654 closed without a direct merge. CuriousBenchmarks merged all eleven audit proposals. [Case and audit](../curiousbenchmarks/README.md) [Change since the original snapshot](CHRONOLOGY.md#since-26-november-2026) |

Submission spans are elapsed time on GitHub, including pauses and parallel work. The snapshot describes public upstream activity and has no model-performance ranking. Author PRs that became unavailable in the original measurement remain outside the visible counts. [Original measurements and closure notes](history/2026-11-26/PR_LOG.md) · [Method in Ukrainian](METHOD.md)

## Selected engineering work

- **NVIDIA Warp.** Wider intermediates restore representable `float16` gradients of `atan2`. The pull request records CPU and CUDA checks. [Warp #2245](https://github.com/NVIDIA/warp/pull/2245)
- **ONNX IR.** The same selected tests were run on the parent and merged production revisions. The signed-zero cases account for two failures before the change, followed by 14 passing tests after it. [ONNX IR #531](https://github.com/onnx/ir-py/pull/531) · [Replay](onnx-ir-replay.md)
- **TensorLy.** FISTA no longer stops early when opposing updates cancel in the stopping criterion. [TensorLy #701](https://github.com/tensorly/tensorly/pull/701)
- **llama-cpp-python.** Disk cache eviction removes the oldest entries one at a time until the cache fits its limit. [llama-cpp-python #2400](https://github.com/abetlen/llama-cpp-python/pull/2400)

## Other upstream outcomes

The **BoTorch** fix landed as a separate patch-equivalent commit on the upstream branch. The author PR was closed. [BoTorch #3542](https://github.com/meta-pytorch/botorch/pull/3542) · [Upstream commit](https://github.com/meta-pytorch/botorch/commit/e9fc749193fcf83d3e0c1b7d6c19665b7f091fc7)

Maintainers also recorded contributions to their own merged fixes in **Instructor**, **TensorDict** and **Prime Intellect**. The original journal links the acknowledgement and the landed changes for each case. [Closure outcomes](history/2026-11-26/PR_LOG.md#closure-outcomes)

## Recompute the record

The two JSON snapshots preserve the observed dates and PR identities. The earlier account label is shown under its current public name. Latest states were matched by URL across GitHub's paginated GraphQL and REST search results. The latest table retains the original closure notes through the dated archive.

```sh
python3 -B benchmark-lezo/history/2026-11-26/measure.py --check
python3 -B tools/build.py --check
```
