"""
Strategy Planner Agent - Plans improvements based on critique feedback.
"""

from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class StrategyPlanner:
    """
    Agent responsible for planning strategic improvements based on critique feedback.
    This is the "meta-cognitive" component that learns from failures and adapts strategies.
    """
    
    def __init__(self, use_mock: bool = True, model: str = "gpt-4"):
        """
        Initialize the strategy planner.
        
        Args:
            use_mock: Whether to use mock planning instead of real API calls
            model: Which LLM model to use for planning
        """
        self.use_mock = use_mock
        self.model = model
        
        # Strategy templates for different improvements
        self.strategy_templates = {
            'step_by_step': {
                'approach': 'step_by_step',
                'instructions': 'Break down the problem into clear, sequential steps. Show your work for each step.',
                'context': 'Focus on methodical problem-solving with explicit steps.'
            },
            'verification': {
                'approach': 'verification',
                'instructions': 'Solve the problem and then verify your answer using an alternative method.',
                'context': 'Double-check all work to ensure accuracy.'
            },
            'optimized': {
                'approach': 'optimized',
                'instructions': 'Focus on creating an efficient, optimized solution with proper error handling.',
                'context': 'Prioritize performance and robustness.'
            },
            'systematic': {
                'approach': 'systematic',
                'instructions': 'Use systematic analysis. Break down into components, analyze relationships, draw conclusions.',
                'context': 'Apply structured reasoning methodology.'
            }
        }
        
        if not use_mock:
            logger.info(f"Initialized planner with {model} (real API)")
        else:
            logger.info("Initialized planner with mock responses")
    
    def plan_improvements(self, task: Dict[str, Any], execution_result: Dict[str, Any], 
                         critique: Dict[str, Any], current_strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Plan strategic improvements based on critique feedback.
        
        Args:
            task: Original task information
            execution_result: Result from TaskExecutor
            critique: Critique from OutputCritic
            current_strategy: Current strategy that was used
            
        Returns:
            Dictionary with improvement plan and updated strategy
        """
        
        if self.use_mock:
            improvement_plan = self._mock_planning(task, execution_result, critique, current_strategy)
        else:
            improvement_plan = self._real_planning(task, execution_result, critique, current_strategy)
        
        return improvement_plan
    
    def _mock_planning(self, task: Dict[str, Any], execution_result: Dict[str, Any], 
                      critique: Dict[str, Any], current_strategy: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mock improvement plans for testing."""
        
        issues = critique['issues']
        task_type = task['type']
        current_approach = current_strategy.get('approach', 'direct')
        
        # Analyze the main issues to determine best improvement strategy
        improvement_strategy = self._select_improvement_strategy(issues, task_type, current_approach)
        
        # Create updated strategy
        updated_strategy = self._create_updated_strategy(
            current_strategy, improvement_strategy, issues, task_type
        )
        
        # Generate specific action items
        action_items = self._generate_action_items(issues, improvement_strategy)
        
        # Assess improvement confidence
        confidence = self._assess_improvement_confidence(issues, current_approach, improvement_strategy)
        
        return {
            'improvement_strategy': improvement_strategy,
            'updated_strategy': updated_strategy,
            'action_items': action_items,
            'confidence': confidence,
            'rationale': self._generate_rationale(issues, improvement_strategy, current_approach)
        }
    
    def _select_improvement_strategy(self, issues: List[Dict], task_type: str, current_approach: str) -> str:
        """Select the best improvement strategy based on identified issues."""
        
        # Count issue types and severities
        issue_types = [issue['type'] for issue in issues]
        high_severity_issues = [issue for issue in issues if issue['severity'] == 'high']
        
        # Strategy selection logic
        if any(issue_type in ['correctness', 'functionality'] for issue_type in issue_types):
            if current_approach != 'verification':
                return 'verification'  # Need to double-check work
            else:
                return 'step_by_step'  # Break it down further
        
        elif any(issue_type in ['showing_work', 'structure'] for issue_type in issue_types):
            return 'step_by_step'  # Need more methodical approach
        
        elif any(issue_type in ['efficiency', 'optimization'] for issue_type in issue_types):
            return 'optimized'  # Focus on optimization
        
        elif any(issue_type in ['logic', 'completeness'] for issue_type in issue_types):
            return 'systematic'  # Need structured reasoning
        
        elif len(high_severity_issues) > 0:
            return 'step_by_step'  # Default for high-severity issues
        
        else:
            # Minor improvements - enhance current approach
            if current_approach == 'direct':
                return 'step_by_step'
            elif current_approach == 'step_by_step':
                return 'verification'
            else:
                return 'optimized'
    
    def _create_updated_strategy(self, current_strategy: Dict[str, Any], improvement_strategy: str, 
                               issues: List[Dict], task_type: str) -> Dict[str, Any]:
        """Create an updated strategy based on the improvement plan."""
        
        # Start with the template for the improvement strategy
        new_strategy = self.strategy_templates[improvement_strategy].copy()
        
        # Add learned lessons from current issues
        learned_lessons = current_strategy.get('learned_lessons', [])
        
        for issue in issues:
            if issue['severity'] in ['high', 'medium']:
                lesson = f"Avoid {issue['type']} issues: {issue['suggestion']}"
                if lesson not in learned_lessons:
                    learned_lessons.append(lesson)
        
        new_strategy['learned_lessons'] = learned_lessons[-5:]  # Keep last 5 lessons
        
        # Task-specific adjustments
        if task_type == 'math':
            new_strategy['instructions'] += " Always verify your arithmetic using alternative methods."
        elif task_type == 'coding':
            new_strategy['instructions'] += " Include proper error handling and documentation."
        elif task_type == 'reasoning':
            new_strategy['instructions'] += " Structure your argument with clear logical flow."
        
        # Add context from previous attempts
        if current_strategy.get('context'):
            new_strategy['context'] += f" Previous context: {current_strategy['context']}"
        
        return new_strategy
    
    def _generate_action_items(self, issues: List[Dict], improvement_strategy: str) -> List[str]:
        """Generate specific action items to address identified issues."""
        
        action_items = []
        
        # Strategy-specific actions
        if improvement_strategy == 'step_by_step':
            action_items.append("Break down the problem into smaller, manageable steps")
            action_items.append("Show work for each step explicitly")
        
        elif improvement_strategy == 'verification':
            action_items.append("Solve the problem using your preferred method")
            action_items.append("Verify the answer using an alternative approach")
            action_items.append("Cross-check all calculations")
        
        elif improvement_strategy == 'optimized':
            action_items.append("Consider algorithmic efficiency improvements")
            action_items.append("Add proper error handling for edge cases")
            action_items.append("Include comprehensive documentation")
        
        elif improvement_strategy == 'systematic':
            action_items.append("Structure reasoning into logical components")
            action_items.append("Analyze relationships between key elements")
            action_items.append("Draw conclusions based on evidence")
        
        # Issue-specific actions
        for issue in issues:
            if issue['severity'] == 'high':
                action_items.append(f"PRIORITY: {issue['suggestion']}")
            elif issue['severity'] == 'medium' and len(action_items) < 5:
                action_items.append(f"Important: {issue['suggestion']}")
        
        return action_items[:6]  # Limit to avoid overwhelming
    
    def _assess_improvement_confidence(self, issues: List[Dict], current_approach: str, 
                                     improvement_strategy: str) -> Dict[str, Any]:
        """Assess confidence in the improvement plan's success."""
        
        high_issues = len([i for i in issues if i['severity'] == 'high'])
        total_issues = len(issues)
        
        # Base confidence on issue severity and strategy change
        if high_issues == 0:
            base_confidence = 0.8
        elif high_issues == 1:
            base_confidence = 0.6
        else:
            base_confidence = 0.4
        
        # Adjust based on strategy change
        if improvement_strategy != current_approach:
            strategy_boost = 0.1  # New approach might help
        else:
            strategy_boost = -0.1  # Same strategy might not improve much
        
        final_confidence = min(0.95, max(0.1, base_confidence + strategy_boost))
        
        confidence_level = 'high' if final_confidence > 0.7 else 'medium' if final_confidence > 0.4 else 'low'
        
        return {
            'score': final_confidence,
            'level': confidence_level,
            'factors': {
                'issue_severity': high_issues,
                'total_issues': total_issues,
                'strategy_change': improvement_strategy != current_approach
            }
        }
    
    def _generate_rationale(self, issues: List[Dict], improvement_strategy: str, current_approach: str) -> str:
        """Generate human-readable rationale for the improvement plan."""
        
        issue_summary = f"Identified {len(issues)} issues"
        if issues:
            high_issues = [i for i in issues if i['severity'] == 'high']
            if high_issues:
                issue_summary += f" including {len(high_issues)} high-severity problems"
        
        strategy_rationale = {
            'step_by_step': "Breaking down the problem systematically should improve clarity and accuracy",
            'verification': "Adding verification steps will help catch errors and build confidence",
            'optimized': "Focusing on optimization will improve efficiency and robustness",
            'systematic': "Structured reasoning will improve logical flow and completeness"
        }
        
        rationale = f"{issue_summary}. {strategy_rationale.get(improvement_strategy, 'Selected strategy should address main issues.')} "
        
        if improvement_strategy != current_approach:
            rationale += f"Switching from '{current_approach}' to '{improvement_strategy}' approach."
        else:
            rationale += f"Refining the '{current_approach}' approach with lessons learned."
        
        return rationale
    
    def _real_planning(self, task: Dict[str, Any], execution_result: Dict[str, Any], 
                      critique: Dict[str, Any], current_strategy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate real improvement plans using LLM API.
        Replace with your preferred implementation.
        """
        
        planning_prompt = f"""
        Based on the following task execution and critique, plan strategic improvements:
        
        Task: {task['description']}
        Task Type: {task['type']}
        
        Current Strategy: {current_strategy}
        
        Execution Output: {execution_result['output'][:500]}...
        
        Critique Summary:
        - Success Score: {critique['success_score']}/10
        - Issues: {len(critique['issues'])} identified
        - Main Issues: {[issue['type'] for issue in critique['issues'][:3]]}
        
        Please provide:
        1. Recommended improvement strategy
        2. Updated strategy configuration
        3. Specific action items
        4. Confidence assessment
        5. Rationale for changes
        
        Focus on actionable improvements that address the identified issues.
        """
        
        # This would make an actual API call
        # response = self._make_api_call(planning_prompt)
        # return self._parse_planning_response(response)
        
        return {
            'improvement_strategy': 'step_by_step',
            'updated_strategy': current_strategy,
            'action_items': ['Real API planning not implemented'],
            'confidence': {'score': 0.5, 'level': 'medium'},
            'rationale': 'API not configured - using fallback strategy'
        }