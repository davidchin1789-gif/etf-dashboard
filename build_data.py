import csv
import json
import os
import re
from glob import glob

DATA_DIR = "data"
OUTPUT_FILE = "data.json"

# 常見 ETF 名稱與市場類型對照表（可自行擴充）
ETF_INFO = {
    "00981A": ("主動統一台股增長", "TW"),
    "00982A": ("主動群益台灣強棒", "TW"),
    "00984A": ("主動安聯台灣", "TW"),
    "00985A": ("主動野村台灣50", "TW"),
    "00987A": ("主動台新優勢成長", "TW"),
    "00988A": ("主動統一全球創新", "OVERSEAS"),
    "00990A": ("主動元大AI新經濟", "OVERSEAS"),
    "00991A": ("主動復華未來50", "TW"),
    "00992A": ("主動群益科技創新", "TW"),
    "00993A": ("主動安聯台灣高息成長", "TW"),
    "00994A": ("主動第一金台股優選", "TW"),
    "00995A": ("主動中信台灣卓越", "TW"),
    "00997A": ("主動群益全球增長", "OVERSEAS"),
    "00999A": ("主動野村台灣高息", "TW"),
    "00400A": ("主動國泰台股動能高息", "TW"),
    "00403A": ("主動統一升級50", "TW"),
    "00404A": ("主動聯邦動能50", "TW"),
    "00405A": ("主動富邦台灣新耀", "TW"),
    "00406A": ("主動中信台灣", "TW"),
    "00407A": ("主動凱基台灣", "TW"),
    "00412A": ("主動安聯亞太半導體", "OVERSEAS"),
    "00631L": ("元大台灣50正2", "TW"),
    "00646":  ("元大S&P500", "OVERSEAS"),
    "00662":  ("富邦NASDAQ", "OVERSEAS"),
    "00685L": ("群益臺灣加權正2", "TW"),
    "00878":  ("國泰永續高股息", "TW"),
    "00888":  ("永豐台灣ESG", "TW"),
    "00910":  ("第一金太空衛星", "OVERSEAS"),
    "00919":  ("群益台灣精選高息", "TW"),
    "00929":  ("復華台灣科技優息", "TW"),
    "00939":  ("統一台灣高息動能", "TW"),
    "00965":  ("元大航太防衛科技", "OVERSEAS"),
    "00980A": ("主動野村臺灣優選", "TW"),
    "009816": ("凱基台灣TOP50", "TW"),
    "009828": ("中信台日韓PCB", "OVERSEAS"),
}

def read_csv_lines(filepath):
    """自動嘗試 UTF-8 與 Big5 編碼讀取 CSV"""
    for enc in ("utf-8-sig", "cp950", "big5", "utf-8"):
        try:
            with open(filepath, "r", encoding=enc) as f:
                return list(csv.reader(f))
        except Exception:
            continue
    return []

def clean_val(s):
    """移除 Excel 公式格式如 =\"...\" """
    if not s:
        return ""
    return re.sub(r'^="?(.*?)"?$', r'\1', s.strip()).strip()

def parse_latest_csvs():
    files = glob(os.path.join(DATA_DIR, "*.csv"))
    # 依 ETF 代號分組，並自動挑選「日期最新」的檔案
    latest = {}
    for fp in files:
        fname = os.path.basename(fp)
        m = re.match(r"([0-9a-zA-Z]+)-(\d{8})\.csv", fname, re.IGNORECASE)
        if not m:
            continue
        code = m.group(1).upper()
        date_str = m.group(2)
        if code not in latest or date_str > latest[code][0]:
            latest[code] = (date_str, fp)

    result = []
    for code in sorted(latest.keys()):
        date_str, fp = latest[code]
        fmt_date = f"{date_str[:4]}/{date_str[4:6]}/{date_str[6:8]}"
        rows = read_csv_lines(fp)
        if len(rows) < 3:
            continue

        # 取得 ETF 名稱與類型
        default_name, market = ETF_INFO.get(code, (code, "TW"))
        holdings = []
        for r in rows[2:]:
            if len(r) < 6:
                continue
            stock = clean_val(r[0])
            if not stock:
                continue
            weight = float(clean_val(r[1]) or 0)
            shares = int(float(clean_val(r[2]) or 0))
            w_diff = float(clean_val(r[3]) or 0)
            s_diff = int(float(clean_val(r[4]) or 0))
            action = clean_val(r[5]) or "持平"
            holdings.append({
                "stock": stock,
                "weight": weight,
                "shares": shares,
                "weightDiff": w_diff,
                "shareDiff": s_diff,
                "action": action,
            })

        result.append({
            "code": code,
            "name": default_name,
            "market": market,
            "date": fmt_date,
            "price": "—",
            "nav": "—",
            "premAmt": "—",
            "premPct": "—",
            "premPctNum": None,
            "source": "CSV自動更新",
            "holdings": holdings[:50],
        })

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"成功更新 {len(result)} 檔 ETF 至 {OUTPUT_FILE}")

if __name__ == "__main__":
    parse_latest_csvs()
