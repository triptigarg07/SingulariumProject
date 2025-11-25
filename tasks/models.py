"""
Task models for the task analyzer application.

Note: For this assignment, we're using a stateless API that doesn't persist tasks.
If persistence was needed, we would define models here.
"""
from django.db import models

# For this assignment, tasks are handled as JSON in the API
# If persistence was required, we could add models like:
#
# class Task(models.Model):
#     title = models.CharField(max_length=200)
#     due_date = models.DateField()
#     estimated_hours = models.FloatField()
#     importance = models.IntegerField()
#     dependencies = models.ManyToManyField('self', symmetrical=False, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#
#     def __str__(self):
#         return self.title

