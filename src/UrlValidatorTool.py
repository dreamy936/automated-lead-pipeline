import pandas as pd
import requests
import os
import time

# =======================
# Config / 設定
# =======================

TEST_LIMIT = None  # テスト時は30などに設定。確認後は None に変更して全件実行

# パス設定
BASE_DIR = r"C:\Users\lytec\OneDrive\デスクトップ\TEST_CRAWL"
INPUT_FILENAME = "Zennichi_With_Homepage_Done.csv"
OUTPUT_FILENAME = "Validated_Zennichi_Final.csv"

INPUT_FILE = os.path.join(BASE_DIR, INPUT_FILENAME)
OUTPUT_FILE = os.path.join(BASE_DIR, OUTPUT_FILENAME)

URL_COL_NAME = "homepage" 
LOC_COL_NAME = "address" 
URL_LENGTH_LIMIT = 120

# 🟢 ブラックリスト
BLACKLIST_KEYWORDS = [
    # 新規追加
    "ielove", "evance",

    # システムページ / 明らかな不要サイト
    "city.", ".tokyo.jp", "pref.", ".lg.jp", ".go.jp", ".ac.jp", ".ed.jp", ".or.jp",
    "wikipedia", "login", "signin", "ansinkaigo", "smbc",
    
    # メディア / ポータルサイト / リスト
    "prtimes", "tsukulink", "towninfo", "machi.to", "bbs", "chiebukuro",
    "nexer.co.jp", "ouchipalette", "k-society", "sumaiida.com", "gnews.jp", 
    "fudosantoshiguide", "mgmmansioncom", "suumo", "homes.co.jp", "athome.co.jp",
    "navitime", "mapion", "teikoku", "baseconnect", "j-net21",
    
    # 求人 / ブログ / SNS
    "doda", "indeed", "rikunabi", "mynavi", "en-japan", "wantedly",
    "blog", "ameblo", "note.com", "fc2", "rakuten", "amazon", "facebook", 
    "instagram", "twitter", "youtube", "tiktok",
    
    # ファイル拡張子 / 無効キーワード
    "science", "search", "bank", ".pdf", ".zip", "nan"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# =======================
# Logic / ロジック
# =======================

def is_blacklisted(url):
    if not isinstance(url, str) or not url or url.lower() == 'nan': return True
    if len(url) > URL_LENGTH_LIMIT: return True
    url_lower = url.lower()
    for keyword in BLACKLIST_KEYWORDS:
        if keyword in url_lower: return TrueS
    return False

def check_url_alive(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=5, stream=True)
        if 200 <= response.status_code < 300: return True
        elif response.status_code == 403: return True 
        else: return False
    except:
        return False

def main():

    print(f"📂 入力ファイル: {INPUT_FILENAME}")
    
    if not os.path.exists(INPUT_FILE):
        print(f"❌ ファイルが見つかりません: {INPUT_FILE}")
        return

    df = None
    for enc in ['utf-8-sig', 'cp932', 'shift_jis', 'utf-8']:
        try:
            df = pd.read_csv(INPUT_FILE, encoding=enc, on_bad_lines='skip', dtype=str)
            print(f"✅ 読み込み成功 (エンコード: {enc})")
            break
        except: continue
            
    if df is None: return

    # 重複・空データの削除
    df = df.dropna(subset=[URL_COL_NAME])
    df = df[df[URL_COL_NAME].str.strip() != '']
    df = df.drop_duplicates(subset=[URL_COL_NAME], keep='first')

    if TEST_LIMIT:
        print(f"⚠️ テストモード: 先頭 {TEST_LIMIT} 件のみ処理")
        df = df.head(TEST_LIMIT)

    valid_data = []
    total = len(df)
    print(f"🔄 検証開始: 全 {total} 件...")

    for index, row in df.iterrows():
        url = str(row.get(URL_COL_NAME, '')).strip()
        c_name = str(row.get('company_name', row.get('商号', 'Unknown')))
        
        print(f"[{index+1}/{total}] {c_name[:10]} -> ", end="")

        if is_blacklisted(url):
            print(f"🗑️ (ブラックリスト)")
            continue
        
        if check_url_alive(url):
            valid_data.append(row)
            print("✅ 有効")
        else:
            print("💀 リンク切れ")
            
        time.sleep(0.5)

    if valid_data:
        df_valid = pd.DataFrame(valid_data)
        df_valid.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
        print(f"\n🎉 完了！有効データ数: {len(df_valid)}")
        print(f"💾 保存先: {OUTPUT_FILENAME}")

if __name__ == "__main__":
    main()