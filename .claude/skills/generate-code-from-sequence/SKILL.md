---
name: generate-code-from-sequence
description: docs/sequences/ のシーケンス図を読み、図に定義された処理をバックエンドに実装する。既存コードがあれば図と突き合わせ、不足分だけを追加・修正する。
argument-hint: "[シーケンス図のパス]"
disable-model-invocation: true
---

# コードジェネレーター（シーケンス図から実装）

入力：$ARGUMENTS

## 目的

シーケンス図を正として、View・Serializer・Service・Model を実装する。既存コードとの差分だけを埋め、図にない処理は追加しない。

## 入力

- **シーケンス図のパス**（例：`docs/sequences/todo-post.md`）。指定がない場合は `docs/sequences/` の一覧を示して選んでもらう。
- エントリーポイント（View クラスやメソッド）は、図の participant と最初のメッセージ（HTTP メソッドとパス）から特定する。特定できない場合だけ聞く。

## 手順

1. 次を読む。
   - 指定されたシーケンス図
   - `backend/CLAUDE.md` の「アーキテクチャ（MTV + Service）」
   - `docs/api/openapi.yaml` の該当エンドポイント
   - `docs/database/ER図.md` の該当テーブル
2. 図から、呼び出し順・分岐（`alt` / `opt`）・エラー時のレスポンスを抽出する。
3. `backend/app/todo/` 配下の既存コードと図をステップごとに照合し、不足・相違を特定する。
4. 実装計画をユーザーに提示し、承認を得る（形式は下記）。次の場合は計画内で明示する。
   - 既存コードの削除や挙動変更を伴う場合
   - 図と OpenAPI・ER 図が食い違っている場合。どちらを正とするかを質問する
   - Model の変更を伴う場合。マイグレーションが必要になる
5. 承認後にファイルを編集する。既存の命名・スタイル・層の責務を守る。
6. 構文や import の誤りがないか確認する。`docker compose exec backend python app/manage.py check` が通ればそれを実行する。

## 実装計画の提示形式

```
シーケンス図：docs/sequences/todo-post.md（POST /api/todos/）

| # | 図のステップ | 現状 | 対応 |
|---|---|---|---|
| 1 | Serializer で入力検証 | 実装済み | なし |
| 2 | title 未指定で 400 | 未実装 | serializers.py に required を追加 |
| 3 | Service.create_todo 呼び出し | 実装済み | なし |

変更ファイル：
- backend/app/todo/serializers.py：title を必須化
要確認：なし

この計画で進めてよいですか？
```

## 守ること

- 図に定義されていない処理（ログ出力や追加のバリデーションなど）は足さない。必要そうなら提案にとどめる。
- `request` / `Response` は View だけで扱う。Service は「対象なし」のとき `None` / `False` を返す。
- テストは作らない。完了レポートで `/generate-unit-test` の実行を案内する。

## 完了レポート

```
対象シーケンス図：docs/sequences/todo-post.md
変更ファイル：
- backend/app/todo/serializers.py：title を必須化
図との差分：なし（全 6 ステップ反映済み）
次の作業：/generate-unit-test backend/app/todo/views.py TodoListView.post
```
