"""
Priority scoring algorithm for task analysis.

This module contains the core logic for calculating task priority scores
based on multiple factors: urgency, importance, effort, and dependencies.
"""
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import copy

# Configuration for algorithm weights (can be customized)
DEFAULT_WEIGHTS = {
    'urgency': 0.35,
    'importance': 0.30,
    'effort': 0.15,
    'dependencies': 0.20
}


def validate_task(task: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """Validate a task object and return (is_valid, error_message)."""
    required_fields = ['title', 'due_date', 'estimated_hours', 'importance', 'dependencies']
    
    for field in required_fields:
        if field not in task:
            return False, f"Missing required field: {field}"
    
    # Validate title
    if not isinstance(task['title'], str) or not task['title'].strip():
        return False, "Title must be a non-empty string"
    
    # Validate due_date
    try:
        datetime.strptime(task['due_date'], '%Y-%m-%d')
    except (ValueError, TypeError):
        return False, "due_date must be in YYYY-MM-DD format"
    
    # Validate estimated_hours
    try:
        hours = float(task['estimated_hours'])
        if hours <= 0:
            return False, "estimated_hours must be positive"
    except (TypeError, ValueError):
        return False, "estimated_hours must be a positive number"
    
    # Validate importance
    try:
        importance = int(task['importance'])
        if not (1 <= importance <= 10):
            return False, "importance must be between 1 and 10"
    except (TypeError, ValueError):
        return False, "importance must be an integer between 1 and 10"
    
    # Validate dependencies
    if not isinstance(task['dependencies'], list):
        return False, "dependencies must be a list"
    
    return True, None


def detect_circular_dependencies(tasks: List[Dict[str, Any]]) -> Tuple[bool, Optional[List[str]]]:
    """
    Detect circular dependencies in tasks.
    Returns (has_circular, cycle_path) where cycle_path is None if no cycle exists.
    """
    # Build a mapping of task index to dependencies
    task_map = {i: task.get('dependencies', []) for i, task in enumerate(tasks)}
    
    def has_cycle(node: int, visited: set, rec_stack: set, path: List[int]) -> Tuple[bool, List[int]]:
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        # Check dependencies (assuming dependencies are task indices or IDs)
        deps = task_map.get(node, [])
        for dep in deps:
            # If dependency is a string/ID, try to find its index
            if isinstance(dep, str):
                # Try to find task with matching title or ID
                dep_idx = None
                for idx, t in enumerate(tasks):
                    if t.get('id') == dep or t.get('title') == dep:
                        dep_idx = idx
                        break
                if dep_idx is None:
                    continue
                dep = dep_idx
            elif isinstance(dep, int) and 0 <= dep < len(tasks):
                dep_idx = dep
            else:
                continue
            
            if dep_idx not in visited:
                cycle, cycle_path = has_cycle(dep_idx, visited, rec_stack, path.copy())
                if cycle:
                    return True, cycle_path
            elif dep_idx in rec_stack:
                # Found a cycle
                cycle_start = path.index(dep_idx)
                return True, path[cycle_start:] + [dep_idx]
        
        rec_stack.remove(node)
        return False, []
    
    visited = set()
    for i in range(len(tasks)):
        if i not in visited:
            has_cycle_bool, cycle_path = has_cycle(i, visited, set(), [])
            if has_cycle_bool:
                cycle_titles = [tasks[idx].get('title', f'Task {idx}') for idx in cycle_path]
                return True, cycle_titles
    
    return False, None


def calculate_urgency_score(due_date_str: str) -> float:
    """
    Calculate urgency score based on due date.
    Past-due tasks get high scores, near-future tasks get medium-high scores.
    Returns a score between 0 and 1.
    """
    try:
        due_date = datetime.strptime(due_date_str, '%Y-%m-%d').date()
        today = datetime.now().date()
        days_until_due = (due_date - today).days
        
        if days_until_due < 0:
            # Past due - high urgency (score approaches 1.0)
            days_overdue = abs(days_until_due)
            # Exponential increase for overdue tasks
            return min(0.95 + (days_overdue * 0.01), 1.0)
        elif days_until_due == 0:
            # Due today
            return 0.9
        elif days_until_due <= 1:
            # Due tomorrow
            return 0.8
        elif days_until_due <= 3:
            # Due in 2-3 days
            return 0.7
        elif days_until_due <= 7:
            # Due in a week
            return 0.5
        elif days_until_due <= 14:
            # Due in 2 weeks
            return 0.3
        else:
            # More than 2 weeks away
            return max(0.1, 0.3 - (days_until_due - 14) * 0.01)
    except (ValueError, TypeError):
        return 0.5  # Default for invalid dates


def calculate_importance_score(importance: int) -> float:
    """Convert importance (1-10) to normalized score (0-1)."""
    try:
        return (int(importance) - 1) / 9.0
    except (TypeError, ValueError):
        return 0.5


def calculate_effort_score(estimated_hours: float) -> float:
    """
    Calculate effort score - lower effort = higher score (quick wins).
    Returns normalized score between 0 and 1.
    """
    try:
        hours = float(estimated_hours)
        if hours <= 0:
            return 0.5
        
        # Inverse relationship: lower hours = higher score
        # Normalize: 1 hour = 1.0, 8+ hours = 0.1
        if hours <= 1:
            return 1.0
        elif hours <= 2:
            return 0.8
        elif hours <= 4:
            return 0.6
        elif hours <= 8:
            return 0.4
        else:
            return max(0.1, 0.4 - (hours - 8) * 0.02)
    except (TypeError, ValueError):
        return 0.5


def calculate_dependency_score(task_idx: int, tasks: List[Dict[str, Any]]) -> float:
    """
    Calculate dependency score - tasks that block others get higher scores.
    Returns normalized score between 0 and 1.
    """
    task = tasks[task_idx]
    task_id = task.get('id', task_idx)
    task_title = task.get('title', '')
    
    # Count how many tasks depend on this one
    blocking_count = 0
    for other_task in tasks:
        deps = other_task.get('dependencies', [])
        for dep in deps:
            if dep == task_id or dep == task_title or dep == task_idx:
                blocking_count += 1
                break
    
    # Normalize: 0 blocking = 0.0, 1+ blocking = 0.5-1.0
    if blocking_count == 0:
        return 0.0
    elif blocking_count == 1:
        return 0.5
    elif blocking_count == 2:
        return 0.7
    else:
        return min(1.0, 0.7 + (blocking_count - 2) * 0.1)


def calculate_priority_score(task: Dict[str, Any], task_idx: int, tasks: List[Dict[str, Any]], 
                           strategy: str = 'smart_balance', weights: Dict[str, float] = None) -> float:
    """
    Calculate priority score for a task based on the selected strategy.
    Returns a score between 0 and 1.
    """
    if weights is None:
        weights = DEFAULT_WEIGHTS.copy()
    
    if strategy == 'fastest_wins':
        # Prioritize low effort
        return calculate_effort_score(task.get('estimated_hours', 8))
    
    elif strategy == 'high_impact':
        # Prioritize importance
        return calculate_importance_score(task.get('importance', 5))
    
    elif strategy == 'deadline_driven':
        # Prioritize urgency
        return calculate_urgency_score(task.get('due_date', ''))
    
    elif strategy == 'smart_balance':
        # Balanced approach using all factors
        urgency = calculate_urgency_score(task.get('due_date', ''))
        importance = calculate_importance_score(task.get('importance', 5))
        effort = calculate_effort_score(task.get('estimated_hours', 8))
        dependencies = calculate_dependency_score(task_idx, tasks)
        
        score = (
            urgency * weights['urgency'] +
            importance * weights['importance'] +
            effort * weights['effort'] +
            dependencies * weights['dependencies']
        )
        return min(1.0, max(0.0, score))
    
    else:
        # Default to smart_balance
        return calculate_priority_score(task, task_idx, tasks, 'smart_balance', weights)


def get_score_explanation(task: Dict[str, Any], task_idx: int, tasks: List[Dict[str, Any]], 
                         score: float, strategy: str) -> str:
    """Generate an explanation for why a task received its score."""
    explanations = []
    
    if strategy == 'fastest_wins':
        hours = task.get('estimated_hours', 0)
        if hours <= 2:
            explanations.append(f"Quick win: only {hours} hour(s) estimated")
        else:
            explanations.append(f"Requires {hours} hours - not a quick win")
    
    elif strategy == 'high_impact':
        importance = task.get('importance', 5)
        explanations.append(f"Importance rating: {importance}/10")
    
    elif strategy == 'deadline_driven':
        due_date = task.get('due_date', '')
        try:
            due = datetime.strptime(due_date, '%Y-%m-%d').date()
            today = datetime.now().date()
            days = (due - today).days
            if days < 0:
                explanations.append(f"OVERDUE by {abs(days)} day(s)")
            elif days == 0:
                explanations.append("Due TODAY")
            elif days <= 3:
                explanations.append(f"Due in {days} day(s)")
            else:
                explanations.append(f"Due in {days} days")
        except:
            explanations.append("Invalid due date")
    
    elif strategy == 'smart_balance':
        urgency = calculate_urgency_score(task.get('due_date', ''))
        importance = calculate_importance_score(task.get('importance', 5))
        effort = calculate_effort_score(task.get('estimated_hours', 8))
        dependencies = calculate_dependency_score(task_idx, tasks)
        
        if urgency > 0.7:
            explanations.append("High urgency")
        if importance > 0.7:
            explanations.append("High importance")
        if effort > 0.7:
            explanations.append("Quick win (low effort)")
        if dependencies > 0.5:
            blocking = sum(1 for t in tasks if task.get('id', task_idx) in t.get('dependencies', []) or 
                          task.get('title', '') in t.get('dependencies', []))
            explanations.append(f"Blocks {blocking} other task(s)")
    
    if not explanations:
        explanations.append("Standard priority")
    
    return " | ".join(explanations)


def get_priority_label(score: float) -> str:
    """Convert score to priority label."""
    if score >= 0.7:
        return "High"
    elif score >= 0.4:
        return "Medium"
    else:
        return "Low"

