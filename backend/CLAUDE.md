# backend/CLAUDE.md

## 注意点

- backend コンテナは `gunicorn` で動くため、コードを変更しても自動リロードされない。変更後は再起動する。
- `pytest.ini` では `pythonpath=app` を設定している。コンテナ内では `PYTHONPATH=/backend/app` も設定されているため、import は `from todo.models import ...` の形になる。
- DB の HOST は `db`（compose のサービス名）に固定されている。そのため、DB を使うテストは実質コンテナ内でしか動かない。DB パスワードは `/run/secrets/mysql_user_password` から読み込み、ファイルがなければ環境変数 `MYSQL_USER_PASSWORD` を使う。
- `app/todo/tests/test_models.py` は仮置きで、`@pytest.mark.django_db` が付いていないため DB を使うテストは失敗する。
- `config/todo/urls.py` は使われていない空ファイル。実際のルーティングは `todo/urls.py`（`config/urls.py` から `api/` で読み込まれる）。

## アーキテクチャ（MTV + Service）

`.github/instructions/copilot-instructions.md` に記載された規約に従う。

```
Request → View (views.py, APIView) → Service (services.py) → Model (models.py)
             ↕ Serializer (serializers.py) で入力検証・出力整形
```

- **View**: `request` と `Response` を扱うのはこの層だけ。`serializer.is_valid(raise_exception=True)` を呼び、`validated_data` を Service に `**kwargs` で渡す。対象が見つからない場合（Service が `None` / `False` を返す）は 404 を返す。
- **Service**: `request` を受け取らない。ORM を直接操作する。存在しない場合は例外ではなく `None` や `False` を返す。単純な CRUD なら View から Model を直接操作してもよい。

## レビューとテストの規約

`.github/agents/backend-code-reviewer.agent.md` では、実装がシーケンス図・OpenAPI・ER 図・アーキテクチャ規約と整合しているか、テストカバレッジが 90% 以上あるかを確認する観点でレビューする。`.github/prompts/generate-unit-test.prompt.md` のテスト規約は次のとおり:
- テストクラス名は `Test{対象}`、メソッド名は `test_{観点}_{条件}` とし、日本語コメントで補足する
- モックには `pytest-mock` または `unittest.mock` を使う
- 正常系・準正常系・データ組み合わせ（境界値）・障害発生時の 4 カテゴリを網羅する
