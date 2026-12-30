# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 概要

TODO アプリのモノレポ（学習用）。`backend/` は Django REST Framework、`frontend/` は Next.js（現状は create-next-app の雛形のみ）、DB は MySQL 8.4。すべて `docker-compose.yml` で起動する。バックエンド固有のガイドは `backend/CLAUDE.md` にある。

回答・ドキュメント・コメントは日本語で書く（README、プロンプト、PR テンプレートがすべて日本語）。

## コマンド

```bash
# 全サービス起動（backend は db のヘルスチェック通過後に起動）
# backend は Dockerfile の dev ステージ（requirements-dev.txt 入り・runserver で自動リロード）でビルドされる
# requirements*.txt を変更したら --build で作り直す。本番イメージは target 未指定（prod ステージ、gunicorn）
docker compose up -d --build

# バックエンドのテスト（pytest は dev ステージにのみ含まれる）
docker compose exec backend pytest
docker compose exec backend pytest app/todo/tests/test_todo_post.py::TestTodoPost::test_returns_201_with_title_only
docker compose exec backend pytest --cov=todo --cov-branch --cov-report=term-missing  # カバレッジ（目標 90%）

# マイグレーション（初回起動時・マイグレーション追加の取り込み時は migrate。モデル変更時は makemigrations してファイルもコミットする）
docker compose exec backend python app/manage.py makemigrations
docker compose exec backend python app/manage.py migrate
```

`docker compose up` の前に `secrets/mysql_root_password` と `secrets/mysql_user_password` が必要（Git 管理外）。

## 設計ドキュメント（実装との整合を取る対象）

- `docs/api/openapi.yaml`: API 仕様
- `docs/database/ER図.md`: DB 定義
- `docs/sequences/*.md`: API ごとの Mermaid シーケンス図（雛形は `_template.md`）
- `docs/TODOアプリ設計.md`: 画面一覧と URL 一覧（ログインやプロジェクトなど、未実装の将来構想を含む）

## スキル・サブエージェント

`.claude/` にのみ置く（GitHub Copilot 用の `.github/prompts/` などは廃止済み）。規約そのものは `backend/CLAUDE.md` にまとめ、スキルとエージェントからはそこを参照する。

- `/generate-unit-test`: 指定したエンドポイントのテストを生成・補完し（DB はモック）、カバレッジを測る
- `/generate-code-from-sequence`: `docs/sequences/*.md` のシーケンス図からコードを実装する
- `/generate-sequence-from-code`: コードからシーケンス図を逆生成する
- `backend-code-reviewer` エージェント: 設計ドキュメントとの整合性と規約を確認するレビュー（読み取り専用）

新しいスキルを作るときは組み込みの `skill-creator`、エージェントを作るときは `/agents` を使う。

## Git / PR

- ブランチは `feature/*` から `develop` に向けて作成し、`main` には直接 push しない。
- PR は `.github/PULL_REQUEST_TEMPLATE.md` に沿って日本語で書き、まず Draft で作成する。
- `develop` 向けの PR で `backend/` を変更すると、GitHub Actions（`.github/workflows/backend-test.yml`）が pytest を実行し、テストが失敗すると CI も失敗する。カバレッジはログに表示する参考値で、目標の 90% を下回っても失敗にはしない。
- レビューは GitHub Copilot ではなく手元の Claude Code で行う。手順と、Claude の深刻度と prefix の対応表は PR テンプレートを正とする。
  - `/code-review <PR番号> --comment`（組み込みスキル）で指摘を PR にコメントする。コメントは `Important:` / `Nit (optional):` などで始まり、prefix は付かない。
  - `backend/app/todo/` または設計ドキュメントの変更を含む場合は `backend-code-reviewer` でも確認する。エージェントは作業ツリーしか読めないので、先に `gh pr checkout <PR番号>` で PR のブランチに切り替え、`git diff --name-only origin/develop...HEAD` で調べた変更ファイルを渡して依頼する。レポート（`ERROR` / `WARNING` / `INFO`）は PR にコメントとして貼る。
- コミットメッセージは `chore: ...` のような prefix に日本語の本文を続ける。
- 新しいパッケージを追加したら `requirements.txt`（開発専用なら `requirements-dev.txt`）または `package.json` を更新する。
