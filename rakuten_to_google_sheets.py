#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
楽天APIから直接Google Sheetsにデータを書き込む統合スクリプト
CSVファイルを経由せずに、楽天APIの検索結果を直接スプレッドシートに保存します
"""

import os
import time
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from multi_search_to_csv import search_item_with_retry, extract_item_data
from google_sheets_client import GoogleSheetsClient

# 環境変数を読み込み
load_dotenv()

def search_and_write_to_sheets(keywords, credentials_path, spreadsheet_id=None, spreadsheet_title=None, hits_per_keyword=10):
    """
    楽天APIで検索して直接Google Sheetsに書き込む
    
    Args:
        keywords (list): 検索キーワードのリスト
        credentials_path (str): サービスアカウントのJSONキーファイルパス
        spreadsheet_id (str): 既存のスプレッドシートID（Noneの場合は新規作成を試行）
        spreadsheet_title (str): スプレッドシートのタイトル
        hits_per_keyword (int): キーワードあたりの取得商品数
    
    Returns:
        str: 使用されたスプレッドシートのID
    """
    all_results = []
    
    print(f"楽天API → Google Sheets 統合処理開始")
    print(f"検索キーワード: {keywords}")
    print(f"キーワードあたりの取得数: {hits_per_keyword}")
    print("=" * 60)
    
    # 楽天APIで検索実行
    for i, keyword in enumerate(keywords, 1):
        print(f"\n[{i}/{len(keywords)}] 検索中: '{keyword}'")
        
        try:
            # 現在時刻を取得
            fetched_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # 商品検索を実行
            search_results = search_item_with_retry(keyword, hits_per_keyword)
            
            # 商品データを抽出
            items = search_results.get('Items', [])
            if items:
                extracted_data = extract_item_data(items, keyword, fetched_at)
                all_results.extend(extracted_data)
                print(f"  -> 成功: {len(extracted_data)}件の商品を取得")
            else:
                print(f"  -> 警告: '{keyword}'の検索結果が見つかりませんでした")
            
            # レート制限対策のため1秒待機
            if i < len(keywords):
                print(f"  -> レート制限対策: 1秒待機中...")
                time.sleep(1)
                
        except Exception as e:
            print(f"  -> エラー: {str(e)}")
            print(f"  -> '{keyword}'の検索をスキップします")
            continue
    
    if not all_results:
        raise Exception("検索結果が0件でした。キーワードまたはAPIの設定を確認してください")
    
    # データをDataFrameに変換
    df = pd.DataFrame(all_results)
    
    # カラム名を要件に合わせて変更
    df = df.rename(columns={
        'item_code': 'ASIN相当',
        'title': 'title',
        'price': 'price',
        'url': 'url',
        'fetched_at': 'fetched_at'
    })
    
    # keywordカラムを削除
    df = df.drop('keyword', axis=1)
    
    print(f"\n📊 データ準備完了: {len(all_results)}件の商品データ")
    
    # Google Sheetsクライアントを初期化
    print(f"\n🔐 Google Sheets API認証中...")
    sheets_client = GoogleSheetsClient(credentials_path)
    
    # スプレッドシートIDの処理
    if spreadsheet_id:
        print(f"\n📋 既存のスプレッドシートを使用: {spreadsheet_id}")
    else:
        # スプレッドシートタイトルの設定
        if not spreadsheet_title:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            spreadsheet_title = f"楽天API商品データ_{timestamp}"
        
        # 新しいスプレッドシートを作成を試行
        try:
            print(f"\n📋 スプレッドシート作成中: {spreadsheet_title}")
            spreadsheet_id = sheets_client.create_spreadsheet(spreadsheet_title)
        except Exception as e:
            print(f"❌ スプレッドシート作成に失敗: {str(e)}")
            print(f"\n💡 解決策:")
            print(f"1. Google Cloud ConsoleでサービスアカウントにGoogle Sheets API権限を付与")
            print(f"2. または、既存のスプレッドシートIDを指定して実行")
            print(f"\n📝 既存スプレッドシートを使用する場合:")
            print(f"python rakuten_to_google_sheets.py --spreadsheet-id YOUR_SPREADSHEET_ID")
            raise
    
    # データを書き込み（日本語のシート名を使用）
    print(f"\n✍️ データ書き込み中...")
    sheets_client.write_data_to_sheet(spreadsheet_id, "シート1", df)
    
    # 書式を設定（ヘッダー行を太字）
    print(f"\n🎨 書式設定中...")
    sheets_client.format_sheet(spreadsheet_id, "シート1", header_row=True)
    
    return spreadsheet_id, df

def main():
    """
    メイン処理
    """
    import sys
    
    # コマンドライン引数の処理
    spreadsheet_id = None
    if len(sys.argv) > 1 and sys.argv[1] == '--spreadsheet-id' and len(sys.argv) > 2:
        spreadsheet_id = sys.argv[2]
        print(f"📋 指定されたスプレッドシートID: {spreadsheet_id}")
    
    # 設定
    keywords = [
        "ワイヤレスイヤホン",
        "ブルートゥースイヤホン",
        "ノイズキャンセリングイヤホン"
    ]
    
    credentials_path = "service-account-key.json"  # サービスアカウントのJSONキー
    hits_per_keyword = 10  # キーワードあたりの取得数
    
    # 認証ファイルの存在確認
    if not os.path.exists(credentials_path):
        print(f"❌ サービスアカウントキーファイルが見つかりません: {credentials_path}")
        print("💡 Google Cloud ConsoleからサービスアカウントのJSONキーをダウンロードしてください")
        print("💡 ファイル名を 'service-account-key.json' に変更して同じフォルダに配置してください")
        return
    
    try:
        # 楽天APIで検索してGoogle Sheetsに書き込み
        spreadsheet_id, df = search_and_write_to_sheets(
            keywords=keywords,
            credentials_path=credentials_path,
            spreadsheet_id=spreadsheet_id,
            spreadsheet_title="楽天API商品データ",
            hits_per_keyword=hits_per_keyword
        )
        
        print(f"\n" + "=" * 60)
        print(f"🎉 楽天API → Google Sheets 統合処理が完了しました！")
        print(f"📋 スプレッドシートID: {spreadsheet_id}")
        print(f"🔗 スプレッドシートURL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
        print(f"📊 総商品数: {len(df)}件")
        
        print(f"\n📝 スプレッドシートには以下の情報が含まれています:")
        print(f"   - ASIN相当（商品コード）")
        print(f"   - 商品名（title）")
        print(f"   - 価格（price）")
        print(f"   - 商品URL（url）")
        print(f"   - 取得日時（fetched_at）")
        
        print(f"\n📈 サンプルデータ（最初の3件）:")
        print(df.head(3).to_string(index=False))
        
    except KeyboardInterrupt:
        print(f"\n\n⏹️ ユーザーによって中断されました")
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {str(e)}")
        print(f"\n🔧 トラブルシューティング:")
        print(f"1. .envファイルにRAKUTEN_APP_IDが正しく設定されているか確認")
        print(f"2. サービスアカウントのJSONキーファイルが正しく配置されているか確認")
        print(f"3. Google Sheets APIが有効になっているか確認")
        print(f"4. インターネット接続を確認")

if __name__ == "__main__":
    main()
