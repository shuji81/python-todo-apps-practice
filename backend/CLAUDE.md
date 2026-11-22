# backend/CLAUDE.md

## 注意点

- backend コンテナは `gunicorn` で動くため、コードを変更しても自動リロードされない。変更後は再起動する。
- `pytest.ini` では `pythonpath=app` を設定している。コンテナ内では `PYTHONPATH=/backend/app` も設定されているため、import は `from todo.models import ...` の形になる。
- DB の HOST は `db`（compose のサービス名）に固定されている。そのため、DB を使うテストは実質コンテナ内でしか動かない。DB パスワードは `/run/secrets/mysql_user_password` から読み込み、ファイルがなければ環境変数 `MYSQL_USER_PASSWORD` を使う。
- `app/todo/tests/test_models.py` は仮置きで、`@pytest.mark.django_db` が付いていないため DB を使うテストは失敗する。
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

- テストは `app/todo/tests/test_{対象モジュール}.py` に置く（例: `services.py` → `test_services.py`）。
- テストクラス名は `Test{対象クラス名または処理名}`、メソッド名は英語で `test_{観点}_{条件}` とし、意図を日本語コメントで補足する（例: `test_get_todo_returns_none_when_not_found`）。
- DB を使うテストには `@pytest.mark.django_db` を付け、ORM は実際にテスト DB を使う（Model や ORM をモックしない）。モック（`pytest-mock` の `mocker` を優先）は、DB 障害の再現や外部 API など、実物では再現しにくい依存に限って使う。
- View のテストは DRF の `APIClient` を使い、URL 経由でステータスコードとレスポンスボディを確認する。
- 観点は「正常系・準正常系（入力エラー / 対象なし）・データ組み合わせ（境界値、`parametrize`）・障害発生時」の 4 カテゴリ。対象に該当しないカテゴリは、理由を書いたうえで省略してよい。
- カバレッジの目標は `todo` アプリの分岐カバレッジ 90% 以上。次のコマンドで測る:

```bash
docker compose exec backend pytest --cov=todo --cov-branch --cov-report=term-missing
```
