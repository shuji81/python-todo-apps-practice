---
name: generate-unit-test
description: 指定したエンドポイント（HTTP メソッド + パス）のテストを APIClient で生成・補完し、pytest で実行して分岐カバレッジ 90% 以上を確認する。DB はモックする。
argument-hint: "[HTTPメソッド] [パス]（例：POST /api/todos/）"
disable-model-invocation: true
---

# ユニットテストジェネレーター（エンドポイント単位）

入力：$ARGUMENTS

## 目的

指定されたエンドポイントのテストを `backend/CLAUDE.md` の「テスト規約」に沿って作る。テストは URL 経由の HTTP の入出力だけを検証し、View・Serializer・Service を直接呼んだりモックしたりしない（リファクタで IF が変わってもテストを直さずに済むようにするため）。モックするのは DB など外部との通信だけ。既存テストがあれば不足分だけ追加し、最後に実行とカバレッジ測定まで行う。

## 入力

- **HTTP メソッド**と**パス**（例：`POST /api/todos/`、`GET /api/todos/{id}/`）
- メソッドが省略された場合は、そのパスのすべてのメソッドを対象にする。パスもない場合は `todo/urls.py` のエンドポイント一覧を示して選んでもらう。

## 手順

1. `backend/CLAUDE.md` の「テスト規約」を読む。
2. 仕様を読む。**テストの期待値は実装ではなく仕様から決める。**
   - `docs/api/openapi.yaml` の該当エンドポイント（ステータスコード、レスポンス形式、バリデーション条件）
   - `docs/sequences/{リソース}-{操作}.md`（分岐とエラー時のレスポンス）。なければその旨を完了レポートに書く
3. 実装を読み、モックが必要な DB アクセス（`Todo.objects.get` / `create` / `filter().delete()`、`todo.save()` など）と、分岐（400 / 404 / 例外）を洗い出す。実装はモックの設定とカバレッジ確認のためだけに読み、期待値の根拠にはしない。
4. `backend/app/todo/tests/test_{リソース}_{操作}.py`（例：`test_todo_post.py`）の有無を確認し、既存テストと重複するケースは除く。
5. テスト項目を 4 カテゴリで一覧にしてユーザーに提示し、確認を取る（形式は下記）。該当しないカテゴリは理由を 1 行添えて省略する。
6. 承認後にテストを書く。
7. 実行して、失敗したら直す。パスはコンテナ内の作業ディレクトリ（`/backend`）からの相対パスになる。

   ```bash
   docker compose exec backend pytest --version   # 失敗したら次の行で入れる
   docker compose exec backend pip install -r requirements-dev.txt
   docker compose exec backend pytest app/todo/tests/test_{リソース}_{操作}.py --cov=todo --cov-branch --cov-report=term-missing
   ```

8. 分岐カバレッジが 90% 未満なら、`Missing` に出た行のうち、このエンドポイントが通る経路を埋めるテストを追加して再実行する。他のエンドポイントの経路は完了レポートで案内するだけにする。

**失敗の原因が実装側のバグだと判断した場合**は、テストを実装に合わせて書き換えず、ユーザーに報告して判断を仰ぐ。

## テスト項目の提示形式

```
POST /api/todos/ のテストを backend/app/todo/tests/test_todo_post.py に追加します。追加・修正があれば教えてください。

【正常系】
- test_returns_201_with_title_only  # タイトルのみで作成でき、status が open で返る
【準正常系】
- test_returns_400_when_title_missing  # title 未指定で 400
- test_returns_400_when_status_invalid  # enum 以外の status で 400
【データ組み合わせ】
- test_title_length_boundary（parametrize: 255 文字→201 / 256 文字→400）
- test_returns_201_with_each_status（parametrize）
【障害発生時】
- test_raises_when_db_error  # DB 例外が発生した場合の挙動
```

## 書き方の要点

- `APIClient` で URL を呼ぶ。View・Serializer・Service のクラスやメソッドは import もモックもしない。
- DB は `conftest.py` の `todo_db` フィクスチャでモックする。戻り値の `Todo` は `make_todo` フィクスチャで組み立てる。
  ```python
  def test_returns_404_when_not_found(self, client, todo_db):
      # 存在しない ID では 404 を返す
      todo_db.objects.get.side_effect = Todo.DoesNotExist
      response = client.get("/api/todos/999/")
      assert response.status_code == 404
  ```
- `@pytest.mark.django_db` は付けない（付けなければ、モック漏れによる実 DB アクセスがエラーになる）。
- 保存内容を確認したい場合は、モックの呼び出し引数を確認する（例：`todo_db.objects.create.call_args.kwargs["title"]`）。ただし ORM の呼び出し方そのもの（呼び出し回数やメソッドの連なり）には必要以上に依存しない。
- 「障害発生時」は `todo_db.objects.create.side_effect = DatabaseError` のように設定して再現する。API 仕様にエラー時の定義がない場合は、期待する挙動をユーザーに確認する。
- `APIClient` は `client` フィクスチャ（`@pytest.fixture def client(): return APIClient()`）として各テストファイルか `conftest.py` に置く。
- 複数パターンは `@pytest.mark.parametrize` でまとめる。

## 完了レポート

```
対象：POST /api/todos/（TodoListView.post）
出力：backend/app/todo/tests/test_todo_post.py（新規作成 / 既存補完）
参照した仕様：openapi.yaml、docs/sequences/todo-post.md
テスト数：7件（正常系 1 / 準正常系 2 / 組み合わせ 3 / 障害 1）
結果：7 passed
カバレッジ：todo 全体 78%（分岐）。未カバーは GET /api/todos/{id}/ などの未テストのエンドポイント
次の作業：/generate-unit-test GET /api/todos/{id}/
```
