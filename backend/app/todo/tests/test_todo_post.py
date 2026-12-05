"""POST /api/todos/（TODO 新規作成）のテスト。

期待値は docs/api/openapi.yaml の TodoPostRequest / TodoPostResponse / ValidationError と、
docs/sequences/todo-post.md に基づく。
"""

import pytest
from django.db import DatabaseError
from todo.models import Todo

URL = "/api/todos/"
RESPONSE_KEYS = {"id", "title", "description", "status", "created_at", "updated_at"}


@pytest.fixture
def created(todo_db, make_todo):
    """create に渡された値でそのまま Todo を返すようにする。"""
    todo_db.objects.create.side_effect = lambda **fields: make_todo(**fields)
    return todo_db.objects.create


class TestTodoPost:
    # ---- 正常系 ----

    def test_returns_201_with_title_only(self, client, created):
        # title のみで作成でき、description は空文字、status は open が使われる
        response = client.post(URL, {"title": "買い物"}, format="json")

        assert response.status_code == 201
        body = response.json()
        assert set(body) == RESPONSE_KEYS
        assert body["title"] == "買い物"
        assert body["description"] == ""
        assert body["status"] == "open"
        assert created.call_args.kwargs["title"] == "買い物"

    def test_returns_201_with_all_fields(self, client, created):
        # すべての項目を指定すると、その値で保存されて返る
        payload = {"title": "買い物", "description": "牛乳を買う", "status": "progress"}

        response = client.post(URL, payload, format="json")

        assert response.status_code == 201
        body = response.json()
        assert {k: body[k] for k in payload} == payload
        assert created.call_args.kwargs == payload

    def test_ignores_read_only_fields(self, client, created):
        # id / created_at / updated_at は読み取り専用のため、指定しても保存処理に渡されない
        payload = {"title": "買い物", "id": 999, "created_at": "2000-01-01T00:00:00Z"}

        response = client.post(URL, payload, format="json")

        assert response.status_code == 201
        assert not {"id", "created_at", "updated_at"} & set(created.call_args.kwargs)

    # ---- 準正常系 ----

    @pytest.mark.parametrize(
        "payload",
        [
            pytest.param({}, id="title未指定"),
            pytest.param({"title": ""}, id="title空文字"),
            pytest.param({"title": None}, id="titleがnull"),
        ],
    )
    def test_returns_400_when_title_invalid(self, client, todo_db, payload):
        # title が未指定・空文字・null の場合は 400 を返し、保存しない
        response = client.post(URL, payload, format="json")

        assert response.status_code == 400
        assert "title" in response.json()
        todo_db.objects.create.assert_not_called()

    def test_returns_400_when_status_invalid(self, client, todo_db):
        # status が enum 以外の場合は 400 を返し、保存しない
        response = client.post(URL, {"title": "買い物", "status": "unknown"}, format="json")

        assert response.status_code == 400
        assert "status" in response.json()
        todo_db.objects.create.assert_not_called()

    def test_error_body_is_list_of_messages(self, client, todo_db):
        # エラーレスポンスは { フィールド名: [メッセージ, ...] } の形式
        response = client.post(URL, {"title": "", "status": "unknown"}, format="json")

        body = response.json()
        assert set(body) == {"title", "status"}
        assert all(isinstance(v, list) and v and all(isinstance(m, str) for m in v) for v in body.values())

    # ---- データ組み合わせ ----

    @pytest.mark.parametrize(
        ("length", "expected_status"),
        [
            pytest.param(1, 201, id="1文字"),
            pytest.param(255, 201, id="255文字(上限)"),
            pytest.param(256, 400, id="256文字(上限超過)"),
        ],
    )
    def test_title_length_boundary(self, client, created, length, expected_status):
        # title は最大 255 文字
        response = client.post(URL, {"title": "あ" * length}, format="json")

        assert response.status_code == expected_status

    @pytest.mark.parametrize("status", [s.value for s in Todo.Status])
    def test_returns_201_with_each_status(self, client, created, status):
        # enum のすべての値で作成できる
        response = client.post(URL, {"title": "買い物", "status": status}, format="json")

        assert response.status_code == 201
        assert response.json()["status"] == status

    # ---- 障害発生時 ----

    def test_raises_when_db_error(self, client, todo_db):
        # DB 障害時は例外がそのまま送出される（API 仕様に定義がないため現状の挙動を固定）
        todo_db.objects.create.side_effect = DatabaseError

        with pytest.raises(DatabaseError):
            client.post(URL, {"title": "買い物"}, format="json")
