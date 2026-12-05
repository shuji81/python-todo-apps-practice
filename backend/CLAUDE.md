# backend/CLAUDE.md

## 注意点

- backend コンテナは `gunicorn` で動くため、コードを変更しても自動リロードされない。変更後は再起動する。
- `pytest.ini` では `pythonpath=app` を設定している。コンテナ内では `PYTHONPATH=/backend/app` も設定されているため、import は `from todo.models import ...` の形になる。
- DB の HOST は `db`（compose のサービス名）に固定されている。DB パスワードは `/run/secrets/mysql_user_password` から読み込み、ファイルがなければ環境変数 `MYSQL_USER_PASSWORD` を使う。テストは DB をモックするため、DB には接続しない（下記「テスト規約」）。
- `app/todo/tests/test_models.py` は旧方針（モジュール単位）の仮置き。DB をモックしていないため `Todo.objects.create` のテストは失敗する。エンドポイント単位のテストに置き換えたら削除する。
- `config/todo/urls.py` は使われていない空ファイル。実際のルーティングは `todo/urls.py`（`config/urls.py` から `api/` で読み込まれる）。

## アーキテクチャ（MTV + Service）

このセクションがバックエンドのアーキテクチャ規約の正本。スキル（`/generate-code-from-sequence` など）とレビューエージェント（`backend-code-reviewer`）もここを参照する。

```
Request → View (views.py, APIView) → Service (services.py) → Model (models.py)
             ↕ Serializer (serializers.py) で入力検証・出力整形
```

- **View**: `request` と `Response` を扱うのはこの層だけ。`serializer.is_valid(raise_exception=True)` を呼び、`validated_data` を Service に `**kwargs` で渡す。対象が見つからない場合（Service が `None` / `False` を返す）は 404 を返す。
- **Service**: `request` を受け取らない。ORM を直接操作する。存在しない場合は例外ではなく `None` や `False` を返す。単純な CRUD なら View から Model を直接操作してもよい。

## テスト規約

`/generate-unit-test` と `backend-code-reviewer` はこの規約に従う。

### 方針：エンドポイント単位でテストし、モックは外部との通信だけ

モジュール（View / Serializer / Service）ごとにテストすると、層の間の IF を変えるたびにテストの修正が必要になり、リファクタしにくくなる。そのため、テストは **エンドポイント × HTTP メソッド** を単位とし、HTTP の入出力だけを検証する。

- **呼び出し方**: DRF の `APIClient` で URL（例: `/api/todos/`）を呼ぶ。View・Serializer・Service のクラスやメソッドを直接呼んだり、モックしたりしない。
- **検証するもの**: ステータスコードとレスポンスボディを `docs/api/openapi.yaml` と照合する。必要に応じて、DB モックに渡された値（保存される内容）も確認する。
- **モックするもの**: DB 接続や外部 API など、外部との通信が発生する処理だけ（`pytest-mock` の `mocker` を使う）。テスト用 DB は環境に依存するため使わない。
  - DB は `app/todo/tests/conftest.py` の `todo_db` フィクスチャで、`Todo.objects`（マネージャ）と `Todo.save` / `Todo.delete` をまとめて差し替える。ORM の戻り値は `Todo(id=1, title=..., created_at=...)` のようにメモリ上で組み立てる。
  - `@pytest.mark.django_db` は付けない。付けなければ pytest-django が実 DB へのアクセスをエラーにするため、モック漏れにすぐ気づける。
  - 「障害発生時」は DB モックに `side_effect=DatabaseError` を設定して再現する。

### ファイル・命名

- テストは `app/todo/tests/test_{リソース}_{操作}.py` に置き、シーケンス図のファイル名と合わせる（例: `docs/sequences/todo-post.md` → `test_todo_post.py`）。
- テストクラス名は `Test{リソース}{操作}`（例: `TestTodoPost`）、メソッド名は英語で `test_{観点}_{条件}` とし、意図を日本語コメントで補足する（例: `test_returns_404_when_not_found`）。

### 観点とカバレッジ

- 観点は「正常系・準正常系（入力エラー 400 / 対象なし 404）・データ組み合わせ（境界値、`parametrize`）・障害発生時」の 4 カテゴリ。該当しないカテゴリは、理由を書いたうえで省略してよい。
- 期待値は実装ではなく、`openapi.yaml` と `docs/sequences/` のシーケンス図から決める。
- カバレッジの目標は `todo` アプリの分岐カバレッジ 90% 以上（エンドポイントのテストだけで達成する）。次のコマンドで測る:

```bash
docker compose exec backend pytest --cov=todo --cov-branch --cov-report=term-missing
```
