import requests
import os
import time
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
import json

# 環境変数を読み込み
load_dotenv()

def search_item_with_retry(keyword, hits=30, max_retries=1):
    """
    楽天Ichiba Item Search APIを使用して商品を検索する（リトライ機能付き）
    
    Args:
        keyword (str): 検索キーワード
        hits (int): 取得する商品数（デフォルト: 30）
        max_retries (int): 最大リトライ回数（デフォルト: 1）
    
    Returns:
        dict: APIレスポンスのJSONデータ
    """
    # 環境変数からApp IDを取得
    app_id = os.getenv('RAKUTEN_APP_ID')
    if not app_id:
        raise ValueError("RAKUTEN_APP_ID が環境変数に設定されていません")
    
    # APIのベースURL
    base_url = "https://app.rakuten.co.jp/services/api/IchibaItem/Search/20170706"
    
    # リクエストパラメータ
    params = {
        'applicationId': app_id,
        'keyword': keyword,
        'hits': hits,
        'format': 'json'
    }
    
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            # APIリクエストを送信
            response = requests.get(base_url, params=params, timeout=10)
            
            # HTTPエラーチェック
            response.raise_for_status()
            
            # JSONデータを返す
            return response.json()
            
        except requests.exceptions.Timeout:
            last_exception = Exception(f"APIリクエストがタイムアウトしました（試行 {attempt + 1}/{max_retries + 1}）")
        except requests.exceptions.ConnectionError:
            last_exception = Exception(f"インターネット接続エラーが発生しました（試行 {attempt + 1}/{max_retries + 1}）")
        except requests.exceptions.HTTPError as e:
            if response.status_code == 400:
                last_exception = Exception(f"リクエストパラメータが正しくありません（試行 {attempt + 1}/{max_retries + 1}）")
            elif response.status_code == 401:
                last_exception = Exception(f"認証エラーです（試行 {attempt + 1}/{max_retries + 1}）")
            elif response.status_code == 403:
                last_exception = Exception(f"アクセスが拒否されました（試行 {attempt + 1}/{max_retries + 1}）")
            elif response.status_code == 404:
                last_exception = Exception(f"APIエンドポイントが見つかりません（試行 {attempt + 1}/{max_retries + 1}）")
            elif response.status_code == 429:
                last_exception = Exception(f"APIの利用制限に達しました（試行 {attempt + 1}/{max_retries + 1}）")
            else:
                last_exception = Exception(f"HTTPエラーが発生しました: {response.status_code} - {response.reason}（試行 {attempt + 1}/{max_retries + 1}）")
        except requests.exceptions.RequestException as e:
            last_exception = Exception(f"予期しないエラーが発生しました: {str(e)}（試行 {attempt + 1}/{max_retries + 1}）")
        except json.JSONDecodeError:
            last_exception = Exception(f"APIから無効なJSONレスポンスが返されました（試行 {attempt + 1}/{max_retries + 1}）")
        
        # リトライの場合は少し待機
        if attempt < max_retries:
            print(f"  -> リトライ中... ({attempt + 2}秒後に再試行)")
            time.sleep(attempt + 2)
    
    # すべてのリトライが失敗した場合
    raise last_exception

def extract_item_data(items, keyword, fetched_at):
    """
    検索結果から商品データを抽出する
    
    Args:
        items (list): 商品リスト
        keyword (str): 検索キーワード
        fetched_at (str): 取得日時
    
    Returns:
        list: 商品データのリスト
    """
    extracted_data = []
    
    for item in items:
        item_info = item.get('Item', {})
        
        # 商品コード（ASIN相当）
        item_code = item_info.get('itemCode', '')
        
        # 商品名
        title = item_info.get('itemName', '')
        
        # 価格
        price = item_info.get('itemPrice', 0)
        
        # 商品URL
        url = item_info.get('itemUrl', '')
        
        # データを辞書として追加
        extracted_data.append({
            'item_code': item_code,
            'title': title,
            'price': price,
            'url': url,
            'keyword': keyword,
            'fetched_at': fetched_at
        })
    
    return extracted_data

def search_multiple_keywords_to_csv(keywords, hits_per_keyword=30, output_file='results.csv'):
    """
    複数キーワードを検索してCSVファイルに保存する
    
    Args:
        keywords (list): 検索キーワードのリスト
        hits_per_keyword (int): キーワードあたりの取得商品数
        output_file (str): 出力CSVファイル名
    """
    all_results = []
    
    print(f"楽天API複数キーワード検索開始")
    print(f"検索キーワード: {keywords}")
    print(f"キーワードあたりの取得数: {hits_per_keyword}")
    print("=" * 60)
    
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
            if i < len(keywords):  # 最後のキーワード以外は待機
                print(f"  -> レート制限対策: 1秒待機中...")
                time.sleep(1)
                
        except Exception as e:
            print(f"  -> エラー: {str(e)}")
            print(f"  -> '{keyword}'の検索をスキップします")
            continue
    
    # 結果をDataFrameに変換してCSVに保存
    if all_results:
        df = pd.DataFrame(all_results)
        
        # カラム名を要件に合わせて変更
        df = df.rename(columns={
            'item_code': 'ASIN相当',
            'title': 'title',
            'price': 'price',
            'url': 'url',
            'fetched_at': 'fetched_at'
        })
        
        # keywordカラムを削除（要件に含まれていないため）
        df = df.drop('keyword', axis=1)
        
        # CSVファイルに保存
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        
        print(f"\n" + "=" * 60)
        print(f"検索完了!")
        print(f"総取得商品数: {len(all_results)}件")
        print(f"保存ファイル: {output_file}")
        print(f"ファイルサイズ: {os.path.getsize(output_file)} bytes")
        
        # サンプルデータを表示
        print(f"\nサンプルデータ（最初の3件）:")
        print(df.head(3).to_string(index=False))
        
    else:
        print(f"\n" + "=" * 60)
        print(f"エラー: 検索結果が0件でした")
        print(f"キーワードまたはAPIの設定を確認してください")

if __name__ == "__main__":
    # 検索キーワードのリスト
    keywords = [
        "ワイヤレスイヤホン",
        "ブルートゥースイヤホン",
        "ノイズキャンセリングイヤホン"
    ]
    
    try:
        # 複数キーワード検索を実行
        search_multiple_keywords_to_csv(
            keywords=keywords,
            hits_per_keyword=10,  # キーワードあたり10件取得
            output_file='results.csv'
        )
        
    except KeyboardInterrupt:
        print(f"\n\nユーザーによって中断されました")
    except Exception as e:
        print(f"\n\n予期しないエラーが発生しました: {str(e)}")
        print(f"\nトラブルシューティング:")
        print(f"1. .envファイルにRAKUTEN_APP_IDが正しく設定されているか確認してください")
        print(f"2. インターネット接続を確認してください")
        print(f"3. pandasがインストールされているか確認してください")
