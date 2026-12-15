from django.urls import path

from . import item_views, views


urlpatterns = [
    path("", views.todo_lists, name="todo_lists"),
    path("new/", views.create_list, name="create_list"),
    path("<int:list_id>/rename/", views.rename_list, name="rename_list"),
    path("<int:list_id>/delete/", views.delete_list, name="delete_list"),
    path("<int:list_id>/", item_views.list_detail, name="list_detail"),
    path("<int:list_id>/items/<int:item_id>/edit/", item_views.edit_item, name="edit_item"),
    path("<int:list_id>/items/<int:item_id>/status/", item_views.update_item_status, name="update_item_status"),
    path("<int:list_id>/items/<int:item_id>/delete/", item_views.delete_item, name="delete_item"),
]
