"""
Output Critic Agent - Analyzes and critiques task outputs for improvement.
"""

import re
import random
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class OutputCritic:
    """
    Agent responsible for critiquing task outputs and identifying areas for improvement.
    Uses meta-cognitive analysis to evaluate quality, correctness, and completeness.
    """
    
    def __init__(self, use_mock: bool = True, model: str = "gpt-4"):
        """
        Initialize the output critic.
        
        Args:
            use_mock: Whether to use mock critiques instead of real API calls
            model: Which LLM model to use for critiquing
        """
        self.use_mock = use_mock
        self.model = model
        
        # Critique criteria for different task types
        self.critique_criteria = {
            'math': ['correctness', 'showing_work', 'verification', 'clarity'],
            'coding': ['functionality', 'efficiency', 'readability', 'error_handling', 'documentation'],
            'reasoning': ['logic', 'completeness', 'evidence', 'structure']
        }
        
        if not use_mock:
            logger.info(f"Initialized critic with {model} (real API)")
        else:
            logger.info("Initialized critic with mock responses")
    
    def critique_output(self, task: Dict[str, Any], execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze and critique the execution output.
        
        Args:
            task: Original task information
            execution_result: Result from TaskExecutor
            
        Returns:
            Dictionary with critique analysis and improvement suggestions
        """
        
        output = execution_result['output']
        task_type = task['type']
        
        if self.use_mock:
            critique = self._mock_critique(task, output, task_type)
        else:
            critique = self._real_critique(task, output)
        
        # Add meta-analysis
        critique['meta_analysis'] = self._meta_analyze(task, execution_result, critique)
        
        return critique
    
    def _mock_critique(self, task: Dict[str, Any], output: str, task_type: str) -> Dict[str, Any]:
        """Generate mock critiques for testing."""
        
        if task_type == 'math':
            return self._mock_math_critique(task, output)
        elif task_type == 'coding':
            return self._mock_coding_critique(task, output)
        elif task_type == 'reasoning':
            return self._mock_reasoning_critique(task, output)
        else:
            return self._generic_mock_critique(output)
    
    def _mock_math_critique(self, task: Dict[str, Any], output: str) -> Dict[str, Any]:
        """Generate mock critique for math tasks."""
        
        issues = []
        score = 8  # Start with good score
        
        # Check for common math issues
        if '35 ÷ 5' in task['description'] or '35 divided by 5' in task['description']:
            if '6' in output and '7' not in output:
                issues.append({
                    'type': 'correctness',
                    'severity': 'high',
                    'description': 'The answer appears to be incorrect. 35 ÷ 5 should equal 7, not 6.',
                    'suggestion': 'Double-check your arithmetic. Try using multiplication to verify: 6 × 5 = 30, not 35.'
                })
                score = 3
            elif '7' in output:
                if 'step' not in output.lower():
                    issues.append({
                        'type': 'showing_work',
                        'severity': 'medium',
                        'description': 'While the answer is correct, you should show your work step by step.',
                        'suggestion': 'Break down the division process or show verification through multiplication.'
                    })
                    score = 6
        
        if not issues:
            # Sometimes add minor suggestions for improvement
            if random.random() < 0.3:
                issues.append({
                    'type': 'verification',
                    'severity': 'low',
                    'description': 'Consider adding verification step to double-check your answer.',
                    'suggestion': 'Use multiplication to verify division results.'
                })
                score = 7
        
        return {
            'success_score': score,
            'issues': issues,
            'strengths': self._identify_strengths(output, 'math'),
            'overall_assessment': 'Good' if score >= 7 else 'Needs improvement'
        }
    
    def _mock_coding_critique(self, task: Dict[str, Any], output: str) -> Dict[str, Any]:
        """Generate mock critique for coding tasks."""
        
        issues = []
        score = 7  # Start with decent score
        
        # Check for common coding issues
        if 'def' not in output:
            issues.append({
                'type': 'functionality',
                'severity': 'high',
                'description': 'No function definition found in the code.',
                'suggestion': 'Define a proper function with clear parameters and return values.'
            })
            score = 4
        
        if '# ' not in output and '"""' not in output:
            issues.append({
                'type': 'documentation',
                'severity': 'medium',
                'description': 'Code lacks comments or documentation.',
                'suggestion': 'Add comments to explain the logic and docstrings for functions.'
            })
            score -= 1
        
        # Check for prime number specific issues
        if 'prime' in task['description'].lower():
            if 'range(2, n)' in output:
                issues.append({
                    'type': 'efficiency',
                    'severity': 'medium',
                    'description': 'Algorithm is inefficient - checking all numbers up to n.',
                    'suggestion': 'Only check divisors up to sqrt(n) for better performance.'
                })
                score -= 1
            
            if 'n < 2' not in output:
                issues.append({
                    'type': 'error_handling',
                    'severity': 'medium',
                    'description': 'Missing edge case handling for numbers less than 2.',
                    'suggestion': 'Handle edge cases like n < 2 explicitly.'
                })
                score -= 1
        
        return {
            'success_score': max(score, 1),
            'issues': issues,
            'strengths': self._identify_strengths(output, 'coding'),
            'overall_assessment': 'Good' if score >= 7 else 'Needs improvement'
        }
    
    def _mock_reasoning_critique(self, task: Dict[str, Any], output: str) -> Dict[str, Any]:
        """Generate mock critique for reasoning tasks."""
        
        issues = []
        score = 6
        
        # Check reasoning structure
        if not any(word in output.lower() for word in ['first', 'then', 'finally', 'step', '1.', '2.']):
            issues.append({
                'type': 'structure',
                'severity': 'medium',
                'description': 'Reasoning lacks clear step-by-step structure.',
                'suggestion': 'Organize your reasoning into clear, numbered steps or logical flow.'
            })
            score -= 2
        
        if len(output) < 100:
            issues.append({
                'type': 'completeness',
                'severity': 'medium',
                'description': 'Response seems too brief for a reasoning task.',
                'suggestion': 'Provide more detailed analysis and explanation of your reasoning process.'
            })
            score -= 1
        
        return {
            'success_score': max(score, 1),
            'issues': issues,
            'strengths': self._identify_strengths(output, 'reasoning'),
            'overall_assessment': 'Adequate' if score >= 5 else 'Needs improvement'
        }
    
    def _generic_mock_critique(self, output: str) -> Dict[str, Any]:
        """Generic critique for unknown task types."""
        
        return {
            'success_score': 5,
            'issues': [{
                'type': 'general',
                'severity': 'low',
                'description': 'Unable to provide specific critique for this task type.',
                'suggestion': 'Consider providing more context about the expected output format.'
            }],
            'strengths': ['Response provided'],
            'overall_assessment': 'Generic response'
        }
    
    def _identify_strengths(self, output: str, task_type: str) -> List[str]:
        """Identify positive aspects of the output."""
        
        strengths = []
        
        if task_type == 'math':
            if 'step' in output.lower():
                strengths.append('Shows step-by-step work')
            if any(op in output for op in ['×', '*', '÷', '/']):
                strengths.append('Uses mathematical notation')
            if 'verify' in output.lower() or 'check' in output.lower():
                strengths.append('Includes verification')
        
        elif task_type == 'coding':
            if 'def ' in output:
                strengths.append('Proper function definition')
            if '#' in output or '"""' in output:
                strengths.append('Includes documentation')
            if 'print(' in output:
                strengths.append('Provides example usage')
            if 'if ' in output:
                strengths.append('Handles conditional logic')
        
        elif task_type == 'reasoning':
            if any(word in output.lower() for word in ['because', 'therefore', 'thus', 'since']):
                strengths.append('Uses logical connectives')
            if len(output) > 200:
                strengths.append('Comprehensive analysis')
        
        return strengths if strengths else ['Response provided']
    
    def _meta_analyze(self, task: Dict[str, Any], execution_result: Dict[str, Any], critique: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform meta-analysis of the critique and execution process.
        This is where the "meta-cognitive" aspect comes in.
        """
        
        strategy_used = execution_result.get('strategy_applied', {})
        
        meta_insights = {
            'strategy_effectiveness': self._assess_strategy_effectiveness(strategy_used, critique),
            'improvement_potential': self._assess_improvement_potential(critique),
            'learning_opportunities': self._identify_learning_opportunities(task, critique),
            'confidence_level': self._estimate_confidence(critique)
        }
        
        return meta_insights
    
    def _assess_strategy_effectiveness(self, strategy: Dict[str, Any], critique: Dict[str, Any]) -> Dict[str, Any]:
        """Assess how well the current strategy worked."""
        
        score = critique['success_score']
        approach = strategy.get('approach', 'unknown')
        
        if score >= 8:
            effectiveness = 'high'
        elif score >= 6:
            effectiveness = 'medium'
        else:
            effectiveness = 'low'
        
        return {
            'rating': effectiveness,
            'score': score,
            'approach_used': approach,
            'recommendation': 'continue' if effectiveness == 'high' else 'modify'
        }
    
    def _assess_improvement_potential(self, critique: Dict[str, Any]) -> Dict[str, Any]:
        """Assess the potential for improvement in the next iteration."""
        
        high_severity_issues = len([i for i in critique['issues'] if i['severity'] == 'high'])
        total_issues = len(critique['issues'])
        
        if high_severity_issues > 0:
            potential = 'high'
        elif total_issues > 2:
            potential = 'medium'
        else:
            potential = 'low'
        
        return {
            'level': potential,
            'priority_issues': high_severity_issues,
            'total_issues': total_issues
        }
    
    def _identify_learning_opportunities(self, task: Dict[str, Any], critique: Dict[str, Any]) -> List[str]:
        """Identify what can be learned for future attempts."""
        
        opportunities = []
        
        for issue in critique['issues']:
            if issue['severity'] == 'high':
                opportunities.append(f"Critical: {issue['description']}")
            elif issue['severity'] == 'medium':
                opportunities.append(f"Important: {issue['description']}")
        
        return opportunities[:3]  # Limit to top 3 to avoid overwhelming
    
    def _estimate_confidence(self, critique: Dict[str, Any]) -> float:
        """Estimate confidence in the critique assessment."""
        
        # Simple heuristic based on number of issues and their severity
        high_issues = len([i for i in critique['issues'] if i['severity'] == 'high'])
        medium_issues = len([i for i in critique['issues'] if i['severity'] == 'medium'])
        
        if high_issues == 0 and medium_issues <= 1:
            return 0.9
        elif high_issues <= 1:
            return 0.7
        else:
            return 0.5
    
    def _real_critique(self, task: Dict[str, Any], output: str) -> Dict[str, Any]:
        """
        Generate real critique using LLM API.
        Replace with your preferred implementation.
        """
        
        critique_prompt = f"""
        Please critique the following output for the given task:
        
        Task: {task['description']}
        Task Type: {task['type']}
        
        Output to critique:
        {output}
        
        Please provide:
        1. A success score from 1-10
        2. List of specific issues with severity (high/medium/low)
        3. Constructive suggestions for improvement
        4. Identified strengths
        
        Format your response as a structured analysis.
        """
        
        # This would make an actual API call
        # response = self._make_api_call(critique_prompt)
        # return self._parse_critique_response(response)
        
        return {
            'success_score': 5,
            'issues': [{'type': 'api', 'severity': 'low', 'description': 'Real API critique not implemented', 'suggestion': 'Implement real API calls'}],
            'strengths': ['Placeholder response'],
            'overall_assessment': 'API not configured'
        }