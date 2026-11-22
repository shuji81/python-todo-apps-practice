---
name: generate-unit-test
description: 指定した関数・メソッドのユニットテストを生成または補完し、pytest で実行して分岐カバレッジ 90% 以上を確認する。
argument-hint: "[ファイルパス] [関数・メソッド名]"
disable-model-invocation: true
---

# ユニットテストジェネレーター

入力：$ARGUMENTS

## 目的

指定された関数・メソッドのテストを `backend/CLAUDE.md` の「テスト規約」に沿って作る。既存テストがあれば不足分だけ追加し、最後に実行とカバレッジ測定まで行う。

## 入力

- **ファイルパス**と**関数・メソッド名**（例：`backend/app/todo/services.py` `TodoService.create_todo`）
- 関数名が省略された場合は、そのファイル内のすべての公開関数・メソッドを対象にする。ファイルパスもない場合だけユーザーに聞く。

## 手順

1. `backend/CLAUDE.md` の「テスト規約」と「アーキテクチャ」を読む。
2. 対象コードを読み、引数・戻り値・分岐（`if`、`try/except`、`None` や `False` を返す経路）・依存先を洗い出す。
3. 関連する設計ドキュメントを確認する。テストの期待値は実装ではなく仕様から決める。
   - View・Serializer の場合は `docs/api/openapi.yaml`（ステータスコード、レスポンス形式、バリデーション条件）
   - Model の場合は `docs/database/ER図.md`（最大長、デフォルト値、選択肢）
4. `backend/app/todo/tests/test_{モジュール名}.py` の有無を確認し、既存テストと重複するケースは除く。
5. テスト項目を 4 カテゴリで一覧にしてユーザーに提示し、確認を取る（形式は下記）。該当しないカテゴリは理由を 1 行添えて省略する。
6. 承認後にテストを書く。
7. 実行して、失敗したら直す。

   ```bash
   docker compose exec backend pip install -r requirements-dev.txt   # pytest が無い場合のみ
   docker compose exec backend pytest app/todo/tests/test_{モジュール名}.py --cov=todo --cov-branch --cov-report=term-missing
   ```

8. 対象モジュールの分岐カバレッジが 90% 未満なら、`Missing` に出た行を埋めるテストを追加して再実行する。

**失敗の原因が実装側のバグだと判断した場合**は、テストを実装に合わせて書き換えず、ユーザーに報告して判断を仰ぐ。

## テスト項目の提示形式

```
以下のテストを追加します。追加・修正があれば教えてください。

【正常系】
- test_create_todo_with_title_only  # タイトルのみで作成でき、status が open になる
【準正常系】
- test_get_todo_returns_none_when_not_found  # 存在しない ID では None を返す
【データ組み合わせ】
- test_create_todo_with_each_status（parametrize）  # 各ステータスで作成できる
【障害発生時】
- test_create_todo_raises_when_db_error  # DB 例外がそのまま送出される
```

## 書き方の要点

- DB を使うテストには `@pytest.mark.django_db` を付ける。ORM はモックしない。
- 「障害発生時」は `mocker.patch.object(Todo.objects, "create", side_effect=DatabaseError)` のように、DB 例外を発生させて再現する。
- View は `rest_framework.test.APIClient` を使い、URL（`/api/todos/`）経由で呼び出す。
- 複数パターンは `@pytest.mark.parametrize` でまとめる。

## 完了レポート

```
対象：backend/app/todo/services.py > TodoService.create_todo
出力：backend/app/todo/tests/test_services.py（新規作成 / 既存補完）
テスト数：5件（正常系 1 / 準正常系 2 / 組み合わせ 1 / 障害 1）
結果：5 passed
カバレッジ：todo/services.py 100%（分岐）
```
