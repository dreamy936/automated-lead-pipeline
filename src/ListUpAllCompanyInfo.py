import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import os
import time
import csv
from urllib.parse import urljoin
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

# =======================
# Config / 設定
# =======================

# 🟢 1. 実行モード
# 20〜50件ほどテスト実行し、除外ロジックが厳しすぎないか確認することを推奨します。
# 確認後、None に変更して全件実行してください。
TEST_LIMIT = 50

# 🟢 2. パス設定
BASE_DIR = r"C:\LeadPipelineDemo\new"
# 入力ファイル名
INPUT_CSV = os.path.join(BASE_DIR, "validated_companies_for_crawl_result.csv")

# 🟢 3. 出力ファイル
OUTPUT_CSV = os.path.join(BASE_DIR, "Final_Company_Details_Result.csv")
OUTPUT_XLSX = os.path.join(BASE_DIR, "Final_Company_Details_Result.xlsx")

# 待機時間 (秒) - サーバー負荷軽減のため
SLEEP_SEC = 0.8
TIMEOUT = 20

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# 出力カラム
CSV_COLUMNS = [
    "company_name", "homepage", "profile_url", "established_ym", 
    "affiliation", "address", "label", "phone_number", 
    "email", "representative_name", "capital_yen", 
    "employees", "business_content", 
    "company_overview"
]

# =======================
# ヘルパー関数
# =======================

