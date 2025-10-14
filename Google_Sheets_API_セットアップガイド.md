# Google Sheets API セットアップガイド

楽天APIで取得したデータをGoogle Sheetsに書き込むためのセットアップ手順です。

## 1. Google Cloud Console での設定

### 1.1 プロジェクトの作成または選択
1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成するか、既存のプロジェクトを選択

### 1.2 Google Sheets API を有効化
1. 「APIとサービス」→「ライブラリ」に移動
2. 「Google Sheets API」を検索
3. 「有効にする」をクリック

### 1.3 サービスアカウントの作成
1. 「APIとサービス」→「認証情報」に移動
2. 「認証情報を作成」→「サービスアカウント」をクリック
3. サービスアカウント名を入力（例: `rakuten-sheets-integration`）
4. 「作成して続行」をクリック
5. ロールは「編集者」または「オーナー」を選択
6. 「完了」をクリック

### 1.4 サービスアカウントキーの作成
1. 作成したサービスアカウントをクリック
2. 「キー」タブに移動
3. 「鍵を追加」→「新しい鍵を作成」をクリック
4. 「JSON」を選択して「作成」をクリック
5. ダウンロードされたJSONファイルを `service-account-key.json` にリネーム
6. プロジェクトフォルダに配置

## 2. Python依存関係のインストール

```bash
pip install -r requirements.txt
```

## 3. 使用方法

### 3.1 方法1: CSVファイルからスプレッドシートに書き込み

```bash
python csv_to_google_sheets.py
```

この方法では、先に楽天APIでCSVファイルを生成してから、そのCSVをスプレッドシートに書き込みます。

### 3.2 方法2: 楽天APIから直接スプレッドシートに書き込み（推奨）

```bash
python rakuten_to_google_sheets.py
```

この方法では、CSVファイルを経由せずに、楽天APIの検索結果を直接スプレッドシートに書き込みます。

## 4. ファイル構成

```
楽天API/
├── .env                          # 楽天APIのApp ID設定
├── service-account-key.json      # Googleサービスアカウントキー
├── requirements.txt              # Python依存関係
├── google_sheets_client.py       # Google Sheets APIクライアント
├── csv_to_google_sheets.py       # CSV→スプレッドシート変換ツール
├── rakuten_to_google_sheets.py   # 楽天API→スプレッドシート統合ツール
├── multi_search_to_csv.py        # 楽天API検索CSV出力ツール
└── results.csv                   # 楽天API検索結果（CSV形式）
```

## 5. トラブルシューティング

### 5.1 認証エラー
- サービスアカウントのJSONキーファイルが正しく配置されているか確認
- Google Sheets APIが有効になっているか確認
- サービスアカウントに適切な権限があるか確認

### 5.2 権限エラー
- サービスアカウントに「編集者」または「オーナー」ロールが付与されているか確認
- スプレッドシートの共有設定でサービスアカウントのメールアドレスにアクセス権限があるか確認

### 5.3 API制限エラー
- 楽天APIの利用制限に達していないか確認
- Google Sheets APIの利用制限に達していないか確認

## 6. 出力データ形式

スプレッドシートには以下の列が含まれます：

| 列名 | 説明 | 例 |
|------|------|-----|
| ASIN相当 | 商品コード | `gracevally:10000003` |
| title | 商品名 | `楽天ランキング1位★ワイヤレスイヤホン...` |
| price | 価格 | `2780` |
| url | 商品URL | `https://item.rakuten.co.jp/...` |
| fetched_at | 取得日時 | `2025-10-15 07:37:45` |

## 7. 注意事項

- サービスアカウントのJSONキーファイルは機密情報です。外部に公開しないよう注意してください
- 楽天APIの利用制限（1秒間に1リクエスト）を守ってください
- 大量のデータを扱う場合は、Google Sheets APIの制限（1000リクエスト/100秒）に注意してください
