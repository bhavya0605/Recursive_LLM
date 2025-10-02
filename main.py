#!/usr/bin/env python3
"""
Recursive Self-Improving LLM Agents with Meta-Cognitive Feedback Loops
Main orchestrator for the self-improvement loop.
"""

import json
import os
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

from agents.executor import TaskExecutor
from agents.critic import OutputCritic
from agents.planner import StrategyPlanner

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('results/self_improvement.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class SelfImprovingAgent:
    """
    Main agent that orchestrates the recursive self-improvement loop.
    
    The loop works as follows:
    1. Execute task with current strategy
    2. Critique the output
    3. Plan improvements based on critique
    4. Update strategy and retry
    5. Repeat until success or max iterations
    """
    
    def __init__(self, max_iterations: int = 5, use_mock: bool = True):
        """
        Initialize the self-improving agent.
        
        Args:
            max_iterations: Maximum number of improvement iterations
            use_mock: Whether to use mock LLM responses or real API calls
        """
        self.max_iterations = max_iterations
        self.use_mock = use_mock
        
        # Initialize agent components
        self.executor = TaskExecutor(use_mock=use_mock)
        self.critic = OutputCritic(use_mock=use_mock)
        self.planner = StrategyPlanner(use_mock=use_mock)
        
        # Memory system to track improvements
        self.memory = {
            'attempts': [],
            'strategies': [],
            'critiques': [],
            'improvements': []
        }
        
        # Create results directory if it doesn't exist
        os.makedirs('results', exist_ok=True)
    
    def solve_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main method to solve a task using recursive self-improvement.
        
        Args:
            task: Dictionary containing task information
            
        Returns:
            Dictionary with final results and improvement trace
        """
        logger.info(f"Starting task: {task['description']}")
        
        # Initialize strategy
        current_strategy = {
            'approach': 'direct',
            'instructions': 'Solve the task directly and clearly.',
            'context': '',
            'learned_lessons': []
        }
        
        best_result = None
        best_score = 0
        
        for iteration in range(self.max_iterations):
            logger.info(f"--- Iteration {iteration + 1}/{self.max_iterations} ---")
            
            # Step 1: Execute task with current strategy
            logger.info("Executing task...")
            execution_result = self.executor.execute_task(task, current_strategy)
            
            # Step 2: Critique the output
            logger.info("Critiquing output...")
            critique = self.critic.critique_output(task, execution_result)
            
            # Step 3: Check if we've achieved success
            if critique['success_score'] >= 8:  # Success threshold
                logger.info(f"Task completed successfully with score: {critique['success_score']}")
                best_result = execution_result
                best_score = critique['success_score']
                break
            
            # Track if this is our best attempt so far
            if critique['success_score'] > best_score:
                best_result = execution_result
                best_score = critique['success_score']
            
            # Step 4: Plan improvements for next iteration
            logger.info("Planning improvements...")
            improvement_plan = self.planner.plan_improvements(
                task, execution_result, critique, current_strategy
            )
            
            # Step 5: Update strategy based on improvement plan
            current_strategy = improvement_plan['updated_strategy']
            
            # Store in memory
            self.memory['attempts'].append(execution_result)
            self.memory['strategies'].append(current_strategy.copy())
            self.memory['critiques'].append(critique)
            self.memory['improvements'].append(improvement_plan)
            
            logger.info(f"Score: {critique['success_score']}/10, Issues: {len(critique['issues'])}")
            
            # Small delay to avoid rate limiting
            time.sleep(0.5)
        
        # Compile final results
        final_result = {
            'task': task,
            'final_output': best_result,
            'final_score': best_score,
            'iterations_used': min(iteration + 1, self.max_iterations),
            'improvement_trace': self.memory.copy(),
            'timestamp': datetime.now().isoformat()
        }
        
        # Save results
        self._save_results(final_result)
        
        return final_result
    
    def _save_results(self, results: Dict[str, Any]):
        """Save results to file for analysis."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results/task_result_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"Results saved to {filename}")


def load_tasks(task_file: str) -> List[Dict[str, Any]]:
    """Load tasks from JSON file."""
    with open(task_file, 'r') as f:
        return json.load(f)


def run_experiments():
    """Run experiments on sample tasks."""
    # Initialize the self-improving agent
    agent = SelfImprovingAgent(max_iterations=3, use_mock=True)
    
    # Load and run tasks
    task_files = ['tasks/math_tasks.json', 'tasks/code_tasks.json']
    
    for task_file in task_files:
        if os.path.exists(task_file):
            logger.info(f"\n=== Running tasks from {task_file} ===")
            tasks = load_tasks(task_file)
            
            for i, task in enumerate(tasks[:2]):  # Run first 2 tasks from each file
                logger.info(f"\n--- Task {i+1}: {task['id']} ---")
                result = agent.solve_task(task)
                
                print(f"\nTask: {task['description']}")
                print(f"Final Score: {result['final_score']}/10")
                print(f"Iterations Used: {result['iterations_used']}")
                print(f"Final Output: {result['final_output']['output'][:200]}...")
                print("-" * 50)


if __name__ == "__main__":
    run_experiments()