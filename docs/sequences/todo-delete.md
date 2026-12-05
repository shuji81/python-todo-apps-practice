# TODO削除 API シーケンス図

## 概要

DELETE /api/todos/{todo_id}/ エンドポイントの処理フロー。
`TodoService` 経由で指定した ID の TODO を削除する。削除件数が 0 件（対象なし）の場合は 404 Not Found を返し、削除できた場合は 204 No Content を返す。

レスポンスのIF定義は [openapi.yaml](../api/openapi.yaml) の `/todos/{id}` の `delete` を参照。

## シーケンス図

```mermaid
sequenceDiagram
    autonumber
    participant Client as クライアント
    participant View as TodoDetailView
    participant Service as TodoService
    participant DB as MySQL (todosテーブル)

    Client->>View: DELETE /api/todos/{todo_id}/
    View->>Service: delete_todo(todo_id: int)
    Service->>DB: Todo.objects.filter(id=todo_id).delete()
    Note over DB: DELETE FROM todos<br/>WHERE id = todo_id
    DB-->>Service: (deleted_count: int, { "todo.Todo": deleted_count })
    Service-->>View: deleted: bool（deleted_count > 0）

    alt 対象なし（deleted が False）
        View-->>Client: 404 Not Found（ボディなし）
    else 削除成功（deleted が True）
        View-->>Client: 204 No Content（ボディなし）
    end
```
