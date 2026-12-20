#!/usr/bin/env python3
"""
Annotate call graph with function-level coverage data.
Colors functions GREEN if executed, RED if not executed.
"""

import re
from pathlib import Path
from typing import Dict

def parse_function_coverage(coverage_file: Path) -> Dict[str, int]:
    """
    Parse coverage .info file to get function execution counts.

    Returns:
        Dictionary mapping function_name -> execution_count
    """
    coverage = {}

    with open(coverage_file, 'r') as f:
        for line in f:
            # FNA:index,execution_count,function_name
            if line.startswith('FNA:'):
                parts = line[4:].strip().split(',', 2)
                if len(parts) == 3:
                    exec_count = int(parts[1])
                    func_name = parts[2]
                    coverage[func_name] = exec_count

    return coverage

def annotate_callgraph(input_dot: Path, output_dot: Path, coverage: Dict[str, int]):
    """
    Annotate callgraph DOT file with coverage colors.

    GREEN: function was executed (execution_count > 0)
    RED: function was not executed (execution_count == 0)
    """

    covered_count = 0
    uncovered_count = 0

    with open(input_dot, 'r') as fin, open(output_dot, 'w') as fout:
        for line in fin:
            # Match node definitions: Node0x... [shape=record,label="{function_name}"];
            match = re.match(r'(\s*Node\w+\s*\[)shape=record,label="\{([^}]+)\}"\];', line)

            if match:
                node_prefix = match.group(1)  # "  Node0x... ["
                func_name = match.group(2)

                # Look up function in coverage data
                exec_count = coverage.get(func_name, 0)

                # Determine color
                if exec_count > 0:
                    # COVERED: bright green
                    fillcolor = '#90EE90'  # Light green
                    bordercolor = '#228B22'  # Forest green
                    covered_count += 1
                else:
                    # NOT COVERED: red
                    fillcolor = '#FF6347'  # Tomato red
                    bordercolor = '#DC143C'  # Crimson
                    uncovered_count += 1

                # Write annotated line with proper attribute ordering
                annotated_line = f'{node_prefix}shape=record,label="{{{func_name}}}",color="{bordercolor}",style=filled,fillcolor="{fillcolor}"];'
                fout.write(annotated_line + '\n')
            else:
                # Not a node definition, write as-is
                fout.write(line)

    # Calculate statistics
    total_funcs = covered_count + uncovered_count
    coverage_pct = (covered_count / total_funcs * 100) if total_funcs > 0 else 0

    print(f"Callgraph Annotation Complete:")
    print(f"  Total functions: {total_funcs}")
    print(f"  Covered functions: {covered_count} (GREEN)")
    print(f"  Uncovered functions: {uncovered_count} (RED)")
    print(f"  Function coverage: {coverage_pct:.1f}%")

    return covered_count, uncovered_count, coverage_pct

def add_legend_to_callgraph(output_dot: Path, covered: int, uncovered: int, coverage_pct: float):
    """
    Add a coverage legend to the callgraph.
    """

    # Read the file
    with open(output_dot, 'r') as f:
        content = f.read()

    # Find the closing brace
    # Insert legend before the closing }
    legend = f'''
    subgraph cluster_legend {{
        label="Function Coverage Statistics\\nTotal Functions: {covered + uncovered} | Covered: {covered} | Coverage: {coverage_pct:.1f}%";
        fontsize=14;
        fontname="Arial Bold";

        legend_covered [shape=box, style=filled, fillcolor="#90EE90", color="#228B22", label="COVERED\\n(Executed)"];
        legend_not_covered [shape=box, style=filled, fillcolor="#FF6347", color="#DC143C", label="NOT COVERED\\n(Not Executed)"];

        legend_covered -> legend_not_covered [style=invis];
    }}

}}
'''

    # Replace the last }
    content = content.rstrip()
    if content.endswith('}'):
        content = content[:-1] + legend
    else:
        content += '\n' + legend

    # Write back
    with open(output_dot, 'w') as f:
        f.write(content)

    print(f"  Legend added to callgraph")

def main():
    # Paths
    project_dir = Path(__file__).resolve().parent.parent
    coverage_file = project_dir / "coverage_combined.info"
    input_callgraph = project_dir / "task1_cfg" / "callgraph_noopt.dot"
    output_callgraph = project_dir / "task4_mapping" / "annotated_callgraph_noopt.dot"

    print("Annotating callgraph with function-level coverage...")
    print(f"Coverage file: {coverage_file}")
    print(f"Input callgraph: {input_callgraph}")
    print(f"Output callgraph: {output_callgraph}")
    print()

    # Parse coverage data
    print("Parsing function coverage data...")
    coverage = parse_function_coverage(coverage_file)
    print(f"Found {len(coverage)} functions in coverage data")
    print()

    # Annotate callgraph
    print("Annotating callgraph nodes...")
    covered, uncovered, coverage_pct = annotate_callgraph(input_callgraph, output_callgraph, coverage)
    print()

    # Add legend
    print("Adding legend...")
    add_legend_to_callgraph(output_callgraph, covered, uncovered, coverage_pct)
    print()

    print(f"✅ Annotated callgraph saved to: {output_callgraph}")

    # Generate PNG visualization
    print()
    print("Generating PNG visualization...")
    import subprocess
    png_output = output_callgraph.with_suffix('.png')
    result = subprocess.run(['dot', '-Tpng', str(output_callgraph), '-o', str(png_output)],
                          capture_output=True, text=True)

    if result.returncode == 0:
        print(f"✅ PNG visualization saved to: {png_output}")
    else:
        print(f"❌ Failed to generate PNG: {result.stderr}")

if __name__ == "__main__":
    main()
