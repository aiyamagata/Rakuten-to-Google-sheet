import os
import pandas as pd
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.exceptions import RefreshError
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json

# Google Sheets APIのスコープ
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

class GoogleSheetsClient:
    """
    Google Sheets APIを使用してスプレッドシートを操作するクライアントクラス
    """
    
    def __init__(self, credentials_path=None):
        """
        Google Sheets APIクライアントを初期化
        
        Args:
            credentials_path (str): サービスアカウントのJSONキーファイルパス
        """
        self.credentials_path = credentials_path
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """
        サービスアカウントを使用して認証を行う
        """
        try:
            if not self.credentials_path:
                raise ValueError("サービスアカウントのJSONキーファイルパスが指定されていません")
            
            if not os.path.exists(self.credentials_path):
                raise FileNotFoundError(f"認証ファイルが見つかりません: {self.credentials_path}")
            
            # サービスアカウントの認証情報を読み込み
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path,
                scopes=SCOPES
            )
            
            # Google Sheets APIサービスを構築
            self.service = build('sheets', 'v4', credentials=credentials)
            print("✅ Google Sheets API認証が完了しました")
            
        except Exception as e:
            print(f"❌ Google Sheets API認証エラー: {str(e)}")
            raise
    
    def create_spreadsheet(self, title="楽天API商品データ"):
        """
        新しいスプレッドシートを作成
        
        Args:
            title (str): スプレッドシートのタイトル
        
        Returns:
            str: 作成されたスプレッドシートのID
        """
        try:
            spreadsheet_body = {
                'properties': {
                    'title': title
                }
            }
            
            spreadsheet = self.service.spreadsheets().create(
                body=spreadsheet_body,
                fields='spreadsheetId'
            ).execute()
            
            spreadsheet_id = spreadsheet.get('spreadsheetId')
            print(f"✅ スプレッドシートを作成しました: {title}")
            print(f"📋 スプレッドシートID: {spreadsheet_id}")
            print(f"🔗 URL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
            
            return spreadsheet_id
            
        except HttpError as e:
            print(f"❌ スプレッドシート作成エラー: {str(e)}")
            raise
    
    def write_data_to_sheet(self, spreadsheet_id, sheet_name, data, start_cell='A1'):
        """
        スプレッドシートにデータを書き込む
        
        Args:
            spreadsheet_id (str): スプレッドシートのID
            sheet_name (str): シート名
            data (list or pandas.DataFrame): 書き込むデータ
            start_cell (str): 開始セル位置（デフォルト: A1）
        
        Returns:
            dict: 更新結果
        """
        try:
            # pandas DataFrameの場合はリストに変換
            if isinstance(data, pd.DataFrame):
                # ヘッダー行を追加
                values = [data.columns.tolist()] + data.values.tolist()
            elif isinstance(data, list):
                values = data
            else:
                raise ValueError("データはpandas.DataFrameまたはlistである必要があります")
            
            # データを書き込む範囲を計算
            end_row = len(values)
            end_col = len(values[0]) if values else 0
            end_cell = chr(ord('A') + end_col - 1) + str(end_row)
            range_name = f"{sheet_name}!{start_cell}:{end_cell}"
            
            # データを書き込み
            body = {
                'values': values
            }
            
            result = self.service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption='USER_ENTERED',
                body=body
            ).execute()
            
            print(f"✅ データを書き込みました: {result.get('updatedCells')} セル更新")
            return result
            
        except HttpError as e:
            print(f"❌ データ書き込みエラー: {str(e)}")
            raise
    
    def read_data_from_sheet(self, spreadsheet_id, sheet_name, range_name=None):
        """
        スプレッドシートからデータを読み込む
        
        Args:
            spreadsheet_id (str): スプレッドシートのID
            sheet_name (str): シート名
            range_name (str): 読み込む範囲（指定しない場合はシート全体）
        
        Returns:
            list: 読み込んだデータ
        """
        try:
            if range_name:
                range_full = f"{sheet_name}!{range_name}"
            else:
                range_full = sheet_name
            
            result = self.service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id,
                range=range_full
            ).execute()
            
            values = result.get('values', [])
            print(f"✅ データを読み込みました: {len(values)} 行")
            return values
            
        except HttpError as e:
            print(f"❌ データ読み込みエラー: {str(e)}")
            raise
    
    def add_sheet(self, spreadsheet_id, sheet_name):
        """
        スプレッドシートに新しいシートを追加
        
        Args:
            spreadsheet_id (str): スプレッドシートのID
            sheet_name (str): 新しいシート名
        
        Returns:
            dict: 追加結果
        """
        try:
            request_body = {
                'requests': [{
                    'addSheet': {
                        'properties': {
                            'title': sheet_name
                        }
                    }
                }]
            }
            
            result = self.service.spreadsheets().batchUpdate(
                spreadsheetId=spreadsheet_id,
                body=request_body
            ).execute()
            
            print(f"✅ シートを追加しました: {sheet_name}")
            return result
            
        except HttpError as e:
            print(f"❌ シート追加エラー: {str(e)}")
            raise
    
    def format_sheet(self, spreadsheet_id, sheet_name, header_row=True):
        """
        シートの書式を設定する（ヘッダー行を太字にする等）
        
        Args:
            spreadsheet_id (str): スプレッドシートのID
            sheet_name (str): シート名
            header_row (bool): ヘッダー行を太字にするかどうか
        """
        try:
            requests = []
            
            if header_row:
                # ヘッダー行（1行目）を太字にする
                requests.append({
                    'repeatCell': {
                        'range': {
                            'sheetId': 0,  # 最初のシート
                            'startRowIndex': 0,
                            'endRowIndex': 1
                        },
                        'cell': {
                            'userEnteredFormat': {
                                'textFormat': {
                                    'bold': True
                                }
                            }
                        },
                        'fields': 'userEnteredFormat.textFormat.bold'
                    }
                })
            
            if requests:
                body = {'requests': requests}
                self.service.spreadsheets().batchUpdate(
                    spreadsheetId=spreadsheet_id,
                    body=body
                ).execute()
                print(f"✅ シートの書式を設定しました")
            
        except HttpError as e:
            print(f"❌ 書式設定エラー: {str(e)}")
            raise

