# CuriousBenchmarks

[Українською](README.uk.md) · [Contribution record](../README.md) · [Published audit](https://github.com/resonance-null-backend/audits/blob/main/curiousbenchmarks/2026-12-03/README.md)

On 3 December 2026, we reviewed how CuriousBenchmarks executes and compares .NET benchmark workloads. The [audited revision](https://github.com/antomys/CuriousBenchmarks/tree/0c1a59a674a76aa1b99f2582ecdec579aac61bc5) includes LINQ benchmarks that built deferred queries. An enumeration control checked that the intended sort actually read 10,000 keys for 10,000 models.

The audit records eleven findings. The local review accepted the eighth revision, and eleven focused proposals were opened upstream from 21:56:09 through 21:56:40 UTC. The published audit records the reproducibility checks, proposed changes and original CI observation. On 4 December 2026, the maintainer merged **all eleven pull requests** into `master` between 03:10:13 and 03:14:51 UTC. [Current projects and statuses](../benchmark-lezo/CHRONOLOGY.md#december-2026)

## Findings

| Finding | Merged pull request |
| --- | --- |
| F01 · Execute deferred LINQ sorts | [#217](https://github.com/antomys/CuriousBenchmarks/pull/217) |
| F02 · Require matched commit and job for comparisons | [#218](https://github.com/antomys/CuriousBenchmarks/pull/218) |
| F03 · Require complete ratios for the machine ranking | [#219](https://github.com/antomys/CuriousBenchmarks/pull/219) |
| F04 · Handle root-relative URI paths | [#220](https://github.com/antomys/CuriousBenchmarks/pull/220) |
| F05 · Document the fixed-key GroupBy workload | [#221](https://github.com/antomys/CuriousBenchmarks/pull/221) |
| F06 · Describe deferred reads in serializer results | [#222](https://github.com/antomys/CuriousBenchmarks/pull/222) |
| F07 · Build pooled slugs from the written prefix | [#223](https://github.com/antomys/CuriousBenchmarks/pull/223) |
| F08 · Apply reference equality to query builder keys | [#224](https://github.com/antomys/CuriousBenchmarks/pull/224) |
| F09 · Isolate builders and clear state on failure | [#225](https://github.com/antomys/CuriousBenchmarks/pull/225) |
| F10 · Initialize all returned pooled iterator slots | [#226](https://github.com/antomys/CuriousBenchmarks/pull/226) |
| F11 · Use a JsonSrcGen converter per thread | [#227](https://github.com/antomys/CuriousBenchmarks/pull/227) |
