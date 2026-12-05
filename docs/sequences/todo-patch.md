# TODO部分更新 API シーケンス図

## 概要

PATCH /api/todos/{todo_id}/ エンドポイントの処理フロー。
クライアントからのリクエストを受け取り、`TodoSerializer`（`partial=True`）で指定された項目だけを検証する。
バリデーション失敗時は、対象の存在確認より先に 400 Bad Request を返す。成功時は `TodoService` 経由で対象の TODO を取得し、存在しない場合は 404 Not Found を返す。存在する場合は指定された項目だけを更新して保存し、更新後の TODO を JSON で返す。
項目を 1 つも指定しない場合も保存は行われ、現在の値が返る（`updated_at` は更新される）。

リクエスト・レスポンスのIF定義は [openapi.yaml](../api/openapi.yaml) の `#/components/schemas/TodoPatchInput`・`Todo`・`ValidationError` を参照。

## シーケンス図

```mermaid
sequenceDiagram
    autonumber
    participant Client as クライアント
    participant View as TodoDetailView
    participant Serializer as TodoSerializer
    participant Service as TodoService
    participant DB as MySQL (todosテーブル)

    Client->>View: PATCH /api/todos/{todo_id}/<br/>Content-Type: application/json<br/>{ title?, description?, status? }
    View->>Serializer: TodoSerializer(data=request.data, partial=True)
    View->>Serializer: is_valid(raise_exception=True)

    alt バリデーション失敗（ValidationError）
        Note over Serializer: 失敗条件<br/>・title が空文字 / null / 256文字以上<br/>・status が enum 値以外
        Serializer-->>View: ValidationError 送出
        View-->>Client: 400 Bad Request<br/>{ "field": ["エラーメッセージ"], ... }
    else バリデーション成功
        Serializer-->>View: validated_data<br/>{ 指定された項目のみ }
        View->>Service: update_todo(todo_id: int, **validated_data)
        Service->>DB: Todo.objects.get(id=todo_id)
        Note over DB: SELECT * FROM todos<br/>WHERE id = todo_id

        alt 対象なし（Todo.DoesNotExist）
            DB-->>Service: Todo.DoesNotExist 送出
            Service-->>View: None
            View-->>Client: 404 Not Found（ボディなし）
        else 対象あり
            DB-->>Service: Todo(id, title, description, status, created_at, updated_at)
            Note over Service: validated_data の各項目を<br/>setattr(todo, key, value) で反映
            Service->>DB: todo.save()
            Note over DB: UPDATE todos SET ...<br/>WHERE id = todo_id<br/>updated_at: 自動セット (auto_now)
            Service-->>View: todo: Todo
            View->>Serializer: TodoSerializer(todo)
            Serializer-->>View: serializer.data<br/>{ id: int, title: str, description: str,<br/>  status: str, created_at: str, updated_at: str }
            View-->>Client: 200 OK<br/>{ id, title, description, status, created_at, updated_at }
        end
    end
```
