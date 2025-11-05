# -*- coding: utf-8 -*-
# filename: statistics_data/player_statistics.py
#
# Crawl WhoScored Player Statistics (Summary / Offensive / Defensive / Passing)
# for match 1903191 (Liverpool vs Manchester United, 2025-2026) by parsing DOM.
#
# Outputs:
#   - statistics_data/all_player_stats_dom.json  (merged per player with 4 tabs)
#   - statistics_data/all_player_stats_dom.csv   (flat table per player)
#   - (optional) per-tab CSVs for each side (toggle SAVE_PER_TAB = True)
#
# Requirements:
#   pip install undetected-chromedriver selenium
#
# Tips:
#   - Nếu bị overlay che click, script đã tự dọn overlay + dùng JS dispatch click.
#   - Nếu headless bị chặn/treo, hãy chạy “headed” (bật UI) và tăng wait.
#   - Site rất động: dùng explicit waits đúng cách. :contentReference[oaicite:3]{index=3}

import csv
import json
import os
import sys
import time
from typing import Any, Dict, List

import undetected_chromedriver as uc
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    JavascriptException,
    TimeoutException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# ====== CONFIG ======
MATCH_ID  = 1903191
MATCH_URL = f"https://www.whoscored.com/matches/{MATCH_ID}/livestatistics/england-premier-league-2025-2026-liverpool-manchester-united"

HEADLESS       = False        # nếu bị chặn, đặt False để chạy có UI
PAGELOAD_TO    = 45           # seconds
WAIT_SECS      = 30           # explicit wait
SLEEP_AFTER_GO = 2.0          # buffer sau khi tới trang
SAVE_PER_TAB   = False        # True -> lưu thêm CSV riêng cho từng tab/side

SIDES = [
    {"side": "home", "tabs_ul": "#live-player-home-options"},
    {"side": "away", "tabs_ul": "#live-player-away-options"},
]
TABS = [
    {"name": "summary",   "anchor": "#live-player-{side}-summary",   "table": "#statistics-table-{side}-summary"},
    {"name": "offensive", "anchor": "#live-player-{side}-offensive", "table": "#statistics-table-{side}-offensive"},
    {"name": "defensive", "anchor": "#live-player-{side}-defensive", "table": "#statistics-table-{side}-defensive"},
    {"name": "passing",   "anchor": "#live-player-{side}-passing",   "table": "#statistics-table-{side}-passing"},
]

# ====== OVERLAY DISMISSER ======
def dismiss_overlays(driver):
    """Ẩn/khóa các overlay thường gặp (ads/push/consent) để không che click."""
    js = r"""
    (function(){
      const sel = [
        '.a__sc-np32r2-0.enlWCx',
        '#webpush-notification-center',
        '#webpush-custom-prompt',
        '[id^="sp_message_container"]',
        '#onetrust-consent-sdk',
        '#qc-cmp2-container',
        '.qc-cmp2-container',
        '.sp_veil', '.sp_veil_clickable',
        'iframe[id*="google_ads"], iframe[src*="ads"]'
      ];
      sel.forEach(s => document.querySelectorAll(s).forEach(n => {
        try { n.style.display='none'; n.style.visibility='hidden'; n.style.pointerEvents='none'; } catch(e){}
      }));
      // blanket high z-index fixed
      document.querySelectorAll('div,section').forEach(n=>{
        const cs = getComputedStyle(n);
        if ((cs.position==='fixed' || cs.position==='sticky') && parseInt(cs.zIndex||0) >= 2147483000) {
          n.style.display='none'; n.style.visibility='hidden'; n.style.pointerEvents='none';
        }
      });
      document.documentElement.style.overflow='auto';
      document.body.style.overflow='auto';
    })();
    """
    try:
        driver.execute_script(js)
    except JavascriptException:
        pass

