---
name: generate-sequence-from-code
description: 既存コードのエントリーポイント（View のメソッドなど）から呼び出しフローを解析し、docs/sequences/ に Mermaid シーケンス図の Markdown を生成する。
argument-hint: "[ファイルパス] [クラス.メソッド名]"
disable-model-invocation: true
---

# シーケンス図ジェネレーター（コードから逆生成）

入力：$ARGUMENTS

## 目的

実装済みのコードを正として処理フローを図にし、`docs/sequences/_template.md` の形式で保存する。

## 入力

- **ファイルパス**と**クラス.メソッド名**（例：`backend/app/todo/views.py` `TodoListView.get`）。足りないときだけ聞く。
- 次の項目は聞かずに決める。
  - 保存先：`docs/sequences/`
  - ファイル名：`todo-{操作}.md`（kebab-case）。例：一覧取得は `todo-list-get`、作成は `todo-post`、詳細取得は `todo-detail-get`
  - API 名：URL ルーティング（`todo/urls.py`）と HTTP メソッドから付ける（例：「TODO一覧取得 API」）
- 同名のファイルがすでにある場合は、上書きしてよいかを確認する。

## 手順

1. `docs/sequences/_template.md` と、既存の図（例：`todo-post.md`）を読み、書式を合わせる。
2. エントリーポイントから呼び出し先を追う。Serializer、Service、Model、ORM 操作の順に進み、次を漏らさない。
   - `is_valid(raise_exception=True)` による 400
   - Service が `None` / `False` を返した場合の 404
   - 正常時のステータスコードとレスポンスボディ
3. 生成した図を `docs/api/openapi.yaml` の該当エンドポイントと見比べ、食い違いがあれば完了レポートに記載する。図はコードどおりに描く。
4. ファイルを保存する。

## 書式ルール

- 図は必ず ```` ```mermaid ```` のコードブロックで囲む（囲まないと描画されない）。
- `sequenceDiagram` の直後に `autonumber` を付ける。
- participant のエイリアスは英語のクラス名、ラベルは日本語または「クラス名」にする（例：`participant View as TodoListView`）。宣言したのに使っていない participant を残さない。
- 矢印：同期呼び出しは `->>`、返却は `-->>`、非同期は `-)`。
- 分岐は `alt` / `else` / `end`、任意の処理は `opt` / `end`。ブロックは必ず閉じる。
- 変数名・関数名・クラス名はコード上の表記をそのまま使う。
- テンプレートのセクションのうち該当しないもの（外部サービスの IF 定義など）は削除する。

## 完了レポート

```
ファイル：docs/sequences/todo-list-get.md
エントリーポイント：backend/app/todo/views.py > TodoListView.get
participant：クライアント、TodoListView、TodoSerializer、TodoService、MySQL(todos)
OpenAPI との差分：なし
```
