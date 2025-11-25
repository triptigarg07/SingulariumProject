"""
Serializers for task data validation and transformation.
"""
import sys
import os

# Add project root to path to import scoring module
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from scoring import (
    validate_task,
    detect_circular_dependencies,
    calculate_priority_score,
    get_score_explanation,
    get_priority_label
)
import copy


class TaskSerializer:
    """Serializer for task analysis and validation."""
    
    @staticmethod
    def validate_tasks(tasks):
        """
        Validate a list of tasks.
        Returns (is_valid, validated_tasks, error_message)
        """
        if not isinstance(tasks, list) or len(tasks) == 0:
            return False, None, "Tasks must be a non-empty array"
        
        validated_tasks = []
        for i, task in enumerate(tasks):
            is_valid, error = validate_task(task)
            if not is_valid:
                return False, None, f'Task {i}: {error}'
            validated_tasks.append(task)
        
        # Check for circular dependencies
        has_circular, cycle = detect_circular_dependencies(validated_tasks)
        if has_circular:
            return False, None, f'Circular dependency detected: {" -> ".join(cycle)}'
        
        return True, validated_tasks, None
    
    @staticmethod
    def analyze_tasks(tasks, strategy='smart_balance', weights=None):
        """
        Analyze tasks and return sorted list with priority scores.
        """
        is_valid, validated_tasks, error = TaskSerializer.validate_tasks(tasks)
        if not is_valid:
            return None, error
        
        # Calculate scores and add to tasks
        scored_tasks = []
        for i, task in enumerate(validated_tasks):
            task_copy = copy.deepcopy(task)
            score = calculate_priority_score(task, i, validated_tasks, strategy, weights)
            task_copy['priority_score'] = round(score, 3)
            task_copy['priority_label'] = get_priority_label(score)
            task_copy['explanation'] = get_score_explanation(task, i, validated_tasks, score, strategy)
            scored_tasks.append(task_copy)
        
        # Sort by priority score (descending)
        scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return scored_tasks, None
    
    @staticmethod
    def get_suggestions(tasks, strategy='smart_balance', top_n=3):
        """
        Get top N task suggestions.
        """
        scored_tasks, error = TaskSerializer.analyze_tasks(tasks, strategy)
        if error:
            return None, error
        
        top_tasks = scored_tasks[:top_n]
        return top_tasks, None

