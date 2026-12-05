"""GET /api/todos/{id}/（TODO 詳細取得）のテスト。

openapi.yaml に未定義のため、期待値は backend/CLAUDE.md の規約（対象なしは 404）と
TodoPostResponse の形式に基づく。
"""

import pytest
from django.db import DatabaseError
from todo.models import Todo

RESPONSE_KEYS = {"id", "title", "description", "status", "created_at", "updated_at"}


class TestTodoDetailGet:
    # ---- 正常系 ----

    def test_returns_200_with_todo(self, client, todo_db, make_todo):
        # 指定した ID の TODO を返す
        todo_db.objects.get.return_value = make_todo(id=5, title="詳細", description="説明")

        response = client.get("/api/todos/5/")

        assert response.status_code == 200
        body = response.json()
        assert set(body) == RESPONSE_KEYS
        assert body["id"] == 5
        assert body["title"] == "詳細"
        assert body["description"] == "説明"
        assert todo_db.objects.get.call_args.kwargs == {"id": 5}

    # ---- 準正常系 ----

    def test_returns_404_when_not_found(self, client, todo_db):
        # 存在しない ID では 404 を返す
        todo_db.objects.get.side_effect = Todo.DoesNotExist

        response = client.get("/api/todos/999/")

        assert response.status_code == 404

    def test_returns_404_when_id_is_not_integer(self, client, todo_db):
        # ID が整数でない場合は URL に一致せず 404 を返す
        response = client.get("/api/todos/abc/")

        assert response.status_code == 404
        todo_db.objects.get.assert_not_called()

    # 【データ組み合わせ】入力は ID のみで、上記の準正常系で網羅しているため省略

    # ---- 障害発生時 ----

    def test_raises_when_db_error(self, client, todo_db):
        # DB 障害時は例外がそのまま送出される（API 仕様に定義がないため現状の挙動を固定）
        todo_db.objects.get.side_effect = DatabaseError

        with pytest.raises(DatabaseError):
            client.get("/api/todos/1/")
