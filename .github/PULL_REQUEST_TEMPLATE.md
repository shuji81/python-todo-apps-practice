<!-- I want to review in Japanese. -->
## PRの目的
<!-- PRの目的を記載してください。 -->
本PRの目的を記載してください（例：ユーザー認証機能の追加でのバグ修正など）。

## 変更内容
<!-- 変更内容を箇条書きで記載してください。 -->
変更内容を箇条書きで記載してください（例：新しいAPIエンドポイントの追加、UIの改善など）。

## 影響範囲
<!-- 変更による影響範囲を記載してください。 -->
変更による影響範囲を記載してください（例：既存の機能への影響、パフォーマンスへの影響など）。

## 参考資料
本PRの修正に関連する参考資料を記載してください（例：関連するIssueや設計資料など）。

## レビューに関して
レビューする際には、以下のprefix(接頭辞)を付けましょう。

[must] → かならず変更してね  
[imo] → 自分の意見だとこうだけど修正必須ではないよ(in my opinion)  
[nits] → ささいな指摘(nitpick) 
[ask] → 質問  
[fyi] → 参考情報

Claude のレビューは prefix ではなく独自の深刻度で指摘を出すので、次のように読み替えます。

| prefix | `/code-review` のコメント | `backend-code-reviewer` のレポート |
|---|---|---|
| [must] | `Important:` | `ERROR` |
| [imo] | — | `WARNING` |
| [nits] | `Nit (optional):` | `INFO` |
| [fyi] | `Pre-existing`（この PR より前からある問題） | `INFO` |

## PRのルール
- まずはDraftでPRを作成する。
- レビューに出せる状態になったらOpenにする。
- Openにしたら、手元の Claude Code でレビューを受ける（事前に `gh auth login` で GitHub CLI を認証しておく）。
  - `/code-review <PR番号> --comment` で、指摘を PR にインラインコメントとして付ける（Claude Code の組み込みスキルなので、インストールは不要）。
  - `backend/app/todo/` または設計ドキュメント（`docs/api/`、`docs/database/`、`docs/sequences/`）の変更を含む場合は、`backend-code-reviewer` エージェントでも整合性を確認する。
    - エージェントはファイルを読むことしかできず、PR の差分を取りに行けない。実行する前に `gh pr checkout <PR番号>` で PR のブランチに切り替え、`git diff --name-only origin/develop...HEAD` で変わったファイルを調べて、そのファイル名を渡して依頼する（エージェント自身は git を実行できない）。
    - エージェントは PR にコメントを投稿しないため、出力されたレポートを PR にコメントとして貼る。
- [must]（`Important:` / `ERROR`）の指摘が残っている間はマージしない。
- Claude のレビューはあくまで補助であり、指摘に対応するかどうかと、マージの最終判断は人間が行う。
- レビューなしでのdevelopブランチへのマージは原則禁止
<!-- I want to review in Japanese. -->