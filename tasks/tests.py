"""
Unit tests for the task scoring algorithm.
"""
from django.test import TestCase
import sys
import os

# Add project root to path to import scoring module
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from scoring import (
    calculate_urgency_score,
    calculate_importance_score,
    calculate_effort_score,
    calculate_dependency_score,
    calculate_priority_score,
    detect_circular_dependencies,
    validate_task
)
from datetime import datetime, timedelta


class UrgencyScoreTests(TestCase):
    """Test urgency score calculations."""
    
    def test_past_due_task_high_score(self):
        """Past-due tasks should receive high urgency scores."""
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        score = calculate_urgency_score(yesterday)
        self.assertGreater(score, 0.9, "Past-due tasks should score > 0.9")
    
    def test_due_today_high_score(self):
        """Tasks due today should receive high urgency scores."""
        today = datetime.now().strftime('%Y-%m-%d')
        score = calculate_urgency_score(today)
        self.assertAlmostEqual(score, 0.9, places=1, msg="Tasks due today should score ~0.9")
    
    def test_far_future_low_score(self):
        """Tasks far in the future should receive low urgency scores."""
        far_future = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        score = calculate_urgency_score(far_future)
        self.assertLess(score, 0.3, "Far-future tasks should score < 0.3")


class ImportanceScoreTests(TestCase):
    """Test importance score calculations."""
    
    def test_max_importance_high_score(self):
        """Maximum importance (10) should yield high score."""
        score = calculate_importance_score(10)
        self.assertAlmostEqual(score, 1.0, places=2, msg="Importance 10 should score 1.0")
    
    def test_min_importance_low_score(self):
        """Minimum importance (1) should yield low score."""
        score = calculate_importance_score(1)
        self.assertAlmostEqual(score, 0.0, places=2, msg="Importance 1 should score 0.0")
    
    def test_mid_importance_medium_score(self):
        """Mid-level importance (5) should yield medium score."""
        score = calculate_importance_score(5)
        self.assertAlmostEqual(score, 0.44, places=1, msg="Importance 5 should score ~0.44")


class EffortScoreTests(TestCase):
    """Test effort score calculations."""
    
    def test_low_effort_high_score(self):
        """Low-effort tasks (quick wins) should receive high scores."""
        score = calculate_effort_score(1.0)
        self.assertAlmostEqual(score, 1.0, places=1, msg="1-hour tasks should score ~1.0")
    
    def test_high_effort_low_score(self):
        """High-effort tasks should receive lower scores."""
        score = calculate_effort_score(10.0)
        self.assertLess(score, 0.4, msg="10-hour tasks should score < 0.4")
    
    def test_medium_effort_medium_score(self):
        """Medium-effort tasks should receive medium scores."""
        score = calculate_effort_score(4.0)
        self.assertGreater(score, 0.3, msg="4-hour tasks should score > 0.3")
        self.assertLess(score, 0.7, msg="4-hour tasks should score < 0.7")


class DependencyScoreTests(TestCase):
    """Test dependency score calculations."""
    
    def test_no_dependencies_zero_score(self):
        """Tasks with no dependencies should score 0.0."""
        tasks = [
            {'id': 'task1', 'title': 'Task 1', 'dependencies': []},
            {'id': 'task2', 'title': 'Task 2', 'dependencies': []}
        ]
        score = calculate_dependency_score(0, tasks)
        self.assertEqual(score, 0.0, "Tasks with no dependencies should score 0.0")
    
    def test_blocking_task_high_score(self):
        """Tasks that block others should receive higher scores."""
        tasks = [
            {'id': 'task1', 'title': 'Task 1', 'dependencies': []},
            {'id': 'task2', 'title': 'Task 2', 'dependencies': ['task1']},
            {'id': 'task3', 'title': 'Task 3', 'dependencies': ['task1']}
        ]
        score = calculate_dependency_score(0, tasks)
        self.assertGreater(score, 0.5, "Tasks blocking others should score > 0.5")


