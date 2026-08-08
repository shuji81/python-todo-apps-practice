import pytest
from todo.models import Todo

# TODO：一旦作成しただけでテストは通らない。mockを使ってテストする必要がある。@pytest.mark.django_db
class TestTodoModel:
    def test_create_todo_default_status(self):
        todo = Todo.objects.create(title="テストTODO")
        assert todo.status == Todo.Status.OPEN

    def test_str_returns_title(self):
        todo = Todo(title="タイトル")
        assert str(todo) == "タイトル"
