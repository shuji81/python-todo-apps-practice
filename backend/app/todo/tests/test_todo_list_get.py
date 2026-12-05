"""GET /api/todos/（TODO 一覧取得）のテスト。

openapi.yaml に未定義のため、期待値は backend/CLAUDE.md の規約と TodoPostResponse の形式に基づく。
"""

import pytest
from django.db import DatabaseError

URL = "/api/todos/"
RESPONSE_KEYS = {"id", "title", "description", "status", "created_at", "updated_at"}


class TestTodoListGet:
    # ---- 正常系 ----

    def test_returns_200_with_todos(self, client, todo_db, make_todo):
        # 登録済みの TODO を、取得した順序のまま配列で返す
        todo_db.objects.all.return_value = [
            make_todo(id=2, title="二件目"),
            make_todo(id=1, title="一件目", status="done"),
        ]

        response = client.get(URL)

        assert response.status_code == 200
        body = response.json()
        assert [t["id"] for t in body] == [2, 1]
        assert all(set(t) == RESPONSE_KEYS for t in body)
        assert body[1]["title"] == "一件目"
        assert body[1]["status"] == "done"

    # ---- 準正常系 ----

    def test_returns_200_with_empty_list_when_no_todos(self, client, todo_db):
        # TODO が 1 件もない場合は空配列を返す
        todo_db.objects.all.return_value = []

        response = client.get(URL)

        assert response.status_code == 200
        assert response.json() == []

    # 【データ組み合わせ】入力パラメータがないため省略

    # ---- 障害発生時 ----

    def test_raises_when_db_error(self, client, todo_db):
        # DB 障害時は例外がそのまま送出される（API 仕様に定義がないため現状の挙動を固定）
        todo_db.objects.all.side_effect = DatabaseError

        with pytest.raises(DatabaseError):
            client.get(URL)
