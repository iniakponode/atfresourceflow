from django.urls import path

from . import views


urlpatterns = [
    path("", views.todo_lists, name="todo_lists"),
    path("new/", views.create_list, name="create_list"),
    path("<int:list_id>/rename/", views.rename_list, name="rename_list"),
    path("<int:list_id>/delete/", views.delete_list, name="delete_list"),
]
