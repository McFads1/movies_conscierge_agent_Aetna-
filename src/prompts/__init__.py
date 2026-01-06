"""Prompt management utilities."""
import os

PROMPTS_DIR = os.path.dirname(os.path.abspath(__file__))


def load_prompt(filename: str) -> str:
    """
    Load a prompt from the prompts directory.
    
    Args:
        filename: Name of the prompt file (e.g., 'concierge_system.txt')
    
    Returns:
        Content of the prompt file as a string
    """
    filepath = os.path.join(PROMPTS_DIR, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read().strip()
