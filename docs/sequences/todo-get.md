# TODO一覧取得API シーケンス図

## 概要

`GET /api/todos/` エンドポイントの処理フロー。
クライアントからのリクエストを受け取り、DBからTODO一覧を取得してJSON形式で返す。

## シーケンス図

```mermaid
sequenceDiagram
    autonumber
    participant Client as クライアント
    participant View as TodoListView
    participant Service as TodoService
    participant Serializer as TodoSerializer
    participant DB as MySQL（todosテーブル）

    Client->>View: GET /api/todos/
    View->>Service: get_todo_list()
    Service->>DB: Todo.objects.all()
    DB-->>Service: List[Todo]
    Service-->>View: todos（List[Todo]）
    View->>Serializer: TodoSerializer(todos, many=True)
    Serializer-->>View: serializer.data
    View-->>Client: 200 OK [{ "id": int, "title": str, "description": str, "status": str, "created_at": str, "updated_at": str }, ...]
```
