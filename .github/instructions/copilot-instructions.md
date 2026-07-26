# プロジェクト構成・開発ガイドライン

## 概要

このプロジェクトは、フルスタックのToDoアプリケーションです。  
バックエンドはPython（Django）、フロントエンドはNext.js（TypeScript）で構成され、Dockerを用いた開発・運用が想定されています。

---

## ディレクトリ構成

```
/
├── backend/         # Django バックエンド
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── db.sqlite3
│       ├── get-pip.py
│       ├── manage.py
│       ├── config/
│       │   ├── asgi.py, settings.py, urls.py, wsgi.py, __init__.py
│       │   └── todo/
│       │       └── urls.py
│       └── todo/
│           └── urls.py
├── frontend/        # Next.js フロントエンド
│   ├── Dockerfile
│   ├── app/
│   │   ├── package.json, tsconfig.json, next.config.ts, ...
│   │   └── src/app/
│   │       ├── globals.css, layout.tsx, page.tsx
├── secrets/         # DBパスワード等のシークレット
│   ├── mysql_root_password
│   └── mysql_user_password
├── docker-compose.yml
└── README.md
```

---

## 開発ルール

### 1. バックエンド（Django）

- `backend/app/`配下でDjangoプロジェクト・アプリを管理。
- 設定ファイルは`config/`、アプリ固有のルーティングは`todo/`に配置。
- 依存パッケージは`requirements.txt`で管理。
- DBはMySQLを使用（`secrets/`利用）。

#### 1-1. アーキテクチャ：MTV（+ Service）

Django は公式に **MTV（Model / Template / View）** パターンを採用している。  
REST API では Template の代わりに **Serializer** を使用する。

| Django MTV | DRF での対応 | ファイル | 役割 |
|---|---|---|---|
| Model (M) | Model | `models.py` | データスキーマ定義・ORM |
| Template (T) | → Serializer | `serializers.py` | JSON シリアライズ・入力バリデーション |
| View (V) | APIView / ViewSet | `views.py` | HTTP リクエスト/レスポンス処理 |
| —（拡張） | Service | `services.py` | ビジネスロジック（複雑な場合に View から分離） |

**データフロー:**
```
HTTP Request
  ↓
V: View (views.py)  ← Serializer で入力検証・出力整形
  ↓（ビジネスロジックがある場合）
Service (services.py)  ← ORM を直接使って DB を操作
  ↓
M: Model (models.py)
```

**各層のルール:**

- **View**: `APIView` または `ViewSet` を使用。`request` / `Response` はこの層のみ扱う。ロジックは Service に委譲する。
- **Service**: `request` オブジェクトを受け取らない。Django ORM を直接使って DB を操作する。シンプルな CRUD は View から直接 Model を操作してもよい。
- **Serializer**: View 層の入出力で使用。`validated_data` をそのまま Service / Model に渡す。
- **Model**: データ定義と ORM。単純なデータ操作ロジックはモデルメソッドに置いてよい。

**Djangoアプリのディレクトリ構成（`todo/`アプリ）:**
```
backend/app/todo/
├── __init__.py
├── models.py          # M: データ定義・ORM
├── serializers.py     # T 相当: シリアライズ・バリデーション
├── views.py           # V: HTTP リクエスト/レスポンス
├── services.py        # V から分離したビジネスロジック（複雑な場合）
├── urls.py            # ルーティング
└── migrations/
    └── __init__.py
```

### 2. フロントエンド（Next.js）

- `frontend/app/`配下でNext.jsアプリを管理。
- TypeScript推奨、設定ファイル（`tsconfig.json`等）は`app/`直下。
- グローバルスタイルは`src/app/globals.css`、ページ・レイアウトは`src/app/`配下。

### 3. Docker・コンテナ

- `docker-compose.yml`で全体のサービスを管理。
- 各サービスごとに`Dockerfile`を用意（`backend/`, `frontend/`）。
- シークレット情報は`secrets/`ディレクトリで管理し、Git管理外とする。

### 4. コーディング規約

- Python: PEP8準拠、型アノテーション推奨。
- TypeScript: 厳格な型チェック、ESLint/Prettier推奨。
- コードレビューを必須とし、main/masterブランチへの直接pushは禁止。

### 5. その他

- README.mdにセットアップ・起動手順を記載すること。
- 新規パッケージ追加時は必ず`requirements.txt`または`package.json`を更新。
- シークレット情報は絶対にリポジトリにコミットしないこと。

---
