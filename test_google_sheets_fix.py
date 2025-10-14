#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Google Sheets API権限問題の修正テストスクリプト
適切なスコープで認証してスプレッドシート作成をテストします
"""

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json

def test_google_sheets_with_proper_scopes():
    """
    適切なスコープでGoogle Sheets APIをテストする
    """
    
    # 必要なスコープを定義
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',  # スプレッドシートの読み書き
        'https://www.googleapis.com/auth/drive.file'     # ファイルの作成・管理
    ]
    
    try:
        print("=== Google Sheets API 修正テスト ===")
        print(f"使用スコープ: {SCOPES}")
        print()
        
        # 認証
        credentials = service_account.Credentials.from_service_account_file(
            'service-account-key.json',
            scopes=SCOPES
        )
        
        print(f"✅ 認証成功")
        print(f"サービスアカウント: {credentials.service_account_email}")
        print()
        
        # Google Sheets APIサービスを構築
        sheets_service = build('sheets', 'v4', credentials=credentials)
        drive_service = build('drive', 'v3', credentials=credentials)
        
        print("✅ Google Sheets API サービス構築成功")
        print()
        
        # スプレッドシート作成テスト
        print("=== スプレッドシート作成テスト ===")
        spreadsheet_body = {
            'properties': {
                'title': '楽天API商品データ_テスト'
            }
        }
        
        result = sheets_service.spreadsheets().create(
            body=spreadsheet_body,
            fields='spreadsheetId,spreadsheetUrl,properties.title'
        ).execute()
        
        spreadsheet_id = result.get('spreadsheetId')
        spreadsheet_url = result.get('spreadsheetUrl')
        title = result.get('properties', {}).get('title')
        
        print(f"✅ スプレッドシート作成成功!")
        print(f"タイトル: {title}")
        print(f"ID: {spreadsheet_id}")
        print(f"URL: {spreadsheet_url}")
        print()
        
        # データ書き込みテスト
        print("=== データ書き込みテスト ===")
        test_data = [
            ['ASIN相当', 'title', 'price', 'url', 'fetched_at'],
            ['test:001', 'テスト商品1', '1000', 'https://example.com/1', '2025-10-15 08:00:00'],
            ['test:002', 'テスト商品2', '2000', 'https://example.com/2', '2025-10-15 08:01:00']
        ]
        
        body = {'values': test_data}
        
        update_result = sheets_service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range='A1:E3',
            valueInputOption='USER_ENTERED',
            body=body
        ).execute()
        
        print(f"✅ データ書き込み成功!")
        print(f"更新セル数: {update_result.get('updatedCells')}")
        print()
        
        print("🎉 すべてのテストが成功しました!")
        print(f"📋 作成されたスプレッドシート: {spreadsheet_url}")
        
        return spreadsheet_id
        
    except HttpError as e:
        print(f"❌ HTTPエラー: {e}")
        print(f"エラーコード: {e.resp.status}")
        
        if e.resp.status == 403:
            print("\n🔍 403エラーの詳細分析:")
            print("1. Google Sheets APIが有効になっていない")
            print("2. サービスアカウントに適切な権限がない")
            print("3. プロジェクトの請求設定が無効")
            
            # エラー詳細を取得
            if hasattr(e, 'content'):
                try:
                    error_content = json.loads(e.content.decode('utf-8'))
                    print(f"エラー詳細: {error_content}")
                except:
                    pass
                    
    except Exception as e:
        print(f"❌ 予期しないエラー: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_google_sheets_with_proper_scopes()
