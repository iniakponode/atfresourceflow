from django.conf import settings
from django.db import models


class TodoList(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="todo_lists",
    )
    name = models.CharField(max_length=120)

    class Meta:
        ordering = ("name", "pk")

    def __str__(self):
        return self.name


class TodoItem(models.Model):
    todo_list = models.ForeignKey(TodoList, on_delete=models.CASCADE, related_name="items")
    text = models.CharField(max_length=240)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ("is_completed", "pk")

    def __str__(self):
        return self.text
