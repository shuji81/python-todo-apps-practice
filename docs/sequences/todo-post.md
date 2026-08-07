# TODO作成 API シーケンス図

## 概要

POST /api/todos/ エンドポイントの処理フロー。
クライアントからのリクエストを受け取り、`TodoSerializer` で入力値のバリデーションを行う。
バリデーション失敗時は 400 Bad Request を返し、成功時は `TodoService` 経由で新規 TODO を DB に登録し、作成した TODO を JSON 形式で返す。

リクエスト・レスポンスのIF定義は [openapi.yaml](../api/openapi.yaml) の `#/components/schemas/TodoInput`・`Todo`・`ValidationError` を参照。

## シーケンス図

```mermaid
sequenceDiagram
    autonumber
    participant Client as クライアント
    participant View as TodoListView
    participant Serializer as TodoSerializer
    participant Service as TodoService
    participant DB as MySQL (todosテーブル)

    Client->>View: POST /api/todos/<br/>Content-Type: application/json<br/>{ title, description?, status? }
    View->>Serializer: TodoSerializer(data=request.data)
    View->>Serializer: is_valid(raise_exception=True)

    alt バリデーション失敗（ValidationError）
        Note over Serializer: 失敗条件<br/>・title が未指定 / 空文字 / 256文字以上<br/>・status が enum 値以外
        Serializer-->>View: ValidationError 送出
        View-->>Client: 400 Bad Request<br/>{ "field": ["エラーメッセージ"], ... }
    else バリデーション成功
        Serializer-->>View: validated_data<br/>{ title: str, description: str, status: str }
        View->>Service: create_todo(title: str, description: str, status: str)
        Service->>DB: Todo.objects.create(<br/>  title=title,<br/>  description=description,<br/>  status=status<br/>)
        Note over DB: INSERT INTO todos<br/>id: AUTO_INCREMENT<br/>created_at / updated_at: 自動セット (auto_now_add / auto_now)
        DB-->>Service: Todo(id, title, description, status, created_at, updated_at)
        Service-->>View: todo: Todo
        View->>Serializer: TodoSerializer(todo)
        Serializer-->>View: serializer.data<br/>{ id: int, title: str, description: str,<br/>  status: str, created_at: str, updated_at: str }
        View-->>Client: 201 Created<br/>{ id, title, description, status, created_at, updated_at }
    end
```
