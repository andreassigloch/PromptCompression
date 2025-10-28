"""
Query Runner for LLM Testing

Author: andreas@siglochconsulting

Executes queries against serialized graphs by piping to Claude Code.
Tests LLM comprehension across different format variants.
"""

import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Tuple
import sys
import os
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from benchmark.core.token_counter import TokenCounter


class QueryRunner:
    """
    Executes test queries against serialized graphs using Claude.

    Pipes graph + query to Claude via stdin, captures response.
    """

    def __init__(self, queries_path: str = "benchmark/queries/concrete_queries.json", model: str = "claude"):
        """
        Initialize query runner.

        Args:
            queries_path: Path to concrete queries JSON
            model: Model to use ('claude' or 'local')
        """
        with open(queries_path, 'r') as f:
            self.queries_config = json.load(f)

        self.queries = self.queries_config['queries']
        self.token_counter = TokenCounter()
        self.results = []
        self.model = model

    def load_serialized_graph(self, format_name: str, graph_name: str) -> str:
        """
        Load serialized graph from file.

        Args:
            format_name: Format identifier (A-E)
            graph_name: Graph identifier (G1-G3)

        Returns:
            Serialized graph content
        """
        file_path = f"benchmark/results/serialized/format_{format_name}_{graph_name}.txt"
        with open(file_path, 'r') as f:
            return f.read()

    def build_prompt(self, graph_content: str, query: str, format_name: str) -> str:
        """
        Build complete prompt with graph + query.

        Args:
            graph_content: Serialized graph
            query: Query text
            format_name: Format identifier for context

        Returns:
            Complete prompt string
        """
        format_descriptions = {
            "A": "JSON format with full properties",
            "B": "Minimal JSON with abbreviated keys",
            "C": "Hybrid JSON with nesting optimization",
            "D": "GraphV3+ Markdown format",
            "E": "GraphV3+ Compact format",
            "F": "Python+Markdown pseudo-code format"
        }

        prompt = f"""I have a systems engineering graph in {format_descriptions[format_name]}.

# Graph Data

{graph_content}

# Query

{query}

# Instructions

Please analyze the graph and answer the query. Be specific and reference actual node IDs from the graph.
"""
        return prompt

    def execute_query_with_local_llm(self, prompt: str, timeout: int = 120) -> Tuple[str, float, bool]:
        """
        Execute query using local LLM via OpenAI-compatible API.

        Args:
            prompt: Complete prompt with graph + query
            timeout: Timeout in seconds

        Returns:
            Tuple of (response_text, response_time, success)
        """
        start_time = time.time()

        try:
            # Call local LLM API (OpenAI-compatible endpoint)
            response = requests.post(
                'http://192.168.78.202:1234/v1/chat/completions',
                json={
                    'model': 'local-model',  # Model name doesn't matter for most local servers
                    'messages': [
                        {'role': 'user', 'content': prompt}
                    ],
                    'temperature': 0.7,
                    'max_tokens': 4096
                },
                timeout=timeout
            )

            response_time = time.time() - start_time

            if response.status_code == 200:
                data = response.json()
                response_text = data['choices'][0]['message']['content']
                success = True
            else:
                response_text = f"[ERROR: Local LLM returned status {response.status_code}]\n{response.text}"
                success = False

        except requests.Timeout:
            response_text = "[TIMEOUT: Query exceeded time limit]"
            response_time = timeout
            success = False
        except requests.ConnectionError:
            response_text = "[ERROR: Could not connect to local LLM at http://192.168.78.202:1234/v1/]"
            response_time = time.time() - start_time
            success = False
        except Exception as e:
            response_text = f"[ERROR: {str(e)}]"
            response_time = time.time() - start_time
            success = False

        return response_text, response_time, success

    def execute_query_with_claude(self, prompt: str, timeout: int = 120, model: str = None) -> Tuple[str, float, bool]:
        """
        Execute query by piping to Claude Code.

        Args:
            prompt: Complete prompt with graph + query
            timeout: Timeout in seconds
            model: Specific Claude model (e.g., 'claude-opus-4-20250514', 'claude-haiku-4-20250528')

        Returns:
            Tuple of (response_text, response_time, success)
        """
        start_time = time.time()

        try:
            # Build command with optional model specification
            # Note: --print is required for piping (non-interactive mode)
            cmd = ['claude', '--print']
            if model:
                cmd.extend(['--model', model])

            # Pipe prompt to Claude via stdin
            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # Send prompt and get response
            stdout, stderr = process.communicate(input=prompt, timeout=timeout)
            response_time = time.time() - start_time

            if process.returncode == 0:
                response = stdout.strip()
                success = True
            else:
                response = f"[ERROR: Claude returned code {process.returncode}]\n{stderr}"
                success = False

        except subprocess.TimeoutExpired:
            process.kill()
            response = "[TIMEOUT: Query exceeded time limit]"
            response_time = timeout
            success = False
        except FileNotFoundError:
            response = "[ERROR: 'claude' command not found. Is Claude CLI installed?]"
            response_time = time.time() - start_time
            success = False
        except Exception as e:
            response = f"[ERROR: {str(e)}]"
            response_time = time.time() - start_time
            success = False

        return response, response_time, success

    def run_query(self, query_id: str, format_name: str) -> Dict:
        """
        Run a single query against a specific format.

        Args:
            query_id: Query identifier (e.g., "Q1_dependency")
            format_name: Format identifier (A-E)

        Returns:
            Results dictionary
        """
        query_config = self.queries[query_id]
        graph_name = query_config['graph']
        query_text = query_config['query']

        # Load graph
        graph_content = self.load_serialized_graph(format_name, graph_name)

        # Build prompt
        prompt = self.build_prompt(graph_content, query_text, format_name)

        # Count input tokens
        input_tokens = self.token_counter.count(prompt)

        # Execute query with selected model
        if self.model == 'local':
            response, response_time, success = self.execute_query_with_local_llm(prompt, timeout=120)
        elif self.model in ['haiku-4.5', 'sonnet-4.5']:
            # Map friendly names to actual model IDs
            model_map = {
                'haiku-4.5': 'claude-haiku-4-5-20251001',
                'sonnet-4.5': 'claude-sonnet-4-5-20250929'
            }
            response, response_time, success = self.execute_query_with_claude(prompt, timeout=120, model=model_map[self.model])
        else:  # default to claude (current/default model)
            response, response_time, success = self.execute_query_with_claude(prompt, timeout=120)

        # Count output tokens
        output_tokens = self.token_counter.count(response) if success else 0

        # Collect metrics
        result = {
            "query_id": query_id,
            "query_type": query_config['type'],
            "format": format_name,
            "graph": graph_name,
            "model": self.model,
            "query_text": query_text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "response_time_sec": round(response_time, 2),
            "success": success,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "response": response if success else response,  # Full response
            "response_preview": response[:500] if len(response) > 500 else response  # Preview for logs
        }

        self.results.append(result)
        return result

    def run_all_queries(self, formats: List[str] = None) -> List[Dict]:
        """
        Run all queries across specified formats.

        Args:
            formats: List of format identifiers (default: A, D, E, F - B and C removed)

        Returns:
            List of result dictionaries
        """
        if formats is None:
            formats = ['A', 'D', 'E', 'F']

        total_tests = len(self.queries) * len(formats)
        current_test = 0

        print("=" * 70)
        print("Query Testing - LLM Comprehension Evaluation")
        print("=" * 70)
        print()

        for query_id in self.queries.keys():
            query_type = self.queries[query_id]['type']
            print(f"Query: {query_id} ({query_type})")
            print("-" * 70)

            for format_name in formats:
                current_test += 1
                progress = f"[{current_test}/{total_tests}]"
                print(f"  {progress} Format {format_name}...", end=" ", flush=True)

                result = self.run_query(query_id, format_name)

                if result['success']:
                    print(f"✓ {result['total_tokens']} tokens, {result['response_time_sec']}s")
                else:
                    print(f"✗ {result['response']}")

            print()

        return self.results

    def save_results(self, output_path: str = "benchmark/results/metrics/query_results.json"):
        """
        Save query results to JSON file.

        Args:
            output_path: Path to output JSON file
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)

    def generate_query_report(self) -> str:
        """
        Generate human-readable query testing report.

        Returns:
            Markdown-formatted report
        """
        if not self.results:
            return "No query results available."

        # Get model used from first result
        model_used = self.results[0].get('model', 'claude') if self.results else 'claude'

        lines = [f"# Query Testing Results (LLM Performance - Model: {model_used})\n"]
        lines.append("**Note:** Time (s) measures actual LLM response time, not serialization.\n")

        # Group by query type
        from collections import defaultdict
        by_query = defaultdict(list)
        for result in self.results:
            by_query[result['query_id']].append(result)

        for query_id, query_results in sorted(by_query.items()):
            query_type = query_results[0]['query_type']
            query_text = query_results[0]['query_text']

            lines.append(f"## {query_id} ({query_type})")
            lines.append("")
            lines.append(f"**Question:**")
            lines.append(f"> {query_text}")
            lines.append("")

            lines.append("### Results Summary")
            lines.append("")
            lines.append("| Format | Input Tokens | Output Tokens | Total | Time (s) | Success |")
            lines.append("|--------|--------------|---------------|-------|----------|---------|")

            for result in sorted(query_results, key=lambda x: x['format']):
                success_icon = "✓" if result['success'] else "✗"
                lines.append(f"| {result['format']} | {result['input_tokens']} | {result['output_tokens']} | {result['total_tokens']} | {result['response_time_sec']} | {success_icon} |")

            lines.append("")

            # Add detailed responses for each format
            lines.append("### Responses by Format")
            lines.append("")

            for result in sorted(query_results, key=lambda x: x['format']):
                lines.append(f"#### Format {result['format']}")
                lines.append("")
                if result['success']:
                    lines.append("**Answer:**")
                    lines.append("```")
                    lines.append(result['response'])
                    lines.append("```")
                else:
                    lines.append(f"**Error:** {result['response']}")
                lines.append("")

            lines.append("---")
            lines.append("")

        return '\n'.join(lines)

    def save_query_report(self, output_path: str = "benchmark/results/reports/llm_query_benchmark.md"):
        """
        Save query testing report with versioning.

        Args:
            output_path: Path to output markdown file
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Add counter if file exists
        base_path = Path(output_path)
        if base_path.exists():
            counter = 1
            while True:
                stem = base_path.stem
                new_path = base_path.parent / f"{stem}_{counter:03d}{base_path.suffix}"
                if not new_path.exists():
                    output_path = str(new_path)
                    break
                counter += 1

        report = self.generate_query_report()
        with open(output_path, 'w') as f:
            f.write(report)

        print(f"  Note: LLM query benchmark results saved to {output_path}")


if __name__ == "__main__":
    # Example usage
    runner = QueryRunner()

    # Run a single query for testing
    print("Running sample query...")
    result = runner.run_query("Q1_dependency", "E")
    print(json.dumps(result, indent=2))
