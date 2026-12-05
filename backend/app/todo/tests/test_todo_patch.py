"""PATCH /api/todos/{id}/（TODO 部分更新）のテスト。

openapi.yaml に未定義のため、期待値は backend/CLAUDE.md の規約（入力エラーは 400、対象なしは 404）、
TodoPostRequest のバリデーション条件、TodoPostResponse の形式に基づく。
"""

import pytest
from django.db import DatabaseError
from todo.models import Todo

RESPONSE_KEYS = {"id", "title", "description", "status", "created_at", "updated_at"}


@pytest.fixture
def existing(todo_db, make_todo):
    """更新対象の TODO（id=1）が存在する状態にする。"""
    todo = make_todo(id=1, title="元のタイトル", description="元の説明", status="open")
    todo_db.objects.get.return_value = todo
    return todo


class TestTodoPatch:
    # ---- 正常系 ----

    def test_updates_only_given_fields(self, client, todo_db, existing):
        # 指定した項目だけが更新され、他の項目は元の値のまま返る
        response = client.patch("/api/todos/1/", {"status": "done"}, format="json")

        assert response.status_code == 200
        body = response.json()
        assert set(body) == RESPONSE_KEYS
        assert body["status"] == "done"
        assert body["title"] == "元のタイトル"
        assert body["description"] == "元の説明"
        todo_db.save.assert_called_once()

    def test_updates_all_fields(self, client, todo_db, existing):
        # すべての項目を同時に更新できる
        payload = {"title": "新タイトル", "description": "新しい説明", "status": "review"}

        response = client.patch("/api/todos/1/", payload, format="json")

        assert response.status_code == 200
        body = response.json()
        assert {k: body[k] for k in payload} == payload
        todo_db.save.assert_called_once()

    def test_ignores_read_only_fields(self, client, todo_db, existing):
        # id は読み取り専用のため、指定しても変わらない
        response = client.patch("/api/todos/1/", {"id": 999, "title": "新タイトル"}, format="json")

        assert response.status_code == 200
        assert response.json()["id"] == 1

    # ---- 準正常系 ----

    def test_returns_404_when_not_found(self, client, todo_db):
        # 存在しない ID では 404 を返し、保存しない
        todo_db.objects.get.side_effect = Todo.DoesNotExist

        response = client.patch("/api/todos/999/", {"status": "done"}, format="json")

        assert response.status_code == 404
        todo_db.save.assert_not_called()

    @pytest.mark.parametrize(
        ("payload", "field"),
        [
            pytest.param({"title": ""}, "title", id="title空文字"),
            pytest.param({"title": None}, "title", id="titleがnull"),
            pytest.param({"status": "unknown"}, "status", id="statusがenum外"),
        ],
    )
    def test_returns_400_when_invalid(self, client, todo_db, existing, payload, field):
        # 入力が不正な場合は 400 を返し、保存しない
        response = client.patch("/api/todos/1/", payload, format="json")

        assert response.status_code == 400
        assert field in response.json()
        todo_db.save.assert_not_called()

    def test_returns_400_before_lookup_when_invalid(self, client, todo_db):
        # 入力が不正な場合は、対象の有無を確認する前に 400 を返す
        response = client.patch("/api/todos/999/", {"status": "unknown"}, format="json")

        assert response.status_code == 400
        todo_db.objects.get.assert_not_called()

    # ---- データ組み合わせ ----

    @pytest.mark.parametrize(
        ("length", "expected_status"),
        [
            pytest.param(255, 200, id="255文字(上限)"),
            pytest.param(256, 400, id="256文字(上限超過)"),
        ],
    )
    def test_title_length_boundary(self, client, existing, length, expected_status):
        # title は最大 255 文字
        response = client.patch("/api/todos/1/", {"title": "あ" * length}, format="json")

        assert response.status_code == expected_status

    @pytest.mark.parametrize("status", [s.value for s in Todo.Status])
    def test_updates_to_each_status(self, client, existing, status):
        # enum のすべての値に更新できる
        response = client.patch("/api/todos/1/", {"status": status}, format="json")

        assert response.status_code == 200
        assert response.json()["status"] == status

    def test_returns_200_with_empty_body(self, client, todo_db, existing):
        # 更新項目がなくても 200 を返し、元の値のまま返る
        response = client.patch("/api/todos/1/", {}, format="json")

        assert response.status_code == 200
        assert response.json()["title"] == "元のタイトル"

    # ---- 障害発生時 ----

    def test_raises_when_db_error_on_save(self, client, todo_db, existing):
        # 保存時の DB 障害は例外がそのまま送出される（API 仕様に定義がないため現状の挙動を固定）
        todo_db.save.side_effect = DatabaseError

        with pytest.raises(DatabaseError):
            client.patch("/api/todos/1/", {"status": "done"}, format="json")
