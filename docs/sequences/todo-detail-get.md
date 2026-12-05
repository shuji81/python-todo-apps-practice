# TODO詳細取得 API シーケンス図

## 概要

GET /api/todos/{todo_id}/ エンドポイントの処理フロー。
`TodoService` 経由で指定した ID の TODO を取得する。存在しない場合は 404 Not Found を返し、存在する場合は `TodoSerializer` で整形して JSON で返す。
`todo_id` が整数でない場合は URL パターン（`<int:todo_id>`）に一致しないため、View は呼ばれずに 404 となる。

レスポンスのIF定義は [openapi.yaml](../api/openapi.yaml) の `#/components/schemas/Todo` を参照。

## シーケンス図

```mermaid
sequenceDiagram
    autonumber
    participant Client as クライアント
    participant View as TodoDetailView
    participant Serializer as TodoSerializer
    participant Service as TodoService
    participant DB as MySQL (todosテーブル)

    Client->>View: GET /api/todos/{todo_id}/
    View->>Service: get_todo(todo_id: int)
    Service->>DB: Todo.objects.get(id=todo_id)
    Note over DB: SELECT * FROM todos<br/>WHERE id = todo_id

    alt 対象なし（Todo.DoesNotExist）
        DB-->>Service: Todo.DoesNotExist 送出
        Service-->>View: None
        View-->>Client: 404 Not Found（ボディなし）
    else 対象あり
        DB-->>Service: Todo(id, title, description, status, created_at, updated_at)
        Service-->>View: todo: Todo
        View->>Serializer: TodoSerializer(todo)
        Serializer-->>View: serializer.data<br/>{ id: int, title: str, description: str,<br/>  status: str, created_at: str, updated_at: str }
        View-->>Client: 200 OK<br/>{ id, title, description, status, created_at, updated_at }
    end
```
