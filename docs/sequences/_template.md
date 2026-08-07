# [API名] シーケンス図

## 概要

[対象APIや処理の説明（エンドポイント・処理の目的・入出力の概要）]

## シーケンス図

```mermaid
sequenceDiagram
    autonumber
    participant Client as クライアント
    participant View as [ViewクラスName]
    participant Serializer as [SerializerクラスName]
    participant Service as [ServiceクラスName]
    participant DB as MySQL ([テーブル名]テーブル)

    Client->>[ViewクラスName]: [HTTPメソッド] [パス]<br/>{ [リクエストパラメータ] }
    [ViewクラスName]->>[SerializerクラスName]: [SerializerクラスName](data=request.data)
    [ViewクラスName]->>[SerializerクラスName]: is_valid(raise_exception=True)

    alt バリデーション失敗（ValidationError）
        Note over [SerializerクラスName]: 失敗条件<br/>・[条件1]<br/>・[条件2]
        [SerializerクラスName]-->>[ViewクラスName]: ValidationError 送出
        [ViewクラスName]-->>Client: 400 Bad Request<br/>{ "field": ["エラーメッセージ"], ... }
    else バリデーション成功
        [SerializerクラスName]-->>[ViewクラスName]: validated_data<br/>{ [フィールド名]: [型], ... }
        [ViewクラスName]->>[ServiceクラスName]: [メソッド名]([引数])
        [ServiceクラスName]->>DB: [ORM操作]
        Note over DB: [DB操作の補足]
        DB-->>[ServiceクラスName]: [Modelクラス名]([フィールド一覧])
        [ServiceクラスName]-->>[ViewクラスName]: [戻り値]
        [ViewクラスName]->>[SerializerクラスName]: [SerializerクラスName]([戻り値])
        [SerializerクラスName]-->>[ViewクラスName]: serializer.data<br/>{ [レスポンスフィールド] }
        [ViewクラスName]-->>Client: [ステータスコード] [レスポンスボディ]
    end
```

## IF定義（外部サービス連携）
<!-- 外部サービスへの接続がある場合のみ記載。不要な場合は本セクションを削除する -->

### [外部サービス名]

| 項目       | 内容                        |
|------------|-----------------------------|
| 接続先     | [URL / ホスト名]             |
| メソッド   | [GET / POST / PUT / DELETE]  |
| リクエスト | [パラメータ・ボディ]         |
| レスポンス | [返却値・ステータスコード]   |
| エラー処理 | [エラー時の動作・ステータス] |
