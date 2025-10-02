"""
Recursive Self-Improving LLM Agents Package

This package contains the core agent components for the self-improvement system:
- TaskExecutor: Executes tasks using LLM calls
- OutputCritic: Analyzes and critiques task outputs
- StrategyPlanner: Plans improvements based on critique feedback
"""

from .executor import TaskExecutor
from .critic import OutputCritic  
from .planner import StrategyPlanner

__version__ = "0.1.0"
__all__ = ["TaskExecutor", "OutputCritic", "StrategyPlanner"]