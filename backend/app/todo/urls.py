from django.urls import path

from .views import TodoDetailView, TodoListView

urlpatterns = [
    path('todos/', TodoListView.as_view(), name='todo-list'),
    path('todos/<int:todo_id>/', TodoDetailView.as_view(), name='todo-detail'),
]
