"""
Token Counter Utility

Author: andreas@siglochconsulting

Estimates token count for text using tiktoken (OpenAI's tokenizer).
Claude uses a similar tokenization approach, so this provides reasonable estimates.
"""

import tiktoken
from typing import Union


class TokenCounter:
    """
    Counts tokens in text using tiktoken encoder.

    Uses cl100k_base encoding (used by GPT-4 and similar models).
    Provides reasonable estimates for Claude token usage.
    """

    def __init__(self, encoding_name: str = "cl100k_base"):
        """
        Initialize token counter with specified encoding.

        Args:
            encoding_name: Tiktoken encoding name (default: cl100k_base)
        """
        self.encoder = tiktoken.get_encoding(encoding_name)

    def count(self, text: Union[str, bytes]) -> int:
        """
        Count tokens in text.

        Args:
            text: String or bytes to count tokens for

        Returns:
            Number of tokens
        """
        if isinstance(text, bytes):
            text = text.decode('utf-8', errors='ignore')

        return len(self.encoder.encode(text))

    def count_per_node(self, text: str, num_nodes: int) -> float:
        """
        Calculate average tokens per node.

        Args:
            text: Serialized graph text
            num_nodes: Number of nodes in graph

        Returns:
            Average tokens per node
        """
        if num_nodes == 0:
            return 0.0

        total_tokens = self.count(text)
        return total_tokens / num_nodes

    def count_json(self, json_data: Union[dict, list, str]) -> int:
        """
        Count tokens in JSON data.

        Args:
            json_data: JSON object, list, or JSON string

        Returns:
            Number of tokens
        """
        import json

        if isinstance(json_data, str):
            text = json_data
        else:
            text = json.dumps(json_data, separators=(',', ':'))

        return self.count(text)