def clean_text(text):
    """基本クリーニング"""
    if not text: return ""
    text = str(text)
    text = ILLEGAL_CHARACTERS_RE.sub("", text)
    text = re.sub(r'(MENU|TOP|HOME|トップページ|ホーム|サイトマップ|お問い合わせ).*?(?=\n)', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def clean_address_string(text):
    """住所クリーニング：郵便番号除去"""
    if not text: return ""
    text = re.sub(r'〒?\s*[0-9０-９]{3}[-‐−][0-9０-９]{4}\s*', '', text)
    return text.strip()

def clean_representative_string(text):
    """代表者名クリーニング：役職除去"""
    if not text: return ""
    titles = [
        "代表取締役社長", "代表取締役", "代表社員", "代表執行役", 
        "代表者", "代表", "社長", "CEO", "オーナー"
    ]
    for title in titles:
        if text.startswith(title):
            text = text.replace(title, "")
    return text.lstrip() 

def classify_labels(text):
    """自動タグ付け"""
    labels = []
    text_short = text[:2000]
    rules = {
        "リフォーム": ["リフォーム", "増改築", "改修"],
        "リノベーション": ["リノベーション", "リノベ"],
        "不動産": ["不動産", "賃貸", "売買", "仲介", "宅地"],
        "注文住宅": ["注文住宅", "新築", "木造住宅", "マイホーム"],
        "外壁・屋根": ["外壁", "屋根", "塗装", "防水"],
        "設計・施工": ["設計", "施工", "建築士事務所"]
    }
    for label_name, keywords in rules.items():
        for kw in keywords:
            if kw in text_short:
                labels.append(label_name)
                break
    return ",".join(labels)

def fetch_html(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        if resp.status_code != 200:
            return None, None
        resp.encoding = resp.apparent_encoding 
        return resp.text, resp.url
    except:
        return None, None

def find_profile_link(soup, base_url):
    """
    🟢 リンク探索強化版：全aタグを走査し、ネスト構造の問題を解決
    """
    # キーワードリスト (運営会社, 基本情報, About Us 等を追加)
    keywords = [
        "会社概要", "企業情報", "企業概要", "組織図", "運営会社", "基本情報", "事務所概要",
        "Company", "Profile", "About", "Overview", "About Us", "Who we are",
        "店舗情報", "アクセス"
    ]
    
    # 1. 全ての a タグをループ処理
    for a in soup.find_all('a', href=True):
        # タグ内のテキストを取得 (HTMLタグ除去)
        link_text = a.get_text(strip=True)
        href = a['href']
        
        # キーワードマッチング (大文字小文字無視)
        for kw in keywords:
            if kw.lower() in link_text.lower():
                return urljoin(base_url, href)
            
            # 予備：href リンク自体にキーワードが含まれるかチェック (例: href="/company")
            if kw.lower() in href.lower():
                return urljoin(base_url, href)
                
    return None

def extract_fields(soup, text_content):
    """フィールド抽出"""
    info = {col: "" for col in CSV_COLUMNS}
    
    key_map = {
        "established_ym": ["設立", "創業年月日", "設立年月日"],
        "address": ["住所", "所在地", "本社", "店舗", "Address"], 
        "phone_number": ["電話", "TEL", "Tel", "Phone"],
        "representative_name": ["代表", "社長", "役員", "代表取締役"],
        "capital_yen": ["資本金", "資本"],
        "employees": ["従業員", "社員数", "スタッフ数", "人数"],
        "business_content": ["事業内容", "業務内容", "営業種目", "事業種目", "サービス内容", "Business"],
        "affiliation": ["加盟団体", "免許", "許可", "登録"]
    }

    rows = soup.find_all(['tr', 'dl'])
    for row in rows:
        k_txt, v_txt = "", ""
        th, td = row.find('th'), row.find('td')
        if th and td:
            k_txt, v_txt = clean_text(th.get_text()), clean_text(td.get_text())
        dt, dd = row.find('dt'), row.find('dd')
        if dt and dd:
            k_txt, v_txt = clean_text(dt.get_text()), clean_text(dd.get_text())
            
        if k_txt and v_txt:
            for field, kws in key_map.items():
                if any(kw in k_txt for kw in kws) and not info[field]:
                    info[field] = v_txt

    if not info["email"]:
        emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text_content)
        valid = [e for e in emails if not e.lower().endswith(('.png','.jpg','.js','.css'))]
        if valid: info["email"] = valid[0]

    raw_phone = info["phone_number"]
    if not raw_phone:
        phones = re.findall(r'0\d{1,4}-\d{1,4}-\d{3,4}', text_content)
        if phones: raw_phone = phones[0]
    
    if raw_phone:
        clean_phone_match = re.search(r'0\d{1,4}-\d{1,4}-\d{3,4}', raw_phone)
        info["phone_number"] = clean_phone_match.group(0) if clean_phone_match else ""

    if info["address"]:
        info["address"] = clean_address_string(info["address"])

    if info["representative_name"]:
        info["representative_name"] = clean_representative_string(info["representative_name"])

    info["label"] = classify_labels(text_content)
    info["company_overview"] = clean_text(text_content)[:3000]
    
    return info

# =======================
# メインプログラム
# =======================
def main():
    print(f"🚀 詳細情報スクレイピングツール起動 (v6.5 強力検索/自動除外版)")
    print(f"📂 入力: {INPUT_CSV}")
    
    if not os.path.exists(INPUT_CSV):
        print(f"❌ 入力ファイルが見つかりません")
        return

    # 入力読み込み
    df_input = None
    for enc in ['utf-8-sig', 'cp932', 'shift_jis', 'utf-8']:
        try:
            df_input = pd.read_csv(INPUT_CSV, dtype=str, encoding=enc, on_bad_lines='skip')
            print(f"✅ 入力読み込み成功 ({len(df_input)} 件)")
            break
        except: continue
    
    if df_input is None:
        print("❌ CSV読み込み失敗")
        return

    # 中断データからの再開処理
    processed_urls = set()
    file_exists = os.path.exists(OUTPUT_CSV)
    if file_exists:
        try:
            df_done = pd.read_csv(OUTPUT_CSV, dtype=str, encoding='utf-8-sig', on_bad_lines='skip')
            if 'homepage' in df_done.columns:
                processed_urls = set(df_done['homepage'].dropna().str.strip())
            print(f"📑 中断データ検出：{len(processed_urls)} 件処理済み、自動スキップします。")
        except: pass

    # スクレイピングループ
    with open(OUTPUT_CSV, mode='a', newline='', encoding='utf-8-sig') as f_out:
        writer = csv.DictWriter(f_out, fieldnames=CSV_COLUMNS)
        if not file_exists or os.path.getsize(OUTPUT_CSV) == 0:
            writer.writeheader()

        total = len(df_input)
        count = 0
        skipped_count = 0
        
        for index, row in df_input.iterrows():
            if TEST_LIMIT and count >= TEST_LIMIT:
                print(f"\n🛑 テスト上限に到達 ({TEST_LIMIT})")
                break

            homepage = str(row.get('homepage', '')).strip()
            c_name = str(row.get('company_name', '')).strip()
            input_addr = str(row.get('location_input', '')).strip()
            
            if not homepage or homepage == 'nan' or not homepage.startswith('http'):
                continue
            
            if homepage in processed_urls:
                continue

            count += 1
            print(f"[{index+1}/{total}] 🕷️ {c_name[:15]} ... ", end="")
            
            data = {col: "" for col in CSV_COLUMNS}
            data['company_name'] = c_name
            data['homepage'] = homepage
            data['address'] = input_addr 
            
            html, final_url = fetch_html(homepage)
            
            if html:
                soup = BeautifulSoup(html, "html.parser")
                profile_link = find_profile_link(soup, final_url)
                
                # 🟢 コアロジック変更：概要ページが見つからない場合、スキップする
                if not profile_link:
                    print("🗑️ (概要ページなし) -> Skip")
                    skipped_count += 1
                    time.sleep(0.1) # 少し待機
                    continue # 書き込まずに次へ
                
                # 見つかった場合、詳細取得を継続
                data['profile_url'] = profile_link
                p_html, _ = fetch_html(profile_link)
                
                if p_html:
                    target_html = p_html
                    target_text = BeautifulSoup(p_html, "html.parser").get_text()
                else:
                    # リンクはあるが開けない場合、トップページの情報で代用（有効データとして扱う）
                    target_html = html
                    target_text = soup.get_text()

                fields = extract_fields(BeautifulSoup(target_html, "html.parser"), target_text)
                
                for k, v in fields.items():
                    if v:
                        if k == 'address':
                            if len(v) > 5: data[k] = v
                        else:
                            data[k] = v
                print("✅")
                
                # 保存 (条件を満たしたデータのみ書き込み)
                writer.writerow(data)
                f_out.flush()
            else:
                print("❌ (リンク切れ) -> Skip")
                
            time.sleep(SLEEP_SEC)

    print("\n" + "="*30)
    print(f"🎉 全処理完了！")
    print(f"📉 スキップ数(概要なし/リンク切れ): {skipped_count} 件")
    print(f"💾 有効データ保存完了: {OUTPUT_CSV}")

    # Excelへ変換保存
    try:
        print("🔄 Excel生成中...")
        df_final = pd.read_csv(OUTPUT_CSV, dtype=str, encoding='utf-8-sig', on_bad_lines='skip')
        df_final = df_final.applymap(lambda x: clean_text(x) if isinstance(x, str) else x)
        df_final.to_excel(OUTPUT_XLSX, index=False)
        print(f"✅ Excel作成成功: {OUTPUT_XLSX}")
    except Exception as e:
        print(f"⚠️ Excel変換失敗: {e}")

if __name__ == "__main__":
    main()