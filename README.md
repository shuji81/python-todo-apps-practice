# TODOアプリ モノレポ構成

- `backend/` : Django REST Framework（APIサーバー）
- `frontend/` : Next.js（フロントエンド）

---

## セットアップ手順

### バックエンド
1. `cd backend`
2. Python仮想環境作成 & 有効化
3. Django, djangorestframeworkインストール
4. Djangoプロジェクト作成

### フロントエンド
1. `cd frontend`
2. Next.jsプロジェクト作成

### DB マイグレーション

コンテナを起動したあと、DB にテーブルを作成します。

```bash
# プロジェクトルートで実行
docker compose up -d --build
docker compose exec backend python app/manage.py migrate
```

- 初回の起動時と、マイグレーションファイルが追加された変更を取り込んだ（pull した）ときに実行してください。
- `docker compose exec backend python app/manage.py showmigrations` で適用状況を確認できます（`[X]` が適用済み）。

モデル（`models.py`）を変更したときは、マイグレーションファイルを作成してからテーブルに反映し、作成したファイルもコミットします。

```bash
docker compose exec backend python app/manage.py makemigrations
docker compose exec backend python app/manage.py migrate
```

---

## テスト実行手順（pytest）

> **注意:** `pytest` は開発専用の依存パッケージです。`requirements-dev.txt` で管理しており、本番 Docker イメージには含まれません。

### Docker経由での実行

#### 1. コンテナを起動する

```bash
# プロジェクトルートで実行
docker compose up -d --build
```

`db` サービスのヘルスチェックが通過するまで `backend` は起動待機します。  
`docker compose ps` で全サービスが `running` になっていることを確認してください。

#### 2. テスト用パッケージをコンテナ内にインストールする

```bash
# backend コンテナ内で dev 依存をインストール（コンテナ再起動で消えるため毎回必要）
docker compose exec backend pip install -r requirements-dev.txt
```

#### 3. テストを実行する

```bash
# backend コンテナ内で pytest を実行
docker compose exec backend pytest
```

詳細出力やフィルタリングが必要な場合：

```bash
# 詳細出力
docker compose exec backend pytest -v

# 特定ディレクトリのみ
docker compose exec backend pytest app/todo/tests/

# テスト名でフィルタ
docker compose exec backend pytest -k "test_create"
```

#### 4. コンテナを停止する

```bash
docker compose down
```

---

### ローカルでの実行

#### 前提
`backend/` ディレクトリで Python 仮想環境を有効化していること。  
また、`pytest.ini` の `DJANGO_SETTINGS_MODULE = config.settings` が参照する DB（MySQL）が起動済みであること。  
DB なしでテストする場合は `@pytest.mark.django_db` を使わないテストのみ実行可能です。

#### 手順

```bash
cd backend

# dev 依存パッケージのインストール（初回のみ）
pip install -r requirements-dev.txt

# テスト実行
pytest

# 詳細出力
pytest -v

# 特定ディレクトリのみ
pytest app/todo/tests/

# テスト名でフィルタ
pytest -k "test_create"
```

---

## 目的
- Python/Django REST FrameworkとNext.jsの連携学習
- TODOアプリのAPI/フロント実装
