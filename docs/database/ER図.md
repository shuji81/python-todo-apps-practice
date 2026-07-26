# TODOアプリ DB設計ドキュメント

## 1. DB設計

### 1-1. usersテーブル設計

| カラム名     | 型         | 説明                                 |
|------------|----------|--------------------------------------|
| id         | UUID/INT | アプリ内で一意なユーザーID（主キー）   |
| sub        | VARCHAR  | 外部認証サービスのユーザーID（例：Cognitoのsub、ユニーク、NULL可） |
| name       | VARCHAR  | 表示名（ニックネーム等）              |
| created_at | DATETIME | 作成日時                              |
| updated_at | DATETIME | 更新日時                              |

- メールアドレスやパスワードは保持しない（Cognito等で管理）
- 通知等でメールアドレスが必要な場合はCognito API等で取得
- アプリ独自の追加情報（プロフィール等）は別テーブルで管理
- 外部ID（sub）はCognitoのsub（ユーザー固有ID）を格納

### 1-2. projects テーブル

| カラム名     | 型           | 備考                       |
|--------------|--------------|----------------------------|
| id           | BIGINT       | PK, AUTO_INCREMENT         |
| name         | VARCHAR(255) | プロジェクト名             |
| description  | TEXT         | プロジェクト説明           |
| created_at   | TIMESTAMP    | 作成日時                   |
| updated_at   | TIMESTAMP    | 更新日時                   |

### 1-3. project_user テーブル（プロジェクト管理者・メンバー）

| カラム名     | 型           | 備考                       |
|--------------|--------------|----------------------------|
| id           | BIGINT       | PK, AUTO_INCREMENT         |
| project_id   | BIGINT       | FK: projects.id            |
| user_id      | BIGINT       | FK: users.id               |
| is_admin     | BOOLEAN      | プロジェクト管理者フラグ   |
| created_at   | TIMESTAMP    | 作成日時                   |
| updated_at   | TIMESTAMP    | 更新日時                   |

### 1-4. todos テーブル

| カラム名     | 型           | 備考                                                                 |
|--------------|--------------|---------------------------------------------------------------------|
| id           | BIGINT       | PK, AUTO_INCREMENT                                                  |
| project_id   | BIGINT       | FK: projects.id                                                     |
| assignee_id  | BIGINT       | FK: users.id                                                        |
| title        | VARCHAR(255) | TODOタイトル                                                         |
| description  | TEXT         | TODO内容                                                             |
| status       | ENUM         | 'open','progress', 'pending', 'review', 'done'（デフォルト: 'open'）  |
| created_by   | BIGINT       | FK: users.id（作成者）                                               |
| created_at   | TIMESTAMP    | 作成日時                                                             |
| updated_at   | TIMESTAMP    | 更新日時                                                             |

**備考:**  
- `status`カラムの値は以前は`'open'`, `'closed'`でしたが、より分かりやすくするため、実際には課題作成、進行中、保留中、レビュー中、完了のステータスを表せるように`'open'`,`'progress'`, `'pending'`, `'review'`, `'done'` としました。
- デフォルト値は`'open'`です。
- 複数人が入っているプロジェクトの場合、TODOの担当者がわかるようにしたほうが良いので、 TODOの担当者がわかるようにassignee_idを追加

## 2. ER図

```mermaid
erDiagram
    USERS {
        UUID id PK "アプリ内ユーザーID"
        VARCHAR sub "Cognito等の外部ID"
        VARCHAR name "表示名"
        DATETIME created_at "作成日時"
        DATETIME updated_at "更新日時"
    }
    
    PROFILES {
        UUID id PK "プロフィールID"
        UUID user_id FK "users.idへの外部キー"
        VARCHAR bio "自己紹介など"
        DATETIME created_at
        DATETIME updated_at
    }
    
    TODOS {
        UUID id PK "TODO ID"
        UUID user_id FK "users.idへの外部キー"
        VARCHAR title
        TEXT description
        BOOLEAN is_done
        DATETIME created_at
        DATETIME updated_at
    }
    
    USERS ||--o{ PROFILES : "has"
    USERS ||--o{ TODOS : "has"
```
