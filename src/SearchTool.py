import os
import time
import pandas as pd
import csv
import requests
import json
import re

# ==========================================
print("🚀 データスクレイピングスクリプトを起動中...")
# ==========================================

# =========================
# Config / 設定
# =========================
# 🟢 入力ファイル
INPUT_FILE = "newInfo.xlsx"                

# 🟢 出力ファイル
OUTPUT_FILE = "raw_companies_for_crawl.csv" 

import os

# 配置通过环境变量或配置文件读取，避免硬编码上传到 GitHub
# Configuration loaded from environment variables for security
INTERNAL_API_URL = os.getenv("SEARCH_API_URL", "https://api.example.com/search")
INTERNAL_API_KEY = os.getenv("SEARCH_API_KEY", "your_api_key_here")

def call_internal_api(query):
    if INTERNAL_API_KEY == "your_api_key_here":
        print("⚠️ Please configure your API KEY in environment variables.")
        return None
    # ... rest of the code

# 🟢 推奨：サーバーへの負荷軽減とブロック防止のため、少し待機時間を設けます
SLEEP_SEC = 1.0 

# =========================
# Core Logic / 主要ロジック
# =========================

def clean_ai_citation(text):
    """AIの引用タグを除去し、URLを抽出する"""
    if not text: return ""
    # 【3:0†source】のようなタグを削除
    cleaned_text = re.sub(r"【.*?】", "", text)
    # http リンクを抽出
    match = re.search(r"(https?://[^\s【]+)", cleaned_text)
    if match:
        return match.group(1)
    return cleaned_text.strip()

def call_internal_api(query):
    """内部APIを呼び出して検索結果を取得する"""
    headers = {'Content-Type': 'application/json'}
    params = {'code': INTERNAL_API_KEY}
    data = {"message": query}

    try:
        response = requests.post(
            INTERNAL_API_URL, 
            headers=headers, 
            params=params, 
            data=json.dumps(data), 
            timeout=60
        )
        
        if response.status_code == 200:
            res_json = response.json()
            if res_json.get("status") == "success":
                raw_url = res_json.get("messages", "")
                final_url = clean_ai_citation(raw_url)
                if final_url and "http" in final_url:
                    return final_url
                return None
            else:
                print(f"⚠️ APIステータスエラー: {res_json}")
                return None
        else:
            print(f"❌ HTTPエラー: {response.status_code}")
            return None

    except Exception as e:
        print(f"❌ エラー発生: {e}")
        return None

def search_companies_homepage():
    print(f"--- 1. 入力ファイルを読み込み中: {INPUT_FILE} ---")
    
    try:
        df_input = pd.read_excel(INPUT_FILE, engine='openpyxl')
    except Exception as e:
        print(f"❌ Excelファイルを読み込めません: {e}")
        return

    total_count = len(df_input)
    print(f"📊 総データ件数: {total_count} 件")

    # --- レジューム機能（中断復帰）のロジック ---
    processed_companies = set()
    file_exists = os.path.isfile(OUTPUT_FILE)
    
    if file_exists:
        try:
            # 既に処理済みのデータを読み込む
            df_existing = pd.read_csv(OUTPUT_FILE, encoding='utf-8-sig', on_bad_lines='skip')
            if not df_existing.empty:
                processed_companies = set(df_existing.iloc[:, 0].astype(str).str.strip())
            print(f"🔄 既存ファイルを検出。{len(processed_companies)} 件の処理をスキップします。")
            print(f"👉 最初からやり直す場合は、{OUTPUT_FILE} を削除してから再実行してください。")
        except:
            processed_companies = set()

    print(f"--- 2. 検索実行中 (Azure Internal API) ---")
    
    # 追記モード ('a') でファイルを開く
    with open(OUTPUT_FILE, mode='a', newline='', encoding='utf-8-sig') as f_out:
        writer = csv.writer(f_out)
        
        # 新規ファイルの場合のみヘッダーを書き込む
        if not file_exists:
            writer.writerow(["company_name", "location_input", "homepage"])
            f_out.flush()

        new_search_count = 0
        
        for index, row in df_input.iterrows():
            try:
                company_name = str(row.get('company_name', row.iloc[0])).strip()
                location = str(row.get('location_input', row.iloc[1])).strip()
            except:
                continue 

            if not company_name or company_name == "nan": continue
            
            # すでに処理済みの企業はスキップ
            if company_name in processed_companies:
                continue

            new_search_count += 1
            search_query = f"{company_name} {location} 公式サイト"
            
            # 進捗率を計算
            percent = ((index + 1) / total_count) * 100
            print(f"[{index+1}/{total_count}] {percent:.2f}% 🔍 {company_name} を検索中...")
            
            homepage_url = call_internal_api(search_query)
            final_url = homepage_url if homepage_url else ""
            
            if final_url:
                print(f"    ✅ URL取得完了: {final_url}")
            else:
                print(f"    ⚠️ 見つかりませんでした")

            writer.writerow([company_name, location, final_url])
            f_out.flush() # データを即時保存
            
            time.sleep(SLEEP_SEC)

    print("\n--- すべてのタスクが完了しました ---")

if __name__ == "__main__":
    try:
        search_companies_homepage()
    except KeyboardInterrupt:
        print("\n⛔ ユーザーによって強制停止されました。")
    except Exception as e:
        print(f"\n❌ プログラムがクラッシュしました: {e}")
    
    input("Enterキーを押して終了してください...")