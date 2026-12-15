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