# ====== SAFE TAB SWITCH ======
def safe_switch_tab(driver, wait: WebDriverWait, side: str, tab: str):
    """Click tab bằng WebDriver; nếu bị intercept thì dùng JS dispatch click; chờ bảng có rows."""
    href = f"#live-player-{side}-{tab}"
    table_sel = f"#statistics-table-{side}-{tab}"

    # Đảm bảo thấy UL tabs
    ul_sel = f"#live-player-{side}-options"
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ul_sel)))

    # Thử dọn overlay, scroll top, rồi click
    for attempt in range(3):
        try:
            dismiss_overlays(driver)
            driver.execute_script("window.scrollTo(0, 0)")
            link = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f'{ul_sel} a[href="{href}"]')))
            try:
                link.click()
            except ElementClickInterceptedException:
                # fallback: JS dispatch click (khuyến nghị bypass khi bị overlay). :contentReference[oaicite:4]{index=4}
                driver.execute_script("""
                  const a = arguments[0];
                  a.scrollIntoView({block:'center'});
                  a.dispatchEvent(new MouseEvent('click', {bubbles:true, cancelable:true, view:window}));
                """, link)

            # Chờ bảng hiển thị + có ít nhất 1 row
            wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, table_sel)))
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, f'{table_sel} #player-table-statistics-body tr')))
            return
        except TimeoutException:
            # thử dọn overlay thêm một vòng
            time.sleep(0.5)
            continue

    # phương án cuối: ép hiện cả 4 bảng (bỏ ẩn) rồi check rows
    driver.execute_script("""
      ['home','away'].forEach(side=>{
        ['summary','offensive','defensive','passing'].forEach(tab=>{
          const s = `#statistics-table-${side}-${tab}`;
          const el = document.querySelector(s);
          if(el){ el.style.display='block'; el.style.visibility='visible'; }
        });
      });
    """)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, f'{table_sel} #player-table-statistics-body tr')))

# ====== TABLE PARSER (runs in browser) ======
JS_PARSE_TABLE = r"""
const tableSel = arguments[0];
const side = arguments[1];

function clean(t){ return (t ?? '').toString().replace(/\s+/g,' ').trim(); }

const table = document.querySelector(tableSel);
if(!table) return [];

const head = table.querySelector('thead#player-table-statistics-head');
const body = table.querySelector('tbody#player-table-statistics-body');
if(!head || !body) return [];

const headers = [];
head.querySelectorAll('th').forEach(th=>{
  const n = th.getAttribute('data-stat-name') || clean(th.textContent);
  headers.push(n);
});

function getCellText(tds, statName) {
  const idx = headers.findIndex(h => h && h.toLowerCase() === statName.toLowerCase());
  if (idx >= 0 && tds[idx]) return clean(tds[idx].textContent);
  return '';
}

const rows = [];
body.querySelectorAll('tr').forEach(tr=>{
  const tds = tr.querySelectorAll('td');
  if(!tds.length) return;

  // player cell thường ở cột thứ hai (cột clone-ghost). fallback: cột đầu
  const ghost = tds[1] || tds[0];
  let name = '', playerId = '', age = '', pos = '';

  const a = ghost.querySelector('a.player-link[href*="/players/"]');
  if(a){
    name = clean(a.textContent);
    const m = a.getAttribute('href').match(/\/players\/(\d+)\/show/);
    if(m) playerId = m[1];
  } else {
    name = clean(ghost.textContent);
  }

  const meta = ghost.querySelectorAll('.player-meta-data');
  if(meta && meta.length){
    age = clean(meta[0]?.textContent || '');
    pos = clean(meta[1]?.textContent || '');
  }

  // build row data: copy toàn bộ cột theo data-stat-name
  const obj = { side, playerId, name, age, pos, __raw: {} };
  headers.forEach((h, i)=>{
    const key = h || `col_${i}`;
    obj.__raw[key] = clean(tds[i]?.textContent || '');
  });

  // Map vài tên chuẩn (nếu có) để tiện merge CSV "namespaced"
  const mapKeys = [
    'Rating','ShotsTotal','ShotOnTarget','KeyPassTotal','PassSuccessInMatch','DuelAerialWon','Touches',
    'Tackle','InterceptionAll','Clearance','OutfielderBlock',
    'DribbleWon','FoulGiven','OffsideGiven','Dispossessed','Turnover',
    'PassTotal','PassCrossTotal','PassCrossAcc','PassLongBallTotal','PassLongBallAcc','PassThroughBallTotal','PassThroughBallAcc'
  ];
  mapKeys.forEach(k => { obj[k] = getCellText(tds, k); });

  if(name) rows.push(obj);
});

return rows;
"""

