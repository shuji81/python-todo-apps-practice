# TODOアプリ モノレポ構成

- `backend/` : Django REST Framework（APIサーバー）
- `frontend/` : Next.js（フロントエンド）
- DB : MySQL 8.4

すべてのサービスは `docker-compose.yml` で起動します。

---

## セットアップ手順

### 前提

- Docker（Docker Compose v2）がインストールされていること

### 1. DB パスワードを用意する

`docker compose` は `secrets/` 配下のファイルから MySQL のパスワードを読み込みます。`secrets/` は Git 管理外なので、クローン後に作成してください。

```bash
# bash（Git Bash・WSL・macOS・Linux）の場合
# プロジェクトルートで実行（パスワードは任意の値に置き換える）
mkdir -p secrets
printf '%s' 'root-password' > secrets/mysql_root_password
printf '%s' 'user-password' > secrets/mysql_user_password
```

```powershell
# PowerShell の場合
# プロジェクトルートで実行（パスワードは任意の値に置き換える）
New-Item -ItemType Directory -Force secrets | Out-Null
[IO.File]::WriteAllText("$PWD/secrets/mysql_root_password", 'root-password')
[IO.File]::WriteAllText("$PWD/secrets/mysql_user_password", 'user-password')
```

> **注意:** PowerShell の `>` や `Out-File` でファイルを作ると、BOM 付きの UTF-16 や UTF-8 で保存されます。その場合、パスワードの先頭に BOM が付いてしまい、DB に接続できなくなります。上の `WriteAllText` を使ってください（BOM なし・改行なしで書き込めます）。

| ファイル | 用途 |
|---|---|
| `secrets/mysql_root_password` | MySQL の root ユーザーのパスワード |
| `secrets/mysql_user_password` | アプリが使う `todo_user` のパスワード（backend からも参照） |

> **注意:** MySQL のパスワードは、DB ボリュームを初めて作成したときにだけ設定されます。あとからファイルを変更した場合は、`docker compose down -v` でボリュームを削除してから起動し直してください（DB のデータも消えます）。

### 2. コンテナを起動する

```bash
# プロジェクトルートで実行
docker compose up -d --build
```

`db` サービスのヘルスチェックが通過するまで `backend` は起動待機します。  
`docker compose ps` で全サービスが `running` になっていることを確認してください。

| サービス | URL |
|---|---|
| backend（API） | http://localhost:8000/api/todos/ |
| frontend | http://localhost:3000 |

> **補足:** `docker-compose.yml` は backend を開発用ステージ（`backend/Dockerfile` の `dev`）でビルドします。Django の `runserver` で動くため、コードを変更すると自動で再読み込みされます。pytest などの開発専用パッケージもイメージに含まれています。
>
> `requirements.txt` / `requirements-dev.txt` を変更したときは、`docker compose up -d --build` でイメージを作り直してください。
>
> 本番用イメージ（gunicorn で起動し、開発専用パッケージを含まない）は、ステージを指定せずにビルドします: `docker build backend`

### 3. DB マイグレーション

コンテナを起動したあと、DB にテーブルを作成します。

```bash
# プロジェクトルートで実行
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

> **注意:** `pytest` は開発専用の依存パッケージです。`requirements-dev.txt` で管理しており、開発用イメージ（`docker compose` で起動するもの）にだけ含まれ、本番イメージには含まれません。

テストは DB をモックして実行するため、MySQL には接続しません（テスト用 DB も使いません）。DB へのアクセスをモックし忘れると、pytest-django がエラーにします。テストの書き方は `backend/CLAUDE.md` の「テスト規約」を参照してください。

### Docker 経由での実行

#### 1. テストを実行する

セットアップ手順の「2. コンテナを起動する」を済ませてから実行します。テスト用パッケージは開発用イメージに含まれているため、インストールは不要です。

```bash
# backend コンテナ内で pytest を実行
docker compose exec backend pytest
```

詳細出力やフィルタリングが必要な場合：

```bash
# 詳細出力
docker compose exec backend pytest -v

# 特定のファイルのみ
docker compose exec backend pytest app/todo/tests/test_todo_post.py

# テスト名でフィルタ
docker compose exec backend pytest -k "404"

# カバレッジ（目標：分岐カバレッジ 90%）
docker compose exec backend pytest --cov=todo --cov-branch --cov-report=term-missing
```

#### 2. コンテナを停止する

```bash
docker compose down
```

---

### ローカルでの実行

#### 前提

- `backend/` 用の Python 仮想環境を作成し、有効化していること
- `mysqlclient` をビルドできること（MySQL のクライアントライブラリが必要。OS によっては別途インストールが必要）

DB は起動していなくても構いません。

#### 手順

```bash
# プロジェクトルートから backend/ に移動する
cd backend

# dev 依存パッケージのインストール（初回のみ）
pip install -r requirements-dev.txt

# テスト実行
pytest

# 詳細出力
pytest -v

# 特定のファイルのみ
pytest app/todo/tests/test_todo_post.py

# テスト名でフィルタ
pytest -k "404"
```

---

## 目的
- Python/Django REST FrameworkとNext.jsの連携学習
- TODOアプリのAPI/フロント実装