class PriorityScoreTests(TestCase):
    """Test overall priority score calculations."""
    
    def test_smart_balance_combines_factors(self):
        """Smart balance strategy should combine all factors."""
        today = datetime.now().strftime('%Y-%m-%d')
        task = {
            'title': 'Test Task',
            'due_date': today,
            'estimated_hours': 2,
            'importance': 9,
            'dependencies': []
        }
        tasks = [task]
        score = calculate_priority_score(task, 0, tasks, 'smart_balance')
        # Should be a combination of high urgency, high importance, medium effort
        self.assertGreater(score, 0.5, "Well-balanced task should score > 0.5")
        self.assertLessEqual(score, 1.0, "Score should not exceed 1.0")
    
    def test_fastest_wins_prioritizes_effort(self):
        """Fastest wins strategy should prioritize low effort."""
        task1 = {'estimated_hours': 1, 'importance': 5, 'due_date': '2025-12-31'}
        task2 = {'estimated_hours': 8, 'importance': 10, 'due_date': '2025-11-30'}
        tasks = [task1, task2]
        
        score1 = calculate_priority_score(task1, 0, tasks, 'fastest_wins')
        score2 = calculate_priority_score(task2, 1, tasks, 'fastest_wins')
        
        self.assertGreater(score1, score2, "Low-effort task should score higher in fastest_wins")
    
    def test_high_impact_prioritizes_importance(self):
        """High impact strategy should prioritize importance."""
        task1 = {'importance': 10, 'estimated_hours': 8, 'due_date': '2025-12-31'}
        task2 = {'importance': 2, 'estimated_hours': 1, 'due_date': '2025-11-30'}
        tasks = [task1, task2]
        
        score1 = calculate_priority_score(task1, 0, tasks, 'high_impact')
        score2 = calculate_priority_score(task2, 1, tasks, 'high_impact')
        
        self.assertGreater(score1, score2, "High-importance task should score higher in high_impact")
    
    def test_deadline_driven_prioritizes_urgency(self):
        """Deadline driven strategy should prioritize urgency."""
        today = datetime.now().strftime('%Y-%m-%d')
        far_future = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        
        task1 = {'due_date': today, 'importance': 2, 'estimated_hours': 8}
        task2 = {'due_date': far_future, 'importance': 10, 'estimated_hours': 1}
        tasks = [task1, task2]
        
        score1 = calculate_priority_score(task1, 0, tasks, 'deadline_driven')
        score2 = calculate_priority_score(task2, 1, tasks, 'deadline_driven')
        
        self.assertGreater(score1, score2, "Urgent task should score higher in deadline_driven")


class CircularDependencyTests(TestCase):
    """Test circular dependency detection."""
    
    def test_no_circular_dependencies(self):
        """Tasks without circular dependencies should pass."""
        tasks = [
            {'id': 'task1', 'title': 'Task 1', 'dependencies': []},
            {'id': 'task2', 'title': 'Task 2', 'dependencies': ['task1']},
            {'id': 'task3', 'title': 'Task 3', 'dependencies': ['task2']}
        ]
        has_circular, cycle = detect_circular_dependencies(tasks)
        self.assertFalse(has_circular, "Linear dependencies should not be circular")
    
    def test_detects_circular_dependencies(self):
        """Should detect circular dependencies."""
        tasks = [
            {'id': 'task1', 'title': 'Task 1', 'dependencies': ['task2']},
            {'id': 'task2', 'title': 'Task 2', 'dependencies': ['task1']}
        ]
        has_circular, cycle = detect_circular_dependencies(tasks)
        self.assertTrue(has_circular, "Should detect circular dependency")
        self.assertIsNotNone(cycle, "Should return cycle path")


class ValidationTests(TestCase):
    """Test task validation."""
    
    def test_valid_task_passes(self):
        """Valid tasks should pass validation."""
        task = {
            'title': 'Test Task',
            'due_date': '2025-12-31',
            'estimated_hours': 5,
            'importance': 7,
            'dependencies': []
        }
        is_valid, error = validate_task(task)
        self.assertTrue(is_valid, "Valid task should pass validation")
        self.assertIsNone(error)
    
    def test_missing_field_fails(self):
        """Tasks with missing fields should fail validation."""
        task = {
            'title': 'Test Task',
            'due_date': '2025-12-31',
            # Missing estimated_hours
            'importance': 7,
            'dependencies': []
        }
        is_valid, error = validate_task(task)
        self.assertFalse(is_valid, "Task with missing field should fail")
        self.assertIsNotNone(error)
    
    def test_invalid_importance_fails(self):
        """Tasks with invalid importance should fail validation."""
        task = {
            'title': 'Test Task',
            'due_date': '2025-12-31',
            'estimated_hours': 5,
            'importance': 15,  # Invalid: > 10
            'dependencies': []
        }
        is_valid, error = validate_task(task)
        self.assertFalse(is_valid, "Task with invalid importance should fail")
        self.assertIsNotNone(error)

