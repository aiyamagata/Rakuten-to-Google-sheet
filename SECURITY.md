# セキュリティガイド

## 🔒 機密情報について

このリポジトリには以下の機密情報は**含まれていません**：

- `service-account-key.json` - Googleサービスアカウントの秘密鍵
- `.env` - 環境変数（楽天API App ID等）
- `results.csv` - 個人データを含む検索結果

## 📋 セットアップ手順

### 1. 必要なファイルの作成

以下のファイルを手動で作成してください：

#### `.env`ファイル
```
RAKUTEN_APP_ID=あなたの楽天App_ID
```

#### `service-account-key.json`ファイル
Google Cloud ConsoleからサービスアカウントのJSONキーをダウンロードして配置してください。

### 2. 使用方法

```bash
# 依存関係のインストール
pip install -r requirements.txt

# 楽天APIからGoogle Sheetsに直接書き込み
python3 rakuten_to_google_sheets.py --spreadsheet-id YOUR_SPREADSHEET_ID
```

## ⚠️ 注意事項

- **絶対に機密情報をコミットしないでください**
- サービスアカウントキーは外部に公開しないでください
- 楽天API App IDは外部に公開しないでください
