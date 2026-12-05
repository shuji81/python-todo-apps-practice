"""
テスト共通のフィクスチャ。

テストはエンドポイント単位で行い、DB との通信だけをモックする（backend/CLAUDE.md「テスト規約」）。
"""

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from rest_framework.test import APIClient
from todo.models import Todo


@pytest.fixture
def client() -> APIClient:
    """API を URL 経由で呼び出すクライアント。"""
    return APIClient()


@pytest.fixture
def todo_db(mocker) -> SimpleNamespace:
    """Todo の DB アクセスをまとめてモックする。

    - objects: `Todo.objects` の代わりの MagicMock（get / create / all / filter など）
    - save:    `Todo.save` のモック（インスタンスの保存）
    - delete:  `Todo.delete` のモック（インスタンスの削除）

    使用例:
        todo_db.objects.get.return_value = make_todo(id=1)
        todo_db.objects.get.side_effect = Todo.DoesNotExist
        todo_db.objects.filter.return_value.delete.return_value = (1, {"todo.Todo": 1})
    """
    objects = MagicMock(name="Todo.objects")
    mocker.patch.object(Todo, "objects", objects)
    save = mocker.patch.object(Todo, "save", autospec=True)
    delete = mocker.patch.object(Todo, "delete", autospec=True)
    return SimpleNamespace(objects=objects, save=save, delete=delete)


@pytest.fixture
def make_todo():
    """DB を使わずに Todo インスタンスを組み立てる。"""

    def _make(**fields: object) -> Todo:
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        defaults: dict[str, object] = {
            "id": 1,
            "title": "テストTODO",
            "description": "",
            "status": Todo.Status.OPEN,
            "created_at": now,
            "updated_at": now,
        }
        defaults.update(fields)
        return Todo(**defaults)

    return _make
