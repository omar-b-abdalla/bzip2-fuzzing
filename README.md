# Fuzzing and coverage analysis of bzip2

SWE 326 (Software Testing) course project, KFUPM, fall 2025 (term 251). A team project by three students; this repository is Omar Abdalla's copy of the team's work.

The course's project description is in [`docs/project-handout.pdf`](docs/project-handout.pdf).

We took `bzip2.c`, the single-file version of the bzip2 compressor, and asked how much of it a greybox fuzzer actually reaches, and why the rest stays dark. The work runs in five steps: control-flow graphs, two AFL++ campaigns, source coverage with gcov and lcov, mapping that coverage back onto the graphs, and a written analysis. The full write-up is [`SWE326Report.pdf`](SWE326Report.pdf).

## Results

Two campaigns, each run for more than 24 hours on an Apple M3 with AFL++:

| Campaign | Mode | Fuzzers | Executions | Corpus | Crashes | Hangs |
|---|---|---|---|---|---|---|
| Compression | `bzip2 -z` | 1 | 12.0 M | 836 | 0 | 0 |
| Decompression | `bzip2 -d` | 3 (one main, two secondary) | 350 M | 523 | 21 | 61 |

Running every test case the fuzzers kept through a gcov build of bzip2:

| Metric | Compression | Decompression | Both |
|---|---|---|---|
| Line coverage | 41.8% (1,259 / 3,013) | 28.5% (860 / 3,013) | **65.9%** (1,986 / 3,013) |
| Function coverage | 44.3% (47 / 106) | 28.3% (30 / 106) | **63.2%** (67 / 106) |

The two directions exercise largely different code, so their union is far above either one. What stays uncovered is mostly behind bzip2's input format and its defensive checks: magic bytes, headers, block structure and checksums reject most mutated files early in parsing, and paths such as malloc or file-system failures cannot be reached through input at all. The report discusses these barriers and suggests changes on the developer's side that would make the program easier to test.

## What is in the repository

| Folder | Step |
|---|---|
| [`task1_cfg/`](task1_cfg/) | Call graph and control-flow graphs of `uncompressStream` and `BZ2_bzWrite`, built with LLVM |
| [`task2_fuzzing/`](task2_fuzzing/) | AFL++ setup and outputs for both campaigns: seeds, `fuzzer_stats`, `plot_data`, crashes and hangs. The queues themselves are left out to keep the repository small |
| [`task3_coverage/`](task3_coverage/) | lcov HTML reports for each campaign and for both together ([summary](COVERAGE_SUMMARY.md)) |
| [`task4_mapping/`](task4_mapping/) | Coverage painted onto the graphs, and the script that does it |
| [`task5_report/`](task5_report/) | LaTeX source and figures of the report |
| `bzip2.c` | The program under test |

## Reproducing

The commands below assume macOS with Homebrew; Linux works the same with your package manager.

```bash
brew install afl++ llvm lcov graphviz

# Fuzzing build
afl-clang-fast -O2 -o bzip2_fuzz bzip2.c

# Compression campaign
afl-fuzz -i task2_fuzzing/compression_campaign/seeds_plaintext -o out_compress \
         -D -- ./bzip2_fuzz -z -f -c @@

# Coverage build, then replay a campaign's queue through it
clang -fprofile-arcs -ftest-coverage -O0 -o bzip2-cov bzip2.c
for f in out_compress/default/queue/id*; do ./bzip2-cov -z -f -c < "$f" > /dev/null; done
lcov --capture --directory . --output-file compress.info
genhtml compress.info --output-directory coverage_compress
```

For decompression, seed with valid `.bz2` files (`task2_fuzzing/swarm_campaign/seeds_valid`) and pass `-d` in place of `-z`. Our campaigns also passed a bzip2 token dictionary with `-x`, which is not included here. The coverage-mapping step is `python task4_mapping/annotate_callgraph.py`.
