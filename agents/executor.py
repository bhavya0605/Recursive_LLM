"""
Task Executor Agent - Executes tasks using LLM with given strategy.
"""

import random
import time
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class TaskExecutor:
    """
    Agent responsible for executing tasks using LLM calls.
    Can use either real API calls or mock responses for testing.
    """
    
    def __init__(self, use_mock: bool = True, model: str = "gpt-4"):
        """
        Initialize the task executor.
        
        Args:
            use_mock: Whether to use mock responses instead of real API calls
            model: Which LLM model to use (gpt-4, claude-3, etc.)
        """
        self.use_mock = use_mock
        self.model = model
        
        if not use_mock:
            # Initialize real API client here
            # self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            logger.info(f"Initialized executor with {model} (real API)")
        else:
            logger.info("Initialized executor with mock responses")
    
    def execute_task(self, task: Dict[str, Any], strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task using the given strategy.
        
        Args:
            task: Task dictionary with 'description', 'type', etc.
            strategy: Strategy dictionary with 'approach', 'instructions', etc.
            
        Returns:
            Dictionary with execution results
        """
        # Build the prompt based on task and strategy
        prompt = self._build_prompt(task, strategy)
        
        # Get LLM response
        if self.use_mock:
            response = self._mock_llm_call(task, strategy)
        else:
            response = self._real_llm_call(prompt)
        
        # Package the result
        result = {
            'output': response,
            'prompt_used': prompt,
            'strategy_applied': strategy.copy(),
            'execution_time': time.time(),
            'model': self.model
        }
        
        return result
    
    def _build_prompt(self, task: Dict[str, Any], strategy: Dict[str, Any]) -> str:
        """Build the prompt for the LLM based on task and strategy."""
        
        # Base prompt template
        prompt_parts = []
        
        # Add strategy context if available
        if strategy.get('context'):
            prompt_parts.append(f"Context: {strategy['context']}")
        
        # Add learned lessons from previous attempts
        if strategy.get('learned_lessons'):
            lessons = "\n".join([f"- {lesson}" for lesson in strategy['learned_lessons']])
            prompt_parts.append(f"Lessons learned from previous attempts:\n{lessons}")
        
        # Add specific instructions
        prompt_parts.append(f"Instructions: {strategy['instructions']}")
        
        # Add the actual task
        prompt_parts.append(f"Task: {task['description']}")
        
        # Task-specific additions
        if task['type'] == 'coding':
            prompt_parts.append("Please provide clean, well-commented code with example usage.")
        elif task['type'] == 'math':
            prompt_parts.append("Show your work step by step and verify your answer.")
        elif task['type'] == 'reasoning':
            prompt_parts.append("Think through this logically and explain your reasoning.")
        
        return "\n\n".join(prompt_parts)
    
    def _mock_llm_call(self, task: Dict[str, Any], strategy: Dict[str, Any]) -> str:
        """
        Generate mock responses for testing without API calls.
        This simulates different quality levels based on strategy.
        """
        
        # Simulate processing time
        time.sleep(0.1)
        
        task_type = task['type']
        approach = strategy.get('approach', 'direct')
        
        # Mock responses based on task type and strategy
        if task_type == 'math':
            return self._mock_math_response(task, approach)
        elif task_type == 'coding':
            return self._mock_coding_response(task, approach)
        elif task_type == 'reasoning':
            return self._mock_reasoning_response(task, approach)
        else:
            return f"I'll solve this step by step: {task['description']}"
    
    def _mock_math_response(self, task: Dict[str, Any], approach: str) -> str:
        """Generate mock math responses."""
        
        # Simulate different quality based on approach
        if approach == 'step_by_step':
            return """Let me solve this step by step:

Step 1: I need to find what 35 divided by 5 equals.
Step 2: I can think of this as: how many times does 5 go into 35?
Step 3: 5 × 7 = 35
Step 4: Therefore, 35 ÷ 5 = 7

The answer is 7."""
        
        elif approach == 'verification':
            return """35 ÷ 5 = 7

Let me verify: 7 × 5 = 35 ✓
The answer is correct: 7"""
        
        else:  # direct approach (might have issues)
            # Sometimes give slightly wrong answer to simulate improvement need
            if random.random() < 0.3:
                return "35 divided by 5 is 6."  # Wrong answer
            else:
                return "35 divided by 5 is 7."
    
    def _mock_coding_response(self, task: Dict[str, Any], approach: str) -> str:
        """Generate mock coding responses."""
        
        if 'prime' in task['description'].lower():
            if approach == 'optimized':
                return '''def is_prime(n):
    """
    Check if a number is prime using optimized algorithm.
    Returns True if prime, False otherwise.
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    # Only check odd divisors up to sqrt(n)
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True

# Example usage:
print(is_prime(17))  # True
print(is_prime(15))  # False'''
            
            else:  # direct approach (less optimal)
                return '''def is_prime(n):
    if n < 2:
        return False
    for i in range(2, n):
        if n % i == 0:
            return False
    return True

print(is_prime(17))  # True'''
        
        return f"# Code solution for: {task['description']}\n# Implementation would go here"
    
    def _mock_reasoning_response(self, task: Dict[str, Any], approach: str) -> str:
        """Generate mock reasoning responses."""
        
        if approach == 'systematic':
            return """Let me break this down systematically:

1. First, I'll identify the key components of the problem
2. Then I'll analyze the relationships between them
3. Finally, I'll draw logical conclusions

[Detailed reasoning would follow based on the specific task]"""
        
        else:
            return f"Looking at this problem: {task['description']}\n\nMy analysis suggests... [reasoning continues]"
    
    def _real_llm_call(self, prompt: str) -> str:
        """
        Make actual API call to LLM service.
        Replace this with your preferred LLM API.
        """
        
        # Example with OpenAI (uncomment and modify as needed)
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that solves problems step by step."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"API call failed: {e}")
            return f"Error: Could not complete the task due to API issue: {e}"
        """
        
        # Example with Anthropic Claude
        """
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            
            response = client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"API call failed: {e}")
            return f"Error: Could not complete the task due to API issue: {e}"
        """
        
        # Fallback for demo
        return "Real API call would be made here. Please implement with your preferred LLM service."