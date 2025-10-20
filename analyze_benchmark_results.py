#!/usr/bin/env python3
"""
Analyze and visualize LLM benchmark results

Author: andreas@siglochconsulting
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Load results
results_file = 'benchmark/results/metrics/llm_benchmark_consolidated_20251020_105342.json'
with open(results_file, 'r') as f:
    results = json.load(f)

# Convert to DataFrame
df = pd.DataFrame(results)

# Basic statistics
print("=" * 80)
print("LLM BENCHMARK RESULTS ANALYSIS")
print("=" * 80)
print()

print("Total Tests:", len(df))
print("Successful Tests:", df['success'].sum())
print("Failed Tests:", (~df['success']).sum())
print()

# Success rate by model
print("SUCCESS RATE BY MODEL:")
print("-" * 80)
success_by_model = df.groupby('model')['success'].agg(['sum', 'count', 'mean'])
success_by_model['percentage'] = success_by_model['mean'] * 100
print(success_by_model)
print()

# Success rate by format
print("SUCCESS RATE BY FORMAT:")
print("-" * 80)
success_by_format = df.groupby('format')['success'].agg(['sum', 'count', 'mean'])
success_by_format['percentage'] = success_by_format['mean'] * 100
print(success_by_format)
print()

# Average response time by model
print("AVERAGE RESPONSE TIME BY MODEL (seconds):")
print("-" * 80)
avg_time = df[df['success']].groupby('model')['response_time_sec'].agg(['mean', 'min', 'max', 'std'])
print(avg_time)
print()

# Average response time by format
print("AVERAGE RESPONSE TIME BY FORMAT (seconds):")
print("-" * 80)
avg_time_format = df[df['success']].groupby('format')['response_time_sec'].agg(['mean', 'min', 'max', 'std'])
print(avg_time_format)
print()

# Token efficiency by format
print("TOKEN EFFICIENCY BY FORMAT:")
print("-" * 80)
token_stats = df[df['success']].groupby('format')[['input_tokens', 'output_tokens', 'total_tokens']].mean()
print(token_stats)
print()

# Query success rates
print("SUCCESS RATE BY QUERY:")
print("-" * 80)
query_success = df.groupby('query_id')['success'].agg(['sum', 'count', 'mean'])
query_success['percentage'] = query_success['mean'] * 100
query_success = query_success.sort_values('percentage')
print(query_success)
print()

# Failed queries detail
print("FAILED QUERIES DETAIL:")
print("-" * 80)
failed = df[~df['success']][['query_id', 'model', 'format', 'response_time_sec', 'response']]
for idx, row in failed.iterrows():
    print(f"{row['query_id']:30} | {row['model']:12} | Format {row['format']} | {row['response'][:60]}")
print()

# Create visualizations
print("=" * 80)
print("GENERATING VISUALIZATIONS")
print("=" * 80)
print()

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)

# Create figure with subplots
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
fig.suptitle('LLM Benchmark Results - Model Comparison', fontsize=16, fontweight='bold')

# 1. Success Rate by Model
ax1 = axes[0, 0]
success_data = df.groupby('model')['success'].mean() * 100
colors = ['#2ecc71', '#3498db', '#e74c3c']
success_data.plot(kind='bar', ax=ax1, color=colors, alpha=0.8)
ax1.set_title('Success Rate by Model', fontweight='bold')
ax1.set_ylabel('Success Rate (%)')
ax1.set_xlabel('Model')
ax1.set_ylim([0, 100])
ax1.axhline(y=90, color='gray', linestyle='--', alpha=0.5, label='90% threshold')
ax1.legend()
for i, v in enumerate(success_data):
    ax1.text(i, v + 2, f'{v:.1f}%', ha='center', fontweight='bold')
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=0)

# 2. Average Response Time by Model
ax2 = axes[0, 1]
time_data = df[df['success']].groupby('model')['response_time_sec'].mean()
time_data.plot(kind='bar', ax=ax2, color=colors, alpha=0.8)
ax2.set_title('Average Response Time by Model', fontweight='bold')
ax2.set_ylabel('Response Time (seconds)')
ax2.set_xlabel('Model')
for i, v in enumerate(time_data):
    ax2.text(i, v + 2, f'{v:.1f}s', ha='center', fontweight='bold')
plt.setp(ax2.xaxis.get_majorticklabels(), rotation=0)

# 3. Token Efficiency by Format
ax3 = axes[0, 2]
format_tokens = df[df['success']].groupby('format')['input_tokens'].mean()
format_colors = ['#e74c3c', '#f39c12', '#2ecc71']
format_tokens.plot(kind='bar', ax=ax3, color=format_colors, alpha=0.8)
ax3.set_title('Input Tokens by Format', fontweight='bold')
ax3.set_ylabel('Average Input Tokens')
ax3.set_xlabel('Format')
for i, v in enumerate(format_tokens):
    ax3.text(i, v + 100, f'{int(v)}', ha='center', fontweight='bold')
plt.setp(ax3.xaxis.get_majorticklabels(), rotation=0)

# 4. Success Rate by Query Type
ax4 = axes[1, 0]
query_success_pct = df.groupby('query_id')['success'].mean() * 100
query_success_pct = query_success_pct.sort_values()
query_success_pct.plot(kind='barh', ax=ax4, color='steelblue', alpha=0.8)
ax4.set_title('Success Rate by Query', fontweight='bold')
ax4.set_xlabel('Success Rate (%)')
ax4.set_ylabel('Query ID')
ax4.set_xlim([0, 100])
ax4.axvline(x=90, color='gray', linestyle='--', alpha=0.5)

# 5. Response Time Distribution by Model
ax5 = axes[1, 1]
for model, color in zip(['haiku-4.5', 'sonnet-4.5', 'local'], colors):
    model_data = df[(df['model'] == model) & (df['success'])]['response_time_sec']
    ax5.hist(model_data, bins=20, alpha=0.6, label=model, color=color)
ax5.set_title('Response Time Distribution', fontweight='bold')
ax5.set_xlabel('Response Time (seconds)')
ax5.set_ylabel('Frequency')
ax5.legend()

# 6. Model vs Format Heatmap (Success Rate)
ax6 = axes[1, 2]
pivot_data = df.pivot_table(values='success', index='model', columns='format', aggfunc='mean') * 100
sns.heatmap(pivot_data, annot=True, fmt='.1f', cmap='RdYlGn', ax=ax6, vmin=0, vmax=100, cbar_kws={'label': 'Success Rate (%)'})
ax6.set_title('Success Rate Heatmap (Model × Format)', fontweight='bold')
ax6.set_ylabel('Model')
ax6.set_xlabel('Format')

plt.tight_layout()
plt.savefig('benchmark/results/reports/llm_benchmark_charts.png', dpi=300, bbox_inches='tight')
print("✓ Saved: benchmark/results/reports/llm_benchmark_charts.png")

# Create second figure for detailed metrics
fig2, axes2 = plt.subplots(2, 2, figsize=(16, 12))
fig2.suptitle('LLM Benchmark - Detailed Metrics', fontsize=16, fontweight='bold')

# Chart 1: Response Time by Model and Format
ax1 = axes2[0, 0]
pivot_time = df[df['success']].pivot_table(values='response_time_sec', index='model', columns='format', aggfunc='mean')
pivot_time.plot(kind='bar', ax=ax1, width=0.8)
ax1.set_title('Average Response Time (Model × Format)', fontweight='bold')
ax1.set_ylabel('Response Time (seconds)')
ax1.set_xlabel('Model')
ax1.legend(title='Format', loc='upper left')
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=0)

# Chart 2: Total Tokens by Model and Format
ax2 = axes2[0, 1]
pivot_tokens = df[df['success']].pivot_table(values='total_tokens', index='model', columns='format', aggfunc='mean')
pivot_tokens.plot(kind='bar', ax=ax2, width=0.8)
ax2.set_title('Average Total Tokens (Model × Format)', fontweight='bold')
ax2.set_ylabel('Total Tokens')
ax2.set_xlabel('Model')
ax2.legend(title='Format', loc='upper left')
plt.setp(ax2.xaxis.get_majorticklabels(), rotation=0)

# Chart 3: Query Performance Comparison
ax3 = axes2[1, 0]
query_time = df[df['success']].groupby(['query_id', 'model'])['response_time_sec'].mean().unstack()
query_time.plot(kind='bar', ax=ax3, width=0.8)
ax3.set_title('Response Time by Query and Model', fontweight='bold')
ax3.set_ylabel('Response Time (seconds)')
ax3.set_xlabel('Query ID')
ax3.legend(title='Model', loc='upper left')
plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')

# Chart 4: Cost-Efficiency Score (success rate / response time)
ax4 = axes2[1, 1]
efficiency = []
for model in ['haiku-4.5', 'sonnet-4.5', 'local']:
    model_df = df[df['model'] == model]
    success_rate = model_df['success'].mean()
    avg_time = model_df[model_df['success']]['response_time_sec'].mean()
    efficiency.append({'model': model, 'score': (success_rate / avg_time) * 1000})

efficiency_df = pd.DataFrame(efficiency)
efficiency_df.plot(x='model', y='score', kind='bar', ax=ax4, color=colors, alpha=0.8, legend=False)
ax4.set_title('Efficiency Score (Success Rate / Time) × 1000', fontweight='bold')
ax4.set_ylabel('Efficiency Score')
ax4.set_xlabel('Model')
for i, v in enumerate(efficiency_df['score']):
    ax4.text(i, v + 0.5, f'{v:.1f}', ha='center', fontweight='bold')
plt.setp(ax4.xaxis.get_majorticklabels(), rotation=0)

plt.tight_layout()
plt.savefig('benchmark/results/reports/llm_benchmark_detailed_charts.png', dpi=300, bbox_inches='tight')
print("✓ Saved: benchmark/results/reports/llm_benchmark_detailed_charts.png")

print()
print("=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
