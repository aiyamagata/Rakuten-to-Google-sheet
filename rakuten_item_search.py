import requests
import os
from dotenv import load_dotenv
import json

# 環境変数を読み込み
load_dotenv()

def search_item(keyword, hits=1):
    """
    楽天Ichiba Item Search APIを使用して商品を検索する
    
    Args:
        keyword (str): 検索キーワード
        hits (int): 取得する商品数（デフォルト: 1）
    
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
    
    try:
        # APIリクエストを送信
        response = requests.get(base_url, params=params, timeout=10)
        
        # HTTPエラーチェック
        response.raise_for_status()
        
        # JSONデータを返す
        return response.json()
        
    except requests.exceptions.Timeout:
        raise Exception("APIリクエストがタイムアウトしました。しばらく時間をおいて再試行してください。")
    except requests.exceptions.ConnectionError:
        raise Exception("インターネット接続エラーが発生しました。ネットワーク接続を確認してください。")
    except requests.exceptions.HTTPError as e:
        if response.status_code == 400:
            raise Exception("リクエストパラメータが正しくありません。検索キーワードを確認してください。")
        elif response.status_code == 401:
            raise Exception("認証エラーです。RAKUTEN_APP_IDが正しく設定されているか確認してください。")
        elif response.status_code == 403:
            raise Exception("アクセスが拒否されました。APIの利用制限を確認してください。")
        elif response.status_code == 404:
            raise Exception("APIエンドポイントが見つかりません。")
        elif response.status_code == 429:
            raise Exception("APIの利用制限に達しました。しばらく時間をおいて再試行してください。")
        else:
            raise Exception(f"HTTPエラーが発生しました: {response.status_code} - {response.reason}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"予期しないエラーが発生しました: {str(e)}")
    except json.JSONDecodeError:
        raise Exception("APIから無効なJSONレスポンスが返されました。")

def display_search_results(data):
    """
    検索結果をコンソールに表示する
    
    Args:
        data (dict): APIレスポンスのJSONデータ
    """
    try:
        # 検索結果の取得
        items = data.get('Items', [])
        
        if not items:
            print("検索結果が見つかりませんでした。")
            return
        
        print(f"検索結果: {len(items)}件")
        print("-" * 50)
        
        for i, item in enumerate(items, 1):
            item_info = item.get('Item', {})
            
            # 商品名
            item_name = item_info.get('itemName', '商品名不明')
            
            # 価格
            item_price = item_info.get('itemPrice', '価格不明')
            
            # 商品URL
            item_url = item_info.get('itemUrl', 'URL不明')
            
            print(f"【商品 {i}】")
            print(f"商品名: {item_name}")
            print(f"価格: ¥{item_price}")
            print(f"URL: {item_url}")
            print("-" * 30)
            
    except Exception as e:
        print(f"結果表示エラー: {str(e)}")

if __name__ == "__main__":
    try:
        print("楽天Ichiba Item Search API サンプル")
        print("=" * 50)
        
        # "ワイヤレスイヤホン"を検索
        keyword = "ワイヤレスイヤホン"
        print(f"検索キーワード: {keyword}")
        print()
        
        # 商品検索を実行
        search_results = search_item(keyword, hits=3)  # 3件取得
        
        # 結果を表示
        display_search_results(search_results)
        
    except Exception as e:
        print(f"エラーが発生しました: {str(e)}")
        print("\nトラブルシューティング:")
        print("1. .envファイルにRAKUTEN_APP_IDが正しく設定されているか確認してください")
        print("2. インターネット接続を確認してください")
        print("3. 楽天ウェブサービスのAPI利用制限を確認してください")
