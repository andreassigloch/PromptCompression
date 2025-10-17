#!/usr/bin/env python3
"""
Benchmark Results Visualization

Author: andreas@siglochconsulting

Creates charts and visualizations from aggregated benchmark results
to show token efficiency, response times, and statistical distributions.
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from collections import defaultdict
from typing import List, Dict
import sys


class BenchmarkVisualizer:
    """
    Creates visualizations from benchmark results to show:
    - Token efficiency across formats
    - Response time distributions
    - Success rates
    - Statistical significance
    """

    def __init__(self, results_dir: str = "benchmark/results/scheduled"):
        """
        Initialize visualizer.

        Args:
            results_dir: Directory containing iteration result files
        """
        self.results_dir = Path(results_dir)
        self.output_dir = Path("benchmark/results/charts")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Load all iteration results
        self.iterations = self.load_all_iterations()

    def load_all_iterations(self) -> List[Dict]:
        """Load all iteration result files"""
        iterations = []

        if not self.results_dir.exists():
            print(f"WARNING: Results directory not found: {self.results_dir}")
            return iterations

        for result_file in sorted(self.results_dir.glob("iteration_*.json")):
            with open(result_file, 'r') as f:
                data = json.load(f)
                iterations.append(data)

        print(f"Loaded {len(iterations)} iterations")
        return iterations

    def aggregate_metrics(self) -> Dict:
        """
        Aggregate metrics across all iterations.

        Returns:
            Dictionary with aggregated statistics by format and query
        """
        aggregated = defaultdict(lambda: defaultdict(list))

        for iteration in self.iterations:
            results = iteration.get('results', iteration)  # Handle both wrapped and unwrapped formats

            for result in results:
                format_name = result['format']
                query_id = result['query_id']

                key = (format_name, query_id)

                aggregated[key]['response_times'].append(result['response_time_sec'])
                aggregated[key]['input_tokens'].append(result['input_tokens'])
                aggregated[key]['output_tokens'].append(result['output_tokens'])
                aggregated[key]['total_tokens'].append(result['total_tokens'])
                aggregated[key]['success'].append(1 if result['success'] else 0)

        # Calculate statistics
        stats = {}
        for key, metrics in aggregated.items():
            format_name, query_id = key

            stats[key] = {
                'format': format_name,
                'query_id': query_id,
                'response_time': {
                    'mean': np.mean(metrics['response_times']),
                    'std': np.std(metrics['response_times']),
                    'min': np.min(metrics['response_times']),
                    'max': np.max(metrics['response_times'])
                },
                'total_tokens': {
                    'mean': np.mean(metrics['total_tokens']),
                    'std': np.std(metrics['total_tokens']),
                    'min': np.min(metrics['total_tokens']),
                    'max': np.max(metrics['total_tokens'])
                },
                'success_rate': np.mean(metrics['success']) * 100,
                'n_samples': len(metrics['response_times'])
            }

        return stats

    def plot_response_times_by_format(self, stats: Dict):
        """
        Create bar chart of response times by format with error bars.
        """
        # Group by format
        by_format = defaultdict(list)
        for key, data in stats.items():
            format_name = data['format']
            by_format[format_name].append(data['response_time']['mean'])

        formats = sorted(by_format.keys())
        means = [np.mean(by_format[f]) for f in formats]
        stds = [np.std(by_format[f]) for f in formats]

        fig, ax = plt.subplots(figsize=(10, 6))

        bars = ax.bar(formats, means, yerr=stds, capsize=5, alpha=0.7, color='steelblue')
        ax.set_xlabel('Format', fontsize=12)
        ax.set_ylabel('Response Time (seconds)', fontsize=12)
        ax.set_title('Average Response Time by Format\n(with standard deviation)', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for bar, mean, std in zip(bars, means, stds):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{mean:.2f}s\n±{std:.2f}',
                   ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        output_path = self.output_dir / "response_times_by_format.png"
        plt.savefig(output_path, dpi=150)
        print(f"Saved: {output_path}")
        plt.close()

    def plot_token_efficiency_by_format(self, stats: Dict):
        """
        Create bar chart of token usage by format.
        """
        # Group by format
        by_format = defaultdict(list)
        for key, data in stats.items():
            format_name = data['format']
            by_format[format_name].append(data['total_tokens']['mean'])

        formats = sorted(by_format.keys())
        means = [np.mean(by_format[f]) for f in formats]
        stds = [np.std(by_format[f]) for f in formats]

        fig, ax = plt.subplots(figsize=(10, 6))

        bars = ax.bar(formats, means, yerr=stds, capsize=5, alpha=0.7, color='forestgreen')
        ax.set_xlabel('Format', fontsize=12)
        ax.set_ylabel('Total Tokens', fontsize=12)
        ax.set_title('Average Token Usage by Format\n(with standard deviation)', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for bar, mean, std in zip(bars, means, stds):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{int(mean)}\n±{int(std)}',
                   ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        output_path = self.output_dir / "token_usage_by_format.png"
        plt.savefig(output_path, dpi=150)
        print(f"Saved: {output_path}")
        plt.close()

    def plot_success_rate_by_format(self, stats: Dict):
        """
        Create bar chart of success rates by format.
        """
        # Group by format
        by_format = defaultdict(list)
        for key, data in stats.items():
            format_name = data['format']
            by_format[format_name].append(data['success_rate'])

        formats = sorted(by_format.keys())
        means = [np.mean(by_format[f]) for f in formats]

        fig, ax = plt.subplots(figsize=(10, 6))

        bars = ax.bar(formats, means, alpha=0.7, color='coral')
        ax.set_xlabel('Format', fontsize=12)
        ax.set_ylabel('Success Rate (%)', fontsize=12)
        ax.set_title('Query Success Rate by Format', fontsize=14, fontweight='bold')
        ax.set_ylim(0, 105)
        ax.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for bar, mean in zip(bars, means):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{mean:.1f}%',
                   ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        output_path = self.output_dir / "success_rate_by_format.png"
        plt.savefig(output_path, dpi=150)
        print(f"Saved: {output_path}")
        plt.close()

    def plot_response_time_distribution(self, stats: Dict):
        """
        Create box plot showing response time distribution across all queries.
        """
        # Collect all response times by format
        by_format = defaultdict(list)
        for key, data in stats.items():
            format_name = data['format']
            # Reconstruct individual samples (approximation using mean ± std)
            mean = data['response_time']['mean']
            by_format[format_name].append(mean)

        formats = sorted(by_format.keys())
        data_to_plot = [by_format[f] for f in formats]

        fig, ax = plt.subplots(figsize=(12, 6))

        bp = ax.boxplot(data_to_plot, labels=formats, patch_artist=True)

        # Color the boxes
        for patch in bp['boxes']:
            patch.set_facecolor('lightblue')

        ax.set_xlabel('Format', fontsize=12)
        ax.set_ylabel('Response Time (seconds)', fontsize=12)
        ax.set_title('Response Time Distribution by Format\n(Box plot showing median, quartiles, and outliers)', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)

        plt.tight_layout()
        output_path = self.output_dir / "response_time_distribution.png"
        plt.savefig(output_path, dpi=150)
        print(f"Saved: {output_path}")
        plt.close()

    def plot_query_complexity_comparison(self, stats: Dict):
        """
        Create grouped bar chart comparing formats across different query types.
        """
        # Group by query type
        by_query = defaultdict(lambda: defaultdict(list))
        for key, data in stats.items():
            query_id = data['query_id']
            format_name = data['format']
            by_query[query_id][format_name].append(data['response_time']['mean'])

        # Select a subset of queries for clarity
        queries = sorted(list(by_query.keys()))[:5]  # First 5 queries
        formats = ['A', 'B', 'C', 'D', 'E']

        fig, ax = plt.subplots(figsize=(14, 6))

        x = np.arange(len(queries))
        width = 0.15
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

        for i, format_name in enumerate(formats):
            means = []
            for query_id in queries:
                if format_name in by_query[query_id]:
                    means.append(np.mean(by_query[query_id][format_name]))
                else:
                    means.append(0)

            offset = width * (i - 2)
            bars = ax.bar(x + offset, means, width, label=f'Format {format_name}', color=colors[i])

        ax.set_xlabel('Query', fontsize=12)
        ax.set_ylabel('Response Time (seconds)', fontsize=12)
        ax.set_title('Response Time by Query and Format', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(queries, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)

        plt.tight_layout()
        output_path = self.output_dir / "query_complexity_comparison.png"
        plt.savefig(output_path, dpi=150)
        print(f"Saved: {output_path}")
        plt.close()

    def plot_network_variability_reduction(self, stats: Dict):
        """
        Create chart showing how aggregation reduces variance (demonstrates flattening of network issues).
        """
        # For each format, calculate coefficient of variation (std/mean) for response times
        by_format = defaultdict(list)
        for key, data in stats.items():
            format_name = data['format']
            mean = data['response_time']['mean']
            std = data['response_time']['std']
            cv = (std / mean * 100) if mean > 0 else 0  # Coefficient of variation as percentage
            by_format[format_name].append(cv)

        formats = sorted(by_format.keys())
        cv_means = [np.mean(by_format[f]) for f in formats]

        fig, ax = plt.subplots(figsize=(10, 6))

        bars = ax.bar(formats, cv_means, alpha=0.7, color='purple')
        ax.set_xlabel('Format', fontsize=12)
        ax.set_ylabel('Coefficient of Variation (%)', fontsize=12)
        ax.set_title('Network Variability by Format\n(Lower is better - indicates more consistent response times)', fontsize=14, fontweight='bold')
        ax.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for bar, cv in zip(bars, cv_means):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{cv:.1f}%',
                   ha='center', va='bottom', fontsize=10)

        plt.tight_layout()
        output_path = self.output_dir / "network_variability.png"
        plt.savefig(output_path, dpi=150)
        print(f"Saved: {output_path}")
        plt.close()

    def generate_summary_report(self, stats: Dict):
        """
        Generate markdown summary report with aggregated statistics.
        """
        lines = ["# Aggregated Benchmark Results\n"]
        lines.append(f"**Total Iterations:** {len(self.iterations)}\n")

        # Overall statistics by format
        lines.append("## Summary by Format\n")
        lines.append("| Format | Avg Response Time (s) | Avg Total Tokens | Success Rate | Queries Tested |")
        lines.append("|--------|----------------------|------------------|--------------|----------------|")

        by_format = defaultdict(lambda: {'times': [], 'tokens': [], 'success': [], 'count': 0})
        for key, data in stats.items():
            format_name = data['format']
            by_format[format_name]['times'].append(data['response_time']['mean'])
            by_format[format_name]['tokens'].append(data['total_tokens']['mean'])
            by_format[format_name]['success'].append(data['success_rate'])
            by_format[format_name]['count'] += 1

        for format_name in sorted(by_format.keys()):
            data = by_format[format_name]
            avg_time = np.mean(data['times'])
            std_time = np.std(data['times'])
            avg_tokens = np.mean(data['tokens'])
            avg_success = np.mean(data['success'])
            count = data['count']

            lines.append(f"| {format_name} | {avg_time:.2f} ± {std_time:.2f} | {int(avg_tokens)} | {avg_success:.1f}% | {count} |")

        lines.append("\n## Key Findings\n")

        # Find best format by tokens
        best_tokens = min(by_format.items(), key=lambda x: np.mean(x[1]['tokens']))
        lines.append(f"- **Most Token-Efficient:** Format {best_tokens[0]} ({int(np.mean(best_tokens[1]['tokens']))} avg tokens)")

        # Find fastest format
        best_time = min(by_format.items(), key=lambda x: np.mean(x[1]['times']))
        lines.append(f"- **Fastest Response:** Format {best_time[0]} ({np.mean(best_time[1]['times']):.2f}s avg)")

        # Find most reliable
        best_success = max(by_format.items(), key=lambda x: np.mean(x[1]['success']))
        lines.append(f"- **Highest Success Rate:** Format {best_success[0]} ({np.mean(best_success[1]['success']):.1f}%)")

        lines.append("\n## Generated Charts\n")
        lines.append("The following visualizations have been generated in `benchmark/results/charts/`:\n")
        lines.append("1. `response_times_by_format.png` - Average response times with error bars")
        lines.append("2. `token_usage_by_format.png` - Token efficiency comparison")
        lines.append("3. `success_rate_by_format.png` - Query success rates")
        lines.append("4. `response_time_distribution.png` - Box plots showing variance")
        lines.append("5. `query_complexity_comparison.png` - Performance across different query types")
        lines.append("6. `network_variability.png` - Network consistency metrics")

        return '\n'.join(lines)

    def create_all_visualizations(self):
        """
        Generate all charts and reports.
        """
        print("=" * 70)
        print("Benchmark Results Visualization")
        print("=" * 70)
        print()

        if not self.iterations:
            print("ERROR: No iteration data found. Run scheduled benchmarks first.")
            return

        print("Aggregating metrics...")
        stats = self.aggregate_metrics()
        print(f"Aggregated {len(stats)} unique (format, query) combinations")
        print()

        print("Generating visualizations...")
        self.plot_response_times_by_format(stats)
        self.plot_token_efficiency_by_format(stats)
        self.plot_success_rate_by_format(stats)
        self.plot_response_time_distribution(stats)
        self.plot_query_complexity_comparison(stats)
        self.plot_network_variability_reduction(stats)

        print()
        print("Generating summary report...")
        report = self.generate_summary_report(stats)

        report_path = self.output_dir / "aggregated_summary.md"
        with open(report_path, 'w') as f:
            f.write(report)
        print(f"Saved: {report_path}")

        print()
        print("=" * 70)
        print("Visualization Complete")
        print(f"Charts and reports saved to: {self.output_dir}")
        print("=" * 70)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Visualize aggregated benchmark results"
    )
    parser.add_argument(
        "--results-dir",
        default="benchmark/results/scheduled",
        help="Directory containing iteration result files"
    )

    args = parser.parse_args()

    # Check for matplotlib
    try:
        import matplotlib
    except ImportError:
        print("ERROR: matplotlib not found. Install with: pip install matplotlib")
        sys.exit(1)

    visualizer = BenchmarkVisualizer(results_dir=args.results_dir)
    visualizer.create_all_visualizations()