def csv_to_google_sheets(csv_file_path, credentials_path, spreadsheet_title=None, sheet_name="商品データ"):
    """
    CSVファイルのデータをGoogle Sheetsに書き込む便利関数
    
    Args:
        csv_file_path (str): CSVファイルのパス
        credentials_path (str): サービスアカウントのJSONキーファイルパス
        spreadsheet_title (str): スプレッドシートのタイトル（Noneの場合はCSVファイル名を使用）
        sheet_name (str): シート名
    
    Returns:
        str: 作成されたスプレッドシートのID
    """
    try:
        # CSVファイルを読み込み
        df = pd.read_csv(csv_file_path, encoding='utf-8-sig')
        print(f"📄 CSVファイルを読み込みました: {len(df)} 行")
        
        # Google Sheetsクライアントを初期化
        sheets_client = GoogleSheetsClient(credentials_path)
        
        # スプレッドシートタイトルの設定
        if not spreadsheet_title:
            spreadsheet_title = f"楽天API商品データ_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 新しいスプレッドシートを作成
        spreadsheet_id = sheets_client.create_spreadsheet(spreadsheet_title)
        
        # データを書き込み
        sheets_client.write_data_to_sheet(spreadsheet_id, sheet_name, df)
        
        # 書式を設定（ヘッダー行を太字）
        sheets_client.format_sheet(spreadsheet_id, sheet_name, header_row=True)
        
        return spreadsheet_id
        
    except Exception as e:
        print(f"❌ CSV to Google Sheets エラー: {str(e)}")
        raise

if __name__ == "__main__":
    # テスト用のサンプル実行
    print("Google Sheets API クライアントテスト")
    print("=" * 50)
    
    # 認証ファイルのパスを設定（実際のファイルパスに変更してください）
    credentials_path = "path/to/your/service-account-key.json"
    
    try:
        # クライアントを初期化
        client = GoogleSheetsClient(credentials_path)
        print("✅ Google Sheets APIクライアントが正常に初期化されました")
        
    except Exception as e:
        print(f"❌ 初期化エラー: {str(e)}")
        print("💡 サービスアカウントのJSONキーファイルパスを正しく設定してください")
