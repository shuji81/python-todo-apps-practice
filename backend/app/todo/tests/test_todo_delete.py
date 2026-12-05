"""DELETE /api/todos/{id}/（TODO 削除）のテスト。

openapi.yaml に未定義のため、期待値は backend/CLAUDE.md の規約（対象なしは 404）と、
プロジェクト内 TODO 削除 API（204）の仕様に基づく。
"""

import pytest
from django.db import DatabaseError


class TestTodoDelete:
    # ---- 正常系 ----

    def test_returns_204_when_deleted(self, client, todo_db):
        # 削除できた場合は 204 を返し、ボディは空
        todo_db.objects.filter.return_value.delete.return_value = (1, {"todo.Todo": 1})

        response = client.delete("/api/todos/1/")

        assert response.status_code == 204
        assert response.content == b""
        assert todo_db.objects.filter.call_args.kwargs == {"id": 1}

    # ---- 準正常系 ----

    def test_returns_404_when_not_found(self, client, todo_db):
        # 存在しない ID では 404 を返す
        todo_db.objects.filter.return_value.delete.return_value = (0, {})

        response = client.delete("/api/todos/999/")

        assert response.status_code == 404

    # 【データ組み合わせ】入力は ID のみで、上記の正常系・準正常系で網羅しているため省略

    # ---- 障害発生時 ----

    def test_raises_when_db_error(self, client, todo_db):
        # DB 障害時は例外がそのまま送出される（API 仕様に定義がないため現状の挙動を固定）
        todo_db.objects.filter.return_value.delete.side_effect = DatabaseError

        with pytest.raises(DatabaseError):
            client.delete("/api/todos/1/")