def parse_table(driver, side: str, tab: str) -> List[Dict[str, Any]]:
    sel = f"#statistics-table-{side}-{tab}"
    return driver.execute_script(JS_PARSE_TABLE, sel, side)

# ====== UTIL SAVE ======
def save_json(path: str, obj: Any):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def save_csv(path: str, rows: List[Dict[str, Any]]):
    if not rows:
        return
    # Flatten __raw if present
    def flatten(r: Dict[str, Any]) -> Dict[str, Any]:
        out = {k:v for k,v in r.items() if k != "__raw"}
        raw = r.get("__raw") or {}
        for k,v in raw.items():
            out[f"raw_{k}"] = v
        return out
    flat = [flatten(r) for r in rows]
    headers = sorted(set().union(*[set(r.keys()) for r in flat]))
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        for r in flat: w.writerow(r)

# ====== MAIN ======
def main():
    print("Khởi động undetected-chromedriver ...")
    opts = Options()
    if HEADLESS:
        # Headless có thể bị chặn; nếu lỗi, để False để chạy có UI.
        opts.add_argument("--headless=new")
    opts.add_argument("--lang=en-US")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")

    driver = None
    try:
        driver = uc.Chrome(options=opts)
        driver.set_page_load_timeout(PAGELOAD_TO)

        print(f"Mở trang: {MATCH_URL}")
        driver.get(MATCH_URL)

        # đợi trang ổn định một nhịp — ads/consent/JS render
        time.sleep(SLEEP_AFTER_GO)
        wait = WebDriverWait(driver, WAIT_SECS)

        # Đảm bảo ít nhất 1 bảng summary home có mặt
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#statistics-table-home-summary")))

        all_rows: List[Dict[str, Any]] = []
        per_tab: Dict[str, List[Dict[str, Any]]] = {}

        for s in SIDES:
            side = s["side"]
            for t in TABS:
                tab = t["name"]
                print(f"Đang đọc {side} / {tab} ...")
                safe_switch_tab(driver, wait, side, tab)
                rows = parse_table(driver, side, tab)
                # gắn metadata tab + match
                for r in rows:
                    r["matchId"] = MATCH_ID
                    r["tab"] = tab
                all_rows.extend(rows)
                per_tab.setdefault(f"{side}_{tab}", []).extend(rows)
                time.sleep(0.2)

        # Gộp theo playerId (fallback theo side+name nếu thiếu ID)
        merged: Dict[str, Dict[str, Any]] = {}
        for r in all_rows:
            pid = r.get("playerId") or f'{r["side"]}:{r["name"]}'
            p = merged.setdefault(pid, {"matchId": MATCH_ID, "playerId": pid, "name": r.get("name",""), "side": r.get("side","")})
            # lưu age/pos nếu có
            if r.get("age") and not p.get("age"): p["age"] = r["age"]
            if r.get("pos") and not p.get("pos"): p["pos"] = r["pos"]
            # copy namespace tab: toàn bộ keys “chuẩn” + __raw
            tab = r["tab"]
            p.setdefault(tab, {})
            for k, v in r.items():
                if k in ("matchId","playerId","name","side","tab","age","pos"):
                    continue
                p[tab][k] = v

        # ===== Save =====
        os.makedirs("statistics_data", exist_ok=True)

        json_path = os.path.join("statistics_data", "all_player_stats_dom.json")
        save_json(json_path, {"matchId": MATCH_ID, "players": list(merged.values())})

        # CSV gộp “namespaced” theo tab (những cột chính)
        flat_rows: List[Dict[str, Any]] = []
        for p in merged.values():
            row = {
                "matchId": p["matchId"], "playerId": p["playerId"],
                "name": p.get("name",""), "side": p.get("side",""),
                "age": p.get("age",""), "pos": p.get("pos","")
            }
            def g(tab, key): return (p.get(tab) or {}).get(key, "")
            # Summary
            row.update({
                "summary_Rating": g("summary","Rating"),
                "summary_ShotsTotal": g("summary","ShotsTotal"),
                "summary_ShotOnTarget": g("summary","ShotOnTarget"),
                "summary_KeyPassTotal": g("summary","KeyPassTotal"),
                "summary_PassSuccessInMatch": g("summary","PassSuccessInMatch"),
                "summary_DuelAerialWon": g("summary","DuelAerialWon"),
                "summary_Touches": g("summary","Touches"),
            })
            # Offensive
            row.update({
                "offensive_DribbleWon": g("offensive","DribbleWon"),
                "offensive_FoulGiven": g("offensive","FoulGiven"),
                "offensive_OffsideGiven": g("offensive","OffsideGiven"),
                "offensive_Dispossessed": g("offensive","Dispossessed"),
                "offensive_Turnover": g("offensive","Turnover"),
            })
            # Defensive
            row.update({
                "defensive_Tackle": g("defensive","Tackle"),
                "defensive_InterceptionAll": g("defensive","InterceptionAll"),
                "defensive_Clearance": g("defensive","Clearance"),
                "defensive_OutfielderBlock": g("defensive","OutfielderBlock"),
            })
            # Passing
            row.update({
                "passing_PassTotal": g("passing","PassTotal"),
                "passing_PassCrossTotal": g("passing","PassCrossTotal"),
                "passing_PassCrossAcc": g("passing","PassCrossAcc"),
                "passing_PassLongBallTotal": g("passing","PassLongBallTotal"),
                "passing_PassLongBallAcc": g("passing","PassLongBallAcc"),
                "passing_PassThroughBallTotal": g("passing","PassThroughBallTotal"),
                "passing_PassThroughBallAcc": g("passing","PassThroughBallAcc"),
            })
            flat_rows.append(row)

        csv_path = os.path.join("statistics_data", "all_player_stats_dom.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(flat_rows[0].keys()))
            w.writeheader()
            for r in flat_rows: w.writerow(r)

        # (Optional) save per-tab CSVs (giữ đủ __raw_* để bạn debug mapping)
        if SAVE_PER_TAB:
            for key, rows in per_tab.items():
                per_tab_csv = os.path.join("statistics_data", f"{key}.csv")
                save_csv(per_tab_csv, rows)

        print("✅ Done.")
        print(f"Saved:\n - {json_path}\n - {csv_path}\nPlayers: {len(flat_rows)}")

    except Exception as e:
        print("❌ Lỗi:", e)
        try:
            os.makedirs("statistics_data", exist_ok=True)
            with open("statistics_data/debug_page.html", "w", encoding="utf-8") as f:
                try:
                    f.write(driver.page_source)
                except Exception:
                    pass
            print("Đã lưu statistics_data/debug_page.html để kiểm tra.")
        except Exception:
            pass
        print("Mẹo: chạy headed (HEADLESS=False), tăng wait; đổi IP/VPN nếu vẫn bị overlay cứng đầu.")
    finally:
        if driver:
            driver.quit()
            print("Đã đóng trình duyệt.")

if __name__ == "__main__":
    main()
