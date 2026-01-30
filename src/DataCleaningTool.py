import pandas as pd
import requests
import os
import time
from urllib.parse import urlparse

# =======================
# Config / 設定
# =======================

# 🟢 テストモード: 50件だけ確認。問題なければ None にして全件実行。
TEST_LIMIT = None

# パス設定
BASE_DIR = r"C:\Users\lytec\OneDrive\デスクトップ\pythonToolCrawl\new\testtemp"
INPUT_FILENAME = "Final_Company_Details_Result.csv" # 検索ツールで取得したリスト
OUTPUT_FILENAME = "Cleaned_Final_Company_Details_Result.csv"   # クリーニング済みのリスト

INPUT_FILE = os.path.join(BASE_DIR, INPUT_FILENAME)
OUTPUT_FILE = os.path.join(BASE_DIR, OUTPUT_FILENAME)

# 列名の定義
URL_COL_NAME = "homepage" 

# 🟢 【重要】ブラックリスト（スクレイピングしても無駄なドメイン）
# ここで弾くことで、後続の処理時間を節約します。
BLACKLIST_KEYWORDS = [
    # 不動産ポータル・一括査定
    "suumo.jp", "homes.co.jp", "athome.co.jp", "ielove.co.jp", 
    "home4u", "rehouse", "nomu.com", "mansion-note", 
    
    # 求人・企業DB・電話帳
    "indeed", "doda", "rikunabi", "mynavi", "en-japan", "wantedly",
    "baseconnect", "teikoku", "houjin.jp", "itp.ne.jp", "mapion",
    
    # SNS・ブログ・プラットフォーム
    "facebook", "instagram", "twitter", "youtube", "ameblo", "note.com",
    "prtimes", "rakuten", "amazon", "google", "yahoo",
    
    # 行政・公共機関・学校
    ".go.jp", ".lg.jp", ".ac.jp", ".ed.jp", ".or.jp", "wikipedia",
    
    # その他除外
    ".pdf", ".zip", "login", "signin", "search"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# =======================
# Logic / ロジック
# =======================

def is_blacklisted(url):
    """
    URLがブラックリストに含まれているかチェック
    """
    if not isinstance(url, str) or not url or url.lower() == 'nan':
        return True
    
    url_lower = url.lower()
    
    # 1. ドメイン/キーワードチェック
    for keyword in BLACKLIST_KEYWORDS:
        if keyword in url_lower:
            return True
            
    # 2. 長さチェック (極端に長いURLは検索結果のゴミの可能性が高い)
    if len(url) > 150:
        return True
        
    return False

def quick_health_check(url):
    """
    軽量な生存確認 (HEADリクエスト推奨だが、互換性のためGETでTimeout短め)
    """
    try:
        # stream=True にすることで、中身をDLせずにヘッダーだけ確認して高速化
        response = requests.get(url, headers=HEADERS, timeout=4, stream=True)
        
        # ステータスコードが 200番台ならOK
        if 200 <= response.status_code < 300:
            return True
        # 403 (Forbidden) はサイトは存在するがスクレイピング拒否。
        # ブラウザでは見れる可能性があるので「有効」とみなす。
        elif response.status_code == 403:
            return True
        else:
            return False
    except:
        return False

def main():
    print(f"🚀 URL事前フィルター & 検証ツール起動")
    print(f"📂 入力: {INPUT_FILENAME}")
    
    if not os.path.exists(INPUT_FILE):
        print(f"❌ ファイルが見つかりません: {INPUT_FILE}")
        return

    # CSV読み込み
    df = None
    for enc in ['utf-8-sig', 'cp932', 'shift_jis', 'utf-8']:
        try:
            df = pd.read_csv(INPUT_FILE, encoding=enc, on_bad_lines='skip', dtype=str)
            break
        except: continue
            
    if df is None:
        print("❌ CSVの読み込みに失敗しました。")
        return

    # 前処理: URLがない行を削除
    before_len = len(df)
    df = df.dropna(subset=[URL_COL_NAME])
    df = df[df[URL_COL_NAME].str.strip() != '']
    print(f"📊 データ準備: {before_len} -> {len(df)} 件 (空の行を削除)")

    if TEST_LIMIT:
        print(f"⚠️ テストモード: 先頭 {TEST_LIMIT} 件のみ処理")
        df = df.head(TEST_LIMIT)

    valid_rows = []
    removed_count = 0
    dead_link_count = 0
    
    total = len(df)
    print(f"🔄 フィルタリング開始: 全 {total} 件...")

    for index, row in df.iterrows():
        url = str(row.get(URL_COL_NAME, '')).strip()
        c_name = str(row.get('company_name', 'Unknown'))
        
        # 1. ブラックリストチェック (高速)
        if is_blacklisted(url):
            print(f"[{index+1}] 🗑️ 除外 (不要ドメイン): {url[:40]}...")
            removed_count += 1
            continue
            
        # 2. 簡易生存確認 (低速)
        # ここで「死んでいるサイト」を弾くと、次のスクレイピングツールがスムーズに動く
        if quick_health_check(url):
            valid_rows.append(row)
            # print(f"[{index+1}] ✅ 有効: {c_name}") # ログが多すぎる場合はコメントアウト
        else:
            print(f"[{index+1}] 💀 リンク切れ: {url[:40]}...")
            dead_link_count += 1

    # 結果保存
    if valid_rows:
        df_valid = pd.DataFrame(valid_rows)
        df_valid.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
        
        print("\n" + "="*40)
        print(f"🎉 処理完了")
        print(f"❌ ブラックリスト除外: {removed_count} 件")
        print(f"💀 リンク切れ除外: {dead_link_count} 件")
        print(f"✅ 最終有効リスト: {len(df_valid)} 件")
        print(f"💾 保存先: {OUTPUT_FILENAME}")
        print("="*40)
    else:
        print("⚠️ 有効なデータが残りませんでした。")

if __name__ == "__main__":
    main()