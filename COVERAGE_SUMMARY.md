# Task 3: Source-Based Coverage Analysis Summary

## Overview
This document summarizes the coverage analysis results for both fuzzing campaigns on bzip2.c using lcov and gcov.

## Coverage Collection Method
- **Tool**: lcov 2.3.2 + gcov
- **Approach**: Manual coverage generation (afl-cov not used due to Python 2 dependency)
- **Instrumentation**: Compiled with `clang -fprofile-arcs -ftest-coverage`
- **Binary**: bzip2-cov (213KB, ARM64 native)

## Coverage Results

### Compression Campaign
- **Queue Files Processed**: 836 test cases
- **Command Used**: `./bzip2-cov -z -f -c < test_file`
- **Line Coverage**: 41.8% (1,259 of 3,013 lines)
- **Function Coverage**: 44.3% (47 of 106 functions)
- **HTML Report**: task3_coverage/compression/index.html

### Decompression Campaign
- **Queue Files Processed**: 523 test cases
- **Command Used**: `./bzip2-cov -d -f -c < test_file`
- **Line Coverage**: 28.5% (860 of 3,013 lines)
- **Function Coverage**: 28.3% (30 of 106 functions)
- **HTML Report**: task3_coverage/decompression/index.html

### Combined Coverage (Both Campaigns)
- **Total Queue Files**: 1,359 test cases
- **Line Coverage**: 65.9% (1,986 of 3,013 lines)
- **Function Coverage**: 63.2% (67 of 106 functions)
- **HTML Report**: task3_coverage/combined/index.html

## Coverage Summary Table

| Metric | Compression | Decompression | Combined |
|--------|-------------|---------------|----------|
| Lines Covered | 1,259 | 860 | 1,986 |
| Total Lines | 3,013 | 3,013 | 3,013 |
| Line Coverage % | 41.8% | 28.5% | **65.9%** |
| Functions Covered | 47 | 30 | 67 |
| Total Functions | 106 | 106 | 106 |
| Function Coverage % | 44.3% | 28.3% | **63.2%** |

## Key Observations

1. **Compression vs Decompression**: Compression campaign achieved higher coverage (41.8% vs 28.5%), suggesting compression code paths are more thoroughly exercised.

2. **Combined Coverage**: Combining both campaigns significantly increases coverage to 65.9%, demonstrating that compression and decompression exercise different code paths.

3. **Uncovered Code**: Approximately 34.1% of lines remain uncovered even after both campaigns, likely including:
   - Error handling paths
   - Edge cases and corner conditions
   - Less frequently used features
   - Validation code that requires specific malformed inputs

## Target Functions Coverage

### uncompressStream (Line 5416)
- Function: Decompresses a bzip2 stream
- Expected to be covered primarily by decompression campaign
- Detailed coverage available in HTML reports

### BZ2_bzWrite (Line 4366)
- Function: Writes data to a bzip2 compressed stream
- Expected to be covered primarily by compression campaign
- Detailed coverage available in HTML reports

## HTML Reports Location

All HTML coverage reports are available at:
```
task3_coverage/
├── compression/index.html
├── decompression/index.html
└── combined/index.html
```

Open these files in a browser to view detailed line-by-line coverage with color-coded highlighting:
- **Green**: Lines executed
- **Red**: Lines not executed

## Viewing Reports

To view the coverage reports on macOS:
```bash
open task3_coverage/combined/index.html
```

## Coverage Files Generated

- `coverage_compression.info`: Compression campaign coverage data
- `coverage_decompression.info`: Decompression campaign coverage data
- `coverage_combined.info`: Merged coverage data from both campaigns
- `bzip2-cov-bzip2.gcda`: Raw gcov coverage data file
- `bzip2-cov-bzip2.gcno`: gcov notes file

## Next Steps (Task 4)

The coverage data from this task will be used in Task 4 to:
1. Annotate the call graph with function execution information
2. Annotate CFGs for uncompressStream and BZ2_bzWrite with line coverage
3. Create color-coded visualizations showing covered vs uncovered code paths
