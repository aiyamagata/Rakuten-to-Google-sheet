#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
CSVファイルをGoogle Sheetsに書き込むスクリプト
楽天APIで取得したCSVデータをスプレッドシートに転送します
"""

import os
import sys
from google_sheets_client import csv_to_google_sheets

def main():
    """
    メイン処理: CSVファイルをGoogle Sheetsに書き込む
    """
    print("CSV to Google Sheets 変換ツール")
    print("=" * 50)
    
    # 設定
    csv_file_path = "results.csv"  # 楽天APIで生成されたCSVファイル
    credentials_path = "service-account-key.json"  # サービスアカウントのJSONキー
    
    # ファイルの存在確認
    if not os.path.exists(csv_file_path):
        print(f"❌ CSVファイルが見つかりません: {csv_file_path}")
        print("💡 先に楽天API検索を実行してCSVファイルを生成してください")
        sys.exit(1)
    
    if not os.path.exists(credentials_path):
        print(f"❌ サービスアカウントキーファイルが見つかりません: {credentials_path}")
        print("💡 Google Cloud ConsoleからサービスアカウントのJSONキーをダウンロードしてください")
        print("💡 ファイル名を 'service-account-key.json' に変更して同じフォルダに配置してください")
        sys.exit(1)
    
    try:
        # CSVファイルを読み込んでスプレッドシートに書き込み
        spreadsheet_id = csv_to_google_sheets(
            csv_file_path=csv_file_path,
            credentials_path=credentials_path,
            spreadsheet_title="楽天API商品データ",
            sheet_name="商品一覧"
        )
        
        print("\n" + "=" * 50)
        print("🎉 CSV to Google Sheets 変換が完了しました！")
        print(f"📋 スプレッドシートID: {spreadsheet_id}")
        print(f"🔗 スプレッドシートURL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
        print("\n📝 スプレッドシートには以下の情報が含まれています:")
        print("   - ASIN相当（商品コード）")
        print("   - 商品名（title）")
        print("   - 価格（price）")
        print("   - 商品URL（url）")
        print("   - 取得日時（fetched_at）")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {str(e)}")
        print("\n🔧 トラブルシューティング:")
        print("1. サービスアカウントのJSONキーファイルが正しく配置されているか確認")
        print("2. Google Sheets APIが有効になっているか確認")
        print("3. サービスアカウントにスプレッドシート作成権限があるか確認")
        print("4. インターネット接続を確認")
        sys.exit(1)

if __name__ == "__main__":
    main()
