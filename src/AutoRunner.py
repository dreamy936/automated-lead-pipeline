import subprocess
import logging
import os
import shutil
import datetime
import sys

# =========================
# 配置区域
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 你的 Teams 路径
TEAMS_FOLDER = r"C:\Users\lytec\LYTech株式会社\LYTech社内プロジェクト - 99.顧客データ集計\02_成果物"

BACKUP_DIR = os.path.join(BASE_DIR, "Backups")
LOG_FILE = os.path.join(BASE_DIR, f"daily_run_{datetime.date.today()}.log")

SCRIPTS = [
    "GoogleSearchTool.py",
    "ListUpAllCompanyInfo.py",
    "DataCleaningTool.py"
]

# 🟢 修改点：这里改成 .xlsx
FINAL_FILE = "Daily_Upload_For_Teams.xlsx"

# =========================
# 初始化日志 (保持不变)
# =========================
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)

# ... (run_script 函数保持不变) ...
def run_script(script_name):
    script_path = os.path.join(BASE_DIR, script_name)
    print(f"🔄 正在启动: {script_name} ...")
    logging.info(f"开始执行: {script_name}")
    
    my_env = os.environ.copy()
    my_env["PYTHONIOENCODING"] = "utf-8"

    try:
        result = subprocess.run(
            [sys.executable, script_path], 
            cwd=BASE_DIR, 
            capture_output=True, 
            text=True, 
            encoding='utf-8',   
            env=my_env,         
            check=True
        )
        logging.info(f"{script_name} 输出:\n{result.stdout}")
        print(f"✅ {script_name} 执行成功。")
    except subprocess.CalledProcessError as e:
        error_output = e.stderr if e.stderr else e.stdout
        error_msg = f"❌ {script_name} 执行失败！\n错误信息:\n{error_output}"
        print(error_msg)
        logging.error(error_msg)
        raise Exception(f"{script_name} 失败")

def copy_to_teams():
    source = os.path.join(BASE_DIR, FINAL_FILE)
    
    if not os.path.exists(TEAMS_FOLDER):
        logging.error(f"找不到 Teams 文件夹: {TEAMS_FOLDER}")
        print(f"❌ 错误: 找不到 Teams 文件夹。")
        return

    if os.path.exists(source):
        try:
            date_str = datetime.date.today().strftime("%Y-%m-%d")
            # 🟢 修改点：确保生成的文件名也是 .xlsx
            dest_filename = f"Final_Cleaned_Company_List_{date_str}.xlsx"
            destination = os.path.join(TEAMS_FOLDER, dest_filename)
            shutil.copy2(source, destination)
            logging.info(f"文件已成功复制到 Teams: {destination}")
            print(f"📤 文件已上传 Teams: {destination}")
        except Exception as e:
            logging.error(f"复制到 Teams 失败: {e}")
            print(f"❌ 复制到 Teams 失败: {e}")
    else:
        logging.warning(f"源文件不存在，无法复制: {source}")

def create_local_backup():
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
    source = os.path.join(BASE_DIR, FINAL_FILE)
    if os.path.exists(source):
        date_str = datetime.date.today().strftime("%Y-%m-%d")
        # 🟢 修改点：备份文件名也是 .xlsx
        backup_name = f"Backup_{date_str}.xlsx"
        shutil.copy2(source, os.path.join(BACKUP_DIR, backup_name))
        logging.info(f"本地备份已创建: {backup_name}")

def main():
    print("🚀 === 每日自动化任务开始 ===")
    logging.info("=== 每日自动化任务开始 ===")
    try:
        for script in SCRIPTS:
            run_script(script)
        create_local_backup()
        copy_to_teams()
        logging.info("=== ✅ 所有任务圆满完成 ===")
        print("✨ 所有任务完成！")
    except Exception as e:
        logging.critical(f"⛔ 任务流中断: {e}")
        print(f"⛔ 任务流中断: {e}")

if __name__ == "__main__":
    main()