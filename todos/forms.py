from django import forms

from .models import TodoItem, TodoList


class TodoListForm(forms.ModelForm):
    class Meta:
        model = TodoList
        fields = ("name",)
        labels = {"name": "List name"}


class TodoItemForm(forms.ModelForm):
    class Meta:
        model = TodoItem
        fields = ("text",)
        labels = {"text": "Item"}
