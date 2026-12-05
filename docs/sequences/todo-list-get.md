# TODO一覧取得 API シーケンス図

## 概要

GET /api/todos/ エンドポイントの処理フロー。
`TodoService` 経由で登録済みの TODO をすべて取得し、`TodoSerializer` で整形して JSON の配列で返す。
並び順は `Todo.Meta.ordering`（`-created_at`）により作成日時の新しい順。0 件の場合は空配列を返す。

レスポンスのIF定義は [openapi.yaml](../api/openapi.yaml) の `#/components/schemas/Todo` を参照。

## シーケンス図

```mermaid
sequenceDiagram
    autonumber
    participant Client as クライアント
    participant View as TodoListView
    participant Serializer as TodoSerializer
    participant Service as TodoService
    participant DB as MySQL (todosテーブル)

    Client->>View: GET /api/todos/
    View->>Service: get_todo_list()
    Service->>DB: list(Todo.objects.all())
    Note over DB: SELECT * FROM todos<br/>ORDER BY created_at DESC
    DB-->>Service: list[Todo]（0 件なら空リスト）
    Service-->>View: todos: list[Todo]
    View->>Serializer: TodoSerializer(todos, many=True)
    Serializer-->>View: serializer.data<br/>[ { id: int, title: str, description: str,<br/>  status: str, created_at: str, updated_at: str }, ... ]
    View-->>Client: 200 OK<br/>[ { id, title, description, status, created_at, updated_at }, ... ]
```
