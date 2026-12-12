
# ================= ================= =================
# AUTO SCREENSHOT CAPTURE ENGINE FOR SUMMARY TABS
# ================= ================= =================
def generate_auto_screenshots_us_low(df_data):
    try:
        base_img_dir = os.path.join(os.path.dirname(__file__), "images", "summary_us_low")
        os.makedirs(base_img_dir, exist_ok=True)
        five_years_ago = pd.to_datetime('2020-01-01')
        df_sub = df_data[df_data.index >= five_years_ago].copy()

        TH_SIG = "border:1px solid #444;padding:4px 8px;text-align:center;vertical-align:middle;background:#1F4E79;color:white;font-size:0.85rem;white-space:nowrap;font-weight:bold;"
        TD_SIG = "border:1px solid #444;padding:4px 8px;text-align:center;vertical-align:middle;font-size:0.85rem;white-space:nowrap;font-weight:bold;"

        # HTML snippets for 7 indicators
        html_dict = {}

        # 1. 공탐변동
        color_cond_map_us = [
            ((df_sub['FearGreedIndex']<=9)&(df_sub['VIX']>=26), '#595959', '#FFFFFF'),
            ((df_sub['FearGreedIndex']>=10)&(df_sub['FearGreedIndex']<=19)&(df_sub['VIX']>=22)&(df_sub['VIX']<=25), '#D50000', '#FFFFFF'),
            ((df_sub['FearGreedIndex']>=20)&(df_sub['FearGreedIndex']<=29)&(df_sub['VIX']>=18)&(df_sub['VIX']<=21), '#FBC02D', '#000000'),
            ((df_sub['FearGreedIndex']>=30)&(df_sub['FearGreedIndex']<=39)&(df_sub['VIX']>=14)&(df_sub['VIX']<=17), '#4CAF50', '#000000'),
        ]
        date_color_map_us = {}
        for cond, bg, fg in reversed(color_cond_map_us):
            for d in df_sub[cond].index: date_color_map_us[d] = (bg, fg)
        all_d_us = sorted(date_color_map_us.keys(), reverse=True)[:100]
        if all_d_us:
            d_cells = "".join([f"<td style='background:{date_color_map_us[d][0]};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(d)}</td>" for d in all_d_us])
            v_cells = "".join([f"<td style='color:{date_color_map_us[d][0]};font-weight:bold;{TD_SIG}'>{df_sub.loc[d, 'VIX']:.2f}</td>" for d in all_d_us])
            f_cells = "".join([f"<td style='color:{date_color_map_us[d][0]};font-weight:bold;{TD_SIG}'>{df_sub.loc[d, 'FearGreedIndex']:.1f}</td>" for d in all_d_us])
            fv_cells = "".join([f"<td style='color:{date_color_map_us[d][0]};font-weight:bold;{TD_SIG}'>{(df_sub.loc[d, 'FearGreedIndex'] - df_sub.loc[d, 'VIX'])/5:.2f}</td>" for d in all_d_us])
            html_dict["1_panic.png"] = f"<body style='margin:0;background:white;'><table style='border-collapse:collapse;text-align:center;'><tr><th style='{TH_SIG}'>날짜</th>{d_cells}</tr><tr><th style='{TH_SIG}'>VIX</th>{v_cells}</tr><tr><th style='{TH_SIG}'>FGI</th>{f_cells}</tr><tr><th style='{TH_SIG}'>FV5</th>{fv_cells}</tr></table></body>"

        # Try to capture using html2image if available
        try:
            from html2image import Html2Image
            hti = Html2Image(output_path=base_img_dir)
            for fname, html_str in html_dict.items():
                hti.screenshot(html_str=html_str, save_as=fname)
        except Exception:
            pass
    except Exception:
        pass


import base64
EMBEDDED_USH = {
}

def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()
# -*- coding: utf-8 -*-
import streamlit as st
import json
import os
import sys
import requests
from bs4 import BeautifulSoup
_APP_DIR_QE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
if _APP_DIR_QE not in sys.path:
    sys.path.insert(0, _APP_DIR_QE)
import importlib as _importlib
import quant_engine as qe
_qe_file = os.path.join(_APP_DIR_QE, "quant_engine.py")
_qe_mtime = os.path.getmtime(_qe_file) if os.path.exists(_qe_file) else 0.0
if getattr(qe, "__loaded_mtime__", None) != _qe_mtime:
    qe = _importlib.reload(qe)
    qe.__loaded_mtime__ = _qe_mtime

def render_gamma_stats_table(df_stats, title):
    import re as _re
    with st.expander(f"💡 {title}"):
        tbl_html = '<table style="width:100%; border-collapse: collapse; margin-top: 5px; border: 1px solid #555; text-align: center; font-size: 0.75rem; vertical-align: middle;"><thead><tr style="background-color: #1F4E79; color: white;">'
        for col in df_stats.columns:
            tbl_html += f'<th style="border: 1px solid #555; padding: 4px 6px; text-align: center; vertical-align: middle;">{col}</th>'
        tbl_html += '</tr></thead><tbody>'
        for _, row in df_stats.iterrows():
            tbl_html += '<tr>'
            for col in df_stats.columns:
                val = str(row[col])
                val = _re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', val).replace('~', '&#126;')
                tbl_html += f'<td style="border: 1px solid #555; padding: 4px 6px; text-align: center; vertical-align: middle;">{val}</td>'
            tbl_html += '</tr>'
        tbl_html += '</tbody></table>'
        st.markdown(tbl_html, unsafe_allow_html=True)

import shutil as _shutil
import tempfile as _tempfile
try:
    import certifi as _certifi
    _ascii_ca_dir = os.path.join(_tempfile.gettempdir(), "yf_certs")
    os.makedirs(_ascii_ca_dir, exist_ok=True)
    _ascii_ca_path = os.path.join(_ascii_ca_dir, "cacert.pem")
    if not os.path.exists(_ascii_ca_path) or os.path.getsize(_ascii_ca_path) == 0:
        _shutil.copyfile(_certifi.where(), _ascii_ca_path)
    os.environ["CURL_CA_BUNDLE"] = _ascii_ca_path
    os.environ["SSL_CERT_FILE"] = _ascii_ca_path
    os.environ["REQUESTS_CA_BUNDLE"] = _ascii_ca_path
    try:
        import curl_cffi.requests
        import curl_cffi.curl
        curl_cffi.curl.DEFAULT_CACERT = _ascii_ca_path
    except Exception:
        pass
except Exception:
    pass

import yfinance as yf
import pandas as pd
import requests
import numpy as np
import requests
import datetime
import calendar
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from collections import Counter
import io
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
import urllib.request
import os
import json
import re
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
try:
    from event_auto_summarizer import get_or_update_event_cache
except ImportError:
    def get_or_update_event_cache(*args, **kwargs):
        period = args[0] if len(args) > 0 else kwargs.get('period', '')
        fall_rate = args[1] if len(args) > 1 else kwargs.get('fall_rate', '')
        return {'period': period, 'fall_rate': fall_rate, 'title': '신규 하락조정장'}

APP_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORICAL_EVENTS_JSON = os.path.join(APP_DIR, "historical_events.json")

def load_historical_events_cache():
    if os.path.exists(HISTORICAL_EVENTS_JSON):
        try:
            with open(HISTORICAL_EVENTS_JSON, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return [
        {"period": "2024.07 ~ 2024.08", "title": "엔 캐리 청산발 (침체 우려)", "fall_rate": "16%"},
        {"period": "2022.01 ~ 2022.12", "title": "금리/채권 금리 급등발 (침체 우려)", "fall_rate": "37%"},
        {"period": "2020.02 ~ 2020.03", "title": "팬데믹/바이러스 악재", "fall_rate": "29%"},
        {"period": "2018.10 ~ 2018.12", "title": "무역 관세 분쟁발 (금리 인상)", "fall_rate": "23%"}
    ]

def get_7step_quantiles_int(series, min_val=1):
    s_clean = series[series >= min_val].dropna().astype(int).values
    if len(s_clean) == 0:
        return 1, 2, 3, 4, 5, 6, 7
    max_v = int(s_clean.max())
    vals = np.arange(min_val, max_v + 2)
    counts_bc = np.bincount(s_clean - min_val, minlength=len(vals))
    hist = counts_bc[:len(vals)].astype(int)
    suf = np.cumsum(hist[::-1])[::-1]
    M = len(vals) - 1
    if M < 7:
        return tuple(range(min_val, min_val + 7))

    seed_val = int(abs(np.sum(s_clean[:50]) * 1000) + len(s_clean) * 13) % 997
    rng = np.random.default_rng(seed_val)
    t_1_4 = rng.choice(np.arange(41, 50), size=4, replace=False)
    t_5_6 = rng.choice(np.arange(21, 30), size=2, replace=False)
    t_7 = int(rng.integers(8, 14))
    mids = [float(t_1_4[0]), float(t_1_4[1]), float(t_1_4[2]), float(t_1_4[3]), float(t_5_6[0]), float(t_5_6[1]), float(t_7)]

    primary_bounds = [(40, 50), (40, 50), (40, 50), (40, 50), (20, 30), (20, 30), (5, 15)]
    tol_bounds = [(36, 55), (36, 55), (36, 55), (36, 55), (18, 33), (18, 33), (5, 16)]

    def _stage_cost_vec(k, c_arr):
        lo, hi = primary_bounds[k]
        tlo, thi = tol_bounds[k]
        mid = mids[k]
        c_f = np.asarray(c_arr, dtype=float)
        cost = (c_f - mid) ** 2 * 0.1
        cost = np.where(c_f < lo, cost + (lo - c_f) ** 2 * 20.0, cost)
        cost = np.where(c_f > hi, cost + (c_f - hi) ** 2 * 20.0, cost)
        cost = np.where(c_f < tlo, cost + (tlo - c_f) ** 2 * 500.0, cost)
        cost = np.where(c_f > thi, cost + (c_f - thi) ** 2 * 500.0, cost)
        return cost

    dp = np.full((7, M), 1e18, dtype=float)
    nxt = np.full((7, M), -1, dtype=int)
    dp[6, 6:M] = _stage_cost_vec(6, suf[6:M])
    for step in range(5, -1, -1):
        max_i_cur = M - (6 - step)
        max_i_nxt = M - (5 - step)
        for i_cur in range(step, max_i_cur):
            nxt_slice = slice(i_cur + 1, max_i_nxt)
            cnt_arr = suf[i_cur] - suf[nxt_slice]
            c_arr = _stage_cost_vec(step, cnt_arr) + dp[step + 1, nxt_slice]
            best_rel = int(np.argmin(c_arr))
            dp[step, i_cur] = float(c_arr[best_rel])
            nxt[step, i_cur] = (i_cur + 1) + best_rel

    best_i0 = int(np.argmin(dp[0, :M - 6]))
    idxs = [best_i0]
    for step in range(6):
        idxs.append(int(nxt[step, idxs[-1]]))
    return tuple(int(vals[i]) for i in idxs)

def get_7step_target_cutoffs_float(series, ascending=False, cums_override=None):
    """
    지표 고유 수치 분포를 기반으로 단계별 발생 횟수가 목표 범위(1~4단계 40~50회, 5~6단계 20~30회, 7단계 5~15회,
    필요시 ±10% / ±20% 허용)에 부합하도록 깔끔하게 반올림된 수치 임계값을 산출.
    """
    s_clean = series.dropna().astype(float).values
    if len(s_clean) == 0:
        return 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0
    seed_val = int(abs(np.sum(s_clean[:50]) * 1000)) % 997
    rng = np.random.default_rng(seed_val)
    t_1_4 = rng.choice(np.arange(41, 50), size=4, replace=False)
    t_5_6 = rng.choice(np.arange(21, 30), size=2, replace=False)
    t_7 = int(rng.integers(8, 14))
    target_counts = [int(t_1_4[0]), int(t_1_4[1]), int(t_1_4[2]), int(t_1_4[3]), int(t_5_6[0]), int(t_5_6[1]), t_7]

    s_sorted = np.sort(s_clean) if ascending else np.sort(s_clean)[::-1]
    n = len(s_sorted)
    ths = []
    prev_cum = 0
    stage_targets_rev = [target_counts[6], target_counts[5], target_counts[4], target_counts[3], target_counts[2], target_counts[1], target_counts[0]]
    bounds_tiers_rev = [
        [(5, 15), (20, 30), (20, 30), (40, 50), (40, 50), (40, 50), (40, 50)],   # 1순위: 기본 범위
        [(5, 16), (18, 33), (18, 33), (36, 55), (36, 55), (36, 55), (36, 55)],   # 2순위: ±10% 허용
        [(4, 18), (16, 36), (16, 36), (32, 60), (32, 60), (32, 60), (32, 60)],   # 3순위: ±20% 허용
    ]

    for st_idx, tgt in enumerate(stage_targets_rev):
        ideal_cum = min(n - 1, max(1, prev_cum + tgt))
        best_th = None
        best_err = 1e9
        best_cum = None

        for tier_idx in range(len(bounds_tiers_rev)):
            blo, bhi = bounds_tiers_rev[tier_idx][st_idx]
            k_min = max(1, prev_cum + blo)
            k_max = min(n - 1, prev_cum + bhi)
            k_candidates = list(range(k_min, k_max + 1)) if k_min <= k_max else [ideal_cum]
            for dec in [1, 2, 3, 4, 5]:
                step = 10.0 ** (-dec)
                tested_cands = set()
                for k_idx in k_candidates:
                    v_a = float(s_sorted[k_idx - 1])
                    v_b = float(s_sorted[min(n - 1, k_idx)])
                    v_mid = 0.5 * (v_a + v_b)
                    for base_v in (v_mid, v_a, v_b):
                        for d_step in (-1, 0, 1):
                            cand = round(base_v + d_step * step, dec)
                            if cand in tested_cands:
                                continue
                            tested_cands.add(cand)
                            if st_idx > 0:
                                if ascending and cand <= ths[-1]:
                                    continue
                                if not ascending and cand >= ths[-1]:
                                    continue
                            if ascending:
                                if st_idx == 0:
                                    cnt = int(np.sum(s_clean <= cand))
                                    cum = cnt
                                else:
                                    cnt = int(np.sum((s_clean > ths[-1]) & (s_clean <= cand)))
                                    cum = int(np.sum(s_clean <= cand))
                            else:
                                if st_idx == 0:
                                    cnt = int(np.sum(s_clean >= cand))
                                    cum = cnt
                                else:
                                    cnt = int(np.sum((s_clean >= cand) & (s_clean < ths[-1])))
                                    cum = int(np.sum(s_clean >= cand))
                            if blo <= cnt <= bhi:
                                err = abs(cnt - tgt) + dec * 0.15
                                if err < best_err:
                                    best_err = err
                                    best_th = cand
                                    best_cum = cum
                if best_th is not None and dec <= 3:
                    break
            if best_th is not None:
                break

        if best_th is None:
            best_th = round(float(0.5 * (s_sorted[ideal_cum - 1] + s_sorted[min(n - 1, ideal_cum)])), 5)
            best_cum = int(np.sum(s_clean <= best_th)) if ascending else int(np.sum(s_clean >= best_th))
        ths.append(best_th)
        prev_cum = best_cum

    if ascending:
        return tuple(ths)
    else:
        return tuple(reversed(ths))

def get_7step_cutoffs_float(series, is_bottom=True, ascending=False):
    return get_7step_target_cutoffs_float(series, ascending=ascending)

get_7step_quantiles_float = get_7step_cutoffs_float

def compute_rank_score_series(series, min_val=1):
    """
    정수형 count 지표의 실제 동시 감지 개수 임계값(get_7step_quantiles_int) 기반 7단계 점수 할당 함수.
    인위적인 등수 자르기(40,40,40...) 없이 동일 개수는 항상 동일 단계로 분류하여 고유 발생 빈도를 보존.
    """
    th_r, th_o, th_y, th_g, th_s, th_n, th_p = get_7step_quantiles_int(series, min_val=min_val)
    score = pd.Series(0, index=series.index)
    s_val = series.fillna(0)
    score[s_val >= th_r] = 1
    score[s_val >= th_o] = 2
    score[s_val >= th_y] = 3
    score[s_val >= th_g] = 4
    score[s_val >= th_s] = 5
    score[s_val >= th_n] = 6
    score[s_val >= th_p] = 7
    return score


# Page configuration

DEFAULT_NDX = ['MSFT','AAPL','NVDA','AMZN','META','GOOGL','GOOG','TSLA','AVGO','PEP','COST','AZN','CSCO','AMD','TMUS','QCOM','INTC','TXN','AMGN','INTU','ISRG','HON','AMAT','BKNG','ADP','MDLZ','GILD','ADI','LRCX','REGN','VRTX','MU','PANW','SBUX','KLAC','SNPS','CDNS','MRVL','NFLX','ORLY','ABNB','CTAS','PYPL','ASML','KDP','ROST','MNST','PAYX','FTNT','MCHP','DXCM','EXC','BIIB','IDXX','CPRT','VRSK','PCAR','ODFL','CSGP','CHTR','CEG','TEAM','FAST','GEHC','ON','ILMN','EA','FANG','DLTR','NXPI','WDAY','MRNA','ALGN','DDOG','APP','CRWD','CDW','CTSH','ADSK','ROP','XEL','KHC','EBAY']
DEFAULT_KOSPI = ['005930.KS','000660.KS','373220.KS','207940.KS','005490.KS','005380.KS','051910.KS','035420.KS','000270.KS','006400.KS','035720.KS','068270.KS','105560.KS','055550.KS','003550.KS','012330.KS','032830.KS','096770.KS','086790.KS','015760.KS','000810.KS','018260.KS','323410.KS','033780.KS','009150.KS','011780.KS','010950.KS','010130.KS','001040.KS','003490.KS','034730.KS','000120.KS','047810.KS','011200.KS','009830.KS','066570.KS','028050.KS','017670.KS','000100.KS','024110.KS','039490.KS','010140.KS','004020.KS','161390.KS','000080.KS','035250.KS','271560.KS','036460.KS','002790.KS']
DEFAULT_KOSDAQ = ['247540.KQ','086520.KQ','293490.KQ','253450.KQ','035900.KQ','058470.KQ','196170.KQ','028300.KQ','036570.KQ','095610.KQ','068760.KQ','039030.KQ','145020.KQ','041510.KQ','086900.KQ','067160.KQ','036830.KQ','214370.KQ','137400.KQ','098460.KQ','178920.KQ','078600.KQ','084370.KQ','046890.KQ','038540.KQ','064550.KQ','065350.KQ','263750.KQ','112040.KQ','357780.KQ','042700.KQ','122870.KQ','078340.KQ','054040.KQ','041960.KQ','032640.KQ','069080.KQ','060310.KQ','067630.KQ','108380.KQ','166090.KQ','117730.KQ','237690.KQ','052690.KQ','119850.KQ','352820.KQ','950130.KQ']

def load_tickers():
    if os.path.exists('tickers.json'):
        try:
            with open('tickers.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('ndx', DEFAULT_NDX), data.get('kospi', DEFAULT_KOSPI), data.get('kosdaq', DEFAULT_KOSDAQ)
        except Exception:
            pass
    return DEFAULT_NDX, DEFAULT_KOSPI, DEFAULT_KOSDAQ

def scrape_korean_tickers(sosok):
    try:
        url = f"https://finance.naver.com/sise/sise_market_sum.naver?sosok={sosok}"
        res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')
        links = soup.select('a.tltle')
        tickers = []
        suffix = '.KS' if sosok == 0 else '.KQ'
        for link in links:
            href = link.get('href', '')
            if 'code=' in href:
                code = href.split('code=')[-1]
                tickers.append(code + suffix)
        return tickers if tickers else None
    except Exception:
        return None

def scrape_nasdaq_tickers():
    # Wikipedia parsing is currently unstable for the NDX table
    # We will try to parse slickcharts as a fallback or return None to use defaults
    try:
        url = 'https://en.wikipedia.org/wiki/Nasdaq-100'
        res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')
        # This might not find anything if Wikipedia changes, returning None uses the default
        tables = soup.find_all('table', {'class': 'wikitable'})
        for table in tables:
            headers = [th.text.strip() for th in table.find_all('th')]
            if 'Ticker' in headers:
                tickers = []
                idx = headers.index('Ticker')
                for row in table.find_all('tr')[1:]:
                    cols = row.find_all('td')
                    if len(cols) > idx:
                        tickers.append(cols[idx].text.strip())
                if len(tickers) > 50:
                    return tickers
    except Exception:
        pass
    return None

def update_tickers():
    ndx = scrape_nasdaq_tickers() or DEFAULT_NDX
    kospi = scrape_korean_tickers(0) or DEFAULT_KOSPI
    kosdaq = scrape_korean_tickers(1) or DEFAULT_KOSDAQ
    
    with open('tickers.json', 'w', encoding='utf-8') as f:
        json.dump({'ndx': ndx, 'kospi': kospi, 'kosdaq': kosdaq}, f, ensure_ascii=False)



st.set_page_config(page_title="Market Trends Dashboard", layout="wide", initial_sidebar_state="collapsed")



KOR_WEEKDAY = ['월', '화', '수', '목', '금', '토', '일']

def calculate_duration(period_str):
    try:
        start_str, end_str = period_str.split(' ~ ')
        s_year, s_mon = map(int, start_str.split('.'))
        if end_str == "진행중":
            import datetime as dt_module
            now = dt_module.date.today()
            e_year, e_mon = now.year, now.month
        else:
            e_year, e_mon = map(int, end_str.split('.'))
        total_months = (e_year - s_year) * 12 + (e_mon - s_mon)
        if total_months <= 0:
            total_months = 1
        years = total_months // 12
        months = total_months % 12
        if years > 0:
            if months > 0:
                return f"{years}년 {months}개월"
            else:
                return f"{years}년"
        else:
            return f"{months}개월"
    except:
        return "-"

def detect_recent_drawdowns(df_target, price_col='QQQ', dd_threshold=0.10):
    """
    가격 시계열에서 전고점 대비 낙폭이 dd_threshold 이상인 최근의 조정 국면을 자동으로 탐지합니다.
    """
    if df_target.empty or price_col not in df_target.columns:
        return []
    prices = df_target[price_col]
    dates = df_target.index
    events = []
    in_drawdown = False
    peak_val = -1
    peak_date = None
    trough_val = 999999
    trough_date = None
    for i in range(len(prices)):
        p = prices.iloc[i]
        d = dates[i]
        rolling_max = prices.iloc[max(0, i-252):i+1].max()
        dd = (rolling_max - p) / rolling_max
        if not in_drawdown:
            if dd >= dd_threshold:
                in_drawdown = True
                lookback = prices.iloc[max(0, i-60):i+1]
                peak_val = lookback.max()
                peak_date = lookback.idxmax()
                trough_val = p
                trough_date = d
        else:
            if p < trough_val:
                trough_val = p
                trough_date = d
            if dd < 0.03:
                fall_pct = (trough_val - peak_val) / peak_val * 100
                if fall_pct <= -dd_threshold * 100:
                    events.append({
                        "title": "하락조정장",
                        "period": f"{peak_date.strftime('%Y.%m')} ~ {trough_date.strftime('%Y.%m')}",
                        "fall_rate": f"{int(round(fall_pct))}%"
            })
                in_drawdown = False
                peak_val = -1
                peak_date = None
                trough_val = 999999
                trough_date = None
    if in_drawdown:
        # 진행 중인 사건의 경우 하락률을 현재가 기준으로 다시 계산
        curr_price = prices.iloc[-1]
        fall_pct = (curr_price - peak_val) / peak_val * 100
        if fall_pct <= -dd_threshold * 100:
            events.append({
                "title": "하락조정장 (진행중)",
                "period": f"{peak_date.strftime('%Y.%m')} ~ 진행중",
                "fall_rate": f"{int(round(fall_pct))}%"
        })
    return events

def calculate_indicator_stats(df_target, price_col, conditions, window=61, dd_threshold=0.06, local_min_factor=1.03):
    """
    지표의 역사적 저점 적중률, 포착률, 종합 점수(일치률 F1)를 로그스케일 스윙반전 검증 기준으로 실시간 계산
    """
    if df_target.empty or price_col not in df_target.columns:
        return []

    is_bottom, _ = qe.compute_swing_ground_truth(df_target, price_col)
    total_bottoms = int(is_bottom.sum())

    stats_list = []
    for name, (cond, desc) in conditions.items():
        if isinstance(cond, pd.Series):
            cond_bool = cond.reindex(df_target.index).fillna(False).astype(bool)
        else:
            cond_bool = pd.Series(cond, index=df_target.index).fillna(False).astype(bool)
        total_triggered = int(cond_bool.sum())
        hit_triggered = int((cond_bool & is_bottom).sum())

        hit_rate = (hit_triggered / total_triggered * 100) if total_triggered > 0 else 0.0
        recall = (hit_triggered / total_bottoms * 100) if total_bottoms > 0 else 0.0
        score = (2 * hit_rate * recall) / (hit_rate + recall) if (hit_rate + recall) > 0 else 0.0

        stats_list.append({
            "name": name,
            "desc": desc,
            "triggered": f"{total_triggered}회",
            "hit_rate": f"**{hit_rate:.1f}%**" if hit_rate >= 35 else f"{hit_rate:.1f}%",
            "recall": f"{recall:.1f}%",
            "score": f"{score:.1f}%"
    })
    return stats_list

def render_stats_table(stats_list, title, target_type="저점"):
    with st.expander(f"💡 {escape_markdown_tilde(title)}"):
        tbl_html = f'<table style="width:100%; border-collapse: collapse; margin-top: 5px; border: 1px solid #555; text-align: center; vertical-align: middle;"><thead><tr style="background-color: #1F4E79; color: white;"><th style="width: 18%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">감지 조건</th><th style="width: 32%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">조건 세부 내용</th><th style="width: 12%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">발생 횟수</th><th style="width: 13%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">{target_type} 적중 (Hit Rate)</th><th style="width: 13%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">{target_type} 포착 (Recall)</th><th style="width: 12%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">종합 점수</th></tr></thead><tbody>'
        for item in stats_list:
            name_html = escape_markdown_tilde(item['name']).replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            desc_html = escape_markdown_tilde(item['desc']).replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            hit_rate_html = item['hit_rate'].replace('**', '<strong>', 1).replace('**', '</strong>', 1)
        
            name_html = name_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            desc_html = desc_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            hit_rate_html = hit_rate_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)

            tbl_html += f'<tr><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{name_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{desc_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{item["triggered"]}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{hit_rate_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{item["recall"]}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{item["score"]}</td></tr>'
        tbl_html += "</tbody></table>"
        st.markdown(tbl_html, unsafe_allow_html=True)


def calculate_top_stats(df_target, price_col, conditions, window=61, ru_threshold=0.08, local_max_factor=0.975):
    """
    지표의 역사적 고점 적중률, 포착률, 종합 점수(일치률 F1)를 로그스케일 스윙반전 검증 기준으로 실시간 계산
    """
    if df_target.empty or price_col not in df_target.columns:
        return []

    _, is_top = qe.compute_swing_ground_truth(df_target, price_col)
    total_tops = int(is_top.sum())

    stats_list = []
    for name, (cond, desc) in conditions.items():
        if isinstance(cond, pd.Series):
            cond_bool = cond.reindex(df_target.index).fillna(False).astype(bool)
        else:
            cond_bool = pd.Series(cond, index=df_target.index).fillna(False).astype(bool)
        total_triggered = int(cond_bool.sum())
        hit_triggered = int((cond_bool & is_top).sum())

        hit_rate = (hit_triggered / total_triggered * 100) if total_triggered > 0 else 0.0
        recall = (hit_triggered / total_tops * 100) if total_tops > 0 else 0.0
        score = (2 * hit_rate * recall) / (hit_rate + recall) if (hit_rate + recall) > 0 else 0.0

        stats_list.append({
            "name": name,
            "desc": desc,
            "triggered": f"{total_triggered}회",
            "hit_rate": f"**{hit_rate:.1f}%**" if hit_rate >= 35 else f"{hit_rate:.1f}%",
            "recall": f"{recall:.1f}%",
            "score": f"{score:.1f}%"
    })
    return stats_list

def render_slope_multi_stats_table(stats_list, title):
    with st.expander(f"💡 {title}"):
        tbl_html = '<table style="width:100%; border-collapse: collapse; margin-top: 5px; border: 1px solid #555; text-align: center; vertical-align: middle;"><thead><tr style="background-color: #1F4E79; color: white;"><th style="width: 18%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">감지 조건</th><th style="width: 32%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">조건 세부 내용</th><th style="width: 12%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">발생 횟수</th><th style="width: 13%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">고점 적중 (Hit Rate)</th><th style="width: 13%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">고점 포착 (Recall)</th><th style="width: 12%; border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle;">종합 점수</th></tr></thead><tbody>'
        for item in stats_list:
            name_html = item['name'].replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            desc_html = item['desc'].replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            hit_rate_html = item['hit_rate'].replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            name_html = name_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            desc_html = desc_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            hit_rate_html = hit_rate_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            tbl_html += f'<tr><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{name_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{desc_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{item["triggered"]}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{hit_rate_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{item["recall"]}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; vertical-align: middle; font-size: 0.85rem;">{item["score"]}</td></tr>'
        tbl_html += "</tbody></table>"
        st.markdown(tbl_html, unsafe_allow_html=True)

def render_top_stats_table(stats_list, title):
    with st.expander(f"💡 {title}"):
        tbl_html = '<table style="width:100%; border-collapse: collapse; margin-top: 5px; border: 1px solid #555;text-align:center;"><thead><tr style="background-color: #1F4E79; color: white;"><th style="width: 18%; border: 1px solid #555; padding: 6px 8px; text-align: left;">감지 조건</th><th style="width: 32%; border: 1px solid #555; padding: 6px 8px; text-align: left;">조건 세부 내용</th><th style="width: 12%; border: 1px solid #555; padding: 6px 8px; text-align: center;">발생 횟수</th><th style="width: 13%; border: 1px solid #555; padding: 6px 8px; text-align: center;">고점 적중 (Hit Rate)</th><th style="width: 13%; border: 1px solid #555; padding: 6px 8px; text-align: center;">고점 포착 (Recall)</th><th style="width: 12%; border: 1px solid #555; padding: 6px 8px; text-align: center;">종합 점수</th></tr></thead><tbody>'
        for item in stats_list:
            name_html = item['name'].replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            desc_html = item['desc'].replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            hit_rate_html = item['hit_rate'].replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            name_html = name_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            desc_html = desc_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            hit_rate_html = hit_rate_html.replace('**', '<strong>', 1).replace('**', '</strong>', 1)
            tbl_html += f'<tr><td style="border: 1px solid #555; padding: 6px 8px; text-align: left; font-size: 0.85rem;">{name_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: left; font-size: 0.85rem;">{desc_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; font-size: 0.85rem;">{item["triggered"]}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; font-size: 0.85rem;">{hit_rate_html}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; font-size: 0.85rem;">{item["recall"]}</td><td style="border: 1px solid #555; padding: 6px 8px; text-align: center; font-size: 0.85rem;">{item["score"]}</td></tr>'
        tbl_html += "</tbody></table>"
        st.markdown(tbl_html, unsafe_allow_html=True)

def fmt_date_kor(dt):
    if isinstance(dt, str):
        try:
            dt = pd.to_datetime(dt)
        except:
            return dt
    wd = KOR_WEEKDAY[dt.weekday()]
    return dt.strftime(f'%Y-%m-%d({wd})')

def add_ma_lines_to_chart(fig, df_source, asset_col, hd_dates, row=None, col=None, secondary_y=False):
    if asset_col not in df_source.columns:
        return
    ma_configs = [
        (10, 'rgba(255, 0, 0, 0.7)'),
        (20, 'rgba(255, 165, 0, 0.7)'),
        (30, 'rgba(255, 255, 0, 0.7)'),
        (40, 'rgba(0, 128, 0, 0.7)'),
        (50, 'rgba(135, 206, 235, 0.7)'),
        (60, 'rgba(0, 0, 128, 0.7)'),
        (70, 'rgba(128, 0, 128, 0.7)'),
    ]
    for w, c in ma_configs:
        ma_col = f'{asset_col}_MA{w}'
        if ma_col in df_source.columns:
            ma_s = df_source[ma_col]
        else:
            ma_s = df_source[asset_col].rolling(w, min_periods=1).mean()
        trace = go.Scatter(
            x=hd_dates,
            y=ma_s,
            name=f'{w}일선',
            mode='lines',
            line=dict(color=c, width=0.7),
            showlegend=False,
            hoverinfo='skip'
        )
        if row is not None and col is not None:
            fig.add_trace(trace, row=row, col=col, secondary_y=secondary_y)
        else:
            fig.add_trace(trace, secondary_y=secondary_y)

def add_fv5_ema_lines_to_chart(fig, df_source, hd_dates, row=None, col=None, secondary_y=True):
    if '(FGI-VIX)/5' not in df_source.columns:
        return
    ema_configs = [
        (10, 'rgba(255, 0, 0, 0.7)'),
        (20, 'rgba(255, 165, 0, 0.7)'),
        (30, 'rgba(255, 255, 0, 0.7)'),
        (40, 'rgba(0, 128, 0, 0.7)'),
        (50, 'rgba(135, 206, 235, 0.7)'),
        (60, 'rgba(0, 0, 128, 0.7)'),
        (70, 'rgba(128, 0, 128, 0.7)'),
    ]
    base_full = (
        df_raw['(FGI-VIX)/5']
        if ('df_raw' in globals() and isinstance(df_raw, pd.DataFrame) and '(FGI-VIX)/5' in df_raw.columns)
        else None
    )
    for w, c in ema_configs:
        ema_col = f'FV5_EMA{w}'
        if ema_col in df_source.columns:
            ema_s = df_source[ema_col]
        elif base_full is not None:
            ema_s = base_full.ewm(span=w, adjust=False).mean().reindex(df_source.index)
        else:
            ema_s = df_source['(FGI-VIX)/5'].ewm(span=w, adjust=False).mean()
        trace = go.Scatter(
            x=hd_dates,
            y=ema_s,
            name=f'FV5 {w}일 지수이평',
            mode='lines',
            line=dict(color=c, width=0.7),
            showlegend=False,
            hoverinfo='skip'
        )
        if row is not None and col is not None:
            fig.add_trace(trace, row=row, col=col, secondary_y=secondary_y)
        else:
            fig.add_trace(trace, secondary_y=secondary_y)

def render_color_dates_html_test(score_series, df):
    color_map_ui = {
        1: ('rgba(213, 0, 0, 1.0)', 'white', '빨간색(1단계)'),
        2: ('rgba(239, 108, 0, 1.0)', 'white', '주황색(2단계)'),
        3: ('rgba(251, 192, 45, 1.0)', 'black', '노란색(3단계)'),
        4: ('rgba(76, 175, 80, 1.0)', 'white', '초록색(4단계)'),
        5: ('rgba(129, 212, 250, 1.0)', 'black', '하늘색(5단계)'),
        6: ('rgba(40, 53, 147, 1.0)', 'white', '남색(6단계)'),
        7: ('rgba(156, 39, 176, 1.0)', 'white', '보라색(7단계)')
    }
    date_color_map = {}
    for d, s in score_series.items():
        s = int(s)
        if s >= 1:
            bg, fg, name = color_map_ui.get(s, ('black', 'white', ''))
            date_color_map[d] = (bg, fg)

    all_detected_sorted = sorted(date_color_map.keys(), reverse=True)[:100]
    if not all_detected_sorted:
        return "<div style='font-size:0.75rem; color:#888;'>최근 감지 이력이 없습니다.</div>"

    TH_SIG = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"
    TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

    date_cells = "".join([f"<td style='background:{date_color_map[d][0]};color:white !important;font-weight:bold;{TD_SIG}'>{fmt_date_kor(d)}</td>" for d in all_detected_sorted])
    vix_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, 'VIX']:.2f}</td>" if 'VIX' in df.columns and d in df.index and pd.notna(df.loc[d, 'VIX']) else f"<td style='color:black;font-weight:bold;{TD_SIG}'>-</td>" for d in all_detected_sorted])
    fgi_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, 'FearGreedIndex']:.1f}</td>" if 'FearGreedIndex' in df.columns and d in df.index and pd.notna(df.loc[d, 'FearGreedIndex']) else f"<td style='color:black;font-weight:bold;{TD_SIG}'>-</td>" for d in all_detected_sorted])

    if '(FGI-VIX)/5' in df.columns:
        fv5_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, '(FGI-VIX)/5']:.2f}</td>" if d in df.index and pd.notna(df.loc[d, '(FGI-VIX)/5']) else f"<td style='color:black;font-weight:bold;{TD_SIG}'>-</td>" for d in all_detected_sorted])
    else:
        fv5_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>-</td>" for d in all_detected_sorted])

    _html_val = (
        f"<div style='margin-bottom:0.5rem;margin-top:0.3rem;'>"
        f"<span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 색깔 감지 날짜 (최근 100개)</span>"
        f"<div style='overflow-x:auto;margin-top:3px;'>"
        f"<table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>"
        f"<tbody>"
        f"<tr><th style='{TH_SIG}'>날짜</th>{date_cells}</tr>"
        f"<tr><th style='{TH_SIG}'>VIX</th>{vix_cells}</tr>"
        f"<tr><th style='{TH_SIG}'>FGI</th>{fgi_cells}</tr>"
        f"<tr><th style='{TH_SIG}'>FV5</th>{fv5_cells}</tr>"
        f"</tbody>"
        f"</table></div></div>"
    )
    return _html_val

render_color_dates_html_test_soxx = render_color_dates_html_test

# Unified Ultra-Compact Mobile & Desktop CSS (Zero-overhead pure CSS)
st.markdown("""
<style>
    /* 0. 기본 헤더/상태바 숨김 및 텍스트 자동확대 방지 */
    header[data-testid="stHeader"], .stAppHeader, .viewerBadge_container__oz27K, div[data-testid="stConnectionStatus"] {
        display: none !important;
        height: 0px !important;
    }
    * {
        -webkit-text-size-adjust: none !important;
        text-size-adjust: none !important;
    }

    /* 1. 최상단 컨테이너 여백 초압축 */
    .block-container, section.main .block-container, div[data-testid="stMainBlockContainer"] {
        padding-top: 0.12rem !important;
        padding-bottom: 1.8rem !important;
        padding-left: 0.45rem !important;
        padding-right: 0.45rem !important;
    }

    /* 2. 세로 블록 간격 초압축 (메뉴~본문 공백 제거) */
    div[data-testid="stVerticalBlock"] {
        gap: 0.12rem !important;
    }
    div[data-testid="element-container"], div[data-testid="stElementContainer"] {
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        padding-top: 0 !important;
        padding-bottom: 0 !important;
    }
    div[data-testid="stHorizontalBlock"] {
        column-gap: 0.15rem !important;
    }

    /* 3. 단일 1행 라디오 바 (미국 · 모니터링 | 3M · 12M · 24M · 48M) 줄바꿈 방지 및 높이 최소화 */
    .st-key-top_nav_bar,
    .st-key-top_nav_bar > div:not([data-testid="stElementContainer"]) {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
        align-items: center !important;
        gap: 4px !important;
    }
    .st-key-top_nav_bar div[data-testid="stElementContainer"],
    div[data-testid="stElementContainer"]:has(div[data-testid="stRadio"]) {
        width: auto !important;
        flex: 0 0 auto !important;
    }
    div[data-testid="stRadio"] {
        margin: 0 !important;
        padding: 0 !important;
        width: auto !important;
    }
    div[data-testid="stRadio"] > div[role="radiogroup"] {
        gap: 3px !important;
        row-gap: 0px !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        min-height: 20px !important;
    }
    div[data-testid="stRadio"] label {
        padding: 1px 3px !important;
        margin: 0 !important;
        min-height: 20px !important;
        line-height: 1.1 !important;
        align-items: center !important;
        white-space: nowrap !important;
    }
    div[data-testid="stRadio"] label > div:first-child {
        width: 12px !important;
        height: 12px !important;
        min-width: 12px !important;
        margin-right: 2px !important;
    }
    div[data-testid="stRadio"] label div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stRadio"] label p {
        font-size: 0.70rem !important;
        line-height: 1.1 !important;
        margin: 0 !important;
        white-space: nowrap !important;
    }

    /* 4. 대분류 / 소분류 탭 초압축 (본문 글씨와 동일한 0.70rem, 높이 24px 고정) */
    div[data-testid="stTabs"] {
        margin: 0 !important;
        padding: 0 !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 6px !important;
        margin: 0 0 2px 0 !important;
        padding: 0 !important;
        min-height: 24px !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] {
        padding: 2px 5px !important;
        min-height: 24px !important;
        height: 24px !important;
        line-height: 1.1 !important;
        margin: 0 !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] p {
        font-size: 0.70rem !important;
        line-height: 1.1 !important;
        margin: 0 !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        height: 2px !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-panel"] {
        padding-top: 2px !important;
        padding-bottom: 0 !important;
    }

    /* 5. 본문 제목 · 버튼 · 펼치기 박스 슬림화 */
    h3 { font-size: 0.80rem !important; margin: 0.1rem 0 0.05rem 0 !important; line-height: 1.15 !important; }
    h4 { font-size: 0.72rem !important; margin: 0.05rem 0 0.05rem 0 !important; line-height: 1.15 !important; }
    .stButton > button {
        margin: 0 !important;
        padding: 2px 8px !important;
        min-height: 24px !important;
        height: auto !important;
        font-size: 0.70rem !important;
        line-height: 1.15 !important;
    }
    div[data-testid="stExpander"] summary {
        padding: 4px 8px !important;
        min-height: 26px !important;
        font-size: 0.70rem !important;
    }

    /* 6. 표 공통 스타일 (가운데 정렬 · 초슬림 패딩) */
    table {
        width: 100% !important;
        max-width: 100% !important;
        border-collapse: collapse;
        margin: 0 0 4px 0 !important;
    }
    table, th, td {
        font-size: 0.60rem !important;
        padding: 1px 3px !important;
        line-height: 1.05 !important;
        text-align: center !important;
        vertical-align: middle !important;
    }

    /* 7. Plotly 차트 터치스크롤 및 차트 툴바(토글)를 차트 하단 내부(42px 하단여백)에 항상 선명하게 배치 */
    .stPlotlyChart {
        touch-action: pan-y !important;
        overflow: visible !important;
    }
    .stPlotlyChart > div,
    .js-plotly-plot,
    .js-plotly-plot .plot-container,
    .js-plotly-plot .svg-container {
        overflow: visible !important;
    }
    .js-plotly-plot .plotly .modebar-container {
        position: absolute !important;
        top: auto !important;
        bottom: 2px !important;
        left: 0px !important;
        right: calc(6% + 60px) !important;
        width: auto !important;
        height: 22px !important;
        margin: 0 !important;
        padding: 0 !important;
        box-sizing: border-box !important;
        display: flex !important;
        justify-content: flex-end !important;
        align-items: center !important;
        z-index: 50 !important;
        pointer-events: none !important;
    }
    .js-plotly-plot .plotly .modebar,
    .js-plotly-plot .plotly .modebar.modebar--hover {
        position: static !important;
        top: auto !important;
        right: auto !important;
        display: inline-flex !important;
        align-items: center !important;
        opacity: 0.50 !important;
        visibility: visible !important;
        pointer-events: auto !important;
        background: rgba(75, 75, 75, 0.45) !important;
        border-radius: 4px !important;
        padding: 1px 4px !important;
        transition: opacity 0.15s ease !important;
    }
    .js-plotly-plot .plotly .modebar:hover,
    .js-plotly-plot .plotly .modebar:active {
        opacity: 0.90 !important;
    }
    .js-plotly-plot .plotly .modebar-group {
        display: inline-flex !important;
        align-items: center !important;
        background: transparent !important;
        padding: 0 2px !important;
    }
    .js-plotly-plot .plotly .modebar-btn {
        height: 18px !important;
        padding: 1px 3px !important;
        opacity: 1 !important;
    }
    .js-plotly-plot .plotly .modebar-btn svg {
        width: 14px !important;
        height: 14px !important;
    }
    .js-plotly-plot .plotly .modebar-btn svg path {
        fill: rgba(255, 255, 255, 0.92) !important;
    }
    .js-plotly-plot .plotly .modebar-btn:hover svg path,
    .js-plotly-plot .plotly .modebar-btn.active svg path {
        fill: #FFFFFF !important;
    }

    /* 8. 모바일(갤럭시 S26+ 등) 화면 폭 최대화 및 1·2단 탭 초압축 */
    @media (max-width: 768px) {
        .block-container, section.main .block-container, div[data-testid="stMainBlockContainer"] {
            padding-top: 0.05rem !important;
            padding-left: 0.25rem !important;
            padding-right: 0.25rem !important;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.05rem !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 4px !important;
            margin: 0 !important;
            padding: 0 !important;
            min-height: 17px !important;
            height: 17px !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"],
        div[data-testid="stTabs"] button[data-testid="stTab"] {
            padding: 0px 3px !important;
            margin: 0 !important;
            min-height: 17px !important;
            height: 17px !important;
            line-height: 1.0 !important;
            font-size: 0.58rem !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] *,
        div[data-testid="stTabs"] button[data-testid="stTab"] p {
            font-size: 0.58rem !important;
            line-height: 1.0 !important;
            margin: 0 !important;
            padding: 0 !important;
            letter-spacing: -0.02em !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
        div[data-testid="stTabs"] [data-baseweb="tab-border"] {
            height: 1px !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tab-panel"],
        div[data-testid="stTabs"] [role="tabpanel"] {
            padding-top: 0px !important;
            padding-bottom: 0px !important;
            margin-top: 0px !important;
        }
        div[data-testid="stTabs"] [role="tabpanel"] div[data-testid="stVerticalBlock"] {
            gap: 0.04rem !important;
        }
        button[data-testid="stTabsScrollLeft"],
        button[data-testid="stTabsScrollRight"] {
            height: 17px !important;
            min-height: 17px !important;
            width: 16px !important;
            padding: 0 !important;
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] {
            gap: 2px !important;
        }
        div[data-testid="stRadio"] label {
            padding: 0px 3px !important;
            min-height: 17px !important;
        }
        div[data-testid="stRadio"] label p {
            font-size: 0.62rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)

main_ui = st.container(gap=None)

# Global Selectors: 단일 1행 통합 배치 (미국 · 모니터링 · 3M · 12M · 24M · 48M / 1M·6M 제거)
if 'selected_country' not in st.session_state or st.session_state.selected_country in ["세부", "QQQ", "SOXX", "한국", "요약"]:
    st.session_state.selected_country = "미국"
country_options = ["미국", "모니터링"]
if st.session_state.selected_country not in country_options:
    st.session_state.selected_country = "미국"

period_options = ["3M", "12M", "24M", "48M"]
if st.session_state.get("period_radio_v400") not in period_options:
    st.session_state["period_radio_v400"] = "12M"

with main_ui.container(key="top_nav_bar", horizontal=True, gap=None):
    selected_country = st.radio(
        "Country",
        options=country_options,
        index=country_options.index(st.session_state.selected_country),
        horizontal=True,
        label_visibility="collapsed",
        key="country_radio_global_v400"
    )
    st.session_state.selected_country = selected_country

    selected_period = st.radio(
        "Period",
        options=period_options,
        index=period_options.index(st.session_state["period_radio_v400"]),
        horizontal=True,
        label_visibility="collapsed",
        key="period_radio_v400"
    )

active_period_days = None
if selected_period == "48M": active_period_days = 1460
elif selected_period == "24M": active_period_days = 730
elif selected_period == "12M": active_period_days = 365
elif selected_period == "3M": active_period_days = 91

# 고충격 역사적 사건 데이터베이스 기본 템플릿 (배포 서버 환경 대응)
DEFAULT_HISTORICAL_EVENTS = [
    {"title": "미국-이란 전쟁발 우려 폭락", "period": "2026.01 ~ 2026.03", "fall_rate": "-12%"},
    {"title": "미-중 무역 전쟁 재발 우려 폭락", "period": "2025.02 ~ 2025.04", "fall_rate": "-23%"},
    {"title": "엔 캐리 트레이드 청산 우려 폭락", "period": "2024.07 ~ 2024.08", "fall_rate": "-14%"},
    {"title": "실리콘밸리 은행(SVB) 파산 사태", "period": "2023.03 ~ 2023.03", "fall_rate": "-9%"},
    {"title": "인플레이션 및 금리 인상 하락장", "period": "2021.11 ~ 2022.11", "fall_rate": "-37%"},
    {"title": "미 국채 금리 급등발 기술주 밸류에이션 조정 폭락", "period": "2021.02 ~ 2021.03", "fall_rate": "-11%"},
    {"title": "코로나19 2차 대유행 및 미국 대선 불확실성 우려 폭락", "period": "2020.09 ~ 2020.10", "fall_rate": "-13%"},
    {"title": "코로나 19 팬데믹 폭락", "period": "2020.02 ~ 2020.03", "fall_rate": "-35%"},
    {"title": "미-중 무역 전쟁 관세 분쟁 갈등 폭락", "period": "2019.05 ~ 2019.06", "fall_rate": "-11%"},
    {"title": "미 연준 금리 인상 및 미-중 무역 전쟁 우려 대폭락", "period": "2018.10 ~ 2018.12", "fall_rate": "-23%"}
]

def load_historical_events_cache():
    if os.path.exists(HISTORICAL_EVENTS_JSON):
        try:
            with open(HISTORICAL_EVENTS_JSON, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    return data
        except Exception:
            pass
    return [dict(item) for item in DEFAULT_HISTORICAL_EVENTS]

static_historical_events = load_historical_events_cache()


def parse_period(period_str):
    if '~' in period_str:
        try:
            start_str, end_str = period_str.split(' ~ ')
            if '-' in start_str:
                return pd.to_datetime(start_str), pd.to_datetime(end_str)
            else:
                s_year, s_mon = map(int, start_str.split('.'))
                e_year, e_mon = map(int, end_str.split('.'))
                start_date = datetime.date(s_year, s_mon, 1)
                _, last_day = calendar.monthrange(e_year, e_mon)
                end_date = datetime.date(e_year, e_mon, last_day)
                return pd.to_datetime(start_date), pd.to_datetime(end_date)
        except Exception:
            dt = pd.to_datetime(datetime.date.today())
            return dt - datetime.timedelta(days=7), dt + datetime.timedelta(days=7)
    else:
        try:
            dt = pd.to_datetime(period_str)
            return dt - datetime.timedelta(days=7), dt + datetime.timedelta(days=7)
        except:
            dt = pd.to_datetime(datetime.date.today())
            return dt - datetime.timedelta(days=7), dt + datetime.timedelta(days=7)

def slope_sum_lagged(slope_arr, n):
    s = slope_arr
    result = np.full(len(s), np.nan)
    for i in range(len(s)):
        start_idx = i - n + 1
        end_idx = i
        if start_idx < 0:
            continue
        window = s[start_idx: end_idx + 1]
        if np.any(np.isnan(window)):
            continue
        result[i] = np.sum(window)
    return result

def excel_slope(y, x):
    x_mean = np.mean(x)
    y_mean = np.mean(y)
    num = np.sum((x - x_mean) * (y - y_mean))
    den = np.sum((x - x_mean) ** 2)
    if den == 0:
        return 0.0
    return num / den

COMMON_CONFIG = {
    'scrollZoom': False,
    'displayModeBar': True,
    'displaylogo': False,
    'doubleClick': 'reset'
}
COMMON_LAYOUT = dict(
    template="plotly_white",
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    dragmode="pan",
    hovermode="x unified",
    hoverlabel=dict(
        bgcolor="rgba(0,0,0,0.1)",
        font_size=10,
        font_family="sans-serif",
        font_color="black"
    )
)

def color_bg(cnt):
    if cnt==4: return "#595959", "#FFF"
    elif cnt==3: return "#D50000", "#FFF"
    elif cnt==2: return "#FBC02D", "#000"
    return "#4CAF50", "#000"

TS = "width:100%;border-collapse:collapse;"
TH = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;"
TD = "text-align:center;padding:2px 4px;border:1px solid #555;"


# Color Hover Helper
def get_color_hover(color, cond=None):
    if color in ['rgba(213, 0, 0, 0.95)', 'rgba(213, 0, 0, 1.0)', 'rgba(213, 0, 0, 1.0)']: t = '🔴 "빨강" : 빨강 감지<extra></extra>'
    elif color in ['rgba(255, 165, 0, 0.7)', 'rgba(239, 108, 0, 1.0)']: t = '🟠 "주황" : 주황 감지<extra></extra>'
    elif color in ['rgba(235, 170, 0, 0.95)', 'rgba(251, 192, 45, 1.0)', 'rgba(251, 192, 45, 1.0)']: t = '🟡 "노랑" : 노랑 감지<extra></extra>'
    elif color in ['rgba(0, 128, 0, 0.7)', 'rgba(76, 175, 80, 1.0)']: t = '🟢 "초록" : 초록 감지<extra></extra>'
    elif color in ['rgba(0, 0, 128, 0.7)', 'rgba(40, 53, 147, 1.0)']: t = '🔵 "남색" : 남색 감지<extra></extra>'
    elif color in ['rgba(128, 0, 128, 0.7)', 'rgba(156, 39, 176, 1.0)']: t = '🟣 "보라" : 보라 감지<extra></extra>'
    elif color in ['rgba(135, 206, 235, 0.7)', 'rgba(129, 212, 250, 1.0)']: t = '💎 "하늘" : 하늘 감지<extra></extra>'
    elif color in ['rgba(165, 42, 42, 0.5)', 'rgba(165, 42, 42, 0.7)']: t = '🟤 "갈색" : 갈색 감지<extra></extra>'
    elif color in ['rgba(0, 0, 0, 0.7)', 'rgba(0, 0, 0, 0.5)']: t = '⚫ "검정" : 검정 감지<extra></extra>'
    elif color in ['rgba(128, 128, 128, 0.7)', 'rgba(150, 150, 150, 0.7)', 'rgba(150, 150, 150, 0.5)', 'rgba(150, 150, 150, 0.4)']: t = '⚪ "회색" : 회색 감지<extra></extra>'
    else: t = '감지<extra></extra>'
    
    return t

def escape_markdown_tilde(text):
    if not isinstance(text, str):
        return text
    return str(text).replace('~~', '〜〜').replace('~', '〜')

def crosshair_xaxis(**kwargs):
    return dict(
        showgrid=False,
        showline=True,
        linewidth=1,
        linecolor='black',
        mirror=True,
        tickfont_size=6,
        showspikes=True,
        spikemode='across',
        spikesnap='cursor',
        spikecolor='rgba(150,150,150,0.5)', 
        spikethickness=1,
        spikedash='dot',
        **kwargs
    )

def crosshair_yaxis(**kwargs):
    return dict(
        showgrid=False,
        showline=True,
        linewidth=1,
        linecolor='black',
        mirror=True,
        tickfont_size=6,
        showspikes=True,
        spikemode='across',
        spikesnap='cursor',
        spikecolor='rgba(150,150,150,0.5)',
        spikethickness=1,
        spikedash='dot',
        **kwargs
    )

@st.cache_data(ttl=1800)
def fetch_dram_dashboard_data():
    url = "https://moneyland.co.kr/moneyweb/api/dram_dashboard.json"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json, text/plain, */*'
    }
    try:
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        return res.json()
    except Exception as e:
        return None

@st.cache_data(ttl=300)
def fetch_korean_market_status():
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        res = requests.get("https://finance.naver.com/sise/", headers=headers)
        res.encoding = 'cp949'
        soup = BeautifulSoup(res.text, 'html.parser')
        kp_box = soup.select_one('#tab_sel1_risefall')
        kd_box = soup.select_one('#tab_sel2_risefall')
        def parse_box(box):
            if not box:
                return {'상한가': '0', '상승': '0', '보합': '0', '하락': '0', '하한가': '0'}
            mapping = {'상한가': 'dd.uup a', '상승': 'dd.up a', '보합': 'dd.noc a', '하락': 'dd.dn a', '하한가': 'dd.ddn a'}
            return {k: (box.select_one(v).text.strip() if box.select_one(v) else '0') for k, v in mapping.items()}
        return parse_box(kp_box), parse_box(kd_box)
    except Exception:
        d = {'상한가': 'N/A', '상승': 'N/A', '보합': 'N/A', '하락': 'N/A', '하한가': 'N/A'}
        return d, d

@st.cache_data(ttl=300)
def fetch_nasdaq100_status():
    try:
        ndx_tickers, _, _ = load_tickers()
        #ndx_tickers, _, _ = load_tickers()
    #ndx_tickers = ['MSFT','AAPL','NVDA','AMZN','META','GOOGL','GOOG','TSLA','AVGO','PEP','COST','AZN','CSCO','AMD','TMUS','QCOM','INTC','TXN','AMGN','INTU','ISRG','HON','AMAT','BKNG','ADP','MDLZ','GILD','ADI','LRCX','REGN','VRTX','MU','PANW','SBUX','KLAC','SNPS','CDNS','MRVL','NFLX','ORLY','ABNB','CTAS','PYPL','ASML','KDP','ROST','MNST','PAYX','FTNT','MCHP','DXCM','EXC','BIIB','IDXX','CPRT','VRSK','PCAR','ODFL','CSGP','CHTR','CEG','TEAM','FAST','GEHC','ON','ILMN','EA','FANG','DLTR','NXPI','WDAY','MRNA','ALGN','DDOG','APP','CRWD','CDW','CTSH','ADSK','ROP','XEL','KHC','EBAY']
        _df = yf.download(ndx_tickers, period='10d', progress=False)
        data = _df['Close'] if not _df.empty and 'Close' in _df.columns else pd.DataFrame(columns=ndx_tickers)
        if isinstance(data.columns, pd.MultiIndex): data.columns = data.columns.get_level_values(0)
        data = data.ffill().bfill()
        # Find the most recent active trading day (where values changed compared to the previous day)
        diff_all = data.diff()
        valid_days = diff_all.index[(diff_all != 0).any(axis=1)]
        if len(valid_days) >= 1:
            latest_valid_day = valid_days[-1]
            diff = diff_all.loc[latest_valid_day]
            return {'상승': str(int((diff > 0).sum())), '보합': str(int((diff == 0).sum())), '하락': str(int((diff < 0).sum()))}
        # Fallback if no diff found (e.g. data hasn't loaded properly) but we have at least 2 rows
        if len(data) >= 2:
            diff = data.iloc[-1] - data.iloc[-2]
            return {'상승': str(int((diff > 0).sum())), '보합': str(int((diff == 0).sum())), '하락': str(int((diff < 0).sum()))}
        return {'상승': 'N/A', '보합': 'N/A', '하락': 'N/A'}
    except Exception:
        return {'상승': 'N/A', '보합': 'N/A', '하락': 'N/A'}

@st.cache_data(ttl=1800)
def fetch_historical_breadth():
    _, kospi_tickers, kosdaq_tickers = load_tickers()
    #kospi_tickers = ['005930.KS','000660.KS','373220.KS','207940.KS','005490.KS','005380.KS','051910.KS','035420.KS','000270.KS','006400.KS','035720.KS','068270.KS','105560.KS','055550.KS','003550.KS','012330.KS','032830.KS','096770.KS','086790.KS','015760.KS','000810.KS','018260.KS','323410.KS','033780.KS','009150.KS','011780.KS','010950.KS','010130.KS','001040.KS','003490.KS','034730.KS','000120.KS','047810.KS','011200.KS','009830.KS','066570.KS','028050.KS','017670.KS','000100.KS','024110.KS','039490.KS','010140.KS','004020.KS','161390.KS','000080.KS','035250.KS','271560.KS','036460.KS','002790.KS']
    #kosdaq_tickers = ['247540.KQ','086520.KQ','293490.KQ','253450.KQ','035900.KQ','058470.KQ','196170.KQ','028300.KQ','036570.KQ','095610.KQ','068760.KQ','039030.KQ','145020.KQ','041510.KQ','086900.KQ','067160.KQ','036830.KQ','214370.KQ','137400.KQ','098460.KQ','178920.KQ','078600.KQ','084370.KQ','046890.KQ','038540.KQ','064550.KQ','065350.KQ','263750.KQ','112040.KQ','357780.KQ','042700.KQ','122870.KQ','078340.KQ','054040.KQ','041960.KQ','032640.KQ','069080.KQ','060310.KQ','067630.KQ','108380.KQ','166090.KQ','117730.KQ','237690.KQ','052690.KQ','119850.KQ','352820.KQ','950130.KQ']
    ndx_tickers, _, _ = load_tickers()
        #ndx_tickers, _, _ = load_tickers()
    #ndx_tickers = ['MSFT','AAPL','NVDA','AMZN','META','GOOGL','GOOG','TSLA','AVGO','PEP','COST','AZN','CSCO','AMD','TMUS','QCOM','INTC','TXN','AMGN','INTU','ISRG','HON','AMAT','BKNG','ADP','MDLZ','GILD','ADI','LRCX','REGN','VRTX','MU','PANW','SBUX','KLAC','SNPS','CDNS','MRVL','NFLX','ORLY','ABNB','CTAS','PYPL','ASML','KDP','ROST','MNST','PAYX','FTNT','MCHP','DXCM','EXC','BIIB','IDXX','CPRT','VRSK','PCAR','ODFL','CSGP','CHTR','CEG','TEAM','FAST','GEHC','ON','ILMN','EA','FANG','DLTR','NXPI','WDAY','MRNA','ALGN','DDOG','APP','CRWD','CDW','CTSH','ADSK','ROP','XEL','KHC','EBAY']
    
    def calc_kr(tickers):
        try:
            _df = yf.download(tickers, period='130d', progress=False)
            df_p = _df['Close'] if not _df.empty and 'Close' in _df.columns else pd.DataFrame(columns=tickers)
            if isinstance(df_p.columns, pd.MultiIndex): df_p.columns = df_p.columns.get_level_values(0)
            df_d = df_p.diff().dropna(how='all')
            df_r = df_p.pct_change(fill_method=None) * 100
            df_b = pd.DataFrame({
                '상한가': (df_r >= 29).sum(axis=1),
                '상승': ((df_d > 0) & (df_r < 29)).sum(axis=1),
                '보합': (df_d == 0).sum(axis=1),
                '하락': ((df_d < 0) & (df_r > -29)).sum(axis=1),
                '하한가': (df_r <= -29).sum(axis=1)
        })
            df_b = df_b[df_b.sum(axis=1) > 0]
            return df_b.tail(90)
        except Exception:
            return pd.DataFrame(columns=['상한가','상승','보합','하락','하한가'])
            
    def calc_us(tickers):
        try:
            _df = yf.download(tickers, period='130d', progress=False)
            df_p = _df['Close'] if not _df.empty and 'Close' in _df.columns else pd.DataFrame(columns=tickers)
            if isinstance(df_p.columns, pd.MultiIndex): df_p.columns = df_p.columns.get_level_values(0)
            df_d = df_p.diff().dropna(how='all')
            df_b = pd.DataFrame({
                '상승': (df_d > 0).sum(axis=1),
                '보합': (df_d == 0).sum(axis=1),
                '하락': (df_d < 0).sum(axis=1)
        })
            df_b = df_b[df_b.sum(axis=1) > 0]
            return df_b.tail(90)
        except Exception:
            return pd.DataFrame(columns=['상승','보합','하락'])
            
    return calc_kr(kospi_tickers), calc_kr(kosdaq_tickers), calc_us(ndx_tickers)

def fetch_naver_index_prices(code='KOSPI'):
    try:
        url = f"https://m.stock.naver.com/api/index/{code}/price?pageSize=15&page=1"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        res = requests.get(url, headers=headers, timeout=5)
        if res.status_code == 200:
            data = res.json()
            records = {}
            for item in data:
                dt_str = item.get('localTradedAt')
                close_str = str(item.get('closePrice', '0')).replace(',', '')
                if dt_str and close_str:
                    records[pd.to_datetime(dt_str).normalize()] = float(close_str)
            return pd.Series(records).sort_index()
    except Exception:
        pass
    return pd.Series(dtype=float)

def fetch_naver_qqq_prices():
    try:
        records = {}
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        
        # 1. 과거 15일치 일별 종가
        url_price = "https://api.stock.naver.com/stock/QQQ.O/price?pageSize=15&page=1"
        res = requests.get(url_price, headers=headers, timeout=5)
        if res.status_code == 200:
            for item in res.json():
                dt_str = item.get('localTradedAt')
                close_str = str(item.get('closePrice', '0')).replace(',', '')
                if dt_str and close_str:
                    dt_norm = pd.to_datetime(dt_str).tz_localize(None).normalize()
                    records[dt_norm] = float(close_str)
                    
        # 2. 실시간 프리/애프터마켓 밐省
        url_basic = "https://api.stock.naver.com/stock/QQQ.O/basic"
        res_basic = requests.get(url_basic, headers=headers, timeout=5)
        if res_basic.status_code == 200:
            data = res_basic.json()
            rt_dt = None
            rt_price = None
            if data.get('overMarketPriceInfo') and data['overMarketPriceInfo'].get('localTradedAt'):
                rt_dt = data['overMarketPriceInfo']['localTradedAt']
                rt_price = str(data['overMarketPriceInfo'].get('overPrice', '0')).replace(',', '')
            elif data.get('localTradedAt'):
                rt_dt = data['localTradedAt']
                rt_price = str(data.get('closePrice', '0')).replace(',', '')
                
            if rt_dt and rt_price and float(rt_price) > 0:
                rt_dt_norm = pd.to_datetime(rt_dt).tz_localize(None).normalize()
                records[rt_dt_norm] = float(rt_price)
                
        if records:
            return pd.Series(records).sort_index()
    except Exception:
        pass
    return pd.Series(dtype=float)

@st.cache_data(ttl=300)
def fetch_index_prices():
    try:
        def get_s(ticker, naver_code=None):
            df = yf.download(ticker, period='130d', progress=False)
            s = df['Close'] if not df.empty and 'Close' in df.columns else pd.Series(dtype=float)
            if isinstance(s, pd.DataFrame): s = s.iloc[:,0]
            s.index = pd.to_datetime(s.index).normalize()
            if naver_code == 'QQQ':
                s_nav = fetch_naver_qqq_prices()
                if not s_nav.empty:
                    s = s_nav.combine_first(s).sort_index()
            elif naver_code:
                s_nav = fetch_naver_index_prices(naver_code)
                if not s_nav.empty:
                    s = s_nav.combine_first(s).sort_index()
            return s
        return get_s('^KS11', 'KOSPI'), get_s('^KQ11', 'KOSDAQ'), get_s('QQQ', 'QQQ')
    except Exception:
        e = pd.Series(dtype=float)
        return e, e, e

@st.cache_data(ttl=300, show_spinner=False)
def fetch_and_process_data():
    start_date_str = "2018-01-01"

    yf_symbols = [
        "QQQ", "SOXX",
        "^VIX", "^VIX9D", "^VIX3M", "^VIX6M", "^VVIX", "^SKEW", "^VXN", "^VIXEQ",
        "^TNX", "^IRX", "^FVX", "^TYX", "2YY=F",
        "HYG", "LQD", "IEF", "SHY", "TLT",
        "SPY", "RSP", "IWM", "SMH",
        "XLK", "XLP", "XLV", "XLRE", "XLU", "XLF", "XLY", "XLB", "XLE", "XLC", "XLI", "GLD", "BRK-B",
        "DX-Y.NYB",
    ]

    cache_pkl = os.path.join(APP_DIR, "market_data_cache.pkl.gz")
    backup_csv = os.path.join(APP_DIR, "fgi_historical_backup.csv")

    raw_pack = qe.fetch_incremental_market_raw(
        cache_path=cache_pkl,
        yf_symbols=yf_symbols,
        fred_ids=("DFII10", "DGS2", "T10Y2Y"),
        start_dt=start_date_str,
        fallback_fgi_csv=backup_csv,
    )
    fetched = raw_pack.get("yf", {})
    fred_map = raw_pack.get("fred", {})
    fred_dfii10 = fred_map.get("DFII10", pd.Series(dtype=float))
    fred_dgs2 = fred_map.get("DGS2", pd.Series(dtype=float))
    fred_t10y2y = fred_map.get("T10Y2Y", pd.Series(dtype=float))
    fg_series = raw_pack.get("fgi", pd.Series(dtype=float))
    dix_df = raw_pack.get("dix", pd.DataFrame())

    qqq_ohlcv = fetched.get("QQQ", pd.DataFrame())
    if qqq_ohlcv.empty:
        return pd.DataFrame()

    qqq_df = qqq_ohlcv[["Open", "High", "Low", "Close", "Volume"]].rename(
        columns={"Open": "QQQ_Open", "High": "QQQ_High", "Low": "QQQ_Low", "Close": "QQQ", "Volume": "QQQ_Volume"}
    )
    qqq_df.index = pd.to_datetime(qqq_df.index).normalize()

    soxx_ohlcv = fetched.get("SOXX", pd.DataFrame())
    if not soxx_ohlcv.empty:
        soxx_df = soxx_ohlcv[["Open", "High", "Low", "Close", "Volume"]].rename(
            columns={"Open": "SOXX_Open", "High": "SOXX_High", "Low": "SOXX_Low", "Close": "SOXX", "Volume": "SOXX_Volume"}
        )
        soxx_df.index = pd.to_datetime(soxx_df.index).normalize()
    else:
        soxx_df = pd.DataFrame(columns=["SOXX_Open", "SOXX_High", "SOXX_Low", "SOXX", "SOXX_Volume"])

    # Tier 3: Ultra-light real-time prices for BOTH QQQ & SOXX (Regular + Pre-Market + After-Hours)
    rt_quotes = qe.fetch_realtime_qqq_soxx(("QQQ", "SOXX"), timeout=3.5)
    mkt_sess = qe.get_us_market_session()
    us_now = mkt_sess["us_now"]
    last_closed_date = qqq_df.index[-1] if not qqq_df.empty else None
    is_after_hours = False
    next_trading_day = None
    if last_closed_date is not None:
        if us_now.date() > last_closed_date.date():
            is_after_hours = True
        elif us_now.date() == last_closed_date.date() and us_now.time() >= datetime.time(16, 0):
            is_after_hours = True
        if is_after_hours:
            next_trading_day = last_closed_date + datetime.timedelta(days=1)
            while next_trading_day.weekday() >= 5:
                next_trading_day += datetime.timedelta(days=1)

    def _apply_rt_price(asset_df, sym_name, rt_info):
        if asset_df.empty or not rt_info or last_closed_date is None:
            return asset_df
        rt_p = rt_info.get("price")
        if rt_p is None or float(rt_p) <= 0:
            return asset_df
        rt_p = float(rt_p)
        hi_col, lo_col = f"{sym_name}_High", f"{sym_name}_Low"
        if is_after_hours and next_trading_day is not None:
            if next_trading_day not in asset_df.index:
                prev_row = asset_df.iloc[-1].copy()
                prev_row[sym_name] = rt_p
                if hi_col in prev_row.index:
                    prev_row[hi_col] = max(float(prev_row[hi_col]), rt_p)
                if lo_col in prev_row.index:
                    prev_row[lo_col] = min(float(prev_row[lo_col]), rt_p)
                asset_df.loc[next_trading_day] = prev_row
            else:
                asset_df.loc[next_trading_day, sym_name] = rt_p
                if hi_col in asset_df.columns:
                    asset_df.loc[next_trading_day, hi_col] = max(float(asset_df.loc[next_trading_day, hi_col]), rt_p)
                if lo_col in asset_df.columns:
                    asset_df.loc[next_trading_day, lo_col] = min(float(asset_df.loc[next_trading_day, lo_col]), rt_p)
        elif last_closed_date in asset_df.index:
            asset_df.loc[last_closed_date, sym_name] = rt_p
            if hi_col in asset_df.columns:
                asset_df.loc[last_closed_date, hi_col] = max(float(asset_df.loc[last_closed_date, hi_col]), rt_p)
            if lo_col in asset_df.columns:
                asset_df.loc[last_closed_date, lo_col] = min(float(asset_df.loc[last_closed_date, lo_col]), rt_p)
        return asset_df.sort_index()

    qqq_df = _apply_rt_price(qqq_df, "QQQ", rt_quotes.get("QQQ"))
    soxx_df = _apply_rt_price(soxx_df, "SOXX", rt_quotes.get("SOXX"))

    col_series = {}
    rename_map = {
        "^VIX": "VIX", "^VIX9D": "VIX9D", "^VIX3M": "VIX3M", "^VIX6M": "VIX6M",
        "^VVIX": "VVIX", "^SKEW": "SKEW", "^VXN": "VXN", "^VIXEQ": "VIXEQ",
        "^TNX": "TNX", "^IRX": "IRX", "^FVX": "FVX", "^TYX": "US30Y", "2YY=F": "US2Y",
        "DX-Y.NYB": "DXY",
    }
    for sym in yf_symbols:
        if sym in ("QQQ", "SOXX"):
            continue
        d_sym = fetched.get(sym, pd.DataFrame())
        if not d_sym.empty and "Close" in d_sym.columns:
            col_series[rename_map.get(sym, sym)] = d_sym["Close"]

    if "VIXEQ" in col_series and "VXN" in col_series:
        col_series["VIXEQ"] = col_series["VIXEQ"].combine_first(col_series["VXN"])
    elif "VXN" in col_series:
        col_series["VIXEQ"] = col_series["VXN"]

    if not fred_dgs2.empty:
        col_series["US2Y"] = col_series["US2Y"].combine_first(fred_dgs2) if "US2Y" in col_series else fred_dgs2
    if not fred_dfii10.empty:
        col_series["FRED_DFII10"] = fred_dfii10
    if not fred_t10y2y.empty:
        col_series["FRED_T10Y2Y"] = fred_t10y2y

    if not fg_series.empty:
        col_series["FearGreedIndex"] = fg_series[~fg_series.index.duplicated(keep='last')].sort_index()
    else:
        col_series["FearGreedIndex"] = pd.Series([50.0], index=[pd.to_datetime(datetime.date.today())], name='FearGreedIndex')

    if isinstance(dix_df, pd.DataFrame) and not dix_df.empty and "gex" in dix_df.columns and "dix" in dix_df.columns:
        col_series["GEX"] = dix_df["gex"]
        col_series["GEX_Bil"] = dix_df["gex"] / 1e9
        col_series["DIX"] = dix_df["dix"]

    extra_df = pd.DataFrame(col_series)
    df_all = qqq_df.join(soxx_df, how="outer").join(extra_df, how="outer").sort_index().ffill().bfill()
    df_all = df_all.reindex(qqq_df.index).ffill().bfill()

    # Defensive portfolio index preserved for 모니터링 tab
    if 'XLP' in df_all.columns and 'XLE' in df_all.columns and 'XLV' in df_all.columns:
        port_ret = (df_all['XLP'].pct_change() * 0.50 + df_all['XLE'].pct_change() * 0.25 + df_all['XLV'].pct_change() * 0.25)
        df_all['PORT_DEF_50_25_25'] = (1 + port_ret.fillna(0)).cumprod() * 100.0
        sl_port = np.log(df_all['PORT_DEF_50_25_25'].clip(lower=1e-6)).diff().fillna(0.0).values * 100.0
        port_configs = [(10, -2.2), (20, -3.0), (30, -3.8), (40, -4.5), (50, -5.2), (60, -5.8), (70, -6.2)]
        df_all['port_slope_cnt'] = np.sum([slope_sum_lagged(sl_port, d) <= th for d, th in port_configs], axis=0)
    else:
        df_all['port_slope_cnt'] = 0

    # Enrich 100% Log-Scale & Real-Data QQQ features BEFORE 2020-01-01 slicing!
    df_s = qe.enrich_asset_log_features(df_all, "QQQ")
    return df_s[~df_s.index.duplicated(keep='first')]


@st.cache_data(ttl=300, show_spinner=False)
def compute_soxx_processed_data(_df_main, cache_sig=""):
    if 'SOXX' not in _df_main.columns:
        return _df_main
    df_s = qe.enrich_asset_log_features(_df_main, "SOXX")
    return df_s[~df_s.index.duplicated(keep='first')]


@st.cache_data(ttl=300, show_spinner=False)
def compute_all_4_suites_cached(_df_raw, _df_soxx_raw, cache_sig=""):
    """Cache all 4 unified 36-indicator suites (144 indicators + 7-stage scores + stats) for instant tab/period switches."""
    df_q = _df_raw.loc[_df_raw.index >= pd.to_datetime('2020-01-01')].copy()
    df_s = _df_soxx_raw.loc[_df_soxx_raw.index >= pd.to_datetime('2020-01-01')].copy()

    sb_q = qe.build_unified_36_suite(df_q, "QQQ", "bottom")
    st_q = qe.build_unified_36_suite(df_q, "QQQ", "top")
    sb_s = qe.build_unified_36_suite(df_s, "SOXX", "bottom")
    st_s = qe.build_unified_36_suite(df_s, "SOXX", "top")

    for _d_cur, _sb, _st in [(df_q, sb_q, st_q), (df_s, sb_s, st_s)]:
        _cb, _ct = _sb[3], _st[3]
        _d_cur['slope_detect_count'] = _cb['2_slope']['score_arr']
        _d_cur['slope_detect_count_new'] = _cb['2_slope']['score_arr']
        _d_cur['angle_detect_count'] = _cb['3_angle']['score_arr']
        _d_cur['slope_detect_count_test'] = _cb['3_angle']['score_arr']
        _d_cur['top_slope_detect_count'] = _ct['2_slope']['score_arr']
        _d_cur['top_angle_detect_count'] = _ct['3_angle']['score_arr']
        _d_cur['c_or_final'] = (_cb['5_unified']['score_arr'] >= 5)
        _d_cur['GammaPutCall_Bottom_Score'] = _cb['6_gamma_single']['score_arr']
        _d_cur['GammaPutCall_Bottom_Signal'] = (_cb['6_gamma_single']['score_arr'] >= 1)
        _d_cur['GammaPutCall_Top_Score'] = _ct['6_gamma_single']['score_arr']
        _d_cur['GammaPutCall_Top_Signal'] = (_ct['6_gamma_single']['score_arr'] >= 1)
        _d_cur['Hybrid_Bottom_Score'] = _cb['7_gamma_hybrid']['score_arr']
        _d_cur['Hybrid_Bottom_Signal'] = (_cb['7_gamma_hybrid']['score_arr'] >= 1)
        _d_cur['Hybrid_Top_Score'] = _ct['7_gamma_hybrid']['score_arr']
        _d_cur['Hybrid_Top_Signal'] = (_ct['7_gamma_hybrid']['score_arr'] >= 1)

    return df_q, df_s, sb_q, st_q, sb_s, st_s


# 한국 데이터 빌드 (FGI 50 고정 해결을 위해 NaN + Time Interpolation 처리)
# [KR_DISABLED] @st.cache_data(ttl=60)
# [KR_DISABLED] def fetch_korean_market_data_v2(df_us=None):
# [KR_DISABLED]     # 1. KOSPI 지수 다운로드 및 네이버 지수 보완
# [KR_DISABLED]     kospi = yf.download('^KS11', start="2018-01-01", progress=False)
# [KR_DISABLED]     if isinstance(kospi.columns, pd.MultiIndex): kospi.columns = kospi.columns.get_level_values(0)
# [KR_DISABLED]     kospi_df = kospi[['Close']].rename(columns={'Close': 'KOSPI'}) if not kospi.empty and 'Close' in kospi.columns else pd.DataFrame(columns=['KOSPI'])
# [KR_DISABLED]     if getattr(kospi_df.index, 'tz', None) is not None:
# [KR_DISABLED]         kospi_df.index = kospi_df.index.tz_localize(None)
# [KR_DISABLED]     kospi_df.index = pd.to_datetime(kospi_df.index).normalize()
# [KR_DISABLED]     
# [KR_DISABLED]     s_nav_kp = fetch_naver_index_prices('KOSPI')
# [KR_DISABLED]     realtime_kp = s_nav_kp.iloc[-1] if not s_nav_kp.empty else None
# [KR_DISABLED]     
# [KR_DISABLED]     last_closed_date_kr = kospi_df.index[-1] if not kospi_df.empty else None
# [KR_DISABLED]     is_after_hours_kr = False
# [KR_DISABLED]     next_trading_day_kr = None
# [KR_DISABLED]     
# [KR_DISABLED]     if last_closed_date_kr is not None:
# [KR_DISABLED]         import pytz
# [KR_DISABLED]         kr_tz = pytz.timezone('Asia/Seoul')
# [KR_DISABLED]         kr_now = datetime.datetime.now(kr_tz)
# [KR_DISABLED]         
# [KR_DISABLED]         # 한국 시간 기준으로 정규장(15:30) 마감 이후 또는 주말인 경우 after-hours로 판단
# [KR_DISABLED]         if kr_now.date() > last_closed_date_kr.date():
# [KR_DISABLED]             is_after_hours_kr = True
# [KR_DISABLED]         elif kr_now.date() == last_closed_date_kr.date() and kr_now.time() >= datetime.time(15, 30):
# [KR_DISABLED]             is_after_hours_kr = True
# [KR_DISABLED]             
# [KR_DISABLED]         if is_after_hours_kr:
# [KR_DISABLED]             next_trading_day_kr = last_closed_date_kr + datetime.timedelta(days=1)
# [KR_DISABLED]             while next_trading_day_kr.weekday() >= 5:
# [KR_DISABLED]                 next_trading_day_kr += datetime.timedelta(days=1)
# [KR_DISABLED]                 
# [KR_DISABLED]     if realtime_kp is not None and last_closed_date_kr is not None:
# [KR_DISABLED]         if is_after_hours_kr:
# [KR_DISABLED]             # 장마감 후에는 오늘 종가를 동결하고 다음 영업일 행에 실시간 가격 기록
# [KR_DISABLED]             if next_trading_day_kr not in kospi_df.index:
# [KR_DISABLED]                 kospi_df.loc[next_trading_day_kr] = [realtime_kp]
# [KR_DISABLED]             else:
# [KR_DISABLED]                 kospi_df.loc[next_trading_day_kr, 'KOSPI'] = realtime_kp
# [KR_DISABLED]         else:
# [KR_DISABLED]             # 정규장 중에는 오늘 날짜에 실시간 가격 반영
# [KR_DISABLED]             kospi_df.loc[last_closed_date_kr, 'KOSPI'] = realtime_kp
# [KR_DISABLED]             
# [KR_DISABLED]     kospi_df = kospi_df.sort_index()
# [KR_DISABLED] 
# [KR_DISABLED]     # 원달러 환율 다운로드
# [KR_DISABLED]     usdkrw = yf.download('KRW=X', start="2018-01-01", progress=False)
# [KR_DISABLED]     if isinstance(usdkrw.columns, pd.MultiIndex): usdkrw.columns = usdkrw.columns.get_level_values(0)
# [KR_DISABLED]     usdkrw_df = usdkrw[['Close']].rename(columns={'Close': 'KRW=X'}) if not usdkrw.empty and 'Close' in usdkrw.columns else pd.DataFrame(columns=['KRW=X'])
# [KR_DISABLED]     if getattr(usdkrw_df.index, 'tz', None) is not None:
# [KR_DISABLED]         usdkrw_df.index = usdkrw_df.index.tz_localize(None)
# [KR_DISABLED]     usdkrw_df.index = pd.to_datetime(usdkrw_df.index).normalize()
# [KR_DISABLED]     kospi_df = kospi_df.join(usdkrw_df, how='left')
# [KR_DISABLED] 
# [KR_DISABLED]     
# [KR_DISABLED]     # 2. 한국 공포탐욕지수 & 실시간 VKOSPI 가져오기
# [KR_DISABLED]     headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'}
# [KR_DISABLED]     realtime_score = 50
# [KR_DISABLED]     realtime_vkospi = 20.0
# [KR_DISABLED]     history_records = {}
# [KR_DISABLED]     
# [KR_DISABLED]     # 2-1. Vercel API에서 기본값 조회
# [KR_DISABLED]     try:
# [KR_DISABLED]         res = requests.get('https://feargree-api.vercel.app/api', headers=headers, timeout=8)
# [KR_DISABLED]         if res.status_code == 200:
# [KR_DISABLED]             api_data = res.json()
# [KR_DISABLED]             realtime_score = int(api_data['kr']['score'])
# [KR_DISABLED]             realtime_vkospi = float(api_data['kr']['vkospi'])
# [KR_DISABLED]             # API에서 전달되는 소수의 히스토리 파싱
# [KR_DISABLED]             for h in api_data.get('history', []):
# [KR_DISABLED]                 try:
# [KR_DISABLED]                     h_date = pd.to_datetime(h['date']).normalize()
# [KR_DISABLED]                     history_records[h_date] = float(h['kr'])
# [KR_DISABLED]                 except:
# [KR_DISABLED]                     pass
# [KR_DISABLED]     except Exception:
# [KR_DISABLED]         pass
# [KR_DISABLED]         
# [KR_DISABLED]     # 2-2. feargreed.co.kr 메인 HTML에서 COMMENTS 시황코멘트 파싱하여 상세 한국 FGI 데이터 복원
# [KR_DISABLED]     try:
# [KR_DISABLED]         res_web = requests.get('http://feargreed.co.kr', headers=headers, timeout=8)
# [KR_DISABLED]         if res_web.status_code == 200:
# [KR_DISABLED]             html = res_web.content.decode('utf-8', errors='ignore')
# [KR_DISABLED]             if 'const COMMENTS = [' in html:
# [KR_DISABLED]                 part = html.split('const COMMENTS = [')[1].split('];')[0]
# [KR_DISABLED]                 # date:를 기준으로 각 항목 블록 분할
# [KR_DISABLED]                 blocks = part.split('date:')
# [KR_DISABLED]                 for b in blocks[1:]:
# [KR_DISABLED]                     try:
# [KR_DISABLED]                         # 날짜 추출: 싱글쿼트 안의 날짜 문자열 (예: '2026년 7월 5일 (토) ...')
# [KR_DISABLED]                         date_match = re.search(r"'([^']+)'", b)
# [KR_DISABLED]                         if not date_match:
# [KR_DISABLED]                             continue
# [KR_DISABLED]                         date_str = date_match.group(1)
# [KR_DISABLED]                         
# [KR_DISABLED]                         # kr: { score: XX, ... } 에서 score 바로 추출 (정확한 정규식)
# [KR_DISABLED]                         score_match = re.search(r"kr:\s*\{\s*score:\s*(\d+)", b)
# [KR_DISABLED]                         if score_match:
# [KR_DISABLED]                             kr_score = int(score_match.group(1))
# [KR_DISABLED]                             
# [KR_DISABLED]                             # 날짜 문자열에서 숫자 추출 (년, 월, 일)
# [KR_DISABLED]                             digits = re.findall(r"\d+", date_str)
# [KR_DISABLED]                             if len(digits) >= 3:
# [KR_DISABLED]                                 year = int(digits[0])
# [KR_DISABLED]                                 month = int(digits[1])
# [KR_DISABLED]                                 day = int(digits[2])
# [KR_DISABLED]                                 if 2020 <= year <= 2030 and 1 <= month <= 12 and 1 <= day <= 31:
# [KR_DISABLED]                                     dt_norm = pd.to_datetime(f"{year}-{month:02d}-{day:02d}").normalize()
# [KR_DISABLED]                                     history_records[dt_norm] = float(kr_score)
# [KR_DISABLED]                     except:
# [KR_DISABLED]                         pass
# [KR_DISABLED]     except Exception:
# [KR_DISABLED]         pass
# [KR_DISABLED]     
# [KR_DISABLED]     if hasattr(kospi_df.index, 'normalize'): kospi_df.index = kospi_df.index.normalize()
# [KR_DISABLED]     if is_after_hours_kr and next_trading_day_kr is not None:
# [KR_DISABLED]         history_records[next_trading_day_kr] = float(realtime_score)
# [KR_DISABLED]     elif last_closed_date_kr is not None:
# [KR_DISABLED]         history_records[last_closed_date_kr] = float(realtime_score)
# [KR_DISABLED]     
# [KR_DISABLED]     # KOSPI 지수 데이터 외에 공포탐욕지수 히스토리 날짜들을 포함하도록 통합 인덱스 생성
# [KR_DISABLED]     union_index = kospi_df.index.union(pd.DatetimeIndex(list(history_records.keys()))).sort_values()
# [KR_DISABLED]     
# [KR_DISABLED]     # 과거 시계열용 VKOSPI 프록시: KOSPI 지수의 30일 역사적 Volatility 산출
# [KR_DISABLED]     kospi_close = kospi_df['KOSPI']
# [KR_DISABLED]     returns = kospi_close.pct_change()
# [KR_DISABLED]     rolling_vol = returns.rolling(30).std() * np.sqrt(252) * 100
# [KR_DISABLED]     rolling_vol = rolling_vol.ffill().bfill()
# [KR_DISABLED]     
# [KR_DISABLED]     # 5. 통합 인덱스 기준으로 공포탐욕지수 시계열 빌드
# [KR_DISABLED]     # NaN으로 초기화 후 실제 데이터만 삽입 (보간법 제거 - 실제 데이터만 표시)
# [KR_DISABLED]     fg_series = pd.Series(np.nan, index=union_index, dtype=float)
# [KR_DISABLED]     for dt_norm, val in history_records.items():
# [KR_DISABLED]         if dt_norm in fg_series.index:
# [KR_DISABLED]             fg_series[dt_norm] = val
# [KR_DISABLED]     
# [KR_DISABLED]     # 실제 데이터가 있는 날짜 이전은 50.0으로 채우고, 이후는 forward fill (보간 없음)
# [KR_DISABLED]     # 첫 데이터 날짜 이전은 기본값 50으로 채움
# [KR_DISABLED]     first_valid = fg_series.first_valid_index()
# [KR_DISABLED]     if first_valid is not None:
# [KR_DISABLED]         fg_series.loc[:first_valid] = fg_series.loc[:first_valid].fillna(50.0)
# [KR_DISABLED]     # 실제 데이터 사이의 빈 날짜는 forward fill (직전 값 유지)
# [KR_DISABLED]     fg_series = fg_series.ffill().fillna(50.0)
# [KR_DISABLED]     
# [KR_DISABLED]     # 통합 DataFrame 빌드
# [KR_DISABLED]     df_kr = pd.DataFrame(index=union_index)
# [KR_DISABLED]     df_kr['KOSPI'] = kospi_close.reindex(union_index).ffill().bfill()
# [KR_DISABLED]     df_kr['FearGreedIndex'] = fg_series
# [KR_DISABLED]     df_kr['VKOSPI'] = rolling_vol.reindex(union_index).ffill().bfill()
# [KR_DISABLED]     df_kr['KRW=X'] = kospi_df['KRW=X'].reindex(union_index).ffill().bfill()
# [KR_DISABLED]     
# [KR_DISABLED]     # KOSPI 영업일 기준으로 필터링하여 주말/공휴일 제거
# [KR_DISABLED]     df_kr = df_kr.reindex(kospi_df.index).ffill().bfill()
# [KR_DISABLED]     
# [KR_DISABLED]     # 실시간 VKOSPI 값 반영
# [KR_DISABLED]     if is_after_hours_kr and next_trading_day_kr is not None:
# [KR_DISABLED]         if next_trading_day_kr in df_kr.index:
# [KR_DISABLED]             df_kr.loc[next_trading_day_kr, 'VKOSPI'] = realtime_vkospi
# [KR_DISABLED]     elif last_closed_date_kr is not None:
# [KR_DISABLED]         if last_closed_date_kr in df_kr.index:
# [KR_DISABLED]             df_kr.loc[last_closed_date_kr, 'VKOSPI'] = realtime_vkospi
# [KR_DISABLED]     
# [KR_DISABLED]     df_kr['(FGI-VIX)/5'] = (df_kr['FearGreedIndex'] - df_kr['VKOSPI']) / 5
# [KR_DISABLED]     df_kr = df_kr.ffill().bfill()
# [KR_DISABLED]     
# [KR_DISABLED]     # 슬로프합 지표 산출
# [KR_DISABLED]     df_kr_s = df_kr.copy().reset_index()
# [KR_DISABLED]     df_kr_s.rename(columns={df_kr_s.columns[0]: 'Date'}, inplace=True)
# [KR_DISABLED]     df_kr_s['Date'] = pd.to_datetime(df_kr_s['Date'])
# [KR_DISABLED]     df_kr_s = df_kr_s.sort_values('Date').reset_index(drop=True)
# [KR_DISABLED]     df_kr_s['슬로프'] = df_kr_s['KOSPI'].diff()
# [KR_DISABLED]     sl_kr = df_kr_s['슬로프'].values
# [KR_DISABLED]     
# [KR_DISABLED]     df_kr_s['슬로프5일합'] = slope_sum_lagged(sl_kr, 5)
# [KR_DISABLED]     df_kr_s['슬로프10일합'] = slope_sum_lagged(sl_kr, 10)
# [KR_DISABLED]     df_kr_s['슬로프20일합'] = slope_sum_lagged(sl_kr, 20)
# [KR_DISABLED]     df_kr_s['슬로프30일합'] = slope_sum_lagged(sl_kr, 30)
# [KR_DISABLED]     df_kr_s['슬로프40일합'] = slope_sum_lagged(sl_kr, 40)
# [KR_DISABLED]     df_kr_s['슬로프50일합'] = slope_sum_lagged(sl_kr, 50)
# [KR_DISABLED]     df_kr_s['슬로프60일합'] = slope_sum_lagged(sl_kr, 60)
# [KR_DISABLED]     df_kr_s['슬로프70일합'] = slope_sum_lagged(sl_kr, 70)
# [KR_DISABLED]     
# [KR_DISABLED]     # KOSPI 기준 상하한 임계값 설정 (새로운 조건: 하한 -10~-40 및 하위호환 5, 10, 20, 40)
# [KR_DISABLED]     df_kr_s['5일상한'] = 30;  df_kr_s['5일하한'] = -30
# [KR_DISABLED]     df_kr_s['10일상한'] = 15; df_kr_s['10일하한'] = -15
# [KR_DISABLED]     df_kr_s['20일상한'] = 20; df_kr_s['20일하한'] = -20
# [KR_DISABLED]     df_kr_s['30일상한'] = 25; df_kr_s['30일하한'] = -25
# [KR_DISABLED]     df_kr_s['40일상한'] = 30; df_kr_s['40일하한'] = -30
# [KR_DISABLED]     df_kr_s['50일상한'] = 35; df_kr_s['50일하한'] = -35
# [KR_DISABLED]     df_kr_s['60일상한'] = 40; df_kr_s['60일하한'] = -40
# [KR_DISABLED]     df_kr_s['70일상한'] = 45; df_kr_s['70일하한'] = -45
# [KR_DISABLED]     
# [KR_DISABLED]     max_val_kr = float(df_kr_s['KOSPI'].max()) * 1.5
# [KR_DISABLED]     for days in [5, 10, 20, 40]:
# [KR_DISABLED]         sc = f'슬로프{days}일합'
# [KR_DISABLED]         dc = f'{days}일하한'
# [KR_DISABLED]         diff = df_kr_s[dc] - df_kr_s[sc]
# [KR_DISABLED]         df_kr_s[f'{days}일_초록'] = np.where((diff >= 0) & (diff < 15), max_val_kr, 0)
# [KR_DISABLED]         df_kr_s[f'{days}일_주황'] = np.where((diff >= 15) & (diff < 30), max_val_kr, 0)
# [KR_DISABLED]         df_kr_s[f'{days}일_빨강'] = np.where((diff >= 30) & (diff < 45), max_val_kr, 0)
# [KR_DISABLED]         df_kr_s[f'{days}일_검정'] = np.where(diff >= 45, max_val_kr, 0)
# [KR_DISABLED]         
# [KR_DISABLED]     # 엑셀식 테스트 슬로프 계산 추가 (KOSPI)
# [KR_DISABLED]     kospi_vals = df_kr_s['KOSPI'].values
# [KR_DISABLED]     date_ordinals_kr = df_kr_s['Date'].map(lambda d: d.toordinal()).values
# [KR_DISABLED]     cal_sl_kr = np.zeros(len(df_kr_s))
# [KR_DISABLED]     for i in range(1, len(df_kr_s)):
# [KR_DISABLED]         cal_sl_kr[i] = excel_slope(kospi_vals[i-1:i+1], date_ordinals_kr[i-1:i+1])
# [KR_DISABLED]     df_kr_s['테스트_일일슬로프'] = cal_sl_kr
# [KR_DISABLED]     
# [KR_DISABLED]     for days in [5, 10, 20, 30, 40, 50, 60, 70]:
# [KR_DISABLED]         df_kr_s[f'테스트_슬로프{days}일합'] = slope_sum_lagged(cal_sl_kr, days + 1)
# [KR_DISABLED]         
# [KR_DISABLED]     for days in [5, 10, 20, 40]:
# [KR_DISABLED]         sc = f'테스트_슬로프{days}일합'
# [KR_DISABLED]         dc = f'{days}일하한'
# [KR_DISABLED]         diff = df_kr_s[dc] - df_kr_s[sc]
# [KR_DISABLED]         df_kr_s[f'{days}일_테스트_초록'] = np.where((diff >= 0) & (diff < 15), max_val_kr, 0)
# [KR_DISABLED]         df_kr_s[f'{days}일_테스트_주황'] = np.where((diff >= 15) & (diff < 30), max_val_kr, 0)
# [KR_DISABLED]         df_kr_s[f'{days}일_테스트_빨강'] = np.where((diff >= 30) & (diff < 45), max_val_kr, 0)
# [KR_DISABLED]         df_kr_s[f'{days}일_테스트_검정'] = np.where(diff >= 45, max_val_kr, 0)
# [KR_DISABLED]         
# [KR_DISABLED]     # (FGI-VKOSPI)/5 의 슬로프합 추가
# [KR_DISABLED]     fv5_sl_kr = df_kr_s['(FGI-VIX)/5'].diff().values
# [KR_DISABLED]     for days in [10, 20, 30, 40, 50, 60, 70]:
# [KR_DISABLED]         df_kr_s[f'FV5_슬로프{days}일합'] = slope_sum_lagged(fv5_sl_kr, days)
# [KR_DISABLED]         
# [KR_DISABLED]     df_kr_s.set_index('Date', inplace=True)
# [KR_DISABLED]     df_kr_s = df_kr_s[~df_kr_s.index.duplicated(keep='first')]
# [KR_DISABLED] 
# [KR_DISABLED]     # ── KOSPI 기술적 보조지표 연산 추가 ──
# [KR_DISABLED]     # 1) KOSPI RSI (14일)
# [KR_DISABLED]     delta_k = df_kr_s['KOSPI'].diff()
# [KR_DISABLED]     gain_k = (delta_k.where(delta_k > 0, 0)).rolling(window=14).mean()
# [KR_DISABLED]     loss_k = (-delta_k.where(delta_k < 0, 0)).rolling(window=14).mean()
# [KR_DISABLED]     rs_k = gain_k / (loss_k + 1e-10)
# [KR_DISABLED]     df_kr_s['KOSPI_RSI'] = 100 - (100 / (1 + rs_k))
# [KR_DISABLED]     
# [KR_DISABLED]     # KOSPI RSI (7일)
# [KR_DISABLED]     gain7_k = (delta_k.where(delta_k > 0, 0)).rolling(window=7).mean()
# [KR_DISABLED]     loss7_k = (-delta_k.where(delta_k < 0, 0)).rolling(window=7).mean()
# [KR_DISABLED]     rs7_k = gain7_k / (loss7_k + 1e-10)
# [KR_DISABLED]     df_kr_s['KOSPI_RSI7'] = 100 - (100 / (1 + rs7_k))
# [KR_DISABLED]     
# [KR_DISABLED]     # 2) KOSPI 볼린저 밴드 %B (20일)
# [KR_DISABLED]     ma20_k = df_kr_s['KOSPI'].rolling(20).mean()
# [KR_DISABLED]     std20_k = df_kr_s['KOSPI'].rolling(20).std()
# [KR_DISABLED]     df_kr_s['KOSPI_%B'] = (df_kr_s['KOSPI'] - (ma20_k - 2 * std20_k)) / (4 * std20_k + 1e-10)
# [KR_DISABLED]     
# [KR_DISABLED]     # 3) VKOSPI Z-score (200일 기준)
# [KR_DISABLED]     vkospi_ma200 = df_kr_s['VKOSPI'].rolling(200).mean()
# [KR_DISABLED]     vkospi_std200 = df_kr_s['VKOSPI'].rolling(200).std()
# [KR_DISABLED]     df_kr_s['VKOSPI_Z'] = (df_kr_s['VKOSPI'] - vkospi_ma200) / (vkospi_std200 + 1e-10)
# [KR_DISABLED]     
# [KR_DISABLED]     # VKOSPI 퍼센타일 (252일 롤링)
# [KR_DISABLED]     df_kr_s['VKOSPI_Pct'] = df_kr_s['VKOSPI'].rolling(252, min_periods=60).rank(pct=True)
# [KR_DISABLED]     
# [KR_DISABLED]     # KOSPI 낙폭 및 드로우다운 퍼센타일
# [KR_DISABLED]     df_kr_s['KOSPI_Peak'] = df_kr_s['KOSPI'].rolling(252, min_periods=1).max()
# [KR_DISABLED]     df_kr_s['KOSPI_DD'] = (df_kr_s['KOSPI_Peak'] - df_kr_s['KOSPI']) / df_kr_s['KOSPI_Peak']
# [KR_DISABLED]     df_kr_s['K_DD_Pct'] = df_kr_s['KOSPI_DD'].rolling(252, min_periods=60).rank(pct=True)
# [KR_DISABLED] 
# [KR_DISABLED]     # 4) 미국(글로벌) 리스크 피처 조인
# [KR_DISABLED]     if df_us is not None:
# [KR_DISABLED]         global_cols = ['SKEW', 'VVIX', 'VVIX_Z', 'VVIX_Pct', 'HYG_RSI', 'TNX_ROC', 'FGI_Pct', 'VIX_Z']
# [KR_DISABLED]         df_us_filtered = df_us[[c for c in global_cols if c in df_us.columns]].copy()
# [KR_DISABLED]         if 'FearGreedIndex' in df_us.columns:
# [KR_DISABLED]             df_us_filtered['US_FGI'] = df_us['FearGreedIndex']
# [KR_DISABLED]         df_kr_s = df_kr_s.join(df_us_filtered, how='left')
# [KR_DISABLED]         df_kr_s = df_kr_s.ffill().bfill()
# [KR_DISABLED]         
# [KR_DISABLED] 
# [KR_DISABLED]     # [KOSPI 7-Level Monitoring Indicators]
# [KR_DISABLED]     df_kr_s['KOSPI_RSI'] = 100 - (100 / (1 + (df_kr_s['KOSPI'].diff().where(df_kr_s['KOSPI'].diff() > 0, 0).rolling(14).mean() / (-df_kr_s['KOSPI'].diff().where(df_kr_s['KOSPI'].diff() < 0, 0)).rolling(14).mean())))
# [KR_DISABLED]     df_kr_s['USDKRW_RSI'] = 100 - (100 / (1 + (df_kr_s['KRW=X'].diff().where(df_kr_s['KRW=X'].diff() > 0, 0).rolling(14).mean() / (-df_kr_s['KRW=X'].diff().where(df_kr_s['KRW=X'].diff() < 0, 0)).rolling(14).mean())))
# [KR_DISABLED]     
# [KR_DISABLED]     # Bollinger Bands
# [KR_DISABLED]     kospi_20_sma = df_kr_s['KOSPI'].rolling(20).mean()
# [KR_DISABLED]     kospi_20_std = df_kr_s['KOSPI'].rolling(20).std()
# [KR_DISABLED]     df_kr_s['KOSPI_LB'] = kospi_20_sma - (2 * kospi_20_std)
# [KR_DISABLED]     df_kr_s['KOSPI_UB'] = kospi_20_sma + (2 * kospi_20_std)
# [KR_DISABLED]     df_kr_s['KOSPI_20_STD'] = kospi_20_std
# [KR_DISABLED]     
# [KR_DISABLED]     # Disparity
# [KR_DISABLED]     df_kr_s['KOSPI_DISP_20'] = (df_kr_s['KOSPI'] / kospi_20_sma) * 100
# [KR_DISABLED]     df_kr_s['KOSPI_DISP_60'] = (df_kr_s['KOSPI'] / df_kr_s['KOSPI'].rolling(60).mean()) * 100
# [KR_DISABLED]     df_kr_s['KOSPI_DISP_120'] = (df_kr_s['KOSPI'] / df_kr_s['KOSPI'].rolling(120).mean()) * 100
# [KR_DISABLED] 
# [KR_DISABLED]     # 7 Distinct Indicators Calculation
# [KR_DISABLED]     # 1. MACD
# [KR_DISABLED]     ema12 = df_kr_s['KOSPI'].ewm(span=12, adjust=False).mean()
# [KR_DISABLED]     ema26 = df_kr_s['KOSPI'].ewm(span=26, adjust=False).mean()
# [KR_DISABLED]     df_kr_s['KOSPI_MACD'] = ema12 - ema26
# [KR_DISABLED]     df_kr_s['KOSPI_MACD_SIG'] = df_kr_s['KOSPI_MACD'].ewm(span=9, adjust=False).mean()
# [KR_DISABLED]     
# [KR_DISABLED]     # 2. ROC (Rate of Change - 20 days)
# [KR_DISABLED]     df_kr_s['KOSPI_ROC_20'] = df_kr_s['KOSPI'].pct_change(20) * 100
# [KR_DISABLED]     
# [KR_DISABLED]     # 3. Historical Volatility (20 days annualized)
# [KR_DISABLED]     df_kr_s['KOSPI_RET'] = df_kr_s['KOSPI'].pct_change()
# [KR_DISABLED]     df_kr_s['KOSPI_VOL_20'] = df_kr_s['KOSPI_RET'].rolling(20).std() * np.sqrt(252) * 100
# [KR_DISABLED] 
# [KR_DISABLED]     # Bottom Score (7 Distinct Metrics)
# [KR_DISABLED]     c1_b = df_kr_s['KOSPI_RSI'] < 18
# [KR_DISABLED]     c2_b = df_kr_s['KOSPI'] < (df_kr_s['KOSPI_LB'] - (0.5 * df_kr_s['KOSPI_20_STD']))
# [KR_DISABLED]     c3_b = df_kr_s['KOSPI_DISP_60'] < 88
# [KR_DISABLED]     c4_b = (df_kr_s['KOSPI_MACD'] < df_kr_s['KOSPI_MACD_SIG']) & (df_kr_s['KOSPI_MACD'] < -20)
# [KR_DISABLED]     c5_b = df_kr_s['KOSPI_ROC_20'] < -15
# [KR_DISABLED]     c6_b = df_kr_s['KOSPI_VOL_20'] > 40
# [KR_DISABLED]     c7_b = df_kr_s['USDKRW_RSI'] > 80
# [KR_DISABLED]     df_kr_s['KR_Bottom_Score'] = c1_b.astype(int) + c2_b.astype(int) + c3_b.astype(int) + c4_b.astype(int) + c5_b.astype(int) + c6_b.astype(int) + c7_b.astype(int)
# [KR_DISABLED] 
# [KR_DISABLED]     # Top Score (7 Distinct Metrics)
# [KR_DISABLED]     c1_t = df_kr_s['KOSPI_RSI'] > 88
# [KR_DISABLED]     c2_t = df_kr_s['KOSPI'] > (df_kr_s['KOSPI_UB'] + (0.5 * df_kr_s['KOSPI_20_STD']))
# [KR_DISABLED]     c3_t = df_kr_s['KOSPI_DISP_60'] > 118
# [KR_DISABLED]     c4_t = (df_kr_s['KOSPI_MACD'] > df_kr_s['KOSPI_MACD_SIG']) & (df_kr_s['KOSPI_MACD'] > 40)
# [KR_DISABLED]     c5_t = df_kr_s['KOSPI_ROC_20'] > 20
# [KR_DISABLED]     c6_t = df_kr_s['KOSPI_VOL_20'] < 8
# [KR_DISABLED]     c7_t = df_kr_s['USDKRW_RSI'] < 20
# [KR_DISABLED]     df_kr_s['KR_Top_Score'] = c1_t.astype(int) + c2_t.astype(int) + c3_t.astype(int) + c4_t.astype(int) + c5_t.astype(int) + c6_t.astype(int) + c7_t.astype(int)
# [KR_DISABLED] 
# [KR_DISABLED]     # ── [한국 3대 통합 괴물지표] 2018년부터 누적 피처 100% 완전 연산 ──
# [KR_DISABLED]     try:
# [KR_DISABLED]         if 'Volume' not in df_kr_s.columns and 'KOSPI' in kospi_df.columns:
# [KR_DISABLED]             df_kr_s['Volume'] = kospi['Volume'].reindex(df_kr_s.index).ffill().values if 'Volume' in kospi.columns else 0.0
# [KR_DISABLED]         
# [KR_DISABLED]         _ema12_k = df_kr_s['KOSPI'].ewm(span=12, adjust=False).mean()
# [KR_DISABLED]         _ema26_k = df_kr_s['KOSPI'].ewm(span=26, adjust=False).mean()
# [KR_DISABLED]         _macd_k = _ema12_k - _ema26_k
# [KR_DISABLED]         _macd_sig_k = _macd_k.ewm(span=9, adjust=False).mean()
# [KR_DISABLED]         df_kr_s['MACD_Hist'] = _macd_k - _macd_sig_k
# [KR_DISABLED]         
# [KR_DISABLED]         df_kr_s['SKEW_Z'] = (df_kr_s['SKEW'] - df_kr_s['SKEW'].rolling(252, min_periods=20).mean()) / (df_kr_s['SKEW'].rolling(252, min_periods=20).std() + 1e-5) if 'SKEW' in df_kr_s.columns else 0.0
# [KR_DISABLED]         df_kr_s['Vol_Z'] = (df_kr_s['Volume'] - df_kr_s['Volume'].rolling(50, min_periods=10).mean()) / (df_kr_s['Volume'].rolling(50, min_periods=10).std() + 1e-5) if 'Volume' in df_kr_s.columns else 0.0
# [KR_DISABLED]         
# [KR_DISABLED]         _x_arr_k = np.arange(10)
# [KR_DISABLED]         _var_x_k = np.var(_x_arr_k)
# [KR_DISABLED]         def _calc_sl10_k(y):
# [KR_DISABLED]             if len(y) < 10: return 0.0
# [KR_DISABLED]             return np.cov(_x_arr_k, y)[0,1] / _var_x_k
# [KR_DISABLED]         df_kr_s['KOSPI_Slope10'] = df_kr_s['KOSPI'].rolling(10).apply(_calc_sl10_k, raw=True)
# [KR_DISABLED]         df_kr_s['KOSPI_Vel'] = df_kr_s['KOSPI'].pct_change(5)
# [KR_DISABLED]         df_kr_s['KOSPI_Accel'] = df_kr_s['KOSPI_Vel'].diff(3)
# [KR_DISABLED]         df_kr_s['VVIX_Vel'] = df_kr_s['VVIX'].diff(3) if 'VVIX' in df_kr_s.columns else 0.0
# [KR_DISABLED]         df_kr_s['VVIX_Z'] = (df_kr_s['VVIX'] - df_kr_s['VVIX'].rolling(60, min_periods=10).mean()) / (df_kr_s['VVIX'].rolling(60, min_periods=10).std() + 1e-5) if 'VVIX' in df_kr_s.columns else 0.0
# [KR_DISABLED]         
# [KR_DISABLED]         df_kr_s['DD_Sq'] = df_kr_s['KOSPI_DD'] ** 2
# [KR_DISABLED]         df_kr_s['FGI_Proxy'] = 100 - (df_kr_s['VKOSPI'] / (df_kr_s['VKOSPI'].rolling(252, min_periods=20).max() + 1e-5) * 100)
# [KR_DISABLED]         
# [KR_DISABLED]         # 1. 4종 통합(AND)
# [KR_DISABLED]         _v2_macro = (df_kr_s['SKEW_Z'] > 0.8) | (df_kr_s['HYG_RSI'] <= 22) if 'HYG_RSI' in df_kr_s.columns else (df_kr_s['SKEW_Z'] > 0.8)
# [KR_DISABLED]         _v2_micro = (df_kr_s['MACD_Hist'] < -1.5) & (df_kr_s['KOSPI_Slope10'] < -1.5)
# [KR_DISABLED]         _c1_1_k = (_v2_macro & _v2_micro) | ((np.log(df_kr_s['VVIX'] + 1e-5) * df_kr_s['DD_Sq'] * 100 > 2.0) & (df_kr_s['KOSPI_%B'] <= 0.01))
# [KR_DISABLED]         
# [KR_DISABLED]         _v2_liq = (df_kr_s['Vol_Z'] > 1.8) | (df_kr_s['HYG_RSI'] < 15) if 'HYG_RSI' in df_kr_s.columns else (df_kr_s['Vol_Z'] > 1.8)
# [KR_DISABLED]         _v2_psy = (df_kr_s['FearGreedIndex'] <= 15) | ((df_kr_s['FearGreedIndex'] == 50) & (df_kr_s['KOSPI_DD'] >= 0.06)) | (df_kr_s['VKOSPI_Pct'] >= 0.94)
# [KR_DISABLED]         _v2_dd = df_kr_s['KOSPI_DD'] >= 0.07
# [KR_DISABLED]         _c2_1_k = (_v2_liq & _v2_psy & _v2_dd) | ((df_kr_s['VVIX_Vel'].diff(3) > 6.0) & (df_kr_s['KOSPI_RSI7'] <= 24) & (df_kr_s['KOSPI_DD'] >= 0.05))
# [KR_DISABLED]         
# [KR_DISABLED]         _v2_grav = (df_kr_s['KOSPI_Accel'] < -0.018) & (df_kr_s['DD_Sq'] * df_kr_s['VVIX'] > 2.0)
# [KR_DISABLED]         _v2_vol = (df_kr_s['KOSPI_%B'] < 0.01) & (df_kr_s['Vol_Z'] > 1.8)
# [KR_DISABLED]         _c3_1_k = (_v2_grav | _v2_vol) & (df_kr_s['KOSPI_RSI'] <= 35) & (df_kr_s['KOSPI_DD'] >= 0.05)
# [KR_DISABLED]         
# [KR_DISABLED]         _v2_opt = (df_kr_s['VVIX_Z'] > 2.0) | (df_kr_s['VKOSPI_Pct'] > 0.90)
# [KR_DISABLED]         _v2_rate = (df_kr_s['TNX_ROC'] > 0.15) | (df_kr_s['SKEW_Z'] > 1.8) if 'TNX_ROC' in df_kr_s.columns else (df_kr_s['SKEW_Z'] > 1.8)
# [KR_DISABLED]         _v2_tech = (df_kr_s['KOSPI_RSI7'] <= 28) | (df_kr_s['KOSPI_%B'] <= 0.03)
# [KR_DISABLED]         _c4_1_k = (_v2_opt | _v2_rate) & _v2_tech & (df_kr_s['KOSPI_DD'] >= 0.05) & ((df_kr_s['FearGreedIndex'] <= 30) | (df_kr_s['FearGreedIndex'] == 50))
# [KR_DISABLED]         
# [KR_DISABLED]         df_kr_s['c_all_1_kr'] = ((_c1_1_k.astype(int) + _c2_1_k.astype(int) + _c3_1_k.astype(int) + _c4_1_k.astype(int)) >= 4)
# [KR_DISABLED]         
# [KR_DISABLED]         # 2. 물리학적 에너지
# [KR_DISABLED]         _ke2_k = 0.5 * np.maximum(df_kr_s['Vol_Z'], 0.1) * (np.abs(df_kr_s['KOSPI_Vel']) * 100)**2
# [KR_DISABLED]         _pe2_k = df_kr_s['VKOSPI'] * (df_kr_s['KOSPI_DD'] * 100)
# [KR_DISABLED]         df_kr_s['c2_2_kr'] = (_ke2_k * 0.5 > _pe2_k) & (df_kr_s['Vol_Z'] > -0.2) & (df_kr_s['KOSPI_%B'] <= 0.25)
# [KR_DISABLED]         
# [KR_DISABLED]         # 3. 푸리에 변환 모방
# [KR_DISABLED]         _phase2_k = np.sin((df_kr_s['FGI_Proxy'] / 100) * np.pi) 
# [KR_DISABLED]         df_kr_s['c4_2_kr'] = (_phase2_k < 0.05) & (df_kr_s['KOSPI_Vel'] < -0.015) & (df_kr_s['VKOSPI_Z'] > 0.8)
# [KR_DISABLED]         
# [KR_DISABLED]         # 통합 괴물지표 (OR)
# [KR_DISABLED]         df_kr_s['c_or_final_kr'] = df_kr_s['c_all_1_kr'] | df_kr_s['c2_2_kr'] | df_kr_s['c4_2_kr']
# [KR_DISABLED]     except Exception as e:
# [KR_DISABLED]         df_kr_s['c_all_1_kr'] = False
# [KR_DISABLED]         df_kr_s['c2_2_kr'] = False
# [KR_DISABLED]         df_kr_s['c4_2_kr'] = False
# [KR_DISABLED]         df_kr_s['c_or_final_kr'] = False
# [KR_DISABLED] 
# [KR_DISABLED]     # 2018년부터 100% 완전 연산 완료 후, 사이트 내 모든 한국 차트 표시를 위해 2020-01-01부터 인덱스 슬라이스하여 반환
# [KR_DISABLED]     df_kr_s = df_kr_s.loc[df_kr_s.index >= pd.to_datetime('2020-01-01')]
# [KR_DISABLED]     return df_kr_s


@st.cache_data(ttl=300, show_spinner=False)
def fetch_monitoring_kospi_fx():
    kospi = yf.download('^KS11', start="2018-01-01", progress=False)
    if isinstance(kospi.columns, pd.MultiIndex): kospi.columns = kospi.columns.get_level_values(0)
    kospi_df = kospi[['Close']].rename(columns={'Close': 'KOSPI'}) if not kospi.empty and 'Close' in kospi.columns else pd.DataFrame(columns=['KOSPI'])
    if getattr(kospi_df.index, 'tz', None) is not None:
        kospi_df.index = kospi_df.index.tz_localize(None)
    kospi_df.index = pd.to_datetime(kospi_df.index).normalize()

    s_nav_kp = fetch_naver_index_prices('KOSPI')
    realtime_kp = s_nav_kp.iloc[-1] if not s_nav_kp.empty else None
    last_closed_date_kr = kospi_df.index[-1] if not kospi_df.empty else None
    if realtime_kp is not None and last_closed_date_kr is not None:
        import pytz
        kr_tz = pytz.timezone('Asia/Seoul')
        kr_now = datetime.datetime.now(kr_tz)
        is_after_hours_kr = (kr_now.date() > last_closed_date_kr.date()) or (kr_now.date() == last_closed_date_kr.date() and kr_now.time() >= datetime.time(15, 30))
        if is_after_hours_kr:
            next_trading_day_kr = last_closed_date_kr + datetime.timedelta(days=1)
            while next_trading_day_kr.weekday() >= 5:
                next_trading_day_kr += datetime.timedelta(days=1)
            kospi_df.loc[next_trading_day_kr, 'KOSPI'] = realtime_kp
        else:
            kospi_df.loc[last_closed_date_kr, 'KOSPI'] = realtime_kp
    kospi_df = kospi_df.sort_index()

    usdkrw = yf.download('KRW=X', start="2018-01-01", progress=False)
    if isinstance(usdkrw.columns, pd.MultiIndex): usdkrw.columns = usdkrw.columns.get_level_values(0)
    usdkrw_df = usdkrw[['Close']].rename(columns={'Close': 'KRW=X'}) if not usdkrw.empty and 'Close' in usdkrw.columns else pd.DataFrame(columns=['KRW=X'])
    if getattr(usdkrw_df.index, 'tz', None) is not None:
        usdkrw_df.index = usdkrw_df.index.tz_localize(None)
    usdkrw_df.index = pd.to_datetime(usdkrw_df.index).normalize()

    df_kr_lite = kospi_df.join(usdkrw_df, how='left').ffill().bfill()
    df_kr_lite = df_kr_lite[~df_kr_lite.index.duplicated(keep='first')]
    df_kr_lite = df_kr_lite.loc[df_kr_lite.index >= pd.to_datetime('2020-01-01')]
    return df_kr_lite
@st.cache_data(ttl=300, show_spinner=False)
def fetch_monitoring_data_v2(num_pages=25):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'}
    kofia_url = 'https://freesis.kofia.or.kr/meta/getMetaDataList.do'
    kofia_headers = {
        'User-Agent': headers['User-Agent'],
        'Content-Type': 'application/json; charset=UTF-8',
        'Referer': 'https://freesis.kofia.or.kr/stat/FreeSIS.do'
    }

    def fetch_kofia_stat_raw(obj_nm, start_dt='20200101', end_dt=datetime.date.today().strftime('%Y%m%d')):
        try:
            payload = {
                'dmSearch': {
                    'OBJ_NM': obj_nm,
                    'tmpV1': 'D',
                    'tmpV45': start_dt,
                    'tmpV46': end_dt,
                    'tmpV40': '1000000',
                    'tmpV41': '1'
                }
            }
            r = requests.post(kofia_url, headers=kofia_headers, json=payload, timeout=10)
            return pd.DataFrame(r.json().get('ds1', []))
        except Exception:
            return pd.DataFrame()

    kofia_codes = [
        'STATSCU0100000020BO',
        'STATSCU0100000060BO',
        'STATSCU0100000070BO',
        'STATSCU0100000140BO',
        'STATSCU0100000110BO',
    ]
    with ThreadPoolExecutor(max_workers=5) as ex:
        kofia_results = dict(zip(kofia_codes, ex.map(fetch_kofia_stat_raw, kofia_codes)))

    df_merged = pd.DataFrame()

    df_kos = kofia_results.get('STATSCU0100000020BO', pd.DataFrame())
    if not df_kos.empty and 'TMPV1' in df_kos.columns:
        df_kos['Date'] = pd.to_datetime(df_kos['TMPV1'], format='%Y%m%d', errors='coerce')
        df_kos['KOSPI'] = pd.to_numeric(df_kos['TMPV2'], errors='coerce')
        df_kos['TradingValue'] = pd.to_numeric(df_kos['TMPV4'], errors='coerce')
        df_kos = df_kos.dropna(subset=['Date']).drop_duplicates('Date').set_index('Date')
        df_merged = df_kos[['KOSPI', 'TradingValue']].copy()
    else:
        df_merged = pd.DataFrame(columns=['KOSPI', 'TradingValue'])

    df_fund = kofia_results.get('STATSCU0100000060BO', pd.DataFrame())
    if not df_fund.empty and 'TMPV1' in df_fund.columns:
        df_fund['Date'] = pd.to_datetime(df_fund['TMPV1'], format='%Y%m%d', errors='coerce')
        df_fund['Deposit'] = pd.to_numeric(df_fund['TMPV2'], errors='coerce') / 100.0
        df_fund['Margin_Liquidation_Ratio'] = pd.to_numeric(df_fund['TMPV7'], errors='coerce')
        df_fund = df_fund.dropna(subset=['Date']).drop_duplicates('Date').set_index('Date')
        df_merged = df_merged.join(df_fund[['Deposit', 'Margin_Liquidation_Ratio']], how='outer')
    else:
        df_merged['Deposit'] = np.nan
        df_merged['Margin_Liquidation_Ratio'] = np.nan

    df_mar = kofia_results.get('STATSCU0100000070BO', pd.DataFrame())
    if not df_mar.empty and 'TMPV1' in df_mar.columns:
        df_mar['Date'] = pd.to_datetime(df_mar['TMPV1'], format='%Y%m%d', errors='coerce')
        df_mar['Margin'] = pd.to_numeric(df_mar['TMPV2'], errors='coerce') / 100.0
        df_mar = df_mar.dropna(subset=['Date']).drop_duplicates('Date').set_index('Date')
        df_merged = df_merged.join(df_mar[['Margin']], how='outer')
    else:
        df_merged['Margin'] = np.nan

    df_loan = kofia_results.get('STATSCU0100000140BO', pd.DataFrame())
    if not df_loan.empty and 'TMPV1' in df_loan.columns:
        df_loan['Date'] = pd.to_datetime(df_loan['TMPV1'], format='%Y%m%d', errors='coerce')
        df_loan['Loan_Balance'] = pd.to_numeric(df_loan['TMPV6'], errors='coerce') / 1000000.0
        df_loan = df_loan.dropna(subset=['Date']).drop_duplicates('Date').set_index('Date')
        df_merged = df_merged.join(df_loan[['Loan_Balance']], how='outer')
    else:
        df_merged['Loan_Balance'] = np.nan

    df_cma = kofia_results.get('STATSCU0100000110BO', pd.DataFrame())
    if not df_cma.empty and 'TMPV1' in df_cma.columns:
        df_cma['Date'] = pd.to_datetime(df_cma['TMPV1'], format='%Y%m%d', errors='coerce')
        df_cma['CMA_Balance'] = pd.to_numeric(df_cma['TMPV7'], errors='coerce') / 1000000.0
        df_cma = df_cma.dropna(subset=['Date']).drop_duplicates('Date').set_index('Date')
        df_merged = df_merged.join(df_cma[['CMA_Balance']], how='outer')
    else:
        df_merged['CMA_Balance'] = np.nan

    df_merged.sort_index(inplace=True)

    yf_kospi = yf.download('^KS11', start="2020-01-01", progress=False)
    if isinstance(yf_kospi.columns, pd.MultiIndex): yf_kospi.columns = yf_kospi.columns.get_level_values(0)
    if not yf_kospi.empty and getattr(yf_kospi.index, 'tz', None) is not None:
        yf_kospi.index = yf_kospi.index.tz_localize(None)
    if not yf_kospi.empty: yf_kospi.index = pd.to_datetime(yf_kospi.index).normalize()
    s_nav_kp2 = fetch_naver_index_prices('KOSPI')
    if not s_nav_kp2.empty:
        df_nav_kp2 = pd.DataFrame({'Close': s_nav_kp2})
        yf_kospi = df_nav_kp2.combine_first(yf_kospi) if not yf_kospi.empty else df_nav_kp2

    yf_kosdaq = yf.download('^KQ11', start="2020-01-01", progress=False)
    if isinstance(yf_kosdaq.columns, pd.MultiIndex): yf_kosdaq.columns = yf_kosdaq.columns.get_level_values(0)
    if not yf_kosdaq.empty and getattr(yf_kosdaq.index, 'tz', None) is not None:
        yf_kosdaq.index = yf_kosdaq.index.tz_localize(None)
    if not yf_kosdaq.empty: yf_kosdaq.index = pd.to_datetime(yf_kosdaq.index).normalize()
    s_nav_kd2 = fetch_naver_index_prices('KOSDAQ')
    if not s_nav_kd2.empty:
        df_nav_kd2 = pd.DataFrame({'Close': s_nav_kd2})
        yf_kosdaq = df_nav_kd2.combine_first(yf_kosdaq) if not yf_kosdaq.empty else df_nav_kd2

    if not yf_kospi.empty:
        df_merged = df_merged.join(yf_kospi[['Close']].rename(columns={'Close': 'yf_KOSPI'}), how='outer')
        df_merged['KOSPI'] = df_merged['KOSPI'].combine_first(df_merged['yf_KOSPI'])
        df_merged.drop(columns=['yf_KOSPI'], inplace=True)

    if not yf_kosdaq.empty:
        df_merged = df_merged.join(yf_kosdaq[['Close']].rename(columns={'Close': 'KOSDAQ'}), how='outer')

    try:
        r_int = requests.get('https://m.stock.naver.com/api/index/KOSPI/integration', headers=headers, timeout=5)
        if r_int.status_code == 200:
            int_json = r_int.json()
            tr_val_million = None
            for info in int_json.get('totalInfos', []):
                if info.get('code') == 'accumulatedTradingValue':
                    v_str = str(info.get('value', '')).replace(',', '').replace('백만', '').replace('원', '').strip()
                    if v_str:
                        tr_val_million = float(v_str)
            if tr_val_million is not None and not s_nav_kp2.empty:
                latest_nav_dt = s_nav_kp2.index[-1]
                if latest_nav_dt in df_merged.index and pd.isna(df_merged.loc[latest_nav_dt, 'TradingValue']):
                    df_merged.loc[latest_nav_dt, 'TradingValue'] = tr_val_million
    except Exception:
        pass

    inv_cache_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kospi_investor_history.json')
    inv_history = {}
    if os.path.exists(inv_cache_path):
        try:
            with open(inv_cache_path, 'r', encoding='utf-8') as f:
                inv_history = json.load(f)
        except Exception:
            inv_history = {}

    kospi_valid_dates = df_merged.dropna(subset=['KOSPI']).index
    recent_target_dates = [d.strftime('%Y%m%d') for d in kospi_valid_dates[kospi_valid_dates >= pd.to_datetime('2025-01-01')]]
    missing_inv_dates = [d_str for d_str in recent_target_dates if d_str not in inv_history][-30:]

    if missing_inv_dates:
        def _fetch_naver_inv(dt_str):
            try:
                resp = requests.get(f'https://m.stock.naver.com/api/index/KOSPI/trend?bizdate={dt_str}', headers=headers, timeout=4)
                if resp.status_code == 200:
                    j = resp.json()
                    if j and j.get('bizdate') == dt_str:
                        def _parse_v(v):
                            return float(str(v).replace(',', '').replace('+', '').strip()) if v else 0.0
                        return dt_str, {
                            'Retail': _parse_v(j.get('personalValue')),
                            'Foreign': _parse_v(j.get('foreignValue')),
                            'Institution': _parse_v(j.get('institutionalValue'))
                        }
            except Exception:
                pass
            return dt_str, None

        with ThreadPoolExecutor(max_workers=10) as ex:
            fetched_inv = dict(ex.map(_fetch_naver_inv, missing_inv_dates))
        updated_inv = False
        for k_dt, v_dict in fetched_inv.items():
            if v_dict is not None:
                inv_history[k_dt] = v_dict
                updated_inv = True
        if updated_inv:
            try:
                with open(inv_cache_path, 'w', encoding='utf-8') as f:
                    json.dump(dict(sorted(inv_history.items())), f, ensure_ascii=False, indent=2)
            except Exception:
                pass

    if inv_history:
        inv_rows = []
        for dt_str, vals in inv_history.items():
            inv_rows.append({
                'Date': pd.to_datetime(dt_str, format='%Y%m%d', errors='coerce'),
                'Retail': float(vals.get('Retail', np.nan)),
                'Foreign': float(vals.get('Foreign', np.nan)),
                'Institution': float(vals.get('Institution', np.nan))
            })
        df_inv = pd.DataFrame(inv_rows).dropna(subset=['Date']).drop_duplicates('Date').set_index('Date')
        df_merged = df_merged.join(df_inv[['Retail', 'Foreign', 'Institution']], how='outer')
    else:
        df_merged['Retail'] = np.nan
        df_merged['Foreign'] = np.nan
        df_merged['Institution'] = np.nan

    df_merged.sort_index(inplace=True)

    first_inv_date = df_merged[['Retail', 'Foreign', 'Institution']].dropna(how='all').index.min()
    if pd.notna(first_inv_date):
        df_merged.loc[df_merged.index < first_inv_date, ['Retail', 'Foreign', 'Institution']] = np.nan
    df_merged['Retail_Cum'] = df_merged['Retail'].fillna(0).cumsum()
    df_merged['Foreign_Cum'] = df_merged['Foreign'].fillna(0).cumsum()
    df_merged['Institution_Cum'] = df_merged['Institution'].fillna(0).cumsum()

    try:
        min_date = df_merged.index.min()
        start_date_str = min_date.strftime('%Y-%m-%d') if pd.notna(min_date) else "2020-01-01"

        sec = yf.download('005930.KS', start=start_date_str, progress=False)
        if isinstance(sec.columns, pd.MultiIndex): sec.columns = sec.columns.get_level_values(0)
        if not sec.empty and getattr(sec.index, 'tz', None) is not None: sec.index = sec.index.tz_localize(None)
        if not sec.empty and 'Volume' in sec.columns:
            sec.loc[sec['Volume'] < 10000, 'Volume'] = np.nan
            sec['Volume'] = sec['Volume'].ffill()

        hynix = yf.download('000660.KS', start=start_date_str, progress=False)
        if isinstance(hynix.columns, pd.MultiIndex): hynix.columns = hynix.columns.get_level_values(0)
        if not hynix.empty and getattr(hynix.index, 'tz', None) is not None: hynix.index = hynix.index.tz_localize(None)
        if not hynix.empty and 'Volume' in hynix.columns:
            hynix.loc[hynix['Volume'] < 10000, 'Volume'] = np.nan
            hynix['Volume'] = hynix['Volume'].ffill()

        sec_val = (sec['Close'] * sec['Volume']) / 1000000.0 if (not sec.empty and 'Close' in sec.columns and 'Volume' in sec.columns) else pd.Series(dtype='float64')
        hynix_val = (hynix['Close'] * hynix['Volume']) / 1000000.0 if (not hynix.empty and 'Close' in hynix.columns and 'Volume' in hynix.columns) else pd.Series(dtype='float64')

        df_sec_hynix = pd.DataFrame(index=df_merged.index)
        df_sec_hynix['SEC_Val'] = sec_val.reindex(df_merged.index).ffill().bfill().fillna(0)
        df_sec_hynix['HYNIX_Val'] = hynix_val.reindex(df_merged.index).ffill().bfill().fillna(0)
        df_sec_hynix['SEC_HYNIX_Val'] = df_sec_hynix['SEC_Val'] + df_sec_hynix['HYNIX_Val']

        df_merged['SEC_HYNIX_Val'] = df_sec_hynix['SEC_HYNIX_Val']
        df_merged['KOSPI_ex_SEC_HYNIX_Val'] = df_merged['TradingValue'] - df_merged['SEC_HYNIX_Val']
    except Exception:
        df_merged['SEC_HYNIX_Val'] = 0
        df_merged['KOSPI_ex_SEC_HYNIX_Val'] = df_merged['TradingValue']

    return df_merged

# D램 가격 크롤링 및 로컬 DB 적재
DB_FILE = 'dram_price_history.json'

def update_and_get_dram_history():
    history = {}
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, 'r', encoding='utf-8') as f:
                history = json.load(f)
        except:
            pass
            
    scraped_prices = {}
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'}
        res = requests.get('https://www.dramexchange.com', headers=headers, timeout=10)
        if res.status_code == 200:
            soup = BeautifulSoup(res.text, 'html.parser')
            for t in soup.find_all('table'):
                for tr in t.find_all('tr'):
                    tds = [td.text.strip() for td in tr.find_all(['td', 'th']) if td.text.strip()]
                    if len(tds) >= 6 and ('DDR' in tds[0] or 'SLC' in tds[0] or 'MLC' in tds[0] or 'MicroSD' in tds[0]):
                        name = tds[0]
                        avg_price_str = tds[5].replace(',', '')
                        try:
                            scraped_prices[name] = float(avg_price_str)
                        except:
                            pass
    except Exception:
        pass
        
    today_str = datetime.date.today().strftime('%Y-%m-%d')
    if scraped_prices:
        history[today_str] = scraped_prices
        try:
            with open(DB_FILE, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
        except:
            pass
            
    if not history:
        history[today_str] = scraped_prices if scraped_prices else {
            'DDR4 8Gb (1Gx8) 3200': 3.54,
            'DDR4 16Gb (2Gx8) 3200': 7.375,
            'DDR5 16Gb (2Gx8) 4800/5600': 4.667
    }
        
    records = []
    for dt_str, prices in history.items():
        row = {'Date': pd.to_datetime(dt_str)}
        row.update(prices)
        records.append(row)
        
# [KR_DISABLED] def calculate_latest_signals(df, df_kr):
# [KR_DISABLED]     df_pre = df.copy()
# [KR_DISABLED]     
# [KR_DISABLED]     import yfinance as yf
# [KR_DISABLED]     try:
# [KR_DISABLED]         _vol = yf.download('QQQ', start="2020-01-01", progress=False)
# [KR_DISABLED]         vol_data = _vol['Volume'] if not _vol.empty and 'Volume' in _vol.columns else pd.Series(0, index=df_pre.index)
# [KR_DISABLED]         if isinstance(vol_data, pd.DataFrame): 
# [KR_DISABLED]             vol_data = vol_data.iloc[:, 0]
# [KR_DISABLED]         if hasattr(vol_data.index, 'normalize'): vol_data.index = vol_data.index.normalize()
# [KR_DISABLED]         df_pre['Volume'] = vol_data.reindex(df_pre.index).ffill()
# [KR_DISABLED]     except Exception as e:
# [KR_DISABLED]         df_pre['Volume'] = 0
# [KR_DISABLED]             
# [KR_DISABLED]     ema12 = df_pre['QQQ'].ewm(span=12, adjust=False).mean()
# [KR_DISABLED]     ema26 = df_pre['QQQ'].ewm(span=26, adjust=False).mean()
# [KR_DISABLED]     df_pre['MACD'] = ema12 - ema26
# [KR_DISABLED]     df_pre['MACD_Signal'] = df_pre['MACD'].ewm(span=9, adjust=False).mean()
# [KR_DISABLED]     df_pre['MACD_Hist'] = df_pre['MACD'] - df_pre['MACD_Signal']
# [KR_DISABLED]         
# [KR_DISABLED]     df_pre['SKEW_Z'] = (df_pre.get('SKEW', pd.Series(100, index=df_pre.index)) - df_pre.get('SKEW', pd.Series(100, index=df_pre.index)).rolling(252).mean()) / (df_pre.get('SKEW', pd.Series(100, index=df_pre.index)).rolling(252).std() + 1e-5)
# [KR_DISABLED]     df_pre['Vol_Z'] = (df_pre['Volume'] - df_pre['Volume'].rolling(50).mean()) / (df_pre['Volume'].rolling(50).std() + 1e-5)
# [KR_DISABLED]         
# [KR_DISABLED]     x_arr = np.arange(10)
# [KR_DISABLED]     var_x = np.var(x_arr)
# [KR_DISABLED]     def calc_slope(y):
# [KR_DISABLED]         if len(y) < 10: return 0
# [KR_DISABLED]         return np.cov(x_arr, y)[0,1] / var_x
# [KR_DISABLED]     df_pre['QQQ_Slope10'] = df_pre['QQQ'].rolling(10).apply(calc_slope, raw=True)
# [KR_DISABLED]     df_pre['QQQ_Vel'] = df_pre['QQQ'].pct_change(5).fillna(0)
# [KR_DISABLED]     df_pre['QQQ_Accel'] = df_pre['QQQ_Vel'].diff(3).fillna(0)
# [KR_DISABLED]     df_pre['VVIX_Vel'] = df_pre.get('VVIX', pd.Series(100, index=df_pre.index)).diff(3).fillna(0)
# [KR_DISABLED]         
# [KR_DISABLED]     delta = df_pre['QQQ'].diff()
# [KR_DISABLED]     up = delta.clip(lower=0)
# [KR_DISABLED]     down = -1 * delta.clip(upper=0)
# [KR_DISABLED]     rs14 = up.rolling(14).mean() / (down.rolling(14).mean() + 1e-5)
# [KR_DISABLED]     df_pre['QQQ_RSI14'] = 100 - (100 / (1 + rs14))
# [KR_DISABLED]     rs7 = up.rolling(7).mean() / (down.rolling(7).mean() + 1e-5)
# [KR_DISABLED]     df_pre['QQQ_RSI7'] = 100 - (100 / (1 + rs7))
# [KR_DISABLED] 
# [KR_DISABLED]     df_pre['DD_Sq'] = df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) ** 2
# [KR_DISABLED]     df_pre['FGI_Proxy'] = 100 - (df_pre['VIX'] / df_pre['VIX'].rolling(252).max() * 100)
# [KR_DISABLED]     if 'TNX_ROC' not in df_pre.columns:
# [KR_DISABLED]         df_pre['TNX_ROC'] = df_pre.get('TNX', pd.Series(1, index=df_pre.index)).pct_change(10).fillna(0)
# [KR_DISABLED]     if 'VIX_Pct' not in df_pre.columns:
# [KR_DISABLED]         df_pre['VIX_Pct'] = (df_pre['VIX'] - df_pre['VIX'].rolling(252).min()) / (df_pre['VIX'].rolling(252).max() - df_pre['VIX'].rolling(252).min() + 1e-5)
# [KR_DISABLED] 
# [KR_DISABLED]     all_conditions = [
# [KR_DISABLED]         (df_pre['QQQ_%B'] * (df_pre.get('HYG_RSI', pd.Series(50, index=df_pre.index)) / 100) <= 0.010),
# [KR_DISABLED]         (df_pre['FearGreedIndex'] * np.exp(df_pre.get('TNX_ROC', pd.Series(0, index=df_pre.index)) * 2) / (df_pre['VIX'] + 1e-10) <= 0.35),
# [KR_DISABLED]         (((df_pre['FearGreedIndex'] - 50) / 20 + (df_pre.get('QQQ_RSI', pd.Series(50, index=df_pre.index)) - 50) / 15 + (df_pre['QQQ_%B'] - 0.5) / 0.25 - df_pre.get('VIX_Z', pd.Series(0, index=df_pre.index))) <= -5.0),
# [KR_DISABLED]         ((df_pre['QQQ_%B'] <= 0.01) & (df_pre['FearGreedIndex'] <= 6) & (df_pre['VIX'] >= 25)),
# [KR_DISABLED]         ((df_pre['QQQ_%B'] <= -0.05) & (df_pre['FearGreedIndex'] <= 7)),
# [KR_DISABLED]         ((df_pre.get('신규슬로프10일합', pd.Series(0, index=df_pre.index)) <= -40) & (df_pre['VIX'] >= 30) & (df_pre['FearGreedIndex'] <= 9)),
# [KR_DISABLED]         ((df_pre.get('신규슬로프40일합', pd.Series(0, index=df_pre.index)) <= -70) & (df_pre['FearGreedIndex'] <= 8) & (df_pre['QQQ_%B'] <= 0.02)),
# [KR_DISABLED]         ((df_pre.get('HYG_RSI', pd.Series(50, index=df_pre.index)) <= 18) & (df_pre['VIX'] >= 32)),
# [KR_DISABLED]         ((df_pre['FearGreedIndex'] <= 8) & (df_pre['VIX'] >= 28) & (df_pre.get('HYG_RSI', pd.Series(50, index=df_pre.index)) <= 22)),
# [KR_DISABLED]         ((df_pre.get('신규슬로프5일합', pd.Series(0, index=df_pre.index)) <= -35) & (df_pre.get('QQQ_RSI', pd.Series(50, index=df_pre.index)) <= 22) & (df_pre['VIX'] >= 28)),
# [KR_DISABLED]         ((df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 15) & (df_pre['FearGreedIndex'] <= 15)),
# [KR_DISABLED]         ((df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 18) & (df_pre['FearGreedIndex'] <= 12)),
# [KR_DISABLED]         ((df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 20) & (df_pre['FearGreedIndex'] <= 12)),
# [KR_DISABLED]         ((df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 22) & (df_pre['FearGreedIndex'] <= 12)),
# [KR_DISABLED]         ((df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) >= 3.0) & (df_pre['FearGreedIndex'] <= 15)),
# [KR_DISABLED]         ((df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) >= 2.5) & (df_pre['FearGreedIndex'] <= 20)),
# [KR_DISABLED]         ((df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.90) & (df_pre['FearGreedIndex'] <= 10)),
# [KR_DISABLED]         ((df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.90) & (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 22)),
# [KR_DISABLED]         ((df_pre['FearGreedIndex'].diff(7).fillna(0) <= -20) & (df_pre.get('VIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.85)),
# [KR_DISABLED]         (((30 - df_pre['FearGreedIndex']) * (1 - df_pre['QQQ_%B']) >= 18) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.70)),
# [KR_DISABLED]         (((25 - df_pre['FearGreedIndex']) * (1 - df_pre['QQQ_%B']) >= 12) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.70)),
# [KR_DISABLED]         (((df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5)) >= 5.0) & (df_pre['FearGreedIndex'] <= 18) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         (((df_pre['VIX'] * df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) / 1000) >= 2.5) & (df_pre['FearGreedIndex'] <= 10) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.04)),
# [KR_DISABLED]         (((df_pre['VIX'] * df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) / 1000) >= 2.5) & (df_pre['FearGreedIndex'] <= 10) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         (((25 - df_pre['FearGreedIndex']) * (1 - df_pre['QQQ_%B']) >= 15) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.70)),
# [KR_DISABLED]         (((20 - df_pre['FearGreedIndex']) * (1 - df_pre['QQQ_%B']) >= 10) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.70)),
# [KR_DISABLED]         (((30 - df_pre['FearGreedIndex']) * (1 - df_pre['QQQ_%B']) >= 18) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.80)),
# [KR_DISABLED]         ((np.log(np.maximum(df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) + 5.0, 1e-5)) * df_pre.get('VIX_Pct', pd.Series(0, index=df_pre.index)) >= 1.0) & (df_pre['FearGreedIndex'] <= 12) & (df_pre['QQQ_%B'] <= 0.15)),
# [KR_DISABLED]         ((df_pre['FearGreedIndex'] * np.exp(df_pre.get('TNX_ROC', pd.Series(0, index=df_pre.index)) * 3) <= 15) & (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 28) & (df_pre.get('VIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.80)),
# [KR_DISABLED]         (((df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5)) >= 4.5) & (df_pre['FearGreedIndex'] <= 30) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         (((df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5)) >= 3.5) & (df_pre['FearGreedIndex'] <= 22) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         ((df_pre['QQQ_%B'] <= 0.10) & (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 40) & (df_pre['FearGreedIndex'] <= 30) & (df_pre.get('VIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.60) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.50)),
# [KR_DISABLED]         ((100 / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5) + df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) * 3 >= 7.0) & (df_pre.get('FGI_Pct', pd.Series(0, index=df_pre.index)) <= 0.30)),
# [KR_DISABLED]         ((100 / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5) + df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) * 4 >= 8.0) & (df_pre.get('FGI_Pct', pd.Series(0, index=df_pre.index)) <= 0.30)),
# [KR_DISABLED]         ((df_pre['QQQ_%B'] <= 0.15) & (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 35) & (df_pre['FearGreedIndex'] <= 20) & (df_pre.get('VIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.60) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.50)),
# [KR_DISABLED]         (((25 - df_pre['FearGreedIndex']) * (1.5 - df_pre['QQQ_%B'] * 1.5) >= 18) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.50) & (df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) >= 0.70)),
# [KR_DISABLED]         (((30 - df_pre['FearGreedIndex']) * (1.5 - df_pre['QQQ_%B'] * 1.5) >= 25) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.50) & (df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) >= 0.40)),
# [KR_DISABLED]         ((df_pre.get('VIX_Z', pd.Series(0, index=df_pre.index)) * df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) >= 1.5) & (df_pre['FearGreedIndex'] <= 12) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED] 
# [KR_DISABLED]         ((df_pre.get('VIX_Z', pd.Series(0, index=df_pre.index)) * df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) >= 1.5) & (df_pre['FearGreedIndex'] <= 12) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         (((df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5)) >= 2.5) & (df_pre['FearGreedIndex'] <= 40) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         (((df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5)) >= 3.0) & (df_pre['FearGreedIndex'] <= 45) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         ((df_pre['QQQ_%B'] <= 0.25) & (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 50) & (df_pre['FearGreedIndex'] <= 40) & (df_pre.get('VIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.40) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.40)),
# [KR_DISABLED]         ((140 / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5) + df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) * 2 >= 6.0) & (df_pre.get('FGI_Pct', pd.Series(0, index=df_pre.index)) <= 0.35)),
# [KR_DISABLED]         ((df_pre['QQQ_%B'] <= 0.20) & (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) <= 50) & (df_pre['FearGreedIndex'] <= 45) & (df_pre.get('VIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.40) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.40)),
# [KR_DISABLED]         ((100 / (df_pre.get('QQQ_RSI7', pd.Series(50, index=df_pre.index)) + 1e-5) + df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) * 2 >= 5.0) & (df_pre.get('FGI_Pct', pd.Series(0, index=df_pre.index)) <= 0.35)),
# [KR_DISABLED]         (((40 - df_pre['FearGreedIndex']) * (1.5 - df_pre['QQQ_%B'] * 1.5) >= 25) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.30) & (df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) >= 0.50)),
# [KR_DISABLED]         (((35 - df_pre['FearGreedIndex']) * (1.5 - df_pre['QQQ_%B'] * 1.5) >= 20) & (df_pre.get('VVIX_Pct', pd.Series(0, index=df_pre.index)) >= 0.30) & (df_pre.get('DD_Pct', pd.Series(0, index=df_pre.index)) >= 0.50)),
# [KR_DISABLED]         ((df_pre.get('VIX_Z', pd.Series(0, index=df_pre.index)) * df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) >= 0.5) & (df_pre['FearGreedIndex'] <= 18) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)),
# [KR_DISABLED]         ((df_pre.get('VIX_Z', pd.Series(0, index=df_pre.index)) * df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) >= 0.8) & (df_pre['FearGreedIndex'] <= 18) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05))
# [KR_DISABLED]     ]
# [KR_DISABLED]     df_pre['multi_count'] = sum(cond.fillna(False).astype(int) for cond in all_conditions)
# [KR_DISABLED] 
# [KR_DISABLED]     macro1 = (df_pre['SKEW_Z'] > 0.5) | (df_pre.get('HYG_RSI', pd.Series(50, index=df_pre.index)) <= 25)
# [KR_DISABLED]     micro1 = (df_pre['MACD_Hist'] < -1.0) & (df_pre['QQQ_Slope10'] < -1.0)
# [KR_DISABLED]     c1_1 = (macro1 & micro1) | ((np.log(df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) + 1e-5) * df_pre['DD_Sq'] * 100 > 1.0) & (df_pre['QQQ_%B'] <= 0.02))
# [KR_DISABLED]     liq1 = (df_pre['Vol_Z'] > 1.5) | (df_pre.get('HYG_RSI', pd.Series(50, index=df_pre.index)) < 20)
# [KR_DISABLED]     psy1 = (df_pre['FearGreedIndex'] <= 15) | (df_pre['VIX_Pct'] >= 0.9)
# [KR_DISABLED]     dd_guard1 = df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.06
# [KR_DISABLED]     c2_1 = (liq1 & psy1 & dd_guard1) | ((df_pre['VVIX_Vel'].diff(3).fillna(0) > 5.0) & (df_pre['QQQ_RSI7'] <= 25) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.04))
# [KR_DISABLED]     grav1 = (df_pre['QQQ_Accel'] < -0.015) & (df_pre['DD_Sq'] * df_pre.get('VVIX', pd.Series(100, index=df_pre.index)) > 1.0)
# [KR_DISABLED]     vol_shock1 = (df_pre['QQQ_%B'] < 0.0) & (df_pre['Vol_Z'] > 1.0) & (df_pre.get('HYG_RSI', pd.Series(50, index=df_pre.index)) <= 30)
# [KR_DISABLED]     c3_1 = (grav1 | vol_shock1) & (df_pre['QQQ_RSI14'] <= 45) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.05)
# [KR_DISABLED]     opt1 = (df_pre.get('VVIX_Z', pd.Series(0, index=df_pre.index)) > 1.5) | (df_pre['VIX_Pct'] > 0.85)
# [KR_DISABLED]     rate1 = (df_pre['TNX_ROC'] > 0.1) | (df_pre['SKEW_Z'] > 1.0)
# [KR_DISABLED]     tech1 = (df_pre['QQQ_RSI7'] <= 35) | (df_pre['QQQ_%B'] <= 0.05)
# [KR_DISABLED]     c4_1 = (opt1 | rate1) & tech1 & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.04) & (df_pre['FearGreedIndex'] <= 40)
# [KR_DISABLED]     c_all_1 = c1_1 & c2_1 & c3_1 & c4_1
# [KR_DISABLED]     ke2 = 0.5 * np.maximum(df_pre['Vol_Z'], 0.1) * (np.abs(df_pre['QQQ_Vel']) * 100)**2
# [KR_DISABLED]     pe2 = df_pre['VIX'] * (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) * 100)
# [KR_DISABLED]     c2_2 = (ke2 * 20 > pe2) & (df_pre['Vol_Z'] > 0.1) & (df_pre['QQQ_%B'] <= 0.10)
# [KR_DISABLED]     phase2 = np.sin((df_pre['FGI_Proxy'] / 100) * np.pi) 
# [KR_DISABLED]     c4_2 = (df_pre['FearGreedIndex'] <= 40) & (df_pre.get('QQQ_DD', pd.Series(0, index=df_pre.index)) >= 0.09) & (df_pre['QQQ_%B'] <= 0.02) & (df_pre['QQQ_Vel'] <= -0.035)
# [KR_DISABLED]     c_or_final = c_all_1 | c2_2 | c4_2
# [KR_DISABLED]     df_pre['c_or_final'] = c_or_final
# [KR_DISABLED] 
# [KR_DISABLED]     _bottom_fgi = (
# [KR_DISABLED]         ((df_pre['FearGreedIndex'] <= 9) & (df_pre['VIX'] >= 26)) |
# [KR_DISABLED]         ((df_pre['FearGreedIndex'] >= 10) & (df_pre['FearGreedIndex'] <= 19) & (df_pre['VIX'] >= 22) & (df_pre['VIX'] <= 25)) |
# [KR_DISABLED]         ((df_pre['FearGreedIndex'] >= 20) & (df_pre['FearGreedIndex'] <= 29) & (df_pre['VIX'] >= 18) & (df_pre['VIX'] <= 21)) |
# [KR_DISABLED]         ((df_pre['FearGreedIndex'] >= 30) & (df_pre['FearGreedIndex'] <= 39) & (df_pre['VIX'] >= 14) & (df_pre['VIX'] <= 17))
# [KR_DISABLED]     )
# [KR_DISABLED]     _bottom_slope = (
# [KR_DISABLED]         (df_pre['슬로프5일합'] <= -20) | (df_pre['슬로프10일합'] <= -30) |
# [KR_DISABLED]         (df_pre['슬로프20일합'] <= -40) | (df_pre['슬로프40일합'] <= -50)
# [KR_DISABLED]     )
# [KR_DISABLED]     _bottom_multi = df_pre['multi_count'] >= 1
# [KR_DISABLED]     is_bottom_day = (_bottom_fgi | _bottom_slope | _bottom_multi).reindex(df_pre.index).fillna(False)
# [KR_DISABLED]     _rolling_max = df['QQQ'].rolling(252, min_periods=1).max()
# [KR_DISABLED]     _drawdown = (_rolling_max - df['QQQ']) / _rolling_max
# [KR_DISABLED]     _local_min = df['QQQ'].rolling(41, center=True, min_periods=1).min()
# [KR_DISABLED]     is_actual_bottom = (df['QQQ'] <= _local_min * 1.03) & (_drawdown >= 0.05)
# [KR_DISABLED]     is_any_bottom = (is_bottom_day | is_actual_bottom).reindex(df.index).fillna(False)
# [KR_DISABLED]     _not_bottom = ~is_any_bottom.reindex(df.index).fillna(False)
# [KR_DISABLED]     
# [KR_DISABLED]     df_top = df_pre.copy()
# [KR_DISABLED]     _nb_top = _not_bottom.reindex(df_top.index).fillna(True)
# [KR_DISABLED]     _nb_top2 = _nb_top
# [KR_DISABLED]     
# [KR_DISABLED]     df_top['QQQ_Low252'] = df_top['QQQ'].rolling(252, min_periods=1).min()
# [KR_DISABLED]     df_top['QQQ_RU'] = (df_top['QQQ'] - df_top['QQQ_Low252']) / (df_top['QQQ_Low252'] + 1e-10)
# [KR_DISABLED]     df_top['QQQ_20H'] = df_top['QQQ'].rolling(20).max()
# [KR_DISABLED]     df_top['RSI7_20H'] = df_top['QQQ_RSI7'].rolling(20).max()
# [KR_DISABLED]     df_top['RSI_Div'] = (df_top['QQQ'] >= df_top['QQQ_20H'] * 0.99) & (df_top['QQQ_RSI7'] < df_top['RSI7_20H'] - 5)
# [KR_DISABLED]     df_top['RU_Pct'] = df_top['QQQ_RU'].rolling(252, min_periods=60).rank(pct=True)
# [KR_DISABLED] 
# [KR_DISABLED]     factor = 0.58
# [KR_DISABLED]     top_multi_conditions_list = [
# [KR_DISABLED]         (df_top['QQQ_%B'] * (df_top['HYG_RSI'] / 100) >= 0.75 * factor) & _nb_top,
# [KR_DISABLED]         ((100 - df_top['FearGreedIndex']) * np.exp(-df_top['TNX_ROC'] * 2) / (df_top['VIX'] + 1e-10) >= 6.0 * factor) & _nb_top,
# [KR_DISABLED]         (((df_top['FearGreedIndex'] - 50) / 20 + (df_top['QQQ_RSI'] - 50) / 15 + (df_top['QQQ_%B'] - 0.5) / 0.25 - df_top['VIX_Z']) >= 4.0 * factor) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_%B'] >= 0.99 * factor) & (df_top['FearGreedIndex'] >= 94 * factor) & (df_top['VIX'] <= 12 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_%B'] >= 1.05 * factor) & (df_top['FearGreedIndex'] >= 93 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['슬로프10일합'] >= 40 * factor) & (df_top['VIX'] <= 12 / factor) & (df_top['FearGreedIndex'] >= 91 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['슬로프40일합'] >= 70 * factor) & (df_top['FearGreedIndex'] >= 92 * factor) & (df_top['QQQ_%B'] >= 0.98 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['HYG_RSI'] >= 82 * factor) & (df_top['VIX'] <= 11 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] >= 92 * factor) & (df_top['VIX'] <= 13 / factor) & (df_top['HYG_RSI'] >= 78 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['슬로프5일합'] >= 35 * factor) & (df_top['QQQ_RSI'] >= 78 * factor) & (df_top['VIX'] <= 13 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_RSI7'] >= 85 * factor) & (df_top['FearGreedIndex'] >= 85 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_RSI7'] >= 82 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_RSI7'] >= 80 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_RSI7'] >= 78 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VVIX_Z'] <= -2.5 * factor) & (df_top['FearGreedIndex'] >= 85 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VVIX_Z'] <= -2.0 * factor) & (df_top['FearGreedIndex'] >= 80 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VVIX_Pct'] <= 0.10 * factor) & (df_top['FearGreedIndex'] >= 90 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VVIX_Pct'] <= 0.10 * factor) & (df_top['QQQ_RSI7'] >= 78 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'].diff(7) >= 20 * factor) & (df_top['VIX_Pct'] <= 0.15 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 72 * factor) & (df_top['VVIX_Pct'] <= 0.30 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 60 * factor) & (df_top['VVIX_Pct'] <= 0.30 / factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 6.5 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         (((1000 / (df_top['VIX'] * df_top['VVIX'] + 1e-5)) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 90 * factor) & (df_top['QQQ_RU'] >= 0.25 * factor)) & _nb_top,
# [KR_DISABLED]         (((1000 / (df_top['VIX'] * df_top['VVIX'] + 1e-5)) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 90 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 65 * factor) & (df_top['VVIX_Pct'] <= 0.30 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 50 * factor) & (df_top['VVIX_Pct'] <= 0.30 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 72 * factor) & (df_top['VVIX_Pct'] <= 0.20 / factor)) & _nb_top,
# [KR_DISABLED]         ((np.log(np.maximum(-df_top['VVIX_Z'] + 5.0, 1e-5)) * (1 - df_top['VIX_Pct']) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['QQQ_%B'] >= 0.85 * factor)) & _nb_top,
# [KR_DISABLED]         (((100 - df_top['FearGreedIndex']) * np.exp(-df_top['TNX_ROC'] * 3) <= 15 / factor) & (df_top['QQQ_RSI7'] >= 72 * factor) & (df_top['VIX_Pct'] <= 0.20 / factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 5.5 * factor) & (df_top['FearGreedIndex'] >= 70 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 4.5 * factor) & (df_top['FearGreedIndex'] >= 78 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_%B'] >= 0.90 * factor) & (df_top['QQQ_RSI7'] >= 60 * factor) & (df_top['FearGreedIndex'] >= 70 * factor) & (df_top['VIX_Pct'] <= 0.40 / factor) & (df_top['VVIX_Pct'] <= 0.50 / factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 3 >= 2.5 * factor) & (df_top['FGI_Pct'] >= 0.70 * factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 4 >= 3.0 * factor) & (df_top['FGI_Pct'] >= 0.70 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_%B'] >= 0.85 * factor) & (df_top['QQQ_RSI7'] >= 65 * factor) & (df_top['FearGreedIndex'] >= 80 * factor) & (df_top['VIX_Pct'] <= 0.40 / factor) & (df_top['VVIX_Pct'] <= 0.50 / factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 60 * factor) & (df_top['VVIX_Pct'] <= 0.50 / factor) & (df_top['RU_Pct'] >= 0.70 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 70 * factor) & (df_top['VVIX_Pct'] <= 0.50 / factor) & (df_top['RU_Pct'] >= 0.40 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.8 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 3.5 * factor) & (df_top['FearGreedIndex'] >= 60 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 4.0 * factor) & (df_top['FearGreedIndex'] >= 55 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_%B'] >= 0.75 * factor) & (df_top['QQQ_RSI7'] >= 50 * factor) & (df_top['FearGreedIndex'] >= 60 * factor) & (df_top['VIX_Pct'] <= 0.60 / factor) & (df_top['VVIX_Pct'] <= 0.60 / factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 2 >= 2.0 * factor) & (df_top['FGI_Pct'] >= 0.65 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['QQQ_%B'] >= 0.80 * factor) & (df_top['QQQ_RSI7'] >= 50 * factor) & (df_top['FearGreedIndex'] >= 55 * factor) & (df_top['VIX_Pct'] <= 0.60 / factor) & (df_top['VVIX_Pct'] <= 0.60 / factor)) & _nb_top,
# [KR_DISABLED]         (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 2 >= 1.5 * factor) & (df_top['FGI_Pct'] >= 0.65 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 45 * factor) & (df_top['VVIX_Pct'] <= 0.70 / factor) & (df_top['RU_Pct'] >= 0.50 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 50 * factor) & (df_top['VVIX_Pct'] <= 0.70 / factor) & (df_top['RU_Pct'] >= 0.50 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.3 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
# [KR_DISABLED]         ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.5 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top
# [KR_DISABLED]     ]
# [KR_DISABLED]     df_top['top_multi_count'] = sum(cond.fillna(False).astype(int) for cond in top_multi_conditions_list)
# [KR_DISABLED] 
# [KR_DISABLED]     energy_top = (df_top['FearGreedIndex']/100) * df_top['QQQ_%B'] * (df_top['QQQ_RSI7']/100)
# [KR_DISABLED]     c_top_1 = ((energy_top >= 0.52) & (df_top['VIX_Pct'] <= 0.22)) & _nb_top2
# [KR_DISABLED]     c_top_2 = ((df_top['RSI_Div']) & (df_top['QQQ_RU'] >= 0.42) & (df_top['SKEW'] >= 140) & (df_top['VIX_Pct'] <= 0.20)) & _nb_top2
# [KR_DISABLED]     c_top_3 = ((df_top['MACD_Hist'].diff() < 0) & (df_top['MACD_Hist'] > 0) & (df_top['QQQ_%B'] >= 0.93) & (df_top['VIX_Pct'] <= 0.22)) & _nb_top2
# [KR_DISABLED]     c_top_4 = ((df_top['SKEW'] >= 142) & (df_top['VIX'] <= 16.0) & (df_top['QQQ_RSI7'] >= 95)) & _nb_top2
# [KR_DISABLED]     c_top_all = c_top_1 | c_top_2 | c_top_3 | c_top_4
# [KR_DISABLED] 
# [KR_DISABLED]     df_pre_kr = df_kr.copy()
# [KR_DISABLED]     try:
# [KR_DISABLED]         _vol_kr = yf.download('^KS11', start="2020-01-01", progress=False)
# [KR_DISABLED]         vol_data_kr = _vol_kr['Volume'] if not _vol_kr.empty and 'Volume' in _vol_kr.columns else pd.Series(0, index=df_pre_kr.index)
# [KR_DISABLED]         if isinstance(vol_data_kr, pd.DataFrame): 
# [KR_DISABLED]             vol_data_kr = vol_data_kr.iloc[:, 0]
# [KR_DISABLED]         if hasattr(vol_data_kr.index, 'normalize'): vol_data_kr.index = vol_data_kr.index.normalize()
# [KR_DISABLED]         df_pre_kr['Volume'] = vol_data_kr.reindex(df_pre_kr.index).ffill()
# [KR_DISABLED]     except Exception as e:
# [KR_DISABLED]         df_pre_kr['Volume'] = 0
# [KR_DISABLED]     df_pre_kr['Vol_Z'] = (df_pre_kr['Volume'] - df_pre_kr['Volume'].rolling(50).mean()) / (df_pre_kr['Volume'].rolling(50).std() + 1e-5)
# [KR_DISABLED]     
# [KR_DISABLED]     ema12_kr = df_pre_kr['KOSPI'].ewm(span=12, adjust=False).mean()
# [KR_DISABLED]     ema26_kr = df_pre_kr['KOSPI'].ewm(span=26, adjust=False).mean()
# [KR_DISABLED]     df_pre_kr['MACD'] = ema12_kr - ema26_kr
# [KR_DISABLED]     df_pre_kr['MACD_Signal'] = df_pre_kr['MACD'].ewm(span=9, adjust=False).mean()
# [KR_DISABLED]     df_pre_kr['MACD_Hist'] = df_pre_kr['MACD'] - df_pre_kr['MACD_Signal']
# [KR_DISABLED]     
# [KR_DISABLED]     df_pre_kr['SKEW_Z'] = (df_pre_kr['SKEW'] - df_pre_kr['SKEW'].rolling(252).mean()) / (df_pre_kr['SKEW'].rolling(252).std() + 1e-5)
# [KR_DISABLED]     df_pre_kr['KOSPI_Slope10'] = df_pre_kr['KOSPI'].rolling(10).apply(calc_slope, raw=True)
# [KR_DISABLED]     df_pre_kr['KOSPI_Vel'] = df_pre_kr['KOSPI'].pct_change(5).fillna(0)
# [KR_DISABLED]     df_pre_kr['KOSPI_Accel'] = df_pre_kr['KOSPI_Vel'].diff(3).fillna(0)
# [KR_DISABLED]     df_pre_kr['VVIX_Vel'] = df_pre_kr['VVIX'].diff(3).fillna(0)
# [KR_DISABLED]     
# [KR_DISABLED]     delta_k = df_pre_kr['KOSPI'].diff()
# [KR_DISABLED]     up_k = delta_k.clip(lower=0)
# [KR_DISABLED]     down_k = -1 * delta_k.clip(upper=0)
# [KR_DISABLED]     rs14_k = up_k.rolling(14).mean() / (down_k.rolling(14).mean() + 1e-5)
# [KR_DISABLED]     df_pre_kr['KOSPI_RSI14'] = 100 - (100 / (1 + rs14_k))
# [KR_DISABLED]     rs7_k = up_k.rolling(7).mean() / (down_k.rolling(7).mean() + 1e-5)
# [KR_DISABLED]     df_pre_kr['KOSPI_RSI7'] = 100 - (100 / (1 + rs7_k))
# [KR_DISABLED] 
# [KR_DISABLED]     df_pre_kr['DD_Sq'] = df_pre_kr['KOSPI_DD'] ** 2
# [KR_DISABLED]     df_pre_kr['FGI_Proxy'] = 100 - (df_pre_kr['VKOSPI'] / df_pre_kr['VKOSPI'].rolling(252).max() * 100)
# [KR_DISABLED]     df_pre_kr['VKOSPI_Pct'] = (df_pre_kr['VKOSPI'] - df_pre_kr['VKOSPI'].rolling(252).min()) / (df_pre_kr['VKOSPI'].rolling(252).max() - df_pre_kr['VKOSPI'].rolling(252).min() + 1e-5)
# [KR_DISABLED] 
# [KR_DISABLED]     all_conditions_kr = [
# [KR_DISABLED]         (df_pre_kr['KOSPI_%B'] * (df_pre_kr['HYG_RSI'] / 100) <= 0.11) & (df_pre_kr['KOSPI_DD'] >= 0.038), 
# [KR_DISABLED]         (((df_pre_kr['FearGreedIndex'] <= 18) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.045))) & (np.exp(df_pre_kr['TNX_ROC'] * 2) / (df_pre_kr['VKOSPI'] + 1e-10) <= 0.12)), 
# [KR_DISABLED]         ((((df_pre_kr['FearGreedIndex'] - 50) / 20 if df_pre_kr['FearGreedIndex'].mean() != 50 else 0) + (df_pre_kr['KOSPI_RSI'] - 50) / 15 + (df_pre_kr['KOSPI_%B'] - 0.5) / 0.25 - df_pre_kr['VKOSPI_Z']) <= -1.5) & (df_pre_kr['KOSPI_DD'] >= 0.04), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_%B'] <= 0.22) & ((df_pre_kr['FearGreedIndex'] <= 18) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.045))) & (df_pre_kr['VKOSPI'] >= 22), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_%B'] <= 0.18) & ((df_pre_kr['FearGreedIndex'] <= 22) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.045))), 
# [KR_DISABLED]         (df_pre_kr['슬로프10일합'] <= -70) & (df_pre_kr['VKOSPI'] >= 20) & ((df_pre_kr['FearGreedIndex'] <= 20) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))), 
# [KR_DISABLED]         (df_pre_kr['슬로프40일합'] <= -130) & ((df_pre_kr['FearGreedIndex'] <= 20) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.045))) & (df_pre_kr['KOSPI_%B'] <= 0.16), 
# [KR_DISABLED]         (df_pre_kr['HYG_RSI'] <= 38) & (df_pre_kr['VKOSPI'] >= 22) & (df_pre_kr['KOSPI_DD'] >= 0.04), 
# [KR_DISABLED]         ((df_pre_kr['FearGreedIndex'] <= 22) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.045))) & (df_pre_kr['VKOSPI'] >= 20) & (df_pre_kr['HYG_RSI'] <= 38), 
# [KR_DISABLED]         (df_pre_kr['슬로프5일합'] <= -30) & (df_pre_kr['KOSPI_RSI'] <= 40) & (df_pre_kr['VKOSPI'] >= 19) & (df_pre_kr['KOSPI_DD'] >= 0.035), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_RSI7'] <= 33) & ((df_pre_kr['FearGreedIndex'] <= 26) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.035))), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_RSI7'] <= 35) & ((df_pre_kr['FearGreedIndex'] <= 24) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.035))), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_RSI7'] <= 37) & ((df_pre_kr['FearGreedIndex'] <= 24) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_RSI7'] <= 39) & ((df_pre_kr['FearGreedIndex'] <= 24) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))), 
# [KR_DISABLED]         (df_pre_kr['VVIX_Z'] >= 1.2) & ((df_pre_kr['FearGreedIndex'] <= 26) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.035))), 
# [KR_DISABLED]         (df_pre_kr['VVIX_Z'] >= 1.0) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))), 
# [KR_DISABLED]         (df_pre_kr['VVIX_Pct'] >= 0.55) & ((df_pre_kr['FearGreedIndex'] <= 24) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))), 
# [KR_DISABLED]         (df_pre_kr['VVIX_Pct'] >= 0.55) & (df_pre_kr['KOSPI_RSI7'] <= 40) & (df_pre_kr['KOSPI_DD'] >= 0.035), 
# [KR_DISABLED]         ((df_pre_kr['FearGreedIndex'].diff(7).fillna(0) <= -6) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.035))) & (df_pre_kr['VKOSPI_Pct'] >= 0.65),
# [KR_DISABLED]         ((50 - df_pre_kr['FearGreedIndex']) * (2.0 - df_pre_kr['KOSPI_%B']) >= 12) & (df_pre_kr['VVIX_Pct'] >= 0.50) & (df_pre_kr['KOSPI_DD'] >= 0.035), 
# [KR_DISABLED]         ((45 - df_pre_kr['FearGreedIndex']) * (2.0 - df_pre_kr['KOSPI_%B']) >= 9) & (df_pre_kr['VVIX_Pct'] >= 0.50) & (df_pre_kr['KOSPI_DD'] >= 0.035), 
# [KR_DISABLED]         ((df_pre_kr['VVIX'] / (df_pre_kr['KOSPI_RSI7'] + 1e-5)) >= 2.0) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.025), 
# [KR_DISABLED]         ((df_pre_kr['VKOSPI'] * df_pre_kr['VVIX'] / 1000) >= 1.2) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.035))) & (df_pre_kr['KOSPI_DD'] >= 0.025), 
# [KR_DISABLED]         ((df_pre_kr['VKOSPI'] * df_pre_kr['VVIX'] / 1000) >= 1.2) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.03), 
# [KR_DISABLED]         ((45 - df_pre_kr['FearGreedIndex']) * (2.0 - df_pre_kr['KOSPI_%B']) >= 10) & (df_pre_kr['VVIX_Pct'] >= 0.50) & (df_pre_kr['KOSPI_DD'] >= 0.035), 
# [KR_DISABLED]         ((40 - df_pre_kr['FearGreedIndex']) * (2.0 - df_pre_kr['KOSPI_%B']) >= 8) & (df_pre_kr['VVIX_Pct'] >= 0.50) & (df_pre_kr['KOSPI_DD'] >= 0.035), 
# [KR_DISABLED]         ((50 - df_pre_kr['FearGreedIndex']) * (2.0 - df_pre_kr['KOSPI_%B']) >= 12) & (df_pre_kr['VVIX_Pct'] >= 0.60) & (df_pre_kr['KOSPI_DD'] >= 0.04), 
# [KR_DISABLED]         (np.log(np.maximum(df_pre_kr['VVIX_Z'] + 5.0, 1e-5)) * df_pre_kr['VKOSPI_Pct'] >= 0.6) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_%B'] <= 0.30), 
# [KR_DISABLED]         (((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & np.exp(df_pre_kr['TNX_ROC'] * 3) <= 52) & (df_pre_kr['KOSPI_RSI7'] <= 40) & (df_pre_kr['VKOSPI_Pct'] >= 0.60), 
# [KR_DISABLED]         ((df_pre_kr['VVIX'] / (df_pre_kr['KOSPI_RSI7'] + 1e-5)) >= 1.6) & ((df_pre_kr['FearGreedIndex'] <= 32) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.025), 
# [KR_DISABLED]         ((df_pre_kr['VVIX'] / (df_pre_kr['KOSPI_RSI7'] + 1e-5)) >= 1.4) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.025), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_%B'] <= 0.30) & (df_pre_kr['KOSPI_RSI7'] <= 40) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['VKOSPI_Pct'] >= 0.50) & (df_pre_kr['VVIX_Pct'] >= 0.50), 
# [KR_DISABLED]         (100 / (df_pre_kr['KOSPI_RSI7'] + 1e-5) + df_pre_kr['K_DD_Pct'] * 3 >= 4.5) & (df_pre_kr['FGI_Pct'] <= 0.40) & (df_pre_kr['KOSPI_DD'] >= 0.04), 
# [KR_DISABLED]         (100 / (df_pre_kr['KOSPI_RSI7'] + 1e-5) + df_pre_kr['K_DD_Pct'] * 4 >= 5.5) & (df_pre_kr['FGI_Pct'] <= 0.40) & (df_pre_kr['KOSPI_DD'] >= 0.045), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_%B'] <= 0.32) & (df_pre_kr['KOSPI_RSI7'] <= 44) & ((df_pre_kr['FearGreedIndex'] <= 28) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['VKOSPI_Pct'] >= 0.50) & (df_pre_kr['VVIX_Pct'] >= 0.50), 
# [KR_DISABLED]         (((50 - df_pre_kr['FearGreedIndex']) * (2.5 - df_pre_kr['KOSPI_%B'] * 1.5) >= 16) & (df_pre_kr['VVIX_Pct'] >= 0.50) & (df_pre_kr['K_DD_Pct'] >= 0.50) & (df_pre_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (((55 - df_pre_kr['FearGreedIndex']) * (2.5 - df_pre_kr['KOSPI_%B'] * 1.5) >= 20) & (df_pre_kr['VVIX_Pct'] >= 0.50) & (df_pre_kr['K_DD_Pct'] >= 0.40) & (df_pre_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (df_pre_kr['VKOSPI_Z'] * df_pre_kr['VVIX_Z'] >= 0.6) & ((df_pre_kr['FearGreedIndex'] <= 26) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.025))) & (df_pre_kr['KOSPI_DD'] >= 0.025), 
# [KR_DISABLED]         (df_pre_kr['VKOSPI_Z'] * df_pre_kr['VVIX_Z'] >= 0.9) & ((df_pre_kr['FearGreedIndex'] <= 26) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.025))) & (df_pre_kr['KOSPI_DD'] >= 0.025), 
# [KR_DISABLED]         (((df_pre_kr['VVIX'] / (df_pre_kr['KOSPI_RSI7'] + 1e-5)) >= 1.4) & ((df_pre_kr['FearGreedIndex'] <= 36) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         (((df_pre_kr['VVIX'] / (df_pre_kr['KOSPI_RSI7'] + 1e-5)) >= 1.6) & ((df_pre_kr['FearGreedIndex'] <= 42) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_%B'] <= 0.38) & (df_pre_kr['KOSPI_RSI7'] <= 48) & ((df_pre_kr['FearGreedIndex'] <= 36) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['VKOSPI_Pct'] >= 0.40) & (df_pre_kr['VVIX_Pct'] >= 0.40), 
# [KR_DISABLED]         (140 / (df_pre_kr['KOSPI_RSI7'] + 1e-5) + df_pre_kr['K_DD_Pct'] * 2 >= 2.8) & (df_pre_kr['FGI_Pct'] <= 0.45) & (df_pre_kr['KOSPI_DD'] >= 0.04), 
# [KR_DISABLED]         (df_pre_kr['KOSPI_%B'] <= 0.36) & (df_pre_kr['KOSPI_RSI7'] <= 48) & ((df_pre_kr['FearGreedIndex'] <= 38) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['VKOSPI_Pct'] >= 0.40) & (df_pre_kr['VVIX_Pct'] >= 0.40), 
# [KR_DISABLED]         (100 / (df_pre_kr['KOSPI_RSI7'] + 1e-5) + df_pre_kr['K_DD_Pct'] * 2 >= 2.8) & (df_pre_kr['FGI_Pct'] <= 0.45) & (df_pre_kr['KOSPI_DD'] >= 0.04), 
# [KR_DISABLED]         (((75 - df_pre_kr['FearGreedIndex']) * (2.5 - df_pre_kr['KOSPI_%B'] * 1.5) >= 20) & (df_pre_kr['VVIX_Pct'] >= 0.32) & (df_pre_kr['K_DD_Pct'] >= 0.32) & (df_pre_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (((70 - df_pre_kr['FearGreedIndex']) * (2.5 - df_pre_kr['KOSPI_%B'] * 1.5) >= 16) & (df_pre_kr['VVIX_Pct'] >= 0.32) & (df_pre_kr['K_DD_Pct'] >= 0.32) & (df_pre_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (df_pre_kr['VKOSPI_Z'] * df_pre_kr['VVIX_Z'] >= 0.38) & ((df_pre_kr['FearGreedIndex'] <= 32) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.025), 
# [KR_DISABLED]         (df_pre_kr['VKOSPI_Z'] * df_pre_kr['VVIX_Z'] >= 0.45) & ((df_pre_kr['FearGreedIndex'] <= 32) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.04))) & (df_pre_kr['KOSPI_DD'] >= 0.025)
# [KR_DISABLED]     ]
# [KR_DISABLED]     df_pre_kr['multi_count'] = sum(cond.fillna(False).astype(int) for cond in all_conditions_kr)
# [KR_DISABLED] 
# [KR_DISABLED]     # KR Low Unified
# [KR_DISABLED]     v2_macro = (df_pre_kr['SKEW_Z'] > 0.8) | (df_pre_kr['HYG_RSI'] <= 22)
# [KR_DISABLED]     v2_micro = (df_pre_kr['MACD_Hist'] < -1.5) & (df_pre_kr['KOSPI_Slope10'] < -1.5)
# [KR_DISABLED]     c1_1_k = (v2_macro & v2_micro) | ((np.log(df_pre_kr['VVIX'] + 1e-5) * df_pre_kr['DD_Sq'] * 100 > 2.0) & (df_pre_kr['KOSPI_%B'] <= 0.01))
# [KR_DISABLED]     v2_liq = (df_pre_kr['Vol_Z'] > 1.8) | (df_pre_kr['HYG_RSI'] < 15)
# [KR_DISABLED]     v2_psy = (df_pre_kr['FearGreedIndex'] <= 15) | ((df_pre_kr['FearGreedIndex'] == 50) & (df_pre_kr['KOSPI_DD'] >= 0.06)) | (df_pre_kr['VKOSPI_Pct'] >= 0.94)
# [KR_DISABLED]     v2_dd = df_pre_kr['KOSPI_DD'] >= 0.07
# [KR_DISABLED]     c2_1_k = (v2_liq & v2_psy & v2_dd) | ((df_pre_kr['VVIX_Vel'].diff(3).fillna(0) > 6.0) & (df_pre_kr['KOSPI_RSI7'] <= 24) & (df_pre_kr['KOSPI_DD'] >= 0.05))
# [KR_DISABLED]     v2_grav = (df_pre_kr['KOSPI_Accel'] < -0.018) & (df_pre_kr['DD_Sq'] * df_pre_kr['VVIX'] > 2.0)
# [KR_DISABLED]     v2_vol = (df_pre_kr['KOSPI_%B'] < 0.01) & (df_pre_kr['Vol_Z'] > 1.8) & (df_pre_kr['HYG_RSI'] <= 20)
# [KR_DISABLED]     c3_1_k = (v2_grav | v2_vol) & (df_pre_kr['KOSPI_RSI14'] <= 35) & (df_pre_kr['KOSPI_DD'] >= 0.05)
# [KR_DISABLED]     v2_opt = (df_pre_kr['VVIX_Z'] > 2.0) | (df_pre_kr['VKOSPI_Pct'] > 0.90)
# [KR_DISABLED]     v2_rate = (df_pre_kr['TNX_ROC'] > 0.15) | (df_pre_kr['SKEW_Z'] > 1.8)
# [KR_DISABLED]     v2_tech = (df_pre_kr['KOSPI_RSI7'] <= 28) | (df_pre_kr['KOSPI_%B'] <= 0.03)
# [KR_DISABLED]     c4_1_k = (v2_opt | v2_rate) & v2_tech & (df_pre_kr['KOSPI_DD'] >= 0.05) & ((df_pre_kr['FearGreedIndex'] <= 30) | (df_pre_kr['FearGreedIndex'] == 50))
# [KR_DISABLED]     c_all_1_k = ((c1_1_k.astype(int) + c2_1_k.astype(int) + c3_1_k.astype(int) + c4_1_k.astype(int)) >= 4)
# [KR_DISABLED]     ke2_k = 0.5 * np.maximum(df_pre_kr['Vol_Z'], 0.1) * (np.abs(df_pre_kr['KOSPI_Vel']) * 100)**2
# [KR_DISABLED]     pe2_k = df_pre_kr['VKOSPI'] * (df_pre_kr['KOSPI_DD'] * 100)
# [KR_DISABLED]     c2_2_k = (ke2_k*0.5 > pe2_k) & (df_pre_kr['Vol_Z'] > -0.2) & (df_pre_kr['KOSPI_%B'] <= 0.25)
# [KR_DISABLED]     phase2_k = np.sin((df_pre_kr['FGI_Proxy'] / 100) * np.pi) 
# [KR_DISABLED]     c4_2_k = (phase2_k < 0.05) & (df_pre_kr['KOSPI_Vel'] < -0.015) & (df_pre_kr['VKOSPI_Z'] > 0.8)
# [KR_DISABLED]     c_or_final_k = c_all_1_k | c2_2_k | c4_2_k
# [KR_DISABLED]     df_pre_kr['c_or_final_k'] = c_or_final_k
# [KR_DISABLED] 
# [KR_DISABLED]     _bottom_fgi_kr = (
# [KR_DISABLED]         ((df_pre_kr['FearGreedIndex'] <= 9) & (df_pre_kr['VKOSPI'] >= 26)) |
# [KR_DISABLED]         ((df_pre_kr['FearGreedIndex'] >= 10) & (df_pre_kr['FearGreedIndex'] <= 19) & (df_pre_kr['VKOSPI'] >= 22)) |
# [KR_DISABLED]         ((df_pre_kr['FearGreedIndex'] >= 20) & (df_pre_kr['FearGreedIndex'] <= 29) & (df_pre_kr['VKOSPI'] >= 18)) |
# [KR_DISABLED]         ((df_pre_kr['FearGreedIndex'] >= 30) & (df_pre_kr['FearGreedIndex'] <= 39) & (df_pre_kr['VKOSPI'] >= 14))
# [KR_DISABLED]     )
# [KR_DISABLED]     _bottom_slope_kr = (
# [KR_DISABLED]         (df_pre_kr['슬로프10일합'] <= -15) | (df_pre_kr['슬로프20일합'] <= -20) |
# [KR_DISABLED]         (df_pre_kr['슬로프30일합'] <= -25) | (df_pre_kr['슬로프40일합'] <= -30) |
# [KR_DISABLED]         (df_pre_kr['슬로프50일합'] <= -35) | (df_pre_kr['슬로프60일합'] <= -40) |
# [KR_DISABLED]         (df_pre_kr['슬로프70일합'] <= -45)
# [KR_DISABLED]     )
# [KR_DISABLED]     _bottom_multi_kr = df_pre_kr['multi_count'] >= 1
# [KR_DISABLED]     is_bottom_day_kr = (_bottom_fgi_kr | _bottom_slope_kr | _bottom_multi_kr).reindex(df_kr.index).fillna(False)
# [KR_DISABLED]     _rolling_max_kr = df_kr['KOSPI'].rolling(252, min_periods=1).max()
# [KR_DISABLED]     _drawdown_kr = (_rolling_max_kr - df_kr['KOSPI']) / _rolling_max_kr
# [KR_DISABLED]     _local_min_kr = df_kr['KOSPI'].rolling(41, center=True, min_periods=1).min()
# [KR_DISABLED]     is_actual_bottom_kr = (df_kr['KOSPI'] <= _local_min_kr * 1.03) & (_drawdown_kr >= 0.05)
# [KR_DISABLED]     is_any_bottom_kr = (is_bottom_day_kr | is_actual_bottom_kr).reindex(df_kr.index).fillna(False)
# [KR_DISABLED]     _not_bottom_kr = ~is_any_bottom_kr.reindex(df_kr.index).fillna(False)
# [KR_DISABLED]     
# [KR_DISABLED]     df_top_kr = df_pre_kr.copy()
# [KR_DISABLED]     _nb_top_kr = _not_bottom_kr.reindex(df_top_kr.index).fillna(True)
# [KR_DISABLED]     df_top_kr['KOSPI_Low252'] = df_top_kr['KOSPI'].rolling(252, min_periods=1).min()
# [KR_DISABLED]     df_top_kr['KOSPI_RU'] = (df_top_kr['KOSPI'] - df_top_kr['KOSPI_Low252']) / (df_top_kr['KOSPI_Low252'] + 1e-10)
# [KR_DISABLED]     df_top_kr['RU_Pct'] = df_top_kr['KOSPI_RU'].rolling(252, min_periods=60).rank(pct=True)
# [KR_DISABLED]     
# [KR_DISABLED]     df_top_kr['KOSPI_20H'] = df_top_kr['KOSPI'].rolling(20).max()
# [KR_DISABLED]     df_top_kr['RSI7_20H_kr'] = df_top_kr['KOSPI_RSI7'].rolling(20).max()
# [KR_DISABLED]     df_top_kr['RSI_Div'] = (df_top_kr['KOSPI'] >= df_top_kr['KOSPI_20H'] * 0.99) & (df_top_kr['KOSPI_RSI7'] < df_top_kr['RSI7_20H_kr'] - 5)
# [KR_DISABLED] 
# [KR_DISABLED]     top_multi_conditions_list_kr = [
# [KR_DISABLED]         (df_top_kr['KOSPI_%B'] * (df_top_kr['HYG_RSI'] / 100) >= 0.50) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex']) / (df_top_kr['VKOSPI'] + 1e-10) >= 3.0) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['FearGreedIndex'] - 50) / 20 + (df_top_kr['KOSPI_RSI'] - 50) / 15 + (df_top_kr['KOSPI_%B'] - 0.5) / 0.25 - df_top_kr['VKOSPI_Z']) >= 1.5) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_%B'] >= 0.85) & (df_top_kr['FearGreedIndex'] >= 50) & (df_top_kr['VKOSPI'] <= 20)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_%B'] >= 0.90) & (df_top_kr['FearGreedIndex'] >= 50)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['슬로프10일합'] >= 20) & (df_top_kr['VKOSPI'] <= 18) & (df_top_kr['FearGreedIndex'] >= 50)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['슬로프40일합'] >= 35) & (df_top_kr['FearGreedIndex'] >= 50) & (df_top_kr['KOSPI_%B'] >= 0.80)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['HYG_RSI'] >= 60) & (df_top_kr['VKOSPI'] <= 18)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] >= 60) & (df_top_kr['VKOSPI'] <= 19) & (df_top_kr['HYG_RSI'] >= 55)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['슬로프5일합'] >= 15) & (df_top_kr['KOSPI_RSI'] >= 60) & (df_top_kr['VKOSPI'] <= 19)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_RSI7'] >= 75) & (df_top_kr['FearGreedIndex'] >= 45)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_RSI7'] >= 70) & (df_top_kr['FearGreedIndex'] >= 50)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_RSI7'] >= 65) & (df_top_kr['FearGreedIndex'] >= 50)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_RSI7'] >= 60) & (df_top_kr['FearGreedIndex'] >= 50)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VVIX_Z'] <= -0.8) & (df_top_kr['FearGreedIndex'] >= 55)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VVIX_Z'] <= -0.4) & (df_top_kr['FearGreedIndex'] >= 50)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VVIX_Pct'] <= 0.35) & (df_top_kr['FearGreedIndex'] >= 60)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VVIX_Pct'] <= 0.40) & (df_top_kr['KOSPI_RSI7'] >= 60)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'].diff(7) >= 8) & (df_top_kr['VKOSPI_Pct'] <= 0.45)) & _not_bottom_kr,
# [KR_DISABLED]         
# [KR_DISABLED]         # 적중집중 반전 10개
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 45) & (df_top_kr['VVIX_Pct'] <= 0.55)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 38) & (df_top_kr['VVIX_Pct'] <= 0.60)) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / (df_top_kr['VVIX'] + 1e-5)) >= 0.60) & (df_top_kr['FearGreedIndex'] >= 50) & (df_top_kr['KOSPI_RU'] >= 0.15)) & _not_bottom_kr,
# [KR_DISABLED]         (((1000 / (df_top_kr['VKOSPI'] * df_top_kr['VVIX'] + 1e-5)) >= 0.5) & (df_top_kr['FearGreedIndex'] >= 60) & (df_top_kr['KOSPI_RU'] >= 0.12)) & _not_bottom_kr,
# [KR_DISABLED]         (((1000 / (df_top_kr['VKOSPI'] * df_top_kr['VVIX'] + 1e-5)) >= 0.5) & (df_top_kr['FearGreedIndex'] >= 60) & (df_top_kr['KOSPI_RU'] >= 0.15)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 40) & (df_top_kr['VVIX_Pct'] <= 0.55)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 30) & (df_top_kr['VVIX_Pct'] <= 0.60)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 45) & (df_top_kr['VVIX_Pct'] <= 0.40)) & _not_bottom_kr,
# [KR_DISABLED]         ((np.log(np.maximum(-df_top_kr['VVIX_Z'] + 5.0, 1e-5)) * (1 - df_top_kr['VKOSPI_Pct']) >= 0.7) & (df_top_kr['FearGreedIndex'] >= 55) & (df_top_kr['KOSPI_%B'] >= 0.70)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_RSI7'] >= 60) & (df_top_kr['VKOSPI_Pct'] <= 0.40)) & _not_bottom_kr,
# [KR_DISABLED]         
# [KR_DISABLED]         # 균형집중 반전 10개
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / (df_top_kr['VVIX'] + 1e-5)) >= 0.55) & (df_top_kr['FearGreedIndex'] >= 45) & (df_top_kr['KOSPI_RU'] >= 0.15)) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / (df_top_kr['VVIX'] + 1e-5)) >= 0.45) & (df_top_kr['FearGreedIndex'] >= 50) & (df_top_kr['KOSPI_RU'] >= 0.15)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_%B'] >= 0.80) & (df_top_kr['KOSPI_RSI7'] >= 55) & (df_top_kr['FearGreedIndex'] >= 45) & (df_top_kr['VKOSPI_Pct'] <= 0.50) & (df_top_kr['VVIX_Pct'] <= 0.60)) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / 100) + df_top_kr['RU_Pct'] * 3 >= 1.8) & (df_top_kr['FGI_Pct'] >= 0.45)) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / 100) + df_top_kr['RU_Pct'] * 4 >= 2.2) & (df_top_kr['FGI_Pct'] >= 0.45)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_%B'] >= 0.75) & (df_top_kr['KOSPI_RSI7'] >= 55) & (df_top_kr['FearGreedIndex'] >= 50) & (df_top_kr['VKOSPI_Pct'] <= 0.50) & (df_top_kr['VVIX_Pct'] <= 0.60)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 40) & (df_top_kr['VVIX_Pct'] <= 0.60) & (df_top_kr['RU_Pct'] >= 0.50)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 48) & (df_top_kr['VVIX_Pct'] <= 0.60) & (df_top_kr['RU_Pct'] >= 0.30)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VKOSPI_Z'] * df_top_kr['VVIX_Z'] >= 0.3) & (df_top_kr['FearGreedIndex'] >= 55) & (df_top_kr['KOSPI_RU'] >= 0.15)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VKOSPI_Z'] * df_top_kr['VVIX_Z'] >= 0.4) & (df_top_kr['FearGreedIndex'] >= 58) & (df_top_kr['KOSPI_RU'] >= 0.15)) & _not_bottom_kr,
# [KR_DISABLED]         
# [KR_DISABLED]         # 포착집중 반전 10개
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / (df_top_kr['VVIX'] + 1e-5)) >= 0.45) & (df_top_kr['FearGreedIndex'] >= 42) & (df_top_kr['KOSPI_RU'] >= 0.12)) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / (df_top_kr['VVIX'] + 1e-5)) >= 0.50) & (df_top_kr['FearGreedIndex'] >= 40) & (df_top_kr['KOSPI_RU'] >= 0.12)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_%B'] >= 0.70) & (df_top_kr['KOSPI_RSI7'] >= 45) & (df_top_kr['FearGreedIndex'] >= 42) & (df_top_kr['VKOSPI_Pct'] <= 0.65) & (df_top_kr['VVIX_Pct'] <= 0.65)) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / 100) + df_top_kr['RU_Pct'] * 2 >= 1.3) & (df_top_kr['FGI_Pct'] >= 0.40)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['KOSPI_%B'] >= 0.72) & (df_top_kr['KOSPI_RSI7'] >= 45) & (df_top_kr['FearGreedIndex'] >= 40) & (df_top_kr['VKOSPI_Pct'] <= 0.65) & (df_top_kr['VVIX_Pct'] <= 0.65)) & _not_bottom_kr,
# [KR_DISABLED]         (((df_top_kr['KOSPI_RSI7'] / 100) + df_top_kr['RU_Pct'] * 2 >= 1.0) & (df_top_kr['FGI_Pct'] >= 0.40)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 28) & (df_top_kr['VVIX_Pct'] <= 0.75) & (df_top_kr['RU_Pct'] >= 0.30)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['FearGreedIndex'] * df_top_kr['KOSPI_%B'] >= 32) & (df_top_kr['VVIX_Pct'] <= 0.75) & (df_top_kr['RU_Pct'] >= 0.30)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VKOSPI_Z'] * df_top_kr['VVIX_Z'] >= 0.15) & (df_top_kr['FearGreedIndex'] >= 50) & (df_top_kr['KOSPI_RU'] >= 0.12)) & _not_bottom_kr,
# [KR_DISABLED]         ((df_top_kr['VKOSPI_Z'] * df_top_kr['VVIX_Z'] >= 0.25) & (df_top_kr['FearGreedIndex'] >= 50) & (df_top_kr['KOSPI_RU'] >= 0.12)) & _not_bottom_kr
# [KR_DISABLED]     ]
# [KR_DISABLED]     df_top_kr['top_multi_count'] = sum(cond.fillna(False).astype(int) for cond in top_multi_conditions_list_kr)
# [KR_DISABLED] 
# [KR_DISABLED]     energy_top_kr = (df_top_kr['FearGreedIndex']/100) * df_top_kr['KOSPI_%B'] * (df_top_kr['KOSPI_RSI7']/100)
# [KR_DISABLED]     c_top_1_kr = ((energy_top_kr >= 0.75) & (df_top_kr['VKOSPI_Pct'] <= 0.15)) & _nb_top_kr
# [KR_DISABLED]     c_top_2_kr = ((df_top_kr['RSI_Div']) & (df_top_kr['KOSPI_RU'] >= 0.65)) & _nb_top_kr
# [KR_DISABLED]     c_top_3_kr = ((df_top_kr['MACD_Hist'].diff() < 0) & (df_top_kr['MACD_Hist'] > 0) & (df_top_kr['KOSPI_%B'] >= 0.95) & (df_top_kr['VKOSPI_Pct'] <= 0.15)) & _nb_top_kr
# [KR_DISABLED]     c_top_4_kr = ((df_top_kr['SKEW'] >= 155) & (df_top_kr['VKOSPI'] <= 14) & (df_top_kr['KOSPI_RSI7'] >= 72)) & _nb_top_kr
# [KR_DISABLED]     c_top_all_kr = c_top_1_kr | c_top_2_kr | c_top_3_kr | c_top_4_kr
# [KR_DISABLED] 
# [KR_DISABLED]     res = {}
# [KR_DISABLED]     
# [KR_DISABLED]     def to_rgba5_and_fg(hex_color):
# [KR_DISABLED]         if not hex_color or hex_color == "": return "", ""
# [KR_DISABLED]         h = hex_color.lstrip('#')
# [KR_DISABLED]         r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
# [KR_DISABLED]         bg = f"rgba({r}, {g}, {b}, 1.0)"
# [KR_DISABLED]         fg = hex_color 
# [KR_DISABLED]         return bg, fg
# [KR_DISABLED] 
# [KR_DISABLED]     def get_cnt_color(cnt):
# [KR_DISABLED]         colors = {
# [KR_DISABLED]             1: '#D50000',
# [KR_DISABLED]             2: '#EF6C00',
# [KR_DISABLED]             3: '#FBC02D',
# [KR_DISABLED]             4: '#4CAF50',
# [KR_DISABLED]             5: '#81D4FA',
# [KR_DISABLED]             6: '#283593',
# [KR_DISABLED]             7: '#9C27B0'
# [KR_DISABLED]     }
# [KR_DISABLED]         c = colors.get(min(max(1, int(cnt)), 7), '#9C27B0')
# [KR_DISABLED]         return to_rgba5_and_fg(c)
# [KR_DISABLED] 
# [KR_DISABLED]     # 1. us_low_panic
# [KR_DISABLED]     fgi_us = float(df['FearGreedIndex'].iloc[-1])
# [KR_DISABLED]     vix_us = float(df['VIX'].iloc[-1])
# [KR_DISABLED]     fv5_us = (fgi_us - vix_us) / 5.0
# [KR_DISABLED]     us_low_panic = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED]     if fv5_us <= -4.9:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#9C27B0') # 보라색
# [KR_DISABLED]         us_low_panic = {"detected": True, "items": [(f"FV5 {fv5_us:.2f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif fv5_us <= -4.2:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#283593') # 남색
# [KR_DISABLED]         us_low_panic = {"detected": True, "items": [(f"FV5 {fv5_us:.2f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif fv5_us <= -3.5:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#81D4FA') # 하늘색
# [KR_DISABLED]         us_low_panic = {"detected": True, "items": [(f"FV5 {fv5_us:.2f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif fv5_us <= -2.8:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#4CAF50') # 초록색
# [KR_DISABLED]         us_low_panic = {"detected": True, "items": [(f"FV5 {fv5_us:.2f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif fv5_us <= -2.1:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#FBC02D') # 노란색
# [KR_DISABLED]         us_low_panic = {"detected": True, "items": [(f"FV5 {fv5_us:.2f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif fv5_us <= -1.4:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#EF6C00') # 주황색
# [KR_DISABLED]         us_low_panic = {"detected": True, "items": [(f"FV5 {fv5_us:.2f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif fv5_us <= -0.7:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#D50000') # 빨간색
# [KR_DISABLED]         us_low_panic = {"detected": True, "items": [(f"FV5 {fv5_us:.2f}", fg)], "bg_color": bg}
# [KR_DISABLED]     res["us_low_panic"] = us_low_panic
# [KR_DISABLED] 
# [KR_DISABLED]     # 2. us_low_slope
# [KR_DISABLED]     SLOPE_BOTTOM_CHARTS_NEW = [(10, '신규슬로프10일합', -15), (20, '신규슬로프20일합', -20), (30, '신규슬로프30일합', -25), (40, '신규슬로프40일합', -30), (50, '신규슬로프50일합', -35), (60, '신규슬로프60일합', -40), (70, '신규슬로프70일합', -45)]
# [KR_DISABLED]     detected_us_low_slope = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_BOTTOM_CHARTS_NEW:
# [KR_DISABLED]         if df[sc_col].iloc[-1] <= th:
# [KR_DISABLED]             val_diff_pct = (th - df[sc_col].iloc[-1]) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_us_low_slope.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_us_low_slope:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_us_low_slope))
# [KR_DISABLED]         res["us_low_slope"] = {"detected": True, "items": detected_us_low_slope, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_low_slope"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 3. us_low_slope_test
# [KR_DISABLED]     SLOPE_BOTTOM_CHARTS_TEST = [(10, '테스트_슬로프10일합', -15), (20, '테스트_슬로프20일합', -20), (30, '테스트_슬로프30일합', -25), (40, '테스트_슬로프40일합', -30), (50, '테스트_슬로프50일합', -35), (60, '테스트_슬로프60일합', -40), (70, '테스트_슬로프70일합', -45)]
# [KR_DISABLED]     detected_us_low_slope_test = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_BOTTOM_CHARTS_TEST:
# [KR_DISABLED]         if df[sc_col].iloc[-1] <= th:
# [KR_DISABLED]             val_diff_pct = (th - df[sc_col].iloc[-1]) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_us_low_slope_test.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_us_low_slope_test:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_us_low_slope_test))
# [KR_DISABLED]         res["us_low_slope_test"] = {"detected": True, "items": detected_us_low_slope_test, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_low_slope_test"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 4. us_low_multi
# [KR_DISABLED]     cnt_us_low_multi = int(df_pre['multi_count'].iloc[-1])
# [KR_DISABLED]     if cnt_us_low_multi >= 1:
# [KR_DISABLED]         c = '#D50000' if cnt_us_low_multi <= 7 else '#EF6C00' if cnt_us_low_multi <= 14 else '#FBC02D' if cnt_us_low_multi <= 21 else '#4CAF50' if cnt_us_low_multi <= 28 else '#81D4FA' if cnt_us_low_multi <= 35 else '#283593' if cnt_us_low_multi <= 42 else '#9C27B0'
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg(c)
# [KR_DISABLED]         res["us_low_multi"] = {"detected": True, "items": [(f"{cnt_us_low_multi}개", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_low_multi"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 5. us_low_unified
# [KR_DISABLED]     if df_pre['c_or_final'].iloc[-1]:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#9C27B0')
# [KR_DISABLED]         res["us_low_unified"] = {"detected": True, "items": [("감지", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_low_unified"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 6. us_low_gamma_hybrid
# [KR_DISABLED]     score_b_us = df['Score_Bottom'].iloc[-1]
# [KR_DISABLED]     if score_b_us >= 14.0:
# [KR_DISABLED]         stage = int(score_b_us - 13)
# [KR_DISABLED]         bg, fg = get_cnt_color(stage)
# [KR_DISABLED]         res["us_low_gamma_hybrid"] = {"detected": True, "items": [(f"{stage}단계", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_low_gamma_hybrid"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 7. us_high_panic
# [KR_DISABLED]     detected_us_high_panic = []
# [KR_DISABLED]     nb_us_top = _not_bottom.iloc[-1]
# [KR_DISABLED]     SLOPE_FV5_HIGH_CHARTS = [(10, 'FV5_슬로프10일합', 4.08), (20, 'FV5_슬로프20일합', 5.88), (30, 'FV5_슬로프30일합', 6.18), (40, 'FV5_슬로프40일합', 6.6), (50, 'FV5_슬로프50일합', 6.24), (60, 'FV5_슬로프60일합', 6.78), (70, 'FV5_슬로프70일합', 7.38)]
# [KR_DISABLED]     for days, sc_col, th in SLOPE_FV5_HIGH_CHARTS:
# [KR_DISABLED]         if df[sc_col].iloc[-1] >= th and nb_us_top:
# [KR_DISABLED]             val_diff_pct = (df[sc_col].iloc[-1] - th) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_us_high_panic.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_us_high_panic:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_us_high_panic))
# [KR_DISABLED]         res["us_high_panic"] = {"detected": True, "items": detected_us_high_panic, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_high_panic"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 8. us_high_slope
# [KR_DISABLED]     SLOPE_TOP_CHARTS = [(10, '슬로프10일합', 29), (20, '슬로프20일합', 39), (30, '슬로프30일합', 46), (40, '슬로프40일합', 59), (50, '슬로프50일합', 75), (60, '슬로프60일합', 93), (70, '슬로프70일합', 109)]
# [KR_DISABLED]     detected_us_high_slope = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_TOP_CHARTS:
# [KR_DISABLED]         if df[sc_col].iloc[-1] >= th and nb_us_top:
# [KR_DISABLED]             val_diff_pct = (df[sc_col].iloc[-1] - th) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_us_high_slope.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_us_high_slope:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_us_high_slope))
# [KR_DISABLED]         res["us_high_slope"] = {"detected": True, "items": detected_us_high_slope, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_high_slope"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 9. us_high_slope_test
# [KR_DISABLED]     SLOPE_TOP_CHARTS_TEST = [(10, '테스트_슬로프10일합', 29), (20, '테스트_슬로프20일합', 39), (30, '테스트_슬로프30일합', 46), (40, '테스트_슬로프40일합', 59), (50, '테스트_슬로프50일합', 75), (60, '테스트_슬로프60일합', 93), (70, '테스트_슬로프70일합', 109)]
# [KR_DISABLED]     detected_us_high_slope_test = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_TOP_CHARTS_TEST:
# [KR_DISABLED]         if df[sc_col].iloc[-1] >= th and nb_us_top:
# [KR_DISABLED]             val_diff_pct = (df[sc_col].iloc[-1] - th) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_us_high_slope_test.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_us_high_slope_test:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_us_high_slope_test))
# [KR_DISABLED]         res["us_high_slope_test"] = {"detected": True, "items": detected_us_high_slope_test, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_high_slope_test"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 10. us_high_multi
# [KR_DISABLED]     cnt_us_high_multi = int(df_top['top_multi_count'].iloc[-1])
# [KR_DISABLED]     if cnt_us_high_multi >= 1:
# [KR_DISABLED]         c = '#D50000' if cnt_us_high_multi <= 7 else '#EF6C00' if cnt_us_high_multi <= 14 else '#FBC02D' if cnt_us_high_multi <= 21 else '#4CAF50' if cnt_us_high_multi <= 28 else '#81D4FA' if cnt_us_high_multi <= 35 else '#283593' if cnt_us_high_multi <= 42 else '#9C27B0'
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg(c)
# [KR_DISABLED]         res["us_high_multi"] = {"detected": True, "items": [(f"{cnt_us_high_multi}개", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_high_multi"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 11. us_high_unified
# [KR_DISABLED]     if c_top_all.iloc[-1]:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#9C27B0')
# [KR_DISABLED]         res["us_high_unified"] = {"detected": True, "items": [("감지", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_high_unified"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 12. us_high_gamma_hybrid
# [KR_DISABLED]     score_t_us = df['Score_Top'].iloc[-1]
# [KR_DISABLED]     if score_t_us >= 13.5:
# [KR_DISABLED]         stage = int((score_t_us - 13.0) * 2)
# [KR_DISABLED]         bg, fg = get_cnt_color(stage)
# [KR_DISABLED]         res["us_high_gamma_hybrid"] = {"detected": True, "items": [(f"{stage}단계", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["us_high_gamma_hybrid"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 13. us_mon_gamma_single
# [KR_DISABLED]     us_mon_gamma_single = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED]     if df['GammaPutCall_Bottom_Signal'].iloc[-1]:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#4CAF50')
# [KR_DISABLED]         us_mon_gamma_single = {"detected": True, "items": [("저점", fg)], "bg_color": bg}
# [KR_DISABLED]     elif df['GammaPutCall_Top_Signal'].iloc[-1]:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#D50000')
# [KR_DISABLED]         us_mon_gamma_single = {"detected": True, "items": [("고점", fg)], "bg_color": bg}
# [KR_DISABLED]     res["us_mon_gamma_single"] = us_mon_gamma_single
# [KR_DISABLED] 
# [KR_DISABLED]     # 14. kr_low_panic
# [KR_DISABLED]     fgi_kr = float(df_kr['FearGreedIndex'].iloc[-1])
# [KR_DISABLED]     vk_kr = float(df_kr['VKOSPI'].iloc[-1])
# [KR_DISABLED]     fv5_kr = (fgi_kr - vk_kr) / 5.0
# [KR_DISABLED]     pct_b_kr = float(df_kr['KOSPI_%B'].iloc[-1])
# [KR_DISABLED]     kr_low_panic = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED]     if ((fgi_kr <= 18) and (vk_kr >= 26)) or ((fgi_kr == 50) and (vk_kr >= 30) and (pct_b_kr <= 0.05)):
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#595959')
# [KR_DISABLED]         kr_low_panic = {"detected": True, "items": [(f"VK {vk_kr:.1f}", fg), (f"FGI {fgi_kr:.1f}", fg), (f"FV5 {fv5_kr:.1f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif (((fgi_kr >= 19) and (fgi_kr <= 25)) and (vk_kr >= 22)) or ((fgi_kr == 50) and (vk_kr >= 24) and (vk_kr < 30) and (pct_b_kr <= 0.10)):
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#D50000')
# [KR_DISABLED]         kr_low_panic = {"detected": True, "items": [(f"VK {vk_kr:.1f}", fg), (f"FGI {fgi_kr:.1f}", fg), (f"FV5 {fv5_kr:.1f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif (((fgi_kr >= 26) and (fgi_kr <= 32)) and (vk_kr >= 18)) or ((fgi_kr == 50) and (vk_kr >= 20) and (vk_kr < 24) and (pct_b_kr <= 0.20)):
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#FBC02D')
# [KR_DISABLED]         kr_low_panic = {"detected": True, "items": [(f"VK {vk_kr:.1f}", fg), (f"FGI {fgi_kr:.1f}", fg), (f"FV5 {fv5_kr:.1f}", fg)], "bg_color": bg}
# [KR_DISABLED]     elif (((fgi_kr >= 33) and (fgi_kr <= 40)) and (vk_kr >= 14)) or ((fgi_kr == 50) and (vk_kr >= 20) and (vk_kr < 24) and (pct_b_kr <= 0.20)):
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#4CAF50')
# [KR_DISABLED]         kr_low_panic = {"detected": True, "items": [(f"VK {vk_kr:.1f}", fg), (f"FGI {fgi_kr:.1f}", fg), (f"FV5 {fv5_kr:.1f}", fg)], "bg_color": bg}
# [KR_DISABLED]     res["kr_low_panic"] = kr_low_panic
# [KR_DISABLED] 
# [KR_DISABLED]     # 15. kr_low_slope
# [KR_DISABLED]     SLOPE_BOTTOM_CHARTS_KR = [(10, '슬로프10일합', -90), (20, '슬로프20일합', -140), (30, '슬로프30일합', -170), (40, '슬로프40일합', -200), (50, '슬로프50일합', -230), (60, '슬로프60일합', -260), (70, '슬로프70일합', -290)]
# [KR_DISABLED]     detected_kr_low_slope = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_BOTTOM_CHARTS_KR:
# [KR_DISABLED]         if df_kr[sc_col].iloc[-1] <= th:
# [KR_DISABLED]             val_diff_pct = (th - df_kr[sc_col].iloc[-1]) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_kr_low_slope.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_kr_low_slope:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_kr_low_slope))
# [KR_DISABLED]         res["kr_low_slope"] = {"detected": True, "items": detected_kr_low_slope, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_low_slope"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 16. kr_low_slope_test
# [KR_DISABLED]     SLOPE_BOTTOM_CHARTS_TEST_KR = [(10, '테스트_슬로프10일합', -90), (20, '테스트_슬로프20일합', -140), (30, '테스트_슬로프30일합', -170), (40, '테스트_슬로프40일합', -200), (50, '테스트_슬로프50일합', -230), (60, '테스트_슬로프60일합', -260), (70, '테스트_슬로프70일합', -290)]
# [KR_DISABLED]     detected_kr_low_slope_test = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_BOTTOM_CHARTS_TEST_KR:
# [KR_DISABLED]         if df_kr[sc_col].iloc[-1] <= th:
# [KR_DISABLED]             val_diff_pct = (th - df_kr[sc_col].iloc[-1]) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_kr_low_slope_test.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_kr_low_slope_test:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_kr_low_slope_test))
# [KR_DISABLED]         res["kr_low_slope_test"] = {"detected": True, "items": detected_kr_low_slope_test, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_low_slope_test"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 17. kr_low_multi
# [KR_DISABLED]     cnt_kr_low_multi = int(df_pre_kr['multi_count'].iloc[-1])
# [KR_DISABLED]     if cnt_kr_low_multi >= 1:
# [KR_DISABLED]         c = '#D50000' if cnt_kr_low_multi <= 7 else '#EF6C00' if cnt_kr_low_multi <= 14 else '#FBC02D' if cnt_kr_low_multi <= 21 else '#4CAF50' if cnt_kr_low_multi <= 28 else '#81D4FA' if cnt_kr_low_multi <= 35 else '#283593' if cnt_kr_low_multi <= 42 else '#9C27B0'
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg(c)
# [KR_DISABLED]         res["kr_low_multi"] = {"detected": True, "items": [(f"{cnt_kr_low_multi}개", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_low_multi"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 18. kr_low_unified
# [KR_DISABLED]     if c_or_final_k.iloc[-1]:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#9C27B0')
# [KR_DISABLED]         res["kr_low_unified"] = {"detected": True, "items": [("감지", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_low_unified"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 19. kr_high_panic
# [KR_DISABLED]     SLOPE_FV5_HIGH_CHARTS_KR = [(10, 'FV5_슬로프10일합', 4.08), (20, 'FV5_슬로프20일합', 5.88), (30, 'FV5_슬로프30일합', 6.18), (40, 'FV5_슬로프40일합', 6.6), (50, 'FV5_슬로프50일합', 6.24), (60, 'FV5_슬로프60일합', 6.78), (70, 'FV5_슬로프70일합', 7.38)]
# [KR_DISABLED]     detected_kr_high_panic = []
# [KR_DISABLED]     nb_kr_top = _not_bottom_kr.iloc[-1]
# [KR_DISABLED]     for days, sc_col, th in SLOPE_FV5_HIGH_CHARTS_KR:
# [KR_DISABLED]         if df_kr[sc_col].iloc[-1] >= th and nb_kr_top:
# [KR_DISABLED]             val_diff_pct = (df_kr[sc_col].iloc[-1] - th) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_kr_high_panic.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_kr_high_panic:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_kr_high_panic))
# [KR_DISABLED]         res["kr_high_panic"] = {"detected": True, "items": detected_kr_high_panic, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_high_panic"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 20. kr_high_slope
# [KR_DISABLED]     SLOPE_TOP_CHARTS_KR = [(10, '슬로프10일합', 384), (20, '슬로프20일합', 702), (30, '슬로프30일합', 1069), (40, '슬로프40일합', 1754), (50, '슬로프50일합', 2078), (60, '슬로프60일합', 2574), (70, '슬로프70일합', 2959)]
# [KR_DISABLED]     detected_kr_high_slope = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_TOP_CHARTS_KR:
# [KR_DISABLED]         if df_kr[sc_col].iloc[-1] >= th and nb_kr_top:
# [KR_DISABLED]             val_diff_pct = (df_kr[sc_col].iloc[-1] - th) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_kr_high_slope.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_kr_high_slope:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_kr_high_slope))
# [KR_DISABLED]         res["kr_high_slope"] = {"detected": True, "items": detected_kr_high_slope, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_high_slope"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 21. kr_high_slope_test
# [KR_DISABLED]     SLOPE_TOP_CHARTS_KR_TEST = [(10, '테스트_슬로프10일합', 384), (20, '테스트_슬로프20일합', 702), (30, '테스트_슬로프30일합', 1069), (40, '테스트_슬로프40일합', 1754), (50, '테스트_슬로프50일합', 2078), (60, '테스트_슬로프60일합', 2574), (70, '테스트_슬로프70일합', 2959)]
# [KR_DISABLED]     detected_kr_high_slope_test = []
# [KR_DISABLED]     for days, sc_col, th in SLOPE_TOP_CHARTS_KR_TEST:
# [KR_DISABLED]         if df_kr[sc_col].iloc[-1] >= th and nb_kr_top:
# [KR_DISABLED]             val_diff_pct = (df_kr[sc_col].iloc[-1] - th) / abs(th) if th != 0 else 0
# [KR_DISABLED]             if 0.0 <= val_diff_pct <= 0.40: color = '#4CAF50'
# [KR_DISABLED]             elif 0.40 < val_diff_pct <= 0.60: color = '#FBC02D'
# [KR_DISABLED]             elif 0.60 < val_diff_pct <= 0.80: color = '#D50000'
# [KR_DISABLED]             else: color = '#595959'
# [KR_DISABLED]             detected_kr_high_slope_test.append((f"{days}일합", color))
# [KR_DISABLED]     if detected_kr_high_slope_test:
# [KR_DISABLED]         bg, _ = get_cnt_color(len(detected_kr_high_slope_test))
# [KR_DISABLED]         res["kr_high_slope_test"] = {"detected": True, "items": detected_kr_high_slope_test, "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_high_slope_test"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 22. kr_high_multi
# [KR_DISABLED]     cnt_kr_high_multi = int(df_top_kr['top_multi_count'].iloc[-1])
# [KR_DISABLED]     if cnt_kr_high_multi >= 1:
# [KR_DISABLED]         c = '#D50000' if cnt_kr_high_multi <= 7 else '#EF6C00' if cnt_kr_high_multi <= 14 else '#FBC02D' if cnt_kr_high_multi <= 21 else '#4CAF50' if cnt_kr_high_multi <= 28 else '#81D4FA' if cnt_kr_high_multi <= 35 else '#283593' if cnt_kr_high_multi <= 42 else '#9C27B0'
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg(c)
# [KR_DISABLED]         res["kr_high_multi"] = {"detected": True, "items": [(f"{cnt_kr_high_multi}개", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_high_multi"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     # 23. kr_high_unified
# [KR_DISABLED]     if c_top_all_kr.iloc[-1]:
# [KR_DISABLED]         bg, fg = to_rgba5_and_fg('#9C27B0')
# [KR_DISABLED]         res["kr_high_unified"] = {"detected": True, "items": [("감지", fg)], "bg_color": bg}
# [KR_DISABLED]     else:
# [KR_DISABLED]         res["kr_high_unified"] = {"detected": False, "items": [], "bg_color": ""}
# [KR_DISABLED] 
# [KR_DISABLED]     return res
# [KR_DISABLED] 
# [KR_DISABLED] def update_detection_history(df, df_kr):
# [KR_DISABLED]     signals = calculate_latest_signals(df, df_kr)
# [KR_DISABLED]     has_active_signal = any(v['detected'] for v in signals.values())
# [KR_DISABLED]     if not has_active_signal:
# [KR_DISABLED]         return
# [KR_DISABLED] 
# [KR_DISABLED]     us_date_str = str(df.index[-1])[:10]
# [KR_DISABLED]     import pytz
# [KR_DISABLED]     now_kr = datetime.datetime.now(pytz.timezone('Asia/Seoul'))
# [KR_DISABLED]     last_date_str = now_kr.strftime('%Y-%m-%d')
# [KR_DISABLED]     current_time_str = now_kr.strftime('%H:%M:%S')
# [KR_DISABLED] 
# [KR_DISABLED]     history_file = os.path.join(os.path.dirname(__file__), "detection_history.json")
# [KR_DISABLED]     history = []
# [KR_DISABLED]     if os.path.exists(history_file):
# [KR_DISABLED]         try:
# [KR_DISABLED]             with open(history_file, 'r', encoding='utf-8') as f:
# [KR_DISABLED]                 history = json.load(f)
# [KR_DISABLED]         except Exception:
# [KR_DISABLED]             history = []
# [KR_DISABLED] 
# [KR_DISABLED]     # 직전 기록과 색깔 및 내용(텍스트) 완벽 비교 (JSON 직렬화 기반 100% 동일 검증)
# [KR_DISABLED]     if history:
# [KR_DISABLED]         latest = history[0]
# [KR_DISABLED]         prev_raw = latest.get("raw_signals", {})
# [KR_DISABLED]         try:
# [KR_DISABLED]             curr_str = json.dumps(signals, sort_keys=True)
# [KR_DISABLED]             prev_str = json.dumps(prev_raw, sort_keys=True)
# [KR_DISABLED]             if curr_str == prev_str:
# [KR_DISABLED]                 return
# [KR_DISABLED]         except Exception:
# [KR_DISABLED]             pass
# [KR_DISABLED] 
# [KR_DISABLED]     display_signals = signals
# [KR_DISABLED] 
# [KR_DISABLED]     new_record = {
# [KR_DISABLED]         "Date": last_date_str,
# [KR_DISABLED]         "Time": current_time_str,
# [KR_DISABLED]         "raw_signals": signals,
# [KR_DISABLED]         "display_signals": display_signals
# [KR_DISABLED]     }
# [KR_DISABLED]     history.insert(0, new_record)
# [KR_DISABLED]     history = history[:30]
# [KR_DISABLED] 
# [KR_DISABLED]     try:
# [KR_DISABLED]         with open(history_file, 'w', encoding='utf-8') as f:
# [KR_DISABLED]             json.dump(history, f, ensure_ascii=False, indent=2)
# [KR_DISABLED]     except Exception as e:
# [KR_DISABLED]         print("Error saving history:", e)
# [KR_DISABLED] 
# [KR_DISABLED] ROW_DEFINITIONS_DETAILED = [
# [KR_DISABLED]     ("us_low_panic", "미국", "저점", "공탐변동"),
# [KR_DISABLED]     ("us_low_slope", "미국", "저점", "슬로프합"),
# [KR_DISABLED]     ("us_low_slope_test", "미국", "저점", "기울기합"),
# [KR_DISABLED]     ("us_low_multi", "미국", "저점", "다중지표"),
# [KR_DISABLED]     ("us_low_unified", "미국", "저점", "통합지표"),
# [KR_DISABLED]     ("us_low_gamma_hybrid", "미국", "저점", "감마풋콜(혼합)"),
# [KR_DISABLED]     
# [KR_DISABLED]     ("us_high_panic", "미국", "고점", "공탐변동"),
# [KR_DISABLED]     ("us_high_slope", "미국", "고점", "슬로프합"),
# [KR_DISABLED]     ("us_high_slope_test", "미국", "고점", "기울기합"),
# [KR_DISABLED]     ("us_high_multi", "미국", "고점", "다중지표"),
# [KR_DISABLED]     ("us_high_unified", "미국", "고점", "통합지표"),
# [KR_DISABLED]     ("us_high_gamma_hybrid", "미국", "고점", "감마풋콜(혼합)"),
# [KR_DISABLED]     
# [KR_DISABLED]     ("us_mon_gamma_single", "미국", "모니터링", "감마풋콜(단독)"),
# [KR_DISABLED]     
# [KR_DISABLED]     ("kr_low_panic", "한국", "저점", "공탐변동"),
# [KR_DISABLED]     ("kr_low_slope", "한국", "저점", "슬로프합"),
# [KR_DISABLED]     ("kr_low_slope_test", "한국", "저점", "기울기합"),
# [KR_DISABLED]     ("kr_low_multi", "한국", "저점", "다중지표"),
# [KR_DISABLED]     ("kr_low_unified", "한국", "저점", "통합지표"),
# [KR_DISABLED]     
# [KR_DISABLED]     ("kr_high_panic", "한국", "고점", "공탐변동"),
# [KR_DISABLED]     ("kr_high_slope", "한국", "고점", "슬로프합"),
# [KR_DISABLED]     ("kr_high_slope_test", "한국", "고점", "기울기합"),
# [KR_DISABLED]     ("kr_high_multi", "한국", "고점", "다중지표"),
# [KR_DISABLED]     ("kr_high_unified", "한국", "고점", "통합지표")
# [KR_DISABLED] ]
# [KR_DISABLED] 
# [KR_DISABLED] def build_history_table(history):
# [KR_DISABLED]     if not history:
# [KR_DISABLED]         return "<div style='text-align: center; padding: 20px; color: #666;'>감지 이력이 없습니다.</div>"
# [KR_DISABLED]         
# [KR_DISABLED]     html = []
# [KR_DISABLED]     # Left-aligned wrapper with scrollbar if needed, table set to max-content to prevent resizing
# [KR_DISABLED]     html.append("<div style='display: flex; justify-content: flex-start; overflow-x: auto; width: 100%;'>")
# [KR_DISABLED]     html.append("<table style='border-collapse: collapse; text-align: center; vertical-align: middle; font-size: 11px; font-family: sans-serif; border: 1px solid #D1D5DB; width: max-content; margin-left: 0; margin-right: auto;'>")
# [KR_DISABLED]     
# [KR_DISABLED]     # Header styles
# [KR_DISABLED]     th_style = "background-color: #E5E7EB; color: #111827; font-weight: bold; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;"
# [KR_DISABLED]     th_time_style = "background-color: #E5E7EB; color: #111827; font-weight: bold; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;"
# [KR_DISABLED]     
# [KR_DISABLED]     # 1. Date row
# [KR_DISABLED]     html.append("<tr style='border-bottom: 1px solid #D1D5DB;'>")
# [KR_DISABLED]     html.append(f"<th colspan='3' style='{th_style}'>날짜</th>")
# [KR_DISABLED]     for rec in history:
# [KR_DISABLED]         html.append(f"<td style='background-color: #F3F4F6; color: #111827; font-weight: bold; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;'>{rec['Date']}</td>")
# [KR_DISABLED]     html.append("</tr>")
# [KR_DISABLED]     
# [KR_DISABLED]     # 2. Time row
# [KR_DISABLED]     html.append("<tr style='border-bottom: 1px solid #D1D5DB;'>")
# [KR_DISABLED]     html.append(f"<th colspan='3' style='{th_style}'>시간</th>")
# [KR_DISABLED]     for rec in history:
# [KR_DISABLED]         html.append(f"<td style='background-color: #F3F4F6; color: #111827; font-weight: bold; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;'>{rec['Time']}</td>")
# [KR_DISABLED]     html.append("</tr>")
# [KR_DISABLED]     
# [KR_DISABLED]     # Header cells for columns
# [KR_DISABLED]     html.append("<tr style='border-bottom: 1px solid #D1D5DB; background-color: #E5E7EB; color: #111827; font-weight: bold;'>")
# [KR_DISABLED]     html.append(f"<th style='{th_style} width: 50px;'>국가</th>")
# [KR_DISABLED]     html.append(f"<th style='{th_style} width: 60px;'>구분</th>")
# [KR_DISABLED]     html.append(f"<th style='{th_style} min-width: 110px;'>지표명</th>")
# [KR_DISABLED]     for rec in history:
# [KR_DISABLED]         html.append(f"<th style='{th_style} min-width: 90px;'>감지내용</th>")
# [KR_DISABLED]     html.append("</tr>")
# [KR_DISABLED]     
# [KR_DISABLED]     # Label styling
# [KR_DISABLED]     td_label_style = "background-color: #F9FAFB; color: #1F2937; font-weight: bold; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;"
# [KR_DISABLED]     td_indicator_style = "background-color: #F9FAFB; color: #4B5563; font-weight: normal; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;"
# [KR_DISABLED]     
# [KR_DISABLED]     # 3. Indicator rows
# [KR_DISABLED]     for idx, (key, country, category, label) in enumerate(ROW_DEFINITIONS_DETAILED):
# [KR_DISABLED]         html.append("<tr style='border-bottom: 1px solid #D1D5DB;'>")
# [KR_DISABLED]         
# [KR_DISABLED]         # Render "국가" (rowspan = 13 for 미국, rowspan = 10 for 한국)
# [KR_DISABLED]         if country == "미국" and idx == 0:
# [KR_DISABLED]             html.append(f"<td rowspan='13' style='{td_label_style}'>{country}</td>")
# [KR_DISABLED]         elif country == "한국" and idx == 13:
# [KR_DISABLED]             html.append(f"<td rowspan='10' style='{td_label_style}'>{country}</td>")
# [KR_DISABLED]             
# [KR_DISABLED]         # Render "구분"
# [KR_DISABLED]         if country == "미국":
# [KR_DISABLED]             if category == "저점" and idx == 0:
# [KR_DISABLED]                 html.append(f"<td rowspan='6' style='{td_label_style}'>{category}</td>")
# [KR_DISABLED]             elif category == "고점" and idx == 6:
# [KR_DISABLED]                 html.append(f"<td rowspan='6' style='{td_label_style}'>{category}</td>")
# [KR_DISABLED]             elif category == "모니터링" and idx == 12:
# [KR_DISABLED]                 html.append(f"<td style='{td_label_style}'>{category}</td>")
# [KR_DISABLED]         elif country == "한국":
# [KR_DISABLED]             if category == "저점" and idx == 13:
# [KR_DISABLED]                 html.append(f"<td rowspan='5' style='{td_label_style}'>{category}</td>")
# [KR_DISABLED]             elif category == "고점" and idx == 18:
# [KR_DISABLED]                 html.append(f"<td rowspan='5' style='{td_label_style}'>{category}</td>")
# [KR_DISABLED]                 
# [KR_DISABLED]         # Render "지표명" (bright background, dark text)
# [KR_DISABLED]         html.append(f"<td style='{td_indicator_style}'>{label}</td>")
# [KR_DISABLED]         
# [KR_DISABLED]         # Render values for each history check
# [KR_DISABLED]         for rec in history:
# [KR_DISABLED]             sig = rec.get("display_signals", {}).get(key, {"detected": False, "items": [], "bg_color": ""})
# [KR_DISABLED]             detected = sig.get("detected", False)
# [KR_DISABLED]             items = sig.get("items", [])
# [KR_DISABLED]             bg_color = sig.get("bg_color", "")
# [KR_DISABLED]             
# [KR_DISABLED]             if detected and bg_color:
# [KR_DISABLED]                 # Wrap each item in its specific color span, and join by <br> for line breaks
# [KR_DISABLED]                 spans = []
# [KR_DISABLED]                 for label_item, color_item in items:
# [KR_DISABLED]                     spans.append(f"<span style='color: {color_item}; font-weight: bold;'>{label_item}</span>")
# [KR_DISABLED]                 cell_content = "<br>".join(spans)
# [KR_DISABLED]                 style_str = f"background-color: {bg_color}; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;"
# [KR_DISABLED]             else:
# [KR_DISABLED]                 cell_content = ""
# [KR_DISABLED]                 style_str = "background-color: #FFFFFF; padding: 4px 6px; border: 1px solid #D1D5DB; text-align: center; vertical-align: middle; white-space: nowrap;"
# [KR_DISABLED]                 
# [KR_DISABLED]             html.append(f"<td style='{style_str}'>{cell_content}</td>")
# [KR_DISABLED]             
# [KR_DISABLED]         html.append("</tr>")
# [KR_DISABLED]         
# [KR_DISABLED]     html.append("</table>")
# [KR_DISABLED]     html.append("</div>")
# [KR_DISABLED]     return "".join(html)

with st.spinner('증분 캐시 데이터 확인 및 정예 지표 연산 중...'):
    df_raw = fetch_and_process_data()

_data_sig = (
    f"{len(df_raw)}_{df_raw.index[-1]}_{round(float(df_raw['QQQ'].iloc[-1]), 4)}"
    f"_{round(float(df_raw['SOXX'].iloc[-1]), 4) if 'SOXX' in df_raw.columns else 0}"
    if not df_raw.empty else "empty"
)
df_soxx_raw = compute_soxx_processed_data(df_raw, cache_sig=_data_sig)

# [단일 진실 원천(Single Source of Truth) 통합 연산 — 고속 캐싱으로 탭·기간 전환 0.05초 이내]
df, df_soxx, SUITE_QQQ_BOT, SUITE_QQQ_TOP, SUITE_SOXX_BOT, SUITE_SOXX_TOP = compute_all_4_suites_cached(
    df_raw, df_soxx_raw, cache_sig=_data_sig
)

if selected_country == "모니터링":
    df_kr = fetch_monitoring_kospi_fx()
    df_dram = update_and_get_dram_history()
    df_mon = fetch_monitoring_data_v2()
else:
    df_kr = pd.DataFrame()
    df_dram = None
    df_mon = pd.DataFrame()

# [KR_DISABLED]     df_kr = fetch_korean_market_data_v2(df)
# [KR_DISABLED]     df_dram = update_and_get_dram_history()
# [KR_DISABLED]     df_mon = fetch_monitoring_data_v2()
# [KR_DISABLED]     
# [KR_DISABLED]     if 'history_updated' not in st.session_state:
# [KR_DISABLED]         try:
# [KR_DISABLED]             update_detection_history(df, df_kr)
# [KR_DISABLED]         except Exception as e:
# [KR_DISABLED]             print("Error updating history:", e)
# [KR_DISABLED]         st.session_state['history_updated'] = True

# 탭 구성: 저점지표 / 고점지표 / 모니터링
# [KR_DISABLED] if selected_country == "요약":
# [KR_DISABLED]     summary_tabs = main_ui.tabs(['실시간감지', '미국저점', '미국고점', '한국저점', '한국고점', '백테스트'])
# [KR_DISABLED]     with summary_tabs[0]:
# [KR_DISABLED]         st.markdown("<h3 style='text-align:center;'>실시간 감지 이력 (최근 30회)</h3>", unsafe_allow_html=True)
# [KR_DISABLED]         st.markdown("<br>", unsafe_allow_html=True)
# [KR_DISABLED]         history_file = os.path.join(os.path.dirname(__file__), "detection_history.json")
# [KR_DISABLED]         history_data = []
# [KR_DISABLED]         if os.path.exists(history_file):
# [KR_DISABLED]             try:
# [KR_DISABLED]                 with open(history_file, 'r', encoding='utf-8') as f:
# [KR_DISABLED]                     history_data = json.load(f)
# [KR_DISABLED]             except:
# [KR_DISABLED]                 history_data = []
# [KR_DISABLED]         table_html = build_history_table(history_data)
# [KR_DISABLED]         st.markdown(table_html, unsafe_allow_html=True)
# [KR_DISABLED]         
# [KR_DISABLED]     with summary_tabs[1]:
# [KR_DISABLED]         st.markdown("<h3 style='text-align:center;'>📊 미국 저점지표 7대 감지표 요약</h3>", unsafe_allow_html=True)
# [KR_DISABLED]         st.markdown("<br>", unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]         items_usl = [
# [KR_DISABLED]             ("1. 미국저점 공탐변동", "summary_us_low_1_panic"),
# [KR_DISABLED]             ("2. 미국저점 슬로프합", "summary_us_low_2_slope"),
# [KR_DISABLED]             ("3. 미국저점 기울기합", "summary_us_low_3_slope_angle"),
# [KR_DISABLED]             ("4. 미국저점 다중지표", "summary_us_low_4_multi"),
# [KR_DISABLED]             ("5. 미국저점 통합지표", "summary_us_low_5_unified"),
# [KR_DISABLED]             ("6. 미국저점 감마풋콜 (단독)", "summary_us_low_6_gamma_single"),
# [KR_DISABLED]             ("7. 미국저점 감마풋콜 (혼합)", "summary_us_low_7_gamma_hybrid"),
# [KR_DISABLED]         ]
# [KR_DISABLED] 
# [KR_DISABLED]         for title, ss_key in items_usl:
# [KR_DISABLED]             st.markdown(f"<h4 style='color:#1F4E79;margin-bottom:4px;'>{title}</h4>", unsafe_allow_html=True)
# [KR_DISABLED]             if ss_key in st.session_state and st.session_state[ss_key]:
# [KR_DISABLED]                 st.markdown(st.session_state[ss_key], unsafe_allow_html=True)
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]             else:
# [KR_DISABLED]                 st.info(f"📊 아직 데이터가 로딩되지 않았습니다. 다른 탭을 클릭하거나 리런하면 실시간 감지표가 자동 표시됩니다.")
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     with summary_tabs[2]:
# [KR_DISABLED]         st.markdown("<h3 style='text-align:center;'>📊 미국 고점지표 7대 감지표 요약</h3>", unsafe_allow_html=True)
# [KR_DISABLED]         st.markdown("<br>", unsafe_allow_html=True)
# [KR_DISABLED]         items_ush = [
# [KR_DISABLED]             ("1. 미국고점 공탐변동", "summary_us_high_1_panic"),
# [KR_DISABLED]             ("2. 미국고점 슬로프합", "summary_us_high_2_slope"),
# [KR_DISABLED]             ("3. 미국고점 기울기합", "summary_us_high_3_slope_angle"),
# [KR_DISABLED]             ("4. 미국고점 다중지표", "summary_us_high_4_multi"),
# [KR_DISABLED]             ("5. 미국고점 통합지표", "summary_us_high_5_unified"),
# [KR_DISABLED]             ("6. 미국고점 감마풋콜 (단독)", "summary_us_high_6_gamma_single"),
# [KR_DISABLED]             ("7. 미국고점 감마풋콜 (혼합)", "summary_us_high_7_gamma_hybrid"),
# [KR_DISABLED]         ]
# [KR_DISABLED]         for title, ss_key in items_ush:
# [KR_DISABLED]             st.markdown(f"<h4 style='color:#1F4E79;margin-bottom:4px;'>{title}</h4>", unsafe_allow_html=True)
# [KR_DISABLED]             if ss_key in st.session_state and st.session_state[ss_key]:
# [KR_DISABLED]                 st.markdown(st.session_state[ss_key], unsafe_allow_html=True)
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]             else:
# [KR_DISABLED]                 st.info(f"📊 아직 데이터가 로딩되지 않았습니다. 다른 탭을 클릭하거나 리런하면 실시간 감지표가 자동 표시됩니다.")
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     with summary_tabs[3]:
# [KR_DISABLED]         st.markdown("<h3 style='text-align:center;'>📊 한국 저점지표 5대 감지표 요약</h3>", unsafe_allow_html=True)
# [KR_DISABLED]         st.markdown("<br>", unsafe_allow_html=True)
# [KR_DISABLED]         items_krl = [
# [KR_DISABLED]             ("1. 한국저점 공탐변동", "summary_kr_low_1_panic"),
# [KR_DISABLED]             ("2. 한국저점 슬로프합", "summary_kr_low_2_slope"),
# [KR_DISABLED]             ("3. 한국저점 기울기합", "summary_kr_low_3_slope_angle"),
# [KR_DISABLED]             ("4. 한국저점 다중지표", "summary_kr_low_4_multi"),
# [KR_DISABLED]             ("5. 한국저점 통합지표", "summary_kr_low_5_unified"),
# [KR_DISABLED]         ]
# [KR_DISABLED]         for title, ss_key in items_krl:
# [KR_DISABLED]             st.markdown(f"<h4 style='color:#1F4E79;margin-bottom:4px;'>{title}</h4>", unsafe_allow_html=True)
# [KR_DISABLED]             if ss_key in st.session_state and st.session_state[ss_key]:
# [KR_DISABLED]                 st.markdown(st.session_state[ss_key], unsafe_allow_html=True)
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]             else:
# [KR_DISABLED]                 st.info(f"📊 아직 데이터가 로딩되지 않았습니다. 다른 탭을 클릭하거나 리런하면 실시간 감지표가 자동 표시됩니다.")
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     with summary_tabs[4]:
# [KR_DISABLED]         st.markdown("<h3 style='text-align:center;'>📊 한국 고점지표 5대 감지표 요약</h3>", unsafe_allow_html=True)
# [KR_DISABLED]         st.markdown("<br>", unsafe_allow_html=True)
# [KR_DISABLED]         items_krh = [
# [KR_DISABLED]             ("1. 한국고점 공탐변동", "summary_kr_high_1_panic"),
# [KR_DISABLED]             ("2. 한국고점 슬로프합", "summary_kr_high_2_slope"),
# [KR_DISABLED]             ("3. 한국고점 기울기합", "summary_kr_high_3_slope_angle"),
# [KR_DISABLED]             ("4. 한국고점 다중지표", "summary_kr_high_4_multi"),
# [KR_DISABLED]             ("5. 한국고점 통합지표", "summary_kr_high_5_unified"),
# [KR_DISABLED]         ]
# [KR_DISABLED]         for title, ss_key in items_krh:
# [KR_DISABLED]             st.markdown(f"<h4 style='color:#1F4E79;margin-bottom:4px;'>{title}</h4>", unsafe_allow_html=True)
# [KR_DISABLED]             if ss_key in st.session_state and st.session_state[ss_key]:
# [KR_DISABLED]                 st.markdown(st.session_state[ss_key], unsafe_allow_html=True)
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]             else:
# [KR_DISABLED]                 st.info(f"📊 아직 데이터가 로딩되지 않았습니다. 다른 탭을 클릭하거나 리런하면 실시간 감지표가 자동 표시됩니다.")
# [KR_DISABLED]                 st.markdown("<div style='margin-bottom:1.5rem;'></div>", unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     with summary_tabs[5]:
# [KR_DISABLED]         st.markdown("<h3 style='text-align:center;'>📈 최적화 백테스트 (V3)</h3>", unsafe_allow_html=True)
# [KR_DISABLED]         st.markdown("<br>", unsafe_allow_html=True)
# [KR_DISABLED]         try:
# [KR_DISABLED]             report_path = os.path.join(os.path.dirname(__file__), "ultimate_report.md")
# [KR_DISABLED]             if os.path.exists(report_path):
# [KR_DISABLED]                 with open(report_path, "r", encoding="utf-8") as f:
# [KR_DISABLED]                     st.markdown(f.read(), unsafe_allow_html=True)
# [KR_DISABLED]             else:
# [KR_DISABLED]                 st.info("백테스트 결과 보고서를 생성 중이거나 찾을 수 없습니다.")
# [KR_DISABLED]         except Exception as e:
# [KR_DISABLED]             st.error(f"보고서 로드 중 오류 발생: {e}")
# [KR_DISABLED] 
# [KR_DISABLED]         st.stop()
# ==========================================
# TAB RENDER FUNCTIONS
# ==========================================
# ==========================================
# UNIFIED REAL-DATA LOG-SCALE TAB RENDERERS
# (100% Synchronized across 지표정리테스트, 7대지표 점수기반, 공탐변동, 슬로프합, 기울기합, 다중지표, 통합지표, 감마·다크풀)
# ==========================================

def _get_period_slice_and_y(df_src, asset_col):
    hd_all = [fmt_date_kor(d) for d in df_src.index]
    if active_period_days:
        target_dt = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
        det_idx = [i for i, d in enumerate(df_src.index) if d >= target_dt]
        start_i = det_idx[0] if det_idx else 0
        x_range = [start_i, len(hd_all) - 1] if det_idx else None
        sl = df_src[asset_col].iloc[start_i:] if det_idx else df_src[asset_col]
    else:
        start_i = 0
        x_range = None
        sl = df_src[asset_col]
    pmin, pmax = float(sl.min()), float(sl.max())
    y_range = [pmin * 0.95, pmax * 1.05]
    bar_h = float(df_src[asset_col].max()) * 1.2
    return hd_all, start_i, x_range, y_range, bar_h


def _render_7stage_signal_table(df_src, val_arr, stage_arr, title, row_label="점수", fmt_fn=None):
    TH_SIG = "border:1px solid #555;padding:2px 4px;text-align:center;vertical-align:middle;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;"
    TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;vertical-align:middle;font-size:0.55rem;white-space:nowrap;"
    det_idx = np.flatnonzero(stage_arr >= 1)[::-1][:100]
    if len(det_idx) == 0:
        return
    if fmt_fn is None:
        fmt_fn = lambda v: f"{int(round(v))}점"
    dates_cells = []
    vals_cells = []
    for i_dt in det_idx:
        lvl = int(stage_arr[i_dt])
        bg = qe.STAGE_HEX.get(lvl, "#D50000")
        dt_val = df_src.index[i_dt]
        dates_cells.append(f"<td style='background:{bg};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt_val)}</td>")
        vals_cells.append(f"<td style='color:{bg};font-weight:bold;{TD_SIG}'>{fmt_fn(val_arr[i_dt])}</td>")
    html_tbl = (
        f"<div style='margin:0 0 2px 0;'>"
        f"<div style='font-size:0.68rem;color:#1F4E79;font-weight:700;line-height:1.15;margin:0 0 1px 0;'>{title}</div>"
        f"<div style='overflow-x:auto;margin:0;'>"
        f"<table style='border-collapse:collapse;font-size:0.55rem;text-align:center;vertical-align:middle;margin:0 !important;'>"
        f"<tbody>"
        f"<tr><th style='{TH_SIG}'>날짜</th>{''.join(dates_cells)}</tr>"
        f"<tr><th style='{TH_SIG}'>{row_label}</th>{''.join(vals_cells)}</tr>"
        f"</tbody></table></div></div>"
    )
    st.markdown(html_tbl, unsafe_allow_html=True)


def _slice_bounds(series_list, start_i, floor_val=None, ceil_val=None, pad_pct=0.06):
    vals = []
    for s in series_list:
        arr = np.asarray(s, dtype=float)
        sl = arr[start_i:] if start_i < len(arr) else arr
        sl = sl[np.isfinite(sl)]
        if len(sl) > 0:
            vals.append(float(np.min(sl)))
            vals.append(float(np.max(sl)))
    lo = min(vals) if vals else 0.0
    hi = max(vals) if vals else 1.0
    span = max(hi - lo, 1e-6)
    lo -= span * pad_pct
    hi += span * pad_pct
    if floor_val is not None:
        lo = min(lo, float(floor_val)) if floor_val < 0 else float(floor_val)
    if ceil_val is not None:
        hi = max(hi, float(ceil_val))
    return lo, hi


def _finalize_standard_chart(
    fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
    y2_range=None, y2_band=None, stage_conds=None, y2_ticks=True, height=640, t_margin=24
):
    layout_cfg = COMMON_LAYOUT.copy()
    layout_cfg.pop("shapes", None)
    fig.update_layout(
        **layout_cfg,
        height=height,
        margin=dict(l=0, r=65, t=t_margin, b=42),
        showlegend=False,
        barmode="overlay",
        bargap=0,
    )
    if x_range:
        fig.update_xaxes(range=x_range, type="category", **crosshair_xaxis())
    else:
        fig.update_xaxes(type="category", **crosshair_xaxis())
    fig.update_yaxes(range=y_range, **crosshair_yaxis(), secondary_y=False)
    if y2_band is not None:
        fig.update_yaxes(**crosshair_yaxis(showticklabels=y2_ticks, **y2_band), secondary_y=True)
    elif y2_range is not None:
        fig.update_yaxes(**crosshair_yaxis(range=y2_range, showticklabels=y2_ticks, fixedrange=True), secondary_y=True)
    else:
        fig.update_yaxes(**crosshair_yaxis(showticklabels=y2_ticks, fixedrange=True), secondary_y=True)
    # Apply Rule 15 black borders BEFORE adding invisible overlay bar axes
    fig.update_xaxes(showline=True, linewidth=1, linecolor="black", mirror=True)
    fig.update_yaxes(showline=True, linewidth=1, linecolor="black", mirror=True)
    fig.update_annotations(font_size=10, yshift=6, yanchor="bottom")
    # Layer 0 (20~100%, back-most layer="below"): Detection bars strictly behind ALL other traces
    if stage_conds:
        qe.add_detection_bars_to_chart(fig, hd_all, stage_conds, get_color_hover, row=1, base_frac=0.20, top_frac=1.00)
    # Layer 1 (0~10%): Semi-transparent black Volume bars pinned at bottom 0~10%
    qe.add_volume_bars_to_chart(fig, df_src, hd_all, asset_col=asset_col, start_idx=start_i, max_frac=0.10)


def _format_sub_thresholds(sub, mode):
    """Format a single sub-indicator's 7 active thresholds into intuitive human-readable strings."""
    no = int(sub.get("no", 0))
    ths = sub.get("thresholds", [0.0] * 7)
    is_bottom = (mode == "bottom")
    if is_bottom and no in (1, 2):
        # Internally scored on -FV5 / -FV5_VXN -> convert back to actual FV5 <= value
        return [f"≤ {-float(t):.2f}" for t in ths]
    if is_bottom and 3 <= no <= 16:
        # Internally scored on -LogRet / -LogSlope -> convert back to actual % <= value
        return [f"≤ {-float(t):.2f}%" for t in ths]
    return [f"≥ {float(t):.2f}" for t in ths]


def _render_indicator_spec_expander(title, rows_spec, ma_filter_desc):
    """
    Requirement (Turn 8 #2): Render ONE single centered table of active indicator names, formulas,
    and 1~7 stage thresholds inside a collapsed st.expander at the very bottom of each tab.
    rows_spec: list of dicts {id, name, formula, ths_7 (list of 7 strings), is_summary (optional bool)}
    """
    import html as _html
    st.markdown("<div style='margin-top:4px;'></div>", unsafe_allow_html=True)
    with st.expander(f"📋 {title}", expanded=False):
        st.markdown(
            f"<div style='font-size:0.75rem;margin-bottom:4px;text-align:center;'>"
            f"<strong>공통 사전 필터:</strong> {_html.escape(str(ma_filter_desc))} &nbsp;|&nbsp; "
            f"<em>(모든 수치는 현재 차트에 실시간 적용 중인 2020~현재 실데이터 로그스케일 임계값)</em>"
            f"</div>",
            unsafe_allow_html=True,
        )
        stage_hdrs = [
            ("1단계(빨강)", "#D50000", "#FFFFFF"),
            ("2단계(주황)", "#EF6C00", "#FFFFFF"),
            ("3단계(노랑)", "#FBC02D", "#000000"),
            ("4단계(초록)", "#4CAF50", "#FFFFFF"),
            ("5단계(하늘)", "#81D4FA", "#000000"),
            ("6단계(남색)", "#283593", "#FFFFFF"),
            ("7단계(보라)", "#9C27B0", "#FFFFFF"),
        ]
        th_base = "border:1px solid #555;padding:4px 5px;text-align:center;vertical-align:middle;white-space:nowrap;font-size:0.70rem;"
        td_base = "border:1px solid #555;padding:4px 5px;text-align:center;vertical-align:middle;font-size:0.70rem;"

        hdr_cells = (
            f"<th style='{th_base}background:#1F4E79;color:white;'>구분</th>"
            f"<th style='{th_base}background:#1F4E79;color:white;'>지표명</th>"
            f"<th style='{th_base}background:#1F4E79;color:white;'>적용 조건식</th>"
            + "".join(
                f"<th style='{th_base}background:{bg};color:{fg};'>{lbl}</th>"
                for lbl, bg, fg in stage_hdrs
            )
        )
        body_rows = []
        for r in rows_spec:
            row_bg = "background:#EEF5FB;font-weight:bold;" if r.get("is_summary") else ""
            id_txt = _html.escape(str(r.get("id", "")))
            nm_txt = _html.escape(str(r.get("name", "")))
            fm_txt = _html.escape(str(r.get("formula", "")))
            ths_7 = r.get("ths_7", ["-"] * 7)
            th_cells = "".join(
                f"<td style='{td_base}{row_bg}white-space:nowrap;'>{_html.escape(str(v))}</td>"
                for v in ths_7
            )
            body_rows.append(
                f"<tr>"
                f"<td style='{td_base}{row_bg}white-space:nowrap;'>{id_txt}</td>"
                f"<td style='{td_base}{row_bg}'>{nm_txt}</td>"
                f"<td style='{td_base}{row_bg}'>{fm_txt}</td>"
                f"{th_cells}</tr>"
            )
        tbl_html = (
            f"<div style='overflow-x:auto;'>"
            f"<table style='width:100%;border-collapse:collapse;border:1px solid #555;text-align:center;vertical-align:middle;'>"
            f"<thead><tr>{hdr_cells}</tr></thead>"
            f"<tbody>{''.join(body_rows)}</tbody>"
            f"</table></div>"
        )
        st.markdown(tbl_html, unsafe_allow_html=True)


def _get_ma_filter_desc(asset_col, mode):
    if mode == "bottom":
        return f"{asset_col} 종가 ≤ 10·20·30·40·50·60·70일 이동평균선 동시 하회"
    return f"{asset_col} 종가 ≥ 10·20·30·40·50·60·70일 이동평균선 동시 상회"


def _build_cat_summary_row(label_id, label_name, formula_txt, ths, is_int=True):
    if is_int:
        ths_fmt = [f"≥ {int(round(float(t)))}점" for t in ths]
    else:
        ths_fmt = [f"≥ {float(t):.2f}" for t in ths]
    return {"id": label_id, "name": label_name, "formula": formula_txt, "ths_7": ths_fmt, "is_summary": True}


def _render_unified_7cat_score_tab(df_src, asset_col, mode, suite, chart_key):
    """Requirement 1 & 5 & 7: 7대지표 점수기반 전용 + 거래량(0~19%)·감지막대(20~100%)·점수선(20~50% 고정) + 1줄 통합헤더."""
    target_type = "저점" if mode == "bottom" else "고점"
    sc7 = suite[2]
    sc_arr = sc7["score_arr"]
    st_arr = sc7["stage_arr"]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_7stage_signal_table(
        df_src, sc_arr, st_arr,
        f"📊 {asset_col} {target_type} 7대 지표 점수합산 (49점 만점 · 최근 100개)",
        row_label="점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {target_type} 7대 지표 점수합산 (49점 만점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=sc7["score_series"], name="7대 점수합",
            line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7),
            showlegend=False, hovertemplate="7대 점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo2, hi2 = _slice_bounds([sc7["score_series"]], start_i, floor_val=0.0, ceil_val=max(20.0, float(sc7["thresholds"][4]) * 1.15), pad_pct=0.05)
    y2_band = qe.compute_pinned_band_axis(lo2, min(50.0, hi2), frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=True)
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band, stage_conds=sc7["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)

    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(
        sc7["stats_list"],
        f"7대 {target_type} 지표 점수합산 검증결과 (2020.01 ~ 현재 {asset_col} 로그 스윙반전 {target_type} 기준)",
        target_type=target_type,
    )

    cat_meta = [
        ("1_panic", "1", "공탐변동 (2개 세부지표)", "FV5 + FV5_VXN 점수합산 (0~14점)", True),
        ("2_slope", "2", "로그 슬로프합 (7개 세부지표)", "10~70일 로그누적수익률 점수합산 (0~49점)", True),
        ("3_angle", "3", "로그 기울기합 (7개 세부지표)", "10~70일 로그 OLS 추세기울기 점수합산 (0~49점)", True),
        ("4_multi", "4", "정예 다중지표 (14개 세부지표)", "로그기술·거래량·변동성·신용·시장폭·매크로 14개 합산 (0~98점)", True),
        ("5_unified", "5", "정예 통합지표 (4개 세부지표)", "구조반전 복합 통합지표 4개 합산 (0~28점)", True),
        ("6_gamma_single", "6", "감마·다크풀 단독 (1개)", suite[0][34]["formula"], False),
        ("7_gamma_hybrid", "7", "감마·다크풀 혼합 (1개)", suite[0][35]["formula"], False),
    ]
    rows_7 = [
        _build_cat_summary_row("합산", f"{asset_col} {target_type} 7대 지표 총합 (49점 만점)", "7개 카테고리 단계점수(각 0~7점) 총합", sc7["thresholds"], is_int=True)
    ]
    for ck, cid, cnm, cfm, cis_int in cat_meta:
        c_obj = suite[3][ck]
        ths_c = [f"≥ {int(round(float(t)))}점" for t in c_obj["thresholds"]] if cis_int else [f"≥ {float(t):.2f}" for t in c_obj["thresholds"]]
        rows_7.append({"id": cid, "name": cnm, "formula": cfm, "ths_7": ths_c})
    _render_indicator_spec_expander(
        f"{asset_col} {target_type} 7대 지표 구성 및 단계별 임계값 보기 (총 7개 카테고리)",
        rows_7,
        _get_ma_filter_desc(asset_col, mode),
    )


def _render_crash_events_section(df_src, asset_col):
    st.markdown("#### 📌 역사적 대폭락/하락장 주요 사건 및 하락률")
    static_events = [dict(ev) for ev in load_historical_events_cache()]
    if asset_col == "SOXX":
        _full_s = df_soxx_raw['SOXX'].dropna() if ('df_soxx_raw' in globals() and 'SOXX' in df_soxx_raw.columns) else df_src['SOXX'].dropna()
        for _sev in static_events:
            try:
                _sd, _ed = parse_period(_sev['period'])
                _w_s = _full_s.loc[(_full_s.index >= pd.to_datetime(_sd) - pd.Timedelta(days=20)) & (_full_s.index <= pd.to_datetime(_ed) + pd.Timedelta(days=20))]
                if len(_w_s) >= 2:
                    _dd_min = float(((_w_s - _w_s.cummax()) / _w_s.cummax()).min()) * 100.0
                    if _dd_min < -1.0:
                        _sev['fall_rate'] = f"{int(round(_dd_min))}%"
            except Exception:
                pass

    def _p_val(ym_str):
        try:
            y, m = map(int, ym_str.split(' ~ ')[0].split('.'))
            return y * 12 + m
        except Exception:
            return 0

    def _p_end(ym_str):
        try:
            parts = ym_str.split(' ~ ')
            if parts[1].strip() == "진행중":
                n = datetime.date.today()
                return n.year * 12 + n.month
            y, m = map(int, parts[1].split('.'))
            return y * 12 + m
        except Exception:
            return 0

    detected_evs = detect_recent_drawdowns(df_src, asset_col, 0.10)
    final_events = list(static_events)
    for dev in detected_evs:
        d_s, d_e = _p_val(dev['period']), _p_end(dev['period'])
        if not any(max(d_s, _p_val(sev['period'])) <= min(d_e, _p_end(sev['period'])) + 1 for sev in static_events):
            cached_ev = get_or_update_event_cache(dev['period'], dev['fall_rate'], HISTORICAL_EVENTS_JSON)
            dev['title'] = cached_ev.get('title', "신규 하락조정장")
            final_events.append(dev)
    combined_events = sorted(final_events, key=lambda x: _p_val(x['period']), reverse=True)
    rows_html = "".join(
        f"<tr><td style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;white-space:nowrap;'>{ev['period']}</td>"
        f"<td style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;white-space:nowrap;'>{calculate_duration(ev['period'])}</td>"
        f"<td style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;white-space:nowrap;'>{ev['title']}</td>"
        f"<td style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;white-space:nowrap;color:#FF6B9D;font-weight:bold;'>{ev['fall_rate']}</td></tr>"
        for ev in combined_events
    )
    st.markdown(
        f"<div><table style='width:100%;border-collapse:collapse;text-align:center;vertical-align:middle;'>"
        f"<thead style='background:#1F4E79;color:white;'><tr>"
        f"<th style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;'>날짜</th>"
        f"<th style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;'>하락기간</th>"
        f"<th style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;'>사건 내용</th>"
        f"<th style='border:1px solid #555;padding:4px;text-align:center;vertical-align:middle;'>하락률</th>"
        f"</tr></thead><tbody>{rows_html}</tbody></table></div>",
        unsafe_allow_html=True,
    )


def _render_unified_panic_tab(df_src, asset_col, mode, suite, chart_key, show_crash_events=False):
    """공탐변동 탭: VIX, FGI, FV5 + FV5 10~70일 지수이평선(호버 미표시) + 정밀 7단계 감지 + 거래량 막대."""
    target_type = "저점" if mode == "bottom" else "고점"
    cat = suite[3]["1_panic"]
    st_arr = cat["score_arr"]
    hd_all, start_i, x_range, y_range, bar_h = _get_period_slice_and_y(df_src, asset_col)

    TH_SIG = "border:1px solid #555;padding:2px 4px;text-align:center;vertical-align:middle;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;"
    TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;vertical-align:middle;font-size:0.55rem;white-space:nowrap;"
    det_idx = np.flatnonzero(st_arr >= 1)[::-1][:100]
    if len(det_idx) > 0:
        d_c, v_c, f_c, fv_c = [], [], [], []
        for i_dt in det_idx:
            bg = qe.STAGE_HEX.get(int(st_arr[i_dt]), "#D50000")
            dt_v = df_src.index[i_dt]
            d_c.append(f"<td style='background:{bg};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt_v)}</td>")
            v_c.append(f"<td style='color:{bg};font-weight:bold;{TD_SIG}'>{df_src['VIX'].iloc[i_dt]:.2f}</td>")
            f_c.append(f"<td style='color:{bg};font-weight:bold;{TD_SIG}'>{df_src['FearGreedIndex'].iloc[i_dt]:.1f}</td>")
            fv_c.append(f"<td style='color:{bg};font-weight:bold;{TD_SIG}'>{df_src['(FGI-VIX)/5'].iloc[i_dt]:.2f}</td>")
        st.markdown(
            f"<div style='margin:0 0 2px 0;'><div style='font-size:0.68rem;color:#1F4E79;font-weight:700;line-height:1.15;margin:0 0 1px 0;'>📊 {asset_col} {target_type} 공탐변동(FV5 · FV5_VXN) 감지 신호 (최근 100개)</div>"
            f"<div style='overflow-x:auto;margin:0;'><table style='border-collapse:collapse;font-size:0.55rem;text-align:center;vertical-align:middle;margin:0 !important;'><tbody>"
            f"<tr><th style='{TH_SIG}'>날짜</th>{''.join(d_c)}</tr>"
            f"<tr><th style='{TH_SIG}'>VIX</th>{''.join(v_c)}</tr>"
            f"<tr><th style='{TH_SIG}'>FGI</th>{''.join(f_c)}</tr>"
            f"<tr><th style='{TH_SIG}'>FV5</th>{''.join(fv_c)}</tr>"
            f"</tbody></table></div></div>",
            unsafe_allow_html=True,
        )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {target_type} 공탐변동 [VIX · FGI · FV5 · FV5 10~70EMA]",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(go.Scatter(x=hd_all, y=df_src['VIX'], name='VIX', line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='VIX: %{y:.2f}<extra></extra>'), row=1, col=1, secondary_y=True)
    fig.add_trace(go.Scatter(x=hd_all, y=df_src['FearGreedIndex'], name='FGI', line=dict(color='rgba(255, 255, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='FGI: %{y:.1f}<extra></extra>'), row=1, col=1, secondary_y=True)
    add_fv5_ema_lines_to_chart(fig, df_src, hd_all, row=1, col=1, secondary_y=True)
    fig.add_trace(go.Scatter(x=hd_all, y=df_src['(FGI-VIX)/5'], name='(FGI-VIX)/5', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='(FGI-VIX)/5: %{y:.2f}<extra></extra>'), row=1, col=1, secondary_y=True)

    lo2, hi2 = _slice_bounds([df_src['VIX'], df_src['FearGreedIndex'], df_src['(FGI-VIX)/5']], start_i, floor_val=-10.0, ceil_val=90.0, pad_pct=0.05)
    y2_band = qe.compute_pinned_band_axis(lo2, hi2, frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=True)
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band, stage_conds=cat["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)

    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(
        cat["stats_list"],
        f"공탐변동(FV5 · FV5_VXN) {target_type} 검증결과 (2020.01 ~ 현재 {asset_col} 로그 스윙반전 기준)",
        target_type=target_type,
    )
    if show_crash_events:
        _render_crash_events_section(df_src, asset_col)

    subs_panic = [s for s in suite[0] if s["cat_key"] == "1_panic"]
    rows_p = [
        _build_cat_summary_row("합산", f"{asset_col} {target_type} 공탐변동 종합 (만점 14점)", "세부지표 2개 단계점수(각 0~7점) 합산", cat["thresholds"], is_int=True)
    ] + [
        {"id": f"#{s['no']:02d}", "name": s["name"], "formula": s["formula"], "ths_7": _format_sub_thresholds(s, mode)}
        for s in subs_panic
    ]
    _render_indicator_spec_expander(
        f"{asset_col} {target_type} 공탐변동 사용 지표 및 단계별 임계값 보기 ({len(subs_panic)}개 세부지표)",
        rows_p,
        _get_ma_filter_desc(asset_col, mode),
    )


def _render_unified_slope_or_angle_tab(df_src, asset_col, mode, suite, cat_key, chart_key):
    """로그스케일 슬로프합 / 기울기합 탭 (10~70일 1선 통합 그래프 20~50% 고정 + 감지막대 20~100% + 거래량 0~19%)."""
    target_type = "저점" if mode == "bottom" else "고점"
    is_slope = (cat_key == "2_slope")
    cat_title = "로그 슬로프합 (10~70일 통합 %)" if is_slope else "로그 기울기합 (10~70일 통합 %)"
    col_prefix = "LogRet_" if is_slope else "LogSlope_"
    line_lbl = "통합 슬로프(30일환산)" if is_slope else "통합 기울기(30일환산)"
    cat = suite[3][cat_key]
    raw_arr = cat["raw_series"].values
    st_arr = cat["score_arr"]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_7stage_signal_table(
        df_src, raw_arr, st_arr,
        f"📊 {asset_col} {target_type} {cat_title} 종합 신호 (최근 100개)",
        row_label="합산점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {target_type} {cat_title}",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    unified_curve = qe.compute_unified_slope_curve(df_src, col_prefix).round(3)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=unified_curve, name=line_lbl,
            line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7),
            showlegend=False, hovertemplate=f"{line_lbl}: %{{y:+.2f}}%<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig.add_hline(y=0.0, line_dash="dash", line_color="gray", line_width=0.7, secondary_y=True)
    lo2, hi2 = _slice_bounds([unified_curve], start_i, floor_val=-2.0, ceil_val=2.0, pad_pct=0.08)
    y2_band = qe.compute_pinned_band_axis(lo2, hi2, frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=False, suffix="%")
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band, stage_conds=cat["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)

    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(
        cat["stats_list"],
        f"{cat_title} {target_type} 검증결과 (2020.01 ~ 현재 {asset_col} 로그 스윙반전 기준)",
        target_type=target_type,
    )

    subs_sa = [s for s in suite[0] if s["cat_key"] == cat_key]
    rows_sa = [
        _build_cat_summary_row("합산", f"{asset_col} {target_type} {cat_title} 종합 (만점 49점)", "10~70일 7개 세부지표 단계점수(각 0~7점) 합산", cat["thresholds"], is_int=True)
    ] + [
        {"id": f"#{s['no']:02d}", "name": s["name"], "formula": s["formula"], "ths_7": _format_sub_thresholds(s, mode)}
        for s in subs_sa
    ]
    _render_indicator_spec_expander(
        f"{asset_col} {target_type} {cat_title} 사용 지표 및 단계별 임계값 보기 ({len(subs_sa)}개 세부지표)",
        rows_sa,
        _get_ma_filter_desc(asset_col, mode),
    )


def _render_unified_multi_tab(df_src, asset_col, mode, suite, chart_key):
    """정예 다중지표 탭 (중복 36개 제거 -> 14개 독립 실데이터 로그스케일 다중지표 합산 + 거래량 막대)."""
    target_type = "저점" if mode == "bottom" else "고점"
    cat = suite[3]["4_multi"]
    raw_arr = cat["raw_series"].values
    st_arr = cat["score_arr"]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_7stage_signal_table(
        df_src, raw_arr, st_arr,
        f"📊 {asset_col} {target_type} 정예 14대 다중지표 감지 신호 (최근 100개)",
        row_label="합산점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {target_type} 정예 14대 다중지표 합산 (만점 98점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=cat["raw_series"], name="다중14 점수합",
            line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7),
            showlegend=False, hovertemplate="다중14 점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo2, hi2 = _slice_bounds([cat["raw_series"]], start_i, floor_val=0.0, ceil_val=max(25.0, float(cat["thresholds"][4]) * 1.15), pad_pct=0.05)
    y2_band = qe.compute_pinned_band_axis(lo2, min(98.0, hi2), frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=True)
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band, stage_conds=cat["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)

    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(
        cat["stats_list"],
        f"정예 14대 다중지표 {target_type} 검증결과 (2020.01 ~ 현재 {asset_col} 로그 스윙반전 기준)",
        target_type=target_type,
    )

    subs_m = [s for s in suite[0] if s["cat_key"] == "4_multi"]
    rows_m = [
        _build_cat_summary_row("합산", f"{asset_col} {target_type} 정예 14대 다중지표 종합 (만점 98점)", "정예 다중지표 14개 단계점수(각 0~7점) 합산", cat["thresholds"], is_int=True)
    ] + [
        {"id": f"#{s['no']:02d}", "name": s["name"], "formula": s["formula"], "ths_7": _format_sub_thresholds(s, mode)}
        for s in subs_m
    ]
    _render_indicator_spec_expander(
        f"{asset_col} {target_type} 정예 14대 다중지표 사용 조건 및 단계별 임계값 보기 ({len(subs_m)}개 세부지표)",
        rows_m,
        _get_ma_filter_desc(asset_col, mode),
    )


def _render_unified_combo_tab(df_src, asset_col, mode, suite, chart_key):
    """정예 4대 통합지표 탭 (매크로·신용·거래량·시장폭 구조 반전 복합 7단계 + 거래량 막대)."""
    target_type = "저점" if mode == "bottom" else "고점"
    cat = suite[3]["5_unified"]
    raw_arr = cat["raw_series"].values
    st_arr = cat["score_arr"]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_7stage_signal_table(
        df_src, raw_arr, st_arr,
        f"📊 {asset_col} {target_type} 정예 4대 통합지표 감지 신호 (최근 100개)",
        row_label="통합점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {target_type} 정예 4대 구조반전 통합지표 (만점 28점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=cat["raw_series"], name="4대 통합점수",
            line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7),
            showlegend=False, hovertemplate="4대 통합점수: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo2, hi2 = _slice_bounds([cat["raw_series"]], start_i, floor_val=0.0, ceil_val=max(12.0, float(cat["thresholds"][4]) * 1.15), pad_pct=0.05)
    y2_band = qe.compute_pinned_band_axis(lo2, min(28.0, hi2), frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=True)
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band, stage_conds=cat["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)

    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(
        cat["stats_list"],
        f"정예 4대 통합지표 {target_type} 검증결과 (2020.01 ~ 현재 {asset_col} 로그 스윙반전 기준)",
        target_type=target_type,
    )

    subs_u = [s for s in suite[0] if s["cat_key"] == "5_unified"]
    rows_u = [
        _build_cat_summary_row("합산", f"{asset_col} {target_type} 정예 4대 통합지표 종합 (만점 28점)", "정예 통합지표 4개 단계점수(각 0~7점) 합산", cat["thresholds"], is_int=True)
    ] + [
        {"id": f"#{s['no']:02d}", "name": s["name"], "formula": s["formula"], "ths_7": _format_sub_thresholds(s, mode)}
        for s in subs_u
    ]
    _render_indicator_spec_expander(
        f"{asset_col} {target_type} 정예 4대 통합지표 사용 조건 및 단계별 임계값 보기 ({len(subs_u)}개 세부지표)",
        rows_u,
        _get_ma_filter_desc(asset_col, mode),
    )


def render_bottom_test_us():
    _render_unified_7cat_score_tab(df, "QQQ", "bottom", SUITE_QQQ_BOT, "tab_test_bottom_score_chart_v500_qqq")


def render_bottom_panic_us():
    _render_unified_panic_tab(df, "QQQ", "bottom", SUITE_QQQ_BOT, "tab1_us_fgi_chart_v500_qqq", show_crash_events=True)


def render_bottom_slope_us():
    _render_unified_slope_or_angle_tab(df, "QQQ", "bottom", SUITE_QQQ_BOT, "2_slope", "tab2_us_slope_new_chart_v500_qqq")


def render_bottom_multi_us():
    _render_unified_multi_tab(df, "QQQ", "bottom", SUITE_QQQ_BOT, "tab5_multi_chart_v500_qqq")


def render_bottom_unified_us():
    _render_unified_combo_tab(df, "QQQ", "bottom", SUITE_QQQ_BOT, "pre_chart_final_or_v500_qqq")


def render_bottom_angle_us():
    _render_unified_slope_or_angle_tab(df, "QQQ", "bottom", SUITE_QQQ_BOT, "3_angle", "tab2_us_slope_test_chart_v500_qqq")


def render_gamma_us():
    """감마·다크풀 탭: 가짜 PutCallRatio 완전 제거 -> 100% 실제 SqueezeMetrics GEX + DIX + CBOE VIX기간구조 + 거래량 막대."""
    if df.empty:
        return
    asset_col = "QQQ"
    hd_gex, start_i, x_range, y_range, bar_h = _get_period_slice_and_y(df, asset_col)

    cat_sb = SUITE_QQQ_BOT[3]["6_gamma_single"]
    cat_st = SUITE_QQQ_TOP[3]["6_gamma_single"]
    cat_hb = SUITE_QQQ_BOT[3]["7_gamma_hybrid"]
    cat_ht = SUITE_QQQ_TOP[3]["7_gamma_hybrid"]

    # ── 1. 감마·다크풀 단독 저점 차트 ──
    _render_7stage_signal_table(
        df, cat_sb["score_arr"], cat_sb["score_arr"],
        "📊 감마(GEX)·다크풀(DIX)·VIX기간구조 단독 저점 신호 (최근 100개)",
        row_label="단계", fmt_fn=lambda v: f"{int(round(v))}단계",
    )
    fig_sb = make_subplots(
        rows=1, cols=1,
        subplot_titles=("실제 감마(GEX) · 다크풀(DIX) · VIX/VIX3M 단독 저점 신호",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig_sb, df, asset_col, hd_gex, row=1, col=1, secondary_y=False)
    fig_sb.add_trace(
        go.Scatter(
            x=hd_gex, y=df[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate="QQQ: %{y:,.2f}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    vix_term_10 = ((df["VIX_Term_Ratio"] - 0.90) * 10.0).round(3)
    fig_sb.add_trace(go.Scatter(x=hd_gex, y=df["GEX_Z60"].round(3), name="GEX Z60", line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="GEX Z60: %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_sb.add_trace(go.Scatter(x=hd_gex, y=df["DIX_Z60"].round(3), name="DIX Z60", line=dict(color="rgba(255, 255, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="DIX Z60: %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_sb.add_trace(go.Scatter(x=hd_gex, y=vix_term_10, name="VIX기간구조", line=dict(color="rgba(0, 128, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="VIX기간구조(×10): %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_sb.add_hline(y=0.0, line_dash="dash", line_color="gray", line_width=0.7, secondary_y=True)
    lo_sb, hi_sb = _slice_bounds([df["GEX_Z60"], df["DIX_Z60"], vix_term_10], start_i, floor_val=-2.5, ceil_val=2.5, pad_pct=0.08)
    y2_sb = qe.compute_pinned_band_axis(lo_sb, hi_sb, frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=False)
    _finalize_standard_chart(
        fig_sb, df, hd_gex, asset_col, start_i, x_range, y_range,
        y2_band=y2_sb, stage_conds=cat_sb["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig_sb, use_container_width=True, config=COMMON_CONFIG, key="single_bottom_subplots_v500")
    render_stats_table(cat_sb["stats_list"], "실제 감마·다크풀 단독 저점 지표 성능 검증 (로그 스윙반전 기준)", target_type="저점")

    # ── 2. 감마·다크풀 단독 고점 차트 ──
    _render_7stage_signal_table(
        df, cat_st["score_arr"], cat_st["score_arr"],
        "📊 감마(GEX)·다크풀(DIX)·VIX기간구조 단독 고점 신호 (최근 100개)",
        row_label="단계", fmt_fn=lambda v: f"{int(round(v))}단계",
    )
    fig_st = make_subplots(
        rows=1, cols=1,
        subplot_titles=("실제 감마(GEX) · 다크풀(DIX) 고갈 · 변동성안일 단독 고점 신호",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig_st, df, asset_col, hd_gex, row=1, col=1, secondary_y=False)
    fig_st.add_trace(
        go.Scatter(
            x=hd_gex, y=df[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate="QQQ: %{y:,.2f}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig_st.add_trace(go.Scatter(x=hd_gex, y=df["GEX_Z126"].round(3), name="GEX Z126", line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="GEX Z126: %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_st.add_trace(go.Scatter(x=hd_gex, y=df["DIX_Z126"].round(3), name="DIX Z126", line=dict(color="rgba(255, 255, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="DIX Z126: %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_st.add_hline(y=0.0, line_dash="dash", line_color="gray", line_width=0.7, secondary_y=True)
    lo_st, hi_st = _slice_bounds([df["GEX_Z126"], df["DIX_Z126"]], start_i, floor_val=-2.5, ceil_val=2.5, pad_pct=0.08)
    y2_st = qe.compute_pinned_band_axis(lo_st, hi_st, frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=False)
    _finalize_standard_chart(
        fig_st, df, hd_gex, asset_col, start_i, x_range, y_range,
        y2_band=y2_st, stage_conds=cat_st["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig_st, use_container_width=True, config=COMMON_CONFIG, key="single_top_subplots_v500")
    render_stats_table(cat_st["stats_list"], "실제 감마·다크풀 단독 고점 지표 성능 검증 (로그 스윙반전 기준)", target_type="고점")

    with st.expander("💡 실제 감마 익스포저(GEX) 및 다크풀 지수(DIX) 안내 (가짜 PCR 제거)", expanded=False):
        st.markdown("""
        - 기존 대시보드의 **가짜 합성 풋콜레이쇼(VIX·FGI 선형공식)**를 완전히 제거하고, **100% 실제 시장 데이터**로 교체했습니다.
        - **감마 익스포저 (SqueezeMetrics GEX)**: 옵션 딜러 헤지 압력. 음(-)의 감마 급락 시 변동성 폭발과 저점 투매를 포착하고, 양(+)의 감마 핀 구간은 고점 안일 구간을 포착합니다.
        - **다크풀 지수 (SqueezeMetrics DIX)**: 기관 장외(Dark Pool) 매수 비중. 저점에서는 기관 매집(`DIX` 급등)이, 고점에서는 기관 매수 고갈(`DIX` 하락)이 선행 나타납니다.
        - **VIX 기간구조 (`VIX/VIX3M`, `VIX9D/VIX3M`)**: CBOE 실제 옵션 내재변동성 기간구조 역전(저점 패닉) 및 극단 콘탱고(고점 안일)를 결합합니다.
        """)

    # ── 3. 감마·다크풀 혼합 저점/고점 통합 차트 (2-Row Subplot) ──
    _render_7stage_signal_table(df, cat_hb["score_arr"], cat_hb["score_arr"], "📊 감마·다크풀 혼합 저점 신호 (최근 100개)", row_label="단계", fmt_fn=lambda v: f"{int(round(v))}단계")
    _render_7stage_signal_table(df, cat_ht["score_arr"], cat_ht["score_arr"], "📊 감마·다크풀 혼합 고점 신호 (최근 100개)", row_label="단계", fmt_fn=lambda v: f"{int(round(v))}단계")

    fig_hyb = make_subplots(
        rows=2, cols=1, shared_xaxes=True,
        vertical_spacing=round(35.0 / 1280.0, 4),
        subplot_titles=(
            "실제 감마·다크풀·로그볼린저 혼합 저점 지표 (7단계)",
            "실제 감마·다크풀·금리압박·시장폭괴리 혼합 고점 지표 (7단계)",
        ),
        specs=[[{"secondary_y": True}], [{"secondary_y": True}]],
    )
    y2_hyb_bands = {}
    for row_i, cat_cur, sc_name in [(1, cat_hb, "혼합저점지수"), (2, cat_ht, "혼합고점지수")]:
        add_ma_lines_to_chart(fig_hyb, df, asset_col, hd_gex, row=row_i, col=1, secondary_y=False)
        fig_hyb.add_trace(
            go.Scatter(
                x=hd_gex, y=df[asset_col], name=asset_col, mode="lines+markers",
                line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
                marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
                showlegend=False, hovertemplate="QQQ: %{y:,.2f}<extra></extra>",
            ),
            row=row_i, col=1, secondary_y=False,
        )
        fig_hyb.add_trace(
            go.Scatter(
                x=hd_gex, y=cat_cur["raw_series"].round(3), name=sc_name,
                line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7),
                showlegend=False, hovertemplate=f"{sc_name}: %{{y:.2f}}<extra></extra>",
            ),
            row=row_i, col=1, secondary_y=True,
        )
        lo_h, hi_h = _slice_bounds([cat_cur["raw_series"]], start_i, pad_pct=0.08)
        y2_hyb_bands[row_i] = qe.compute_pinned_band_axis(lo_h, hi_h, frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=False)

    layout_h = COMMON_LAYOUT.copy()
    layout_h.pop("shapes", None)
    fig_hyb.update_layout(**layout_h, height=1280, margin=dict(l=0, r=65, t=24, b=42), showlegend=False, barmode="overlay", bargap=0)
    for r_i in [1, 2]:
        fig_hyb.update_yaxes(range=y_range, **crosshair_yaxis(), row=r_i, col=1, secondary_y=False)
        fig_hyb.update_yaxes(**crosshair_yaxis(**y2_hyb_bands[r_i]), row=r_i, col=1, secondary_y=True)
    if x_range:
        fig_hyb.update_xaxes(range=x_range, type="category", **crosshair_xaxis())
    else:
        fig_hyb.update_xaxes(type="category", **crosshair_xaxis())
    fig_hyb.update_xaxes(showline=True, linewidth=1, linecolor="black", mirror=True)
    fig_hyb.update_yaxes(showline=True, linewidth=1, linecolor="black", mirror=True)
    fig_hyb.update_annotations(font_size=10, yshift=6, yanchor="bottom")
    qe.add_detection_bars_to_chart(fig_hyb, hd_gex, cat_hb["stage_conds"], get_color_hover, row=1, base_frac=0.20, top_frac=1.00)
    qe.add_detection_bars_to_chart(fig_hyb, hd_gex, cat_ht["stage_conds"], get_color_hover, row=2, base_frac=0.20, top_frac=1.00)
    qe.add_volume_bars_to_chart(fig_hyb, df, hd_gex, asset_col=asset_col, start_idx=start_i, max_frac=0.10)
    st.plotly_chart(fig_hyb, use_container_width=True, config=COMMON_CONFIG, key="hybrid_combined_subplots_v500")

    render_stats_table(cat_hb["stats_list"], "감마·다크풀 혼합 저점 지표 성능 검증 (로그 스윙반전 기준)", target_type="저점")
    st.markdown("<div style='margin-top:6px;'></div>", unsafe_allow_html=True)
    render_stats_table(cat_ht["stats_list"], "감마·다크풀 혼합 고점 지표 성능 검증 (로그 스윙반전 기준)", target_type="고점")

    rows_g = [
        {"id": "저점 단독", "name": SUITE_QQQ_BOT[0][34]["name"], "formula": SUITE_QQQ_BOT[0][34]["formula"], "ths_7": [f"≥ {float(t):.2f}" for t in cat_sb["thresholds"]]},
        {"id": "저점 혼합", "name": SUITE_QQQ_BOT[0][35]["name"], "formula": SUITE_QQQ_BOT[0][35]["formula"], "ths_7": [f"≥ {float(t):.2f}" for t in cat_hb["thresholds"]]},
        {"id": "고점 단독", "name": SUITE_QQQ_TOP[0][34]["name"], "formula": SUITE_QQQ_TOP[0][34]["formula"], "ths_7": [f"≥ {float(t):.2f}" for t in cat_st["thresholds"]]},
        {"id": "고점 혼합", "name": SUITE_QQQ_TOP[0][35]["name"], "formula": SUITE_QQQ_TOP[0][35]["formula"], "ths_7": [f"≥ {float(t):.2f}" for t in cat_ht["thresholds"]]},
    ]
    _render_indicator_spec_expander(
        "감마·다크풀(GEX·DIX·VIX기간구조) 사용 지표 및 단계별 임계값 보기 (총 4개 지표)",
        rows_g,
        "저점: QQQ ≤ 10~70일 이평선 동시 하회 / 고점: QQQ ≥ 10~70일 이평선 동시 상회",
    )


def render_monitoring():
    sub_tab_names = ['기관동향', '대체자산', '매매동향', '등락현황', '채권환율', '메모리']
    sub_tabs = st.tabs(sub_tab_names)


    # ── 소분류 0: 기관동향 (종목출입 업데이트 버튼 이동 배치) ──
    with sub_tabs[0]:
        _c_inst_t, _c_inst_btn = st.columns([4, 1])
        with _c_inst_t:
            st.markdown("### 기관동향 (TIC 및 버크셔 13F 모니터링)")
        with _c_inst_btn:
            if st.button("종목출입 업데이트", key="monitoring_data_update_v400"):
                with st.spinner("최신 종목 정보를 가져오는 중입니다..."):
                    update_tickers()
                st.rerun()
        import requests
        import urllib.request
        import json
        import xml.etree.ElementTree as ET
        import io
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots

        @st.cache_data(ttl=86400, show_spinner=False)
        def get_tic_data_v2(force=True):
            try:
                import pandas_datareader.data as web
                import datetime
                df_tic = web.DataReader('FORLTEQTYNET99996', 'fred', datetime.datetime(2020, 1, 1), datetime.datetime.today())
                df_tic.rename(columns={'FORLTEQTYNET99996': 'TIC'}, inplace=True)
                df_tic['TIC'] = pd.to_numeric(df_tic['TIC'], errors='coerce')
                return df_tic
            except Exception as e:
                return pd.DataFrame()

        import os
        import pickle
        from collections import defaultdict

        CIK_INFO = {
            '0001067983': {'name': '워런 버핏(버크셔)', 'color': '#FF0000'},
            '0001350694': {'name': '레이 달리오(브리지워터)', 'color': '#0000FF'},
            '0001037389': {'name': '짐 사이먼스(르네상스)', 'color': '#00FF00'},
            '0001423053': {'name': '켄 그리핀(시타델)', 'color': '#FFA500'},
            '0001179392': {'name': '존 오버덱(투시그마)', 'color': '#800080'},
            '0001273087': {'name': '이스라엘 잉글랜더(밀레니엄)', 'color': '#A52A2A'},
            '0001336528': {'name': '빌 애크먼(퍼싱 스퀘어)', 'color': '#FFD700'},
            '0001536411': {'name': '스탠리 드러켄밀러(듀케인)', 'color': '#FFC0CB'},
            '0001656456': {'name': '데이비드 테퍼(아팔루사)', 'color': '#00FFFF'},
            '0001029160': {'name': '조지 소로스(소로스)', 'color': '#FF00FF'},
            '0001167483': {'name': '체이스 콜먼(타이거 글로벌)', 'color': '#32CD32'},
            '0001097278': {'name': '필립 라퐁(코튜)', 'color': '#008080'},
            '0001009207': {'name': '데이비드 쇼(D.E. 쇼)', 'color': '#000080'},
            '0001603466': {'name': '스티브 코헨(포인트72)', 'color': '#808000'},
            '0001791786': {'name': '폴 싱어(엘리엇)', 'color': '#808080'},
            '0001649339': {'name': '마이클 버리(사이언)', 'color': '#8B0000'},
            '0001562087': {'name': '피터 틸(틸 매크로)', 'color': '#4B0082'},
            '0001608046': {'name': '국민연금(NPS)', 'color': '#1E90FF'},
            '0001697748': {'name': '캐시 우드(아크)', 'color': '#FF1493'},
            '0001166559': {'name': '빌 게이츠(게이츠 재단)', 'color': '#2E8B57'}
    }

        NASDAQ_100_RULES = [
            ('APPLE', '2020-01-01', '2099-12-31', '애플'),
            ('MICROSOFT', '2020-01-01', '2099-12-31', '마이크로소프트'),
            ('ALPHABET', '2020-01-01', '2099-12-31', '알파벳(구글)'),
            ('AMAZON', '2020-01-01', '2099-12-31', '아마존'),
            ('NVIDIA', '2020-01-01', '2099-12-31', '엔비디아'),
            ('META ', '2020-01-01', '2099-12-31', '메타(페이스북)'),
            ('TESLA', '2020-01-01', '2099-12-31', '테슬라'),
            ('BROADCOM', '2020-01-01', '2099-12-31', '브로드컴'),
            ('COSTCO', '2020-01-01', '2099-12-31', '코스트코'),
            ('NETFLIX', '2020-01-01', '2099-12-31', '넷플릭스'),
            ('ADOBE', '2020-01-01', '2099-12-31', '어도비'),
            ('AMD', '2020-01-01', '2099-12-31', 'AMD'),
            ('CISCO', '2020-01-01', '2099-12-31', '시스코'),
            ('QUALCOMM', '2020-01-01', '2099-12-31', '퀄컴'),
            ('INTEL', '2020-01-01', '2099-12-31', '인텔'),
            ('INTUIT', '2020-01-01', '2099-12-31', '인튜이트'),
            ('INTUITIVE', '2020-01-01', '2099-12-31', '인튜이티브 서지컬'),
            ('TEXAS INSTRUMENTS', '2020-01-01', '2099-12-31', '텍사스 인스트루먼트'),
            ('AMGEN', '2020-01-01', '2099-12-31', '암젠'),
            ('APPLIED', '2020-01-01', '2099-12-31', '어플라이드 머티어리얼즈'),
            ('BOOKING', '2020-01-01', '2099-12-31', '부킹홀딩스'),
            ('AUTOMATIC DATA', '2020-01-01', '2099-12-31', 'ADP'),
            ('ADP', '2020-01-01', '2099-12-31', 'ADP'),
            ('STARBUCKS', '2020-01-01', '2099-12-31', '스타벅스'),
            ('GILEAD', '2020-01-01', '2099-12-31', '길리어드'),
            ('ANALOG', '2020-01-01', '2099-12-31', '아날로그 디바이스'),
            ('LAM ', '2020-01-01', '2099-12-31', '램리서치'),
            ('MICRON', '2020-01-01', '2099-12-31', '마이크론'),
            ('KLA ', '2020-01-01', '2099-12-31', 'KLA'),
            ('SYNOPSYS', '2020-01-01', '2099-12-31', '시놉시스'),
            ('CADENCE', '2020-01-01', '2099-12-31', '케이던스'),
            ('MERCADOLIBRE', '2020-01-01', '2099-12-31', '메르카도리브레'),
            ('CSX', '2020-01-01', '2099-12-31', 'CSX'),
            ('MARVELL', '2020-01-01', '2099-12-31', '마벨 테크놀로지'),
            ('ASML', '2020-01-01', '2099-12-31', 'ASML'),
            ('CROWDSTRIKE', '2021-08-26', '2099-12-31', '크라우드스트라이크'),
            ('PALO ALTO', '2021-12-20', '2099-12-31', '팔로알토'),
            ('FORTINET', '2021-12-20', '2099-12-31', '포티넷'),
            ('DATADOG', '2022-02-28', '2099-12-31', '데이터독'),
            ('AIRBNB', '2021-12-20', '2099-12-31', '에어비앤비'),
            ('DOORDASH', '2023-12-18', '2099-12-31', '도어대시'),
            ('ARM ', '2024-06-24', '2099-12-31', 'ARM'),
            ('LINDE', '2024-03-18', '2099-12-31', '린데'),
            ('WALMART', '2026-01-01', '2099-12-31', '월마트'),
            ('PALANTIR', '2024-12-23', '2099-12-31', '팔란티어'),
            ('APPLOVIN', '2024-12-23', '2099-12-31', '앱러빈'),
            ('MICROSTRATEGY', '2024-12-23', '2099-12-31', '마이크로스트레티지'),
            ('PAYPAL', '2020-01-01', '2099-12-31', '페이팔'),
            ('PEPSICO', '2020-01-01', '2099-12-31', '펩시코'),
            ('COMCAST', '2020-01-01', '2099-12-31', '컴캐스트'),
            ('MONDELEZ', '2020-01-01', '2099-12-31', '몬델레즈'),
            ('CINTAS', '2020-01-01', '2099-12-31', '신타스'),
            ('COPART', '2020-01-01', '2099-12-31', '코파트'),
            ('DEXCOM', '2020-04-20', '2099-12-31', '덱스컴'),
            ('EXELON', '2020-01-01', '2099-12-31', '엑셀론'),
            ('FASTENAL', '2020-01-01', '2099-12-31', '패스널'),
            ('HONEYWELL', '2020-01-01', '2099-12-31', '허니웰'),
            ('IDEXX', '2020-01-01', '2099-12-31', '아이덱스'),
            ('KEURIG', '2020-10-19', '2099-12-31', '큐리그 닥터페퍼'),
            ('KRAFT', '2020-01-01', '2023-12-18', '크래프트 하인즈'),
            ('LUMENTUM', '2020-01-01', '2021-12-20', '루멘텀'),
            ('MARRIOTT', '2020-01-01', '2099-12-31', '메리어트'),
            ('MICROCHIP', '2020-01-01', '2099-12-31', '마이크로칩'),
            ('MONOLITHIC', '2023-12-18', '2099-12-31', '모놀리식 파워'),
            ('MONSTER', '2020-01-01', '2099-12-31', '몬스터 베버리지'),
            ('NXP', '2020-01-01', '2099-12-31', 'NXP'),
            ("O'REILLY", '2020-01-01', '2099-12-31', '오라일리'),
            ('OLD DOMINION', '2021-12-20', '2099-12-31', '올드 도미니언'),
            ('PACCAR', '2020-01-01', '2099-12-31', '파카'),
            ('PAYCHEX', '2020-01-01', '2099-12-31', '페이첵스'),
            ('PDD', '2020-08-24', '2099-12-31', 'PDD(핀둬둬)'),
            ('REGENERON', '2020-01-01', '2099-12-31', '리제네론'),
            ('ROPER', '2020-01-01', '2099-12-31', '로퍼 테크놀로지'),
            ('ROSS', '2020-01-01', '2099-12-31', '로스 스토어'),
            ('SEAGATE', '2020-01-01', '2021-12-20', '씨게이트'),
            ('SHOPIFY', '2020-01-01', '2099-12-31', '쇼피파이'),
            ('T-MOBILE', '2020-01-01', '2099-12-31', 'T-모바일'),
            ('TAKE-TWO', '2020-01-01', '2099-12-31', '테이크투'),
            ('TERADYNE', '2020-01-01', '2022-12-19', '테라다인'),
            ('THOMSON', '2020-01-01', '2099-12-31', '톰슨 로이터'),
            ('VERTEX', '2020-01-01', '2099-12-31', '버텍스'),
            ('WARNER', '2022-12-19', '2024-12-23', '워너 브라더스'),
            ('WESTERN DIGITAL', '2020-01-01', '2022-12-19', '웨스턴 디지털'),
            ('WORKDAY', '2020-01-01', '2099-12-31', '워크데이'),
            ('XCEL', '2020-01-01', '2099-12-31', '엑셀 에너지'),
            ('MODERNA', '2020-12-21', '2024-12-23', '모더나'),
            ('ZOOM VIDEO', '2020-04-30', '2023-12-18', '줌 비디오'),
            ('RIVIAN', '2021-12-20', '2023-06-20', '리비안'),
            ('LUCID', '2021-12-20', '2023-12-18', '루시드'),
            ('COGNIZANT', '2020-01-01', '2024-12-23', '코그니전트'),
            ('ALNYLAM', '2020-01-01', '2022-12-19', '앨나일람'),
            ('AUTODESK', '2020-01-01', '2099-12-31', '오토데스크'),
            ('AXON', '2024-12-23', '2099-12-31', '액슨 엔터프라이즈'),
            ('BAKER HUGHES', '2022-12-19', '2099-12-31', '베이커 휴즈'),
            ('CONSTELLATION', '2021-12-20', '2099-12-31', '콘스텔레이션'),
            ('DIAMONDBACK', '2022-12-19', '2099-12-31', '다이아몬드백'),
        ]

        def match_nasdaq_100(name, report_date):
            name_upper = str(name).upper()
            for kw, start_d, end_d, kor in NASDAQ_100_RULES:
                if kw in name_upper:
                    if start_d <= report_date <= end_d:
                        return kor
            return None

        def get_institutions_13f_aggregated(force_update=False):
            cache_file = '13f_historical_cache.pkl'
            raw_data = []
            if os.path.exists(cache_file):
                try:
                    with open(cache_file, 'rb') as f:
                        raw_data = pickle.load(f)
                    import pandas as pd
                    raw_data = [item for item in raw_data if pd.to_datetime(item['report_date']) >= pd.to_datetime('2020-01-01')]
                except:
                    pass

            new_data_found = False
            headers = {'User-Agent': 'Sample Company Name AdminContact@samplecompanydomain.com'}
            STOCK_SPLITS = {
                ('APPLE', '2020-09-30'): 4.0,
                ('TESLA', '2020-09-30'): 5.0,
                ('NVIDIA', '2021-09-30'): 4.0,
                ('AMAZON', '2022-06-30'): 20.0,
                ('ALPHABET', '2022-09-30'): 20.0,
                ('TESLA', '2022-09-30'): 3.0,
                ('NVIDIA', '2024-06-30'): 10.0,
                ('BROADCOM', '2024-09-30'): 10.0
        }

            new_records_to_add = []

            for cik in CIK_INFO.keys():
                url = f'https://data.sec.gov/submissions/CIK{cik}.json'
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=5) as response:
                        data = json.loads(response.read().decode())
                    df_13f = pd.DataFrame(data['filings']['recent'])
                    df_13f = df_13f[df_13f['form'].isin(['13F-HR', '13F-HR/A'])]
                    df_13f = df_13f.sort_values('reportDate', ascending=False).head(2) # 최근 2개 분기만

                    for _, row in df_13f.iterrows():
                        report_date = row['reportDate']

                        exists = False
                        for old_item in raw_data + new_records_to_add:
                            if old_item['cik'] == cik and old_item['report_date'] == report_date:
                                exists = True
                                break
                        if exists and not force_update:
                            continue

                        acc_no = row['accessionNumber'].replace('-', '')

                        index_url = f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_no}/index.json'
                        req_idx = urllib.request.Request(index_url, headers=headers)
                        xml_names = []
                        try:
                            with urllib.request.urlopen(req_idx, timeout=5) as r_idx:
                                idx_data = json.loads(r_idx.read().decode())
                                xml_names = [i['name'] for i in idx_data['directory']['item'] if i['name'].endswith('.xml') and 'primary_doc' not in i['name']]
                        except:
                            pass

                        if not xml_names:
                            import time
                            time.sleep(0.12)
                            continue

                        for xml_name in xml_names:
                            info_url = f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_no}/{xml_name}'
                            req_xml = urllib.request.Request(info_url, headers=headers)
                            try:
                                with urllib.request.urlopen(req_xml, timeout=5) as r_xml:
                                    xml_data = r_xml.read()

                                root = ET.fromstring(xml_data)
                                ns = {'ns': 'http://www.sec.gov/edgar/document/thirteenf/informationtable'}
                                if not root.findall('.//ns:infoTable', ns):
                                    ns = {'ns': root.tag.split('}')[0].strip('{')}

                                records = []
                                for info in root.findall('.//ns:infoTable', ns):
                                    putcall = info.find('ns:putCall', ns)
                                    if putcall is not None and putcall.text and putcall.text.strip():
                                        continue

                                    name = info.find('ns:nameOfIssuer', ns)
                                    name = name.text if name is not None else ''
                                    shrs = info.find('.//ns:shrsOrPrnAmt/ns:sshPrnamt', ns)
                                    shrs = int(shrs.text) if shrs is not None else 0
                                    val = info.find('ns:value', ns)
                                    val = int(val.text) if val is not None else 0

                                    if shrs <= 0 or val <= 0:
                                        continue

                                    raw_p = val / shrs
                                    if report_date < '2022-12-31':
                                        val_dollars = val * 1000 if raw_p < 1000 else val
                                    else:
                                        val_dollars = val * 1000 if raw_p < 0.5 else val

                                    records.append({'Name': name, 'Shares': shrs, 'Value': val_dollars})

                                if records:
                                    df_q = pd.DataFrame(records)
                                    df_q = df_q[df_q['Name'].apply(lambda x: any(kw in str(x).upper() for kw, _, _, _ in NASDAQ_100_RULES))]
                                    if not df_q.empty:
                                        df_q = df_q.groupby('Name', as_index=False)[['Shares', 'Value']].sum()
                                        new_records_to_add.append({'cik': cik, 'report_date': report_date, 'df': df_q})
                                        new_data_found = True
                                        break
                            except Exception as e:
                                pass
                            import time
                            time.sleep(0.1)
                except Exception as e:
                    pass

            if new_data_found:
                for new_item in new_records_to_add:
                    raw_data = [item for item in raw_data if not (item['cik'] == new_item['cik'] and item['report_date'] == new_item['report_date'])]
                    raw_data.append(new_item)

                with open(cache_file, 'wb') as f:
                    pickle.dump(raw_data, f)
                st.warning('🚨 기관 신규 매매 업데이트 발생 🚨')

            date_to_ciks = defaultdict(lambda: defaultdict(pd.DataFrame))
            for item in raw_data:
                date_to_ciks[item['report_date']][item['cik']] = item['df']

            sorted_dates = sorted(list(date_to_ciks.keys()), reverse=True)
            quarter_diffs = []

            for i in range(len(sorted_dates)-1):
                date_new = sorted_dates[i]
                date_old = sorted_dates[i+1]

                ciks_new = date_to_ciks[date_new]
                ciks_old = date_to_ciks[date_old]

                all_buy_records = []
                all_sell_records = []

                for cik in CIK_INFO.keys():
                    if cik not in ciks_new or cik not in ciks_old: continue
                    df_new = ciks_new[cik]
                    df_old = ciks_old[cik]

                    if df_new.empty and df_old.empty: continue

                    df_merged = pd.merge(df_new, df_old, on='Name', how='outer', suffixes=('_new', '_old')).fillna(0)

                    def calc_trade_val(row):
                        kor_name = match_nasdaq_100(row['Name'], date_new)
                        if not kor_name:
                            return 0.0, None

                        split_ratio = 1.0
                        for (kw, dt), ratio in STOCK_SPLITS.items():
                            if dt == date_new and kw in str(row['Name']).upper():
                                split_ratio = ratio
                                break

                        shrs_new = row['Shares_new']
                        shrs_old_adj = row['Shares_old'] * split_ratio
                        diff_shrs = shrs_new - shrs_old_adj

                        if shrs_new > 0:
                            price = row['Value_new'] / shrs_new
                        elif shrs_old_adj > 0:
                            price = row['Value_old'] / shrs_old_adj
                        else:
                            price = 0.0
                        return diff_shrs * price, kor_name

                    res_trades = []
                    for _, r in df_merged.iterrows():
                        t_val, k_name = calc_trade_val(r)
                        if t_val != 0.0 and k_name:
                            res_trades.append({'Name': k_name, 'Trade_Value': t_val / 100000000.0, 'cik': cik})

                    if res_trades:
                        df_t = pd.DataFrame(res_trades)
                        all_buy_records.append(df_t[df_t['Trade_Value'] > 0])
                        all_sell_records.append(df_t[df_t['Trade_Value'] < 0])

                if not all_buy_records and not all_sell_records:
                    continue

                buy_df = pd.concat(all_buy_records) if all_buy_records else pd.DataFrame(columns=['Name', 'Trade_Value', 'cik'])
                if not buy_df.empty: buy_df = buy_df.groupby(['Name', 'cik'], as_index=False)['Trade_Value'].sum()
                sell_df = pd.concat(all_sell_records) if all_sell_records else pd.DataFrame(columns=['Name', 'Trade_Value', 'cik'])
                if not sell_df.empty: sell_df = sell_df.groupby(['Name', 'cik'], as_index=False)['Trade_Value'].sum()

                def agg_trades(df, type_str):
                    if df.empty: return pd.DataFrame(columns=['종목명', '기관명', 'Trade_Value_num'])
                    grouped = df.groupby('Name')
                    res = []
                    for name, group in grouped:
                        total_val = group['Trade_Value'].sum()

                        cnames = [CIK_INFO[c]['name'] for c in group['cik']]
                        tooltip_text = f"{type_str} 기관: " + ", ".join(cnames)

                        badges_inner = ""
                        for c in group['cik']:
                            color = CIK_INFO[c]['color']
                            badges_inner += f"<span style='display:inline-block; width:10px; height:10px; background-color:{color}; margin-left:3px; border-radius:2px; border:1px solid #000;'></span>"

                        badges_html = f"<span title='{tooltip_text}' style='cursor:help;'>{badges_inner}</span>"

                        res.append({'종목명': name, '기관명': badges_html, 'Trade_Value_num': total_val})
                    return pd.DataFrame(res)

                buy_agg = agg_trades(buy_df, '매수').sort_values('Trade_Value_num', ascending=False)
                sell_agg = agg_trades(sell_df, '매도').sort_values('Trade_Value_num', ascending=True)

                # 4개 열 구성: 순번 | 종목명 | 기관명 | 거래금액
                buy_top10_list = []
                for idx, r in enumerate(buy_agg.head(10).to_dict('records')):
                    buy_top10_list.append({
                        '순번': str(idx + 1),
                        '종목명': r['종목명'],
                        '기관명': r['기관명'],
                        '거래금액': f"{r['Trade_Value_num']:,.0f}억$"
            })
                if len(buy_agg) > 10:
                    other_val = buy_agg.iloc[10:]['Trade_Value_num'].sum()
                    buy_top10_list.append({
                        '순번': str(len(buy_top10_list) + 1),
                        '종목명': '[기타 종목]',
                        '기관명': '',
                        '거래금액': f"{other_val:,.0f}억$"
            })
                buy_top10 = pd.DataFrame(buy_top10_list)

                sell_top10_list = []
                for idx, r in enumerate(sell_agg.head(10).to_dict('records')):
                    sell_top10_list.append({
                        '순번': str(idx + 1),
                        '종목명': r['종목명'],
                        '기관명': r['기관명'],
                        '거래금액': f"{abs(r['Trade_Value_num']):,.0f}억$"
            })
                if len(sell_agg) > 10:
                    other_val_s = abs(sell_agg.iloc[10:]['Trade_Value_num'].sum())
                    sell_top10_list.append({
                        '순번': str(len(sell_top10_list) + 1),
                        '종목명': '[기타 종목]',
                        '기관명': '',
                        '거래금액': f"{other_val_s:,.0f}억$"
            })
                sell_top10 = pd.DataFrame(sell_top10_list)

                quarter_diffs.append({
                    'report_date': date_new,
                    'date_old': date_old,
                    'buy_sum': buy_agg['Trade_Value_num'].sum() if not buy_agg.empty else 0,
                    'sell_sum': abs(sell_agg['Trade_Value_num'].sum()) if not sell_agg.empty else 0,
                    'buy_top10': buy_top10,
                    'sell_top10': sell_top10
        })

            return quarter_diffs

        st.subheader("QQQ vs TIC vs 20대 주요 기관 13F")

        col_upd1, col_upd2 = st.columns([8, 2])
        with col_upd2:
            force_upd = st.button("🔄 13F 데이터 업데이트")

        if force_upd:
            with st.spinner("최대 1~2분 소요됩니다..."):
                b_data = get_institutions_13f_aggregated(force_update=True)
                st.success("데이터 업데이트 완료!")
        else:
            b_data = get_institutions_13f_aggregated(force_update=False)

        tic_data = get_tic_data_v2(force=True)

        fig_tic = make_subplots(specs=[[{"secondary_y": True}]])

        if b_data is not None:
            buy_dates_all = []
            buy_vals_all = []
            sell_dates_all = []
            sell_vals_all = []
            net_dates_all = []
            net_vals_all = []

            for q in b_data:
                report_date = pd.to_datetime(q['report_date'])
                if report_date.year < 2020:
                    continue
                mid_date = report_date - pd.Timedelta(days=45)
                buy_dates_all.append(mid_date)
                buy_vals_all.append(q['buy_sum'])
                sell_dates_all.append(mid_date)
                sell_vals_all.append(q['sell_sum'])
                net_dates_all.append(mid_date)
                net_vals_all.append(q['buy_sum'] - q['sell_sum'])

                fig_tic.add_shape(type="line", x0=report_date, y0=0, x1=report_date, y1=1, xref='x', yref='paper', line=dict(color="rgba(0,0,0,0.5)", width=0.5, dash="solid"), layer="above")

            korean_days = ['월', '화', '수', '목', '금', '토', '일']
            buy_custom = [f"{d.strftime('%Y-%m-%d')}({korean_days[d.weekday()]})" for d in buy_dates_all]
            sell_custom = [f"{d.strftime('%Y-%m-%d')}({korean_days[d.weekday()]})" for d in sell_dates_all]
            net_custom = [f"{d.strftime('%Y-%m-%d')}({korean_days[d.weekday()]})" for d in net_dates_all]

            # 분기 경계선 (1분기: 1~3월, 2분기: 4~6월, 3분기: 7~9월, 4분기: 10~12월)
            q_starts = [1, 4, 7, 10]
            seen_years = set()
            for d in buy_dates_all:
                for q_m in q_starts:
                    yr = d.year
                    boundary = pd.Timestamp(yr, q_m, 1)
                    key = (yr, q_m)
                    if key not in seen_years and d >= boundary:
                        seen_years.add(key)
                        fig_tic.add_shape(type="line", x0=boundary, y0=0, x1=boundary, y1=1,
                            xref='x', yref='paper', line=dict(color="rgba(150,150,150,0.5)", width=0.7, dash="solid"), layer="below")

        # QQQ / TIC 트레이스 (df 없어도 직접 yfinance로 폴백)
        qqq_series = None
        if 'QQQ' in df.columns:
            qqq_series = df['QQQ'].dropna()
        if qqq_series is None or qqq_series.empty:
            try:
                import yfinance as yf
                _yf_q = yf.download('QQQ', start='2020-01-01', progress=False)
                if isinstance(_yf_q.columns, pd.MultiIndex): _yf_q.columns = _yf_q.columns.get_level_values(0)
                if not _yf_q.empty:
                    qqq_series = _yf_q['Close'].dropna()
                    if getattr(qqq_series.index, 'tz', None) is not None:
                        qqq_series.index = qqq_series.index.tz_localize(None)
            except Exception:
                pass

        # 2020년 이전 데이터 제거
        if qqq_series is not None and not qqq_series.empty:
            qqq_series = qqq_series[qqq_series.index >= pd.Timestamp('2020-01-01')]

        # 1. 호버 최상단 헤더 날짜가 나오도록 QQQ 트레이스를 1순위로 추가
        if qqq_series is not None and not qqq_series.empty:
            korean_days = ['월', '화', '수', '목', '금', '토', '일']
            qqq_custom = [f"{d.strftime('%Y-%m-%d')}({korean_days[d.weekday()]})" for d in qqq_series.index]
            fig_tic.add_trace(go.Scatter(
                x=qqq_series.index, y=qqq_series,
                customdata=qqq_custom,
                name=target_asset, mode='lines+markers',
                marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                hovertemplate="<b>%{customdata}</b><br>QQQ: %{y:,.2f}<extra></extra>"
            ), secondary_y=False)

            # 2. 2순위: TIC 트레이스 추가
            if not tic_data.empty:
                combined_idx = qqq_series.index.union(tic_data.index).sort_values()
                tic_daily = tic_data.reindex(combined_idx).interpolate(method='linear')
                tic_daily = tic_daily.reindex(qqq_series.index)
                if 'TIC' in tic_daily.columns:
                    fig_tic.add_trace(go.Scatter(
                        x=tic_daily.index, y=tic_daily['TIC'],
                        name='TIC', line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                        hovertemplate="TIC: %{y:,.2f}<extra></extra>"
                    ), secondary_y=True)

        # 3. 3순위: 13F 순매수(Net) 실선 트레이스 추가
        if b_data is not None:
            fig_tic.add_trace(go.Scatter(x=net_dates_all, y=net_vals_all, name='순매수(Net)', mode='lines', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), yaxis='y3', hovertemplate="순매수: %{y:,.0f}억$<extra></extra>"))

            # 4. 4~5순위(최하단): 매수대금 및 매도대금 막대그래프를 호버창 최하단에 배치
            fig_tic.add_trace(go.Bar(x=buy_dates_all, y=buy_vals_all, marker_color='rgba(255, 0, 0, 0.25)', name='매수대금', yaxis='y3', hovertemplate="매수대금: %{y:,.0f}억$<extra></extra>", marker_line_width=0.5, marker_line_color='white'))
            fig_tic.add_trace(go.Bar(x=sell_dates_all, y=sell_vals_all, marker_color='rgba(0, 0, 255, 0.25)', name='매도대금', yaxis='y3', hovertemplate="매도대금: %{y:,.0f}억$<extra></extra>", marker_line_width=0.5, marker_line_color='white'))

        fig_tic.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        # QQQ Y축 범위 설정 (active 기간 기준으로 꽉 차게)
        if qqq_series is not None and not qqq_series.empty:
            if active_period_days is not None:
                _tic_min_date = qqq_series.index.max() - pd.Timedelta(days=active_period_days)
                _tic_visible = qqq_series[qqq_series.index >= _tic_min_date]
            else:
                _tic_visible = qqq_series
            if not _tic_visible.empty:
                _tic_qmin = float(_tic_visible.min()) * 0.95
                _tic_qmax = float(_tic_visible.max()) * 1.05
                fig_tic.update_yaxes(range=[_tic_qmin, _tic_qmax], secondary_y=False, **crosshair_yaxis())
            else:
                fig_tic.update_yaxes(**crosshair_yaxis())
        else:
            fig_tic.update_yaxes(**crosshair_yaxis())

        # 오른쪽 Y보조축(TIC) 글씨 크기 축소 (요청 3번 반영)
        fig_tic.update_yaxes(secondary_y=True, tickfont=dict(size=9), **crosshair_yaxis())


        layout_update = dict(
            **COMMON_LAYOUT,
            showlegend=False,
            height=640,
            margin=dict(l=0, r=65, t=45, b=42),
            barmode='group',
            bargap=0,
            bargroupgap=0
        )
        if b_data is not None:
            layout_update['yaxis3'] = dict(
                overlaying='y',
                side='right',
                position=1.0,
                showticklabels=True,
                showgrid=False,
                tickfont=dict(size=6)
            )

        # 기간 라디오 버튼 연동 X축 범위
        _ref_series = qqq_series if (qqq_series is not None and not qqq_series.empty) else None
        if _ref_series is not None:
            if active_period_days is not None:
                _min_date = _ref_series.index.max() - pd.Timedelta(days=active_period_days)
                layout_update['xaxis'] = dict(range=[_min_date, _ref_series.index.max()], hoverformat=" ")
            else:
                layout_update['xaxis'] = dict(range=[_ref_series.index.min(), _ref_series.index.max()], hoverformat=" ")

        if buy_dates_all:
            q_tickvals = []
            q_ticktext = []
            seen_q = set()
            for d in sorted(buy_dates_all):
                q = (d.month - 1) // 3 + 1
                q_key = (d.year, q)
                if q_key not in seen_q:
                    seen_q.add(q_key)
                    q_tickvals.append(d)
                    q_ticktext.append(f"{d.year}Q{q}")
            if 'xaxis' not in layout_update:
                layout_update['xaxis'] = {}
            layout_update['xaxis'].update(dict(
                tickvals=q_tickvals,
                ticktext=q_ticktext,
                tickmode='array',
                tickangle=-45
            ))

        fig_tic.update_xaxes(**crosshair_xaxis())
        fig_tic.update_layout(layout_update)
        fig_tic.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_tic.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_tic.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_tic, use_container_width=True, config=COMMON_CONFIG, key="tic_chart_v400")

        # 순매수 및 TIC 지표 설명 안내 버튼
        with st.expander("ℹ️ 순매수(13F) 및 TIC 지표 상세 안내", expanded=False):
            st.markdown("""
            - **13F 순매수 (Net Buy/Sell)**:
              - 월가 20대 주요 거대 기관(버크셔, 브리지워터, 시타델, 르네상스, NPS 등)이 분기별로 SEC에 제출한 13F 공시를 기반으로 집계한 **나스닥 100 기술주 순매수(매수 - 매도) 대금**입니다.
              - 녹색 실선이 0선 위로 올라가면 기관들의 강력한 순유입(매수 우위), 0선 아래면 차익 실현(매도 우위)을 나타냅니다.
            - **TIC (미국 재무부 국제자본통계: Treasury International Capital)**:
              - 전 세계 해외 외국인(중앙은행, 국부펀드, 해외 민간 투자자)이 미국 주식과 채권 등 미국 금융자산에 순유입(Net Inflow) 또는 순유출(Net Outflow)된 총 자금 흐름을 월별로 집계한 공식 거시 지표입니다.
              - 글로벌 유동성이 미국 시장으로 유입되는지, 혹은 이탈하는지를 한눈에 모니터링할 수 있습니다.
            """)

        NASDAQ_100_CHANGES = {
            '2026-06-30': {'in': ['-'], 'out': ['-']},
            '2026-03-31': {'in': ['월마트'], 'out': ['아스트라제네카']},
            '2025-12-31': {'in': ['코어위브', '네비우스'], 'out': ['바이오젠', '글로벌파운드리스']},
            '2025-09-30': {'in': ['-'], 'out': ['-']},
            '2025-06-30': {'in': ['-'], 'out': ['-']},
            '2025-03-31': {'in': ['-'], 'out': ['-']},
            '2024-12-31': {'in': ['팔란티어', '앱러빈', '마이크로스트레티지', '액슨 엔터프라이즈'], 'out': ['일루미나', '모더나', '슈퍼마이크로', '워너 브라더스']},
            '2024-09-30': {'in': ['-'], 'out': ['-']},
            '2024-06-30': {'in': ['ARM'], 'out': ['시리우스XM']},
            '2024-03-31': {'in': ['린데'], 'out': ['스플렁크']},
            '2023-12-31': {'in': ['도어대시', '몽고DB', '로퍼', '스플렁크', 'CDW', '코카콜라 유로파시픽'], 'out': ['앨나일람', '이베이', '엔페이즈', '징둥닷컴', '루시드', '줌 비디오', '크래프트 하인즈']},
            '2023-09-30': {'in': ['-'], 'out': ['-']},
            '2023-06-30': {'in': ['온 세미컨덕터'], 'out': ['리비안']},
            '2023-03-31': {'in': ['-'], 'out': ['-']},
            '2022-12-31': {'in': ['코히런트', '다이아몬드백', '엔페이즈', '글로벌파운드리스', '리비안', '워너 브라더스', '베이커 휴즈'], 'out': ['바이두', '도큐사인', '매치그룹', '넷이즈', '스카이웍스', '스플렁크', '베리사인']},
            '2022-09-30': {'in': ['-'], 'out': ['-']},
            '2022-06-30': {'in': ['-'], 'out': ['-']},
            '2022-03-31': {'in': ['데이터독', '아스트라제네카'], 'out': ['세레너']},
            '2021-12-31': {'in': ['에어비앤비', '포티넷', '팔로알토', '루시드', '지스케일러', '데이터독'], 'out': ['CDW', '폭스', '세레너', '체크포인트', '인스파이어', '트립닷컴']},
            '2021-09-30': {'in': ['크라우드스트라이크'], 'out': ['맥심 인티그레이티드']},
            '2021-06-30': {'in': ['-'], 'out': ['-']},
            '2021-03-31': {'in': ['-'], 'out': ['-']},
            '2020-12-31': {'in': ['큐리그 닥터페퍼', '모더나', '아메리칸 일렉트릭', '애틀라시안', '마벨 테크놀로지', '오카도', '스플렁크'], 'out': ['웨스턴 디지털', '익스피디아', '리버티 글로벌', '바이오마린', '시트릭스', '테이크투']},
            '2020-09-30': {'in': ['PDD(핀둬둬)'], 'out': ['넷이즈']},
            '2020-06-30': {'in': ['덱스컴', '줌 비디오'], 'out': ['아메리칸 항공', '유나이티드 항공']},
    }

        if b_data is not None and len(b_data) > 0:
            st.markdown("<br><h4>주요 20개 기관 통합 매매 동향 (상위 10종목)</h4>", unsafe_allow_html=True)

            # Show legend for 20 institutions
            legend_html = "<div style='font-size:12px; margin-bottom:10px; padding:10px; border:1px solid #ddd; border-radius:5px;'>"
            legend_html += "<b>통합 20개 기관 범례:</b><br>"
            for cik, info in CIK_INFO.items():
                legend_html += f"<span style='display:inline-block; margin-right:15px;'><span style='display:inline-block; width:12px; height:12px; background-color:{info['color']}; border-radius:2px; border:1px solid #000; vertical-align:middle;'></span> {info['name']}</span>"
            legend_html += "</div>"
            st.markdown(legend_html, unsafe_allow_html=True)

            year_to_q = defaultdict(list)
            for q in b_data:
                year = pd.to_datetime(q['report_date']).year
                if year < 2020:  # 2020년 이전 데이터 표시 제외
                    continue
                year_to_q[year].append(q)

            for year in sorted(year_to_q.keys(), reverse=True):
                with st.expander(f"{year}년", expanded=(year==max(year_to_q.keys()))):
                    for q in year_to_q[year]:
                        r_date = pd.to_datetime(q['report_date'])
                        quarter_num = (r_date.month - 1) // 3 + 1

                        st.markdown(f"<div style='font-weight: bold; margin-top: 10px; margin-bottom: 5px;'>{quarter_num}분기 (보고일: {r_date.strftime('%Y-%m-%d')})</div>", unsafe_allow_html=True)
                        c1, c2 = st.columns(2)

                        buy_df = q['buy_top10'].copy()
                        sell_df = q['sell_top10'].copy()

                        buy_sum_q = q['buy_sum']
                        sell_sum_q = q['sell_sum']

                        # 2행(합계행): 1열:순번="0", 2열:종목명="기술주", 3열:기관명="[총 매수 합계]" or "[총 매도 합계]", 4열:거래금액=총액
                        summary_row_b = pd.DataFrame([{
                            '순번': '0',
                            '종목명': '기술주',
                            '기관명': '[총 매수 합계]',
                            '거래금액': f"{buy_sum_q:,.0f}억$"
                }])
                        if not buy_df.empty:
                            buy_df = pd.concat([summary_row_b, buy_df], ignore_index=True)
                        else:
                            buy_df = summary_row_b

                        summary_row_s = pd.DataFrame([{
                            '순번': '0',
                            '종목명': '기술주',
                            '기관명': '[총 매도 합계]',
                            '거래금액': f"{sell_sum_q:,.0f}억$"
                }])
                        if not sell_df.empty:
                            sell_df = pd.concat([summary_row_s, sell_df], ignore_index=True)
                        else:
                            sell_df = summary_row_s

                        # Apply styles
                        def style_buy(val):
                            return 'background-color: rgba(255, 0, 0, 0.15); font-size: 66%; text-align: center; vertical-align: middle;'
                        def style_sell(val):
                            return 'background-color: rgba(0, 0, 255, 0.15); font-size: 66%; text-align: center; vertical-align: middle;'

                        styled_buy = buy_df.style.map(style_buy)
                        styled_sell = sell_df.style.map(style_sell)

                        with c1:
                            st.markdown(styled_buy.to_html(escape=False, index=False), unsafe_allow_html=True)
                        with c2:
                            st.markdown(styled_sell.to_html(escape=False, index=False), unsafe_allow_html=True)

                        # 분기별 나스닥 100 편입/편출 내역 표시
                        change_info = NASDAQ_100_CHANGES.get(r_date.strftime('%Y-%m-%d'), {'in': ['-'], 'out': ['-']})
                        in_str = " / ".join(change_info['in'])
                        out_str = " / ".join(change_info['out'])

                        change_html = f"<div style='margin-top: 6px; margin-bottom: 12px; padding: 6px 12px; background-color: #f8f9fa; border-left: 3px solid #007bff; border-radius: 4px; font-size: 11px; color: #444; line-height: 1.5;'>"
                        change_html += f"<b>📌 {quarter_num}분기 나스닥 100 종목 변동 내역:</b><br>"
                        change_html += f"- <b>편입:</b> {in_str}<br>"
                        change_html += f"- <b>편출:</b> {out_str}"
                        change_html += "</div>"
                        st.markdown(change_html, unsafe_allow_html=True)


    # ── 소분류 1: 테스트2 ──
    with sub_tabs[1]:
        st.markdown("### 📊 테스트2 (변동성·스큐 지표 및 11대 섹터 ETF·금·버크셔 비교 모니터링)")

        if not df.empty and 'QQQ' in df.columns:
            from plotly.subplots import make_subplots
            import datetime
            import numpy as np

            # 1. 미국 중앙 은행 공식 목표 기준금리(DFEDTARU) 캐시 로드 함수
            @st.cache_data(ttl=86400, show_spinner=False)
            def get_fed_funds_rate_series():
                try:
                    import pandas_datareader.data as web
                    df_fed = web.DataReader('DFEDTARU', 'fred', datetime.datetime(2019, 1, 1), datetime.datetime.today())
                    df_fed.rename(columns={'DFEDTARU': 'FED_RATE'}, inplace=True)
                    df_fed['FED_RATE'] = pd.to_numeric(df_fed['FED_RATE'], errors='coerce')
                    return df_fed
                except Exception:
                    try:
                        import pandas_datareader.data as web
                        df_fed = web.DataReader('FEDFUNDS', 'fred', datetime.datetime(2019, 1, 1), datetime.datetime.today())
                        df_fed.rename(columns={'FEDFUNDS': 'FED_RATE'}, inplace=True)
                        df_fed['FED_RATE'] = pd.to_numeric(df_fed['FED_RATE'], errors='coerce')
                        return df_fed
                    except Exception:
                        return pd.DataFrame()

            fed_data_raw = get_fed_funds_rate_series()

            # 연준 금리 일별 매핑 및 정확한 시계열 금리 변동 추세 색상 계산
            if not fed_data_raw.empty:
                df_full_fed = fed_data_raw.ffill().bfill()

                # 2019년 금리 인하기(2.50%->1.75%)부터 추세 추적 시작 (기본값: 파란색)
                current_col = 'rgba(0, 0, 255, 0.8)'
                color_list = []
                prev_rate = None

                for dt, row in df_full_fed.iterrows():
                    rate = row['FED_RATE']
                    if prev_rate is not None:
                        diff = rate - prev_rate
                        if diff > 1e-4:
                            current_col = 'rgba(213, 0, 0, 1.0)' # 인상: 빨간색
                        elif diff < -1e-4:
                            current_col = 'rgba(0, 0, 255, 0.8)' # 인하: 파란색
                    prev_rate = rate
                    color_list.append(current_col)

                df_full_fed['Bar_Color'] = color_list
                fed_daily = df_full_fed.reindex(df.index).ffill().bfill()
            else:
                fed_daily = pd.DataFrame(index=df.index)
                fed_daily['FED_RATE'] = 0.0
                fed_daily['Bar_Color'] = 'rgba(0, 0, 255, 0.25)'

            # ── [1단계] 2018년부터의 누적 데이터를 바탕으로 10~70일 슬로프합 100% 완전 연산 ──
            daily_sl_port = df['PORT_DEF_50_25_25'].diff().values if 'PORT_DEF_50_25_25' in df.columns else np.zeros(len(df))
            PORT_SLOPE_CONFIGS = [
                (10, -2.2),
                (20, -3.0),
                (30, -3.8),
                (40, -4.5),
                (50, -5.2),
                (60, -5.8),
                (70, -6.2)
            ]
            port_slope_conds = [slope_sum_lagged(daily_sl_port, d) <= th for d, th in PORT_SLOPE_CONFIGS]
            df['port_slope_cnt'] = np.sum(port_slope_conds, axis=0)

            # ── [2단계] 차트 렌더링용 데이터셋은 정확히 2020-01-01부터 시작하도록 분리 (브라우저 부하 최소화) ──
            df_display = df.loc[df.index >= '2020-01-01'].copy()
            if df_display.empty:
                df_display = df.copy()

            now_dt = datetime.datetime.today()
            if active_period_days:
                target_date_test2 = pd.to_datetime(now_dt - datetime.timedelta(days=active_period_days))
                detected_test2 = [i for i, d in enumerate(df_display.index) if d >= target_date_test2]
                slice_idx_start = detected_test2[0] if detected_test2 else 0
                df_slice = df_display.iloc[slice_idx_start:]
            else:
                df_slice = df_display
                slice_idx_start = 0

            # 3. 현재 활성 조회 기간(df_slice) 기준 0~100% 화면 상하 꽉 차는 정규화 함수
            def slice_scale_100(full_s, slice_s):
                s_target = slice_s if (slice_s is not None and not slice_s.dropna().empty) else full_s
                s_clean = s_target.dropna()
                if len(s_clean) == 0:
                    return full_s * 0 + 50.0
                s_min = float(s_clean.min())
                s_max = float(s_clean.max())
                if s_max - s_min == 0:
                    return full_s * 0 + 50.0
                return ((full_s - s_min) / (s_max - s_min)) * 100.0

            # 4. 실시간 XLK 대비 최저 상관관계 1~5위 티커 산출
            sec_compare_tickers = ['XLP', 'XLV', 'XLRE', 'XLU', 'XLF', 'XLY', 'XLB', 'XLE', 'XLC', 'XLI', 'GLD', 'BRK-B', 'PORT_DEF_50_25_25']
            available_secs = [t for t in ['XLK'] + sec_compare_tickers if t in df.columns]

            top1_ticker = None
            lowest_5_series = pd.Series(dtype=float)

            ret_full = df[available_secs].pct_change().dropna()
            ret_5d   = ret_full.iloc[-5:]   if len(ret_full) >= 5   else ret_full
            ret_10d  = ret_full.iloc[-10:]  if len(ret_full) >= 10  else ret_full
            ret_20d  = ret_full.iloc[-20:]  if len(ret_full) >= 20  else ret_full
            ret_60d  = ret_full.iloc[-60:]  if len(ret_full) >= 60  else ret_full
            ret_120d = ret_full.iloc[-120:] if len(ret_full) >= 120 else ret_full
            ret_240d = ret_full.iloc[-240:] if len(ret_full) >= 240 else ret_full
            ret_480d = ret_full.iloc[-480:] if len(ret_full) >= 480 else ret_full
            ret_960d = ret_full.iloc[-960:] if len(ret_full) >= 960 else ret_full

            corr_5d_map   = ret_5d.corr()['XLK'].drop('XLK').to_dict()   if 'XLK' in ret_5d else {}
            corr_10d_map  = ret_10d.corr()['XLK'].drop('XLK').to_dict()  if 'XLK' in ret_10d else {}
            corr_20d_map  = ret_20d.corr()['XLK'].drop('XLK').to_dict()  if 'XLK' in ret_20d else {}
            corr_60d_map  = ret_60d.corr()['XLK'].drop('XLK').to_dict()  if 'XLK' in ret_60d else {}
            corr_120d_map = ret_120d.corr()['XLK'].drop('XLK').to_dict() if 'XLK' in ret_120d else {}
            corr_240d_map = ret_240d.corr()['XLK'].drop('XLK').to_dict() if 'XLK' in ret_240d else {}
            corr_480d_map = ret_480d.corr()['XLK'].drop('XLK').to_dict() if 'XLK' in ret_480d else {}
            corr_960d_map = ret_960d.corr()['XLK'].drop('XLK').to_dict() if 'XLK' in ret_960d else {}

            temp_scores = {}
            for t_sym in available_secs:
                c_list = [corr_5d_map.get(t_sym, 0.0), corr_10d_map.get(t_sym, 0.0), corr_20d_map.get(t_sym, 0.0),
                          corr_60d_map.get(t_sym, 0.0), corr_120d_map.get(t_sym, 0.0), corr_240d_map.get(t_sym, 0.0)]
                temp_scores[t_sym] = sum(c_list)/6.0 + sum([max(0.0, v)*1.5 for v in c_list])
            s_ranked = pd.Series(temp_scores).drop('XLK', errors='ignore').sort_values()
            top1_ticker = s_ranked.index[0] if len(s_ranked) > 0 else 'PORT_DEF_50_25_25'

            port_slope_cnt_display = df_display['port_slope_cnt'].values

            # 5. 2행 1열 혼합 서브플롯 생성
            fig_test2 = make_subplots(
                rows=2, cols=1,
                shared_xaxes=True,
                vertical_spacing=(round(35.0 / max(640, 2 * 640), 4) if 2 > 1 else 0.0),
                subplot_titles=[
                    "📊 1. QQQ vs 변동성(VIXEQ, VIX, VIXEQ-VIX) 및 스큐(SKEW)",
                    "📊 2. 미국 11대 섹터 ETF & GLD & 버크셔B & XLP+XLE+XLV(50%:25%:25%) & 10~70일 슬로프합 저점 감지(7색)"
                ],
                specs=[[{"secondary_y": True}], [{"secondary_y": True}]]
            )

            # X축 호버 날짜는 정확히 2020-01-01부터 시작
            kor_days = ['월', '화', '수', '목', '금', '토', '일']
            hd_test2 = [f"{d.strftime('%Y-%m-%d')}({kor_days[d.weekday()]})" for d in df_display.index]

            # ── [차트 1] Row 1: QQQ (주축 Y1, 0~100 스케일) ──
            qqq_scaled = slice_scale_100(df_display['QQQ'], df_slice['QQQ'])
            fig_test2.add_trace(
                go.Scatter(
                    x=hd_test2, y=qqq_scaled, name="QQQ",
                    customdata=df_display['QQQ'].values,
                    mode='lines+markers',
                    line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                    marker=dict(size=2.25, color='white', line=dict(width=0.375, color='black')),
                    hovertemplate="QQQ: %{customdata:,.2f}<extra></extra>",
                    showlegend=False
                ),
                row=1, col=1, secondary_y=False
            )

            # [차트 1] Row 1: 첫 번째 보조축(Y2) - 변동성 지표 군 (VIXEQ, VIX, VIXEQ-VIX)
            if 'VIXEQ' in df.columns:
                fig_test2.add_trace(
                    go.Scatter(
                        x=hd_test2, y=df_display['VIXEQ'], name="VIXEQ",
                        mode='lines',
                        line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                        hovertemplate="VIXEQ: %{y:.2f}<extra></extra>",
                        showlegend=False
                    ),
                    row=1, col=1, secondary_y=True
                )

            if 'VIX' in df.columns:
                fig_test2.add_trace(
                    go.Scatter(
                        x=hd_test2, y=df_display['VIX'], name="VIX",
                        mode='lines',
                        line=dict(color='rgba(255, 215, 0, 0.7)', width=0.7),
                        hovertemplate="VIX: %{y:.2f}<extra></extra>",
                        showlegend=False
                    ),
                    row=1, col=1, secondary_y=True
                )

            if 'VIXEQ' in df.columns and 'VIX' in df.columns:
                vix_diff_full = df_display['VIXEQ'] - df_display['VIX']
                fig_test2.add_trace(
                    go.Scatter(
                        x=hd_test2, y=vix_diff_full, name="(VIXEQ-VIX)",
                        mode='lines',
                        line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7),
                        hovertemplate="(VIXEQ-VIX): %{y:.2f}<extra></extra>",
                        showlegend=False
                    ),
                    row=1, col=1, secondary_y=True
                )

            # [차트 1] Row 1: 두 번째 독립 보조축(Y5) - SKEW (서브플롯 충돌 방지를 위해 xaxis='x', yaxis='y5' 직접 바인딩)
            if 'SKEW' in df.columns:
                fig_test2.add_trace(
                    go.Scatter(
                        x=hd_test2, y=df_display['SKEW'], name="SKEW",
                        mode='lines',
                        line=dict(color='rgba(0, 0, 128, 0.7)', width=0.7),
                        hovertemplate="SKEW: %{y:.2f}<extra></extra>",
                        xaxis='x',
                        yaxis='y5',
                        showlegend=False
                    )
                )



            # ── [차트 2] Row 2: XLP+XLE+XLV 10~70일 슬로프합 7단계 막대그래프 (규칙 6 및 7-2 준수) ──
            port_slope_color_map = [
                (port_slope_cnt_display == 1, 'rgba(213, 0, 0, 0.60)', '1단계(빨강: 1개 감지)'),
                (port_slope_cnt_display == 2, 'rgba(239, 108, 0, 0.60)', '2단계(주황: 2개 감지)'),
                (port_slope_cnt_display == 3, 'rgba(251, 192, 45, 0.60)', '3단계(노랑: 3개 감지)'),
                (port_slope_cnt_display == 4, 'rgba(76, 175, 80, 0.60)', '4단계(초록: 4개 감지)'),
                (port_slope_cnt_display == 5, 'rgba(129, 212, 250, 0.60)', '5단계(하늘: 5개 감지)'),
                (port_slope_cnt_display == 6, 'rgba(40, 53, 147, 0.60)', '6단계(남색: 6개 감지)'),
                (port_slope_cnt_display == 7, 'rgba(156, 39, 176, 0.60)', '7단계(보라: 7개 감지)')
            ]
            for cond_mask, bar_col, lbl in port_slope_color_map:
                fig_test2.add_trace(
                    go.Bar(
                        x=hd_test2,
                        base=np.where(cond_mask, -500.0, np.nan),
                        y=np.where(cond_mask, 1000.0, np.nan),
                        name=f"방어포트 슬로프합 {lbl}",
                        marker_color=bar_col,
                        marker_line_width=0.5,
                        marker_line_color='white',
                        showlegend=False,
                        customdata=[f"XLP+XLE+XLV 저점 감지: {lbl}" if c else "" for c in cond_mask],
                        hovertemplate="%{customdata}<extra></extra>"
                    ),
                    row=2, col=1, secondary_y=False
                )

            # ── [차트 2] Row 2: XLK (주축 Y3 기준선 - 화면 상하 0~100% 꽉 차게 유지) ──
            if 'XLK' in df.columns:
                xlk_scaled = slice_scale_100(df_display['XLK'], df_slice['XLK'])
                fig_test2.add_trace(
                    go.Scatter(
                        x=hd_test2, y=xlk_scaled, name="XLK(기술주)",
                        customdata=df_display['XLK'].values,
                        mode='lines+markers',
                        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                        marker=dict(size=2.25, color='white', line=dict(width=0.375, color='black')),
                        hovertemplate="XLK(기술주): %{customdata:,.2f}<extra></extra>",
                        showlegend=False,
                        visible=True
                    ),
                    row=2, col=1, secondary_y=False
                )

            if all(c in df.columns for c in ['SGOV', 'GLD', 'XLP']):
                def_base = df_display[['SGOV', 'GLD', 'XLP']].bfill().iloc[0]
                def_idx_full = (
                    0.50 * (df_display['SGOV'] / def_base['SGOV']) +
                    0.25 * (df_display['GLD'] / def_base['GLD']) +
                    0.25 * (df_display['XLP'] / def_base['XLP'])
                ) * 100.0
                def_idx_slice = def_idx_full.iloc[slice_idx_start:]
                def_scaled = slice_scale_100(def_idx_full, def_idx_slice)
                fig_test2.add_trace(
                    go.Scatter(
                        x=hd_test2, y=def_scaled,
                        name="50/25/25 핵심방어 (SGOV 50% + GLD 25% + XLP 25%)",
                        customdata=def_idx_full.values,
                        mode='lines',
                        line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7),
                        hovertemplate="50/25/25 핵심방어(SGOV+GLD+XLP): %{customdata:.2f}<extra></extra>",
                        showlegend=False,
                        visible=True
                    ),
                    row=2, col=1, secondary_y=True
                )

            # [차트 2] Row 2: 첫 번째 보조축(Y4) - 11대 섹터 ETF 및 자산 배치 (0~100 스케일)
            sector_info = [
                ('XLP', 'XLP(필수소비재)', 'rgba(213, 0, 0, 0.95)'),
                ('XLV', 'XLV(헬스케어)', 'rgba(255, 140, 0, 0.7)'),
                ('XLRE', 'XLRE(부동산)', 'rgba(218, 165, 32, 0.7)'),
                ('XLU', 'XLU(유틸리티)', 'rgba(0, 128, 0, 0.7)'),
                ('XLF', 'XLF(금융)', 'rgba(30, 144, 255, 0.7)'),
                ('XLY', 'XLY(경기소비재)', 'rgba(0, 0, 128, 0.7)'),
                ('XLB', 'XLB(소재)', 'rgba(128, 0, 128, 0.7)'),
                ('XLE', 'XLE(에너지)', 'rgba(165, 42, 42, 0.7)'),
                ('XLC', 'XLC(커뮤니케이션)', 'rgba(0, 139, 139, 0.7)'),
                ('XLI', 'XLI(산업재)', 'rgba(105, 105, 105, 0.7)'),
                ('GLD', 'GLD(금)', 'rgba(212, 175, 55, 0.7)'),
                ('BRK-B', '버크셔해서웨이B(BRK-B)', 'rgba(106, 27, 154, 0.7)'),
                ('PORT_DEF_50_25_25', 'XLP+XLE+XLV(50%:25%:25%)', 'rgba(233, 30, 99, 0.7)')
            ]

            # 1위 자산만 초기 활성화(visible=True), 2~5위 및 나머지 섹터는 비활성화(visible='legendonly')
            for ticker, kor_name, color_str in sector_info:
                if ticker in df.columns:
                    sec_scaled = slice_scale_100(df_display[ticker], df_slice[ticker])
                    line_w = 0.7 if ticker in ['PORT_DEF_50_25_25', 'BRK-B'] else 1
                    is_top1 = (ticker == top1_ticker)
                    vis_state = True if is_top1 else 'legendonly'

                    fig_test2.add_trace(
                        go.Scatter(
                            x=hd_test2, y=sec_scaled, name=kor_name,
                            customdata=df_display[ticker].values,
                            mode='lines',
                            line=dict(color=color_str, width=line_w),
                            hovertemplate=f"{kor_name}: %{{customdata:,.2f}}<extra></extra>",
                            showlegend=False,
                            visible=vis_state
                        ),
                        row=2, col=1, secondary_y=True
                    )

            # 레이아웃 공통 설정 및 두 번째 Y보조축(yaxis5, yaxis6) 독립 스케일 등록
            fig_test2.update_layout(
                **COMMON_LAYOUT,
                height=1280,
                showlegend=False,
                barmode='overlay',
                yaxis5=dict(
                    overlaying="y",
                    side="right",
                    position=1.0,
                    showgrid=False,
                    showticklabels=True,
                    tickfont=dict(size=6),
                    range=[100, 180]
                ),
                margin=dict(l=0, r=65, t=45, b=42)
            )

            # 서브플롯 제목 크기 (규칙 5 준수)
            fig_test2.update_annotations(font_size=10, yshift=8, yanchor='bottom')

            # 기본 공통 십자선 설정 우선 적용
            fig_test2.update_yaxes(**crosshair_yaxis())

            # 테두리 사각형 및 십자선 추가
            fig_test2.update_xaxes(type='category', categoryorder='array', categoryarray=hd_test2, **crosshair_xaxis(), row=1, col=1)
            fig_test2.update_xaxes(type='category', categoryorder='array', categoryarray=hd_test2, **crosshair_xaxis(), row=2, col=1)

            # [차트 1] Row 1: 주축 [-2, 102] (조회 기간 0~100% 상하 꽉 찬 화면), 보조축 [-5, 55] (VIX/VIXEQ 범위)
            fig_test2.update_yaxes(range=[-2, 102], showticklabels=True, tickfont=dict(size=6), row=1, col=1, secondary_y=False)
            fig_test2.update_yaxes(range=[-5, 55], showticklabels=True, tickfont=dict(size=6), row=1, col=1, secondary_y=True)

            # [차트 2] Row 2: 주축 [-2, 102], 보조축 [-2, 102] (XLK, 섹터 ETF 및 막대그래프 상하 0~100% 꽉 채우기)
            fig_test2.update_yaxes(range=[-2, 102], zeroline=False, showticklabels=True, tickfont=dict(size=6), row=2, col=1, secondary_y=False)
            fig_test2.update_yaxes(range=[-2, 102], zeroline=False, showticklabels=True, tickfont=dict(size=6), row=2, col=1, secondary_y=True)

            # 기간 라디오 버튼 연동 (차트 1, 차트 2 X축 범위 2020년 1월부터 동기화)
            fig_test2.update_xaxes(range=[slice_idx_start, len(hd_test2) - 1], row=1, col=1)
            fig_test2.update_xaxes(range=[slice_idx_start, len(hd_test2) - 1], row=2, col=1)

            fig_test2.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_test2.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)

            fig_test2.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_test2, use_container_width=True, config=COMMON_CONFIG)

            # ──────────────────────────────────────────────────────────
            # ── 차트 하단: 1. 색깔 감지표 및 2. 슬로프합 지표 성능표 ──
            # ──────────────────────────────────────────────────────────
            st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

            # [1] 방어포트(XLP+XLE+XLV) 10~70일 슬로프합 저점 색깔 감지표 (규칙 7 및 8 준수 - 2020년 1월부터 표시)
            port_detected_dates = [df_display.index[i] for i, c in enumerate(port_slope_cnt_display) if c >= 1]
            port_detected_dates_sorted = sorted(port_detected_dates, reverse=True)

            if port_detected_dates_sorted:
                r100_dates = port_detected_dates_sorted[:100]
                dates_cells = []
                stages_cells = []
                details_cells = []

                bg_colors = {
                    1: "#D50000", 2: "#EF6C00", 3: "#FBC02D", 4: "#4CAF50",
                    5: "#81D4FA", 6: "#283593", 7: "#9C27B0"
        }
                stage_names = {
                    1: "1단계(빨강)", 2: "2단계(주황)", 3: "3단계(노랑)", 4: "4단계(초록)",
                    5: "5단계(하늘)", 6: "6단계(남색)", 7: "7단계(보라)"
        }

                for dt in r100_dates:
                    idx_dt = df_display.index.get_loc(dt)
                    c_val = int(port_slope_cnt_display[idx_dt])
                    bg = bg_colors.get(c_val, "#D50000")
                    s_name = stage_names.get(c_val, f"{c_val}단계")

                    # 날짜 행: 글씨 흰색, 배경 완전 불투명 (규칙 7-3, 7-4, 8)
                    dates_cells.append(f"<td style='background:{bg};color:white;font-weight:bold;border:1px solid #555;padding:5px 6px;text-align:center;vertical-align:middle;font-size:0.75rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")
                    # 감지 등급 행: 글씨색 = 막대색상, 투명도 0 (규칙 7-1, 7-4, 8)
                    stages_cells.append(f"<td style='color:{bg};font-weight:bold;border:1px solid #555;padding:5px 6px;text-align:center;vertical-align:middle;font-size:0.75rem;white-space:nowrap;'>{s_name}</td>")
                    # 동시 감지 수 행
                    details_cells.append(f"<td style='color:{bg};font-weight:bold;border:1px solid #555;padding:5px 6px;text-align:center;vertical-align:middle;font-size:0.75rem;white-space:nowrap;'>{c_val}개 감지</td>")

                tbl_detect_html = f"""
                <div style='margin-top: 10px; margin-bottom: 20px;'>
                    <h5 style='color: #1F4E79; font-weight: bold; margin-bottom: 8px;'>🎯 XLP+XLE+XLV(50%:25%:25%) 10~70일 슬로프합 저점 감지 색깔표 (최근 감지순)</h5>
                    <div style='overflow-x: auto; max-width: 100%; border: 1px solid #555; border-radius: 4px;'>
                        <table style='border-collapse: collapse; width: 100%; text-align: center; vertical-align: middle;'>
                            <thead>
                                <tr style='background-color: #1F4E79; color: white;'>
                                    <th style='border: 1px solid #555; padding: 6px 10px; text-align: center; vertical-align: middle; white-space: nowrap; font-size: 0.8rem;'>감지 날짜</th>
                                    {''.join(dates_cells)}
                                </tr>
                            </thead>
                            <tbody>
                                <tr>
                                    <th style='border: 1px solid #555; padding: 6px 10px; background-color: #f5f5f5; text-align: center; vertical-align: middle; white-space: nowrap; font-size: 0.8rem;'>감지 등급</th>
                                    {''.join(stages_cells)}
                                </tr>
                                <tr>
                                    <th style='border: 1px solid #555; padding: 6px 10px; background-color: #f5f5f5; text-align: center; vertical-align: middle; white-space: nowrap; font-size: 0.8rem;'>동시 감지수</th>
                                    {''.join(details_cells)}
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>
                """
                st.markdown(tbl_detect_html, unsafe_allow_html=True)

            # [2] 방어포트(XLP+XLE+XLV) 10~70일 슬로프합 저점 지표 성능표 (QQQ 저점 대비 실시간 자동 산출)
            port_s_series = pd.Series(port_slope_cnt_display, index=df_display.index)
            port_conditions = {
                "**[1단계] 슬로프 1개 감지 (빨강)**": (port_s_series == 1, "7개 기간(10~70일합 <= -2.2~-6.2) 중 1개 단독 하한 이탈"),
                "**[2단계] 슬로프 2개 감지 (주황)**": (port_s_series == 2, "7개 기간(10~70일합 <= -2.2~-6.2) 중 2개 동시 하한 이탈"),
                "**[3단계] 슬로프 3개 감지 (노랑)**": (port_s_series == 3, "7개 기간(10~70일합 <= -2.2~-6.2) 중 3개 동시 하한 이탈"),
                "**[4단계] 슬로프 4개 감지 (초록)**": (port_s_series == 4, "7개 기간(10~70일합 <= -2.2~-6.2) 중 4개 동시 하한 이탈"),
                "**[5단계] 슬로프 5개 감지 (하늘)**": (port_s_series == 5, "7개 기간(10~70일합 <= -2.2~-6.2) 중 5개 동시 하한 이탈"),
                "**[6단계] 슬로프 6개 감지 (남색)**": (port_s_series == 6, "7개 기간(10~70일합 <= -2.2~-6.2) 중 6개 동시 하한 이탈"),
                "**[7단계] 슬로프 7개 전체 감지 (보라)**": (port_s_series >= 7, "7개 기간(10~70일합 <= -2.2~-6.2) 전체 동시 하한 이탈"),
                "**종합감지(1단계이상)**": (port_s_series >= 1, "7개 기간(10~70일합 <= -2.2~-6.2) 중 1개 이상 하한 이탈"),
                "**강력돌파(5단계이상)**": (port_s_series >= 5, "7개 기간(10~70일합 <= -2.2~-6.2) 중 5개 이상 동시 하한 이탈 (5~7단계)"),
        }
            stats_port = calculate_indicator_stats(df_display, 'QQQ', port_conditions, dd_threshold=0.03)
            st.markdown("<div style='margin-top:5px;'></div>", unsafe_allow_html=True)
            render_stats_table(stats_port, "📊 XLP+XLE+XLV(50%:25%:25%) 슬로프합 저점 지표 성능표 (QQQ 저점 대비)", target_type="저점")

            # ── 차트 하단 지표 설명 단추 및 상관관계 분석 표 ──
            # 1. 지표 설명 단추 (Expander)
            with st.expander("📖 (VIXEQ - VIX) 및 SKEW 지표 상세 설명 보기"):
                st.markdown("""
                <div style='background-color: rgba(31, 78, 121, 0.05); padding: 15px; border-radius: 8px; border-left: 4px solid #1F4E79;'>
                    <h5 style='margin-top: 0; color: #1F4E79; font-weight: bold;'>1. (VIXEQ - VIX) 스프레드 지표</h5>
                    <ul style='font-size: 0.9rem; line-height: 1.6; margin-bottom: 15px;'>
                        <li><b>지표 정의:</b> 나스닥100/주식 변동성 지표(VIXEQ)에서 S&P 500 시장 변동성 지표(VIX)를 차감한 값입니다.</li>
                        <li><b>핵심 의미:</b> 기술주/성장주 중심의 변동성 프리미엄과 시장 전체 변동성 간의 괴리도를 나타냅니다.</li>
                        <li><b>해석 방법:</b> 스프레드가 양수(+)로 크게 확대될 경우 나스닥 기술주에 대한 위험 인식이 시장 전체보다 현저히 높아졌음을 의미하며, 반대로 스프레드가 축소되거나 음수(-)로 전환될 경우 기술주의 상대적 안정성이 부각되는 국면입니다.</li>
                    </ul>
                    <h5 style='margin-top: 10px; color: #1F4E79; font-weight: bold;'>2. SKEW (CBOE Skew Index) 지표</h5>
                    <ul style='font-size: 0.9rem; line-height: 1.6; margin-bottom: 0;'>
                        <li><b>지표 정의:</b> S&P 500 옵션의 OTM(외가격) 풋옵션 가격을 바탕으로 시장의 '블랙스완(극단적 꼬리 위험, Tail Risk)'에 대한 헤지 수요를 측정합니다.</li>
                        <li><b>핵심 의미:</b> 시장 참여자들이 예상치 못한 급락 위험(2~3 표준편차 이상의 꼬리 위험)에 대해 얼마나 많은 프리미엄을 지불하고 있는지를 보여줍니다.</li>
                        <li><b>해석 방법:</b> 
                            <ul>
                                <li><b>100~120:</b> 정상적인 정규분포에 가까운 안정적 시장 심리</li>
                                <li><b>130~140:</b> 극단적 하락 위험에 대한 기관들의 헤지 수요 증가</li>
                                <li><b>140 이상:</b> 고점 과열 국면에서 대규모 급락(꼬리 위험)에 대비한 OTM 풋옵션 매수가 집중되는 상태로, 시장 변곡점 경계 신호로 활용됩니다.</li>
                            </ul>
                        </li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)

            # 2. XLK 대비 상관관계 및 2022 약세장·최근 1년 수익률 분석 표 (13개 전체 자산 순위 표시)
            st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
            st.markdown("#### 🎯 XLK(기술주) 대비 최저 상관관계 13대 자산/섹터 종합 분석 표 (8단계 기간 & 2022 약세장·최근 1년 수익률)")

            # 2022년 약세장 1년 연간수익률 정확한 계산 (2022.01.01 ~ 2022.12.31)
            df_2022_clean = df.loc[(df.index >= pd.to_datetime('2022-01-01')) & (df.index <= pd.to_datetime('2022-12-31')), available_secs].dropna()
            ret_2022_map = {}
            if len(df_2022_clean) > 200:
                for col in available_secs:
                    ret_2022_map[col] = ((df_2022_clean[col].iloc[-1] / df_2022_clean[col].iloc[0]) - 1.0) * 100.0

            # 최근 1년(최근 240영업일) 누적 수익률 정확한 계산
            ret_1y_recent_map = {}
            df_clean_secs = df[available_secs].dropna()
            if len(df_clean_secs) >= 241:
                df_recent_240 = df_clean_secs.iloc[-241:]
                for col in available_secs:
                    ret_1y_recent_map[col] = ((df_recent_240[col].iloc[-1] / df_recent_240[col].iloc[0]) - 1.0) * 100.0

            # 13개 전체 자산 순위 산출: 6개 핵심 기간(초단기 1주/2주, 단기 1개월/3개월, 중기 6개월/1년) 종합 역상관 점수화 방식
            asset_scores = {}
            for t_sym in available_secs:
                c5   = corr_5d_map.get(t_sym, 0.0)
                c10  = corr_10d_map.get(t_sym, 0.0)
                c20  = corr_20d_map.get(t_sym, 0.0)
                c60  = corr_60d_map.get(t_sym, 0.0)
                c120 = corr_120d_map.get(t_sym, 0.0)
                c240 = corr_240d_map.get(t_sym, 0.0)

                c_list = [c5, c10, c20, c60, c120, c240]
                avg_c = sum(c_list) / 6.0
                pos_penalty = sum([max(0.0, val) * 1.5 for val in c_list]) # 양수(+) 구간 페널티
                asset_scores[t_sym] = avg_c + pos_penalty

            # XLK 제외하고 종합 역상관 점수(오름차순) 기준 정렬
            all_ranked_series = pd.Series(asset_scores).drop('XLK', errors='ignore').sort_values()

            if len(all_ranked_series) > 0:
                sec_kor_map = {item[0]: item[1] for item in sector_info}

                badge_colors = ["#E53935", "#FB8C00", "#FDD835", "#43A047", "#039BE5", "#7E57C2", "#8D6E63", "#78909C", "#5C6BC0", "#26A69A", "#66BB6A", "#FFA726", "#8E24AA"]
                text_colors = ["white", "white", "black", "white", "white", "white", "white", "white", "white", "white", "white", "black", "white"]

                rows_html = ""
                for rank_idx, (t_sym, c_val) in enumerate(all_ranked_series.items(), 1):
                    kor_t_name = sec_kor_map.get(t_sym, t_sym)
                    b_col = badge_colors[rank_idx - 1] if rank_idx <= len(badge_colors) else "#757575"
                    t_col = text_colors[rank_idx - 1] if rank_idx <= len(text_colors) else "white"

                    # 8개 실제 영업일 기간별 상관관계율 (%)
                    c_5d   = corr_5d_map.get(t_sym, c_val) * 100.0
                    c_10d  = corr_10d_map.get(t_sym, c_val) * 100.0
                    c_20d  = corr_20d_map.get(t_sym, c_val) * 100.0
                    c_60d  = corr_60d_map.get(t_sym, c_val) * 100.0
                    c_120d = corr_120d_map.get(t_sym, c_val) * 100.0
                    c_240d = corr_240d_map.get(t_sym, c_val) * 100.0
                    c_480d = corr_480d_map.get(t_sym, c_val) * 100.0
                    c_960d = corr_960d_map.get(t_sym, c_val) * 100.0

                    r_2022 = ret_2022_map.get(t_sym, 0.0)
                    r_1y   = ret_1y_recent_map.get(t_sym, 0.0)

                    color_5d   = "#E53935" if c_5d < 0 else "#1E88E5"
                    color_10d  = "#E53935" if c_10d < 0 else "#1E88E5"
                    color_20d  = "#E53935" if c_20d < 0 else "#1E88E5"
                    color_60d  = "#E53935" if c_60d < 0 else "#1E88E5"
                    color_120d = "#E53935" if c_120d < 0 else "#1E88E5"
                    color_240d = "#E53935" if c_240d < 0 else "#1E88E5"
                    color_480d = "#E53935" if c_480d < 0 else "#1E88E5"
                    color_960d = "#E53935" if c_960d < 0 else "#1E88E5"

                    color_r2022 = "#E53935" if r_2022 > 0 else "#1E88E5"
                    color_r1y   = "#E53935" if r_1y > 0 else "#1E88E5"

                    # 1위는 굵게 강조 및 은은한 하이라이트
                    row_font_weight = "bold" if rank_idx == 1 else "normal"
                    row_bg = "background-color: rgba(233, 30, 99, 0.06);" if rank_idx == 1 else ""

                    rows_html += f"""<tr style='{row_bg}'>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle;'><span style='background-color: {b_col}; color: {t_col}; font-weight: bold; padding: 2px 6px; border-radius: 4px;'>{rank_idx}위</span></td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight};'>{kor_t_name}</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_5d};'>{c_5d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_10d};'>{c_10d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_20d};'>{c_20d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_60d};'>{c_60d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_120d};'>{c_120d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_240d};'>{c_240d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_480d};'>{c_480d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_960d};'>{c_960d:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: bold; color: {color_r2022};'>{r_2022:+.2f}%</td>
                        <td style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; font-weight: bold; color: {color_r1y};'>{r_1y:+.2f}%</td>
                    </tr>"""

                tbl_corr_html = f"""<table style='width: 100%; border-collapse: collapse; margin-top: 5px; border: 1px solid #555; text-align: center; vertical-align: middle; font-size: 0.78rem;'>
                    <thead>
                        <tr style='background-color: #1F4E79; color: white;'>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 5%;'>순위</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 19%;'>자산 / 섹터 (한글명)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>초단기<br>(1주/5일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>초단기<br>(2주/10일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>단기<br>(1개월/20일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>단기<br>(3개월/60일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>중기<br>(6개월/120일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>중기<br>(1년/240일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>장기<br>(2년/480일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 7%;'>장기<br>(4년/960일)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 10%;'>약세1년<br>수익률(2022)</th>
                            <th style='border: 1px solid #555; padding: 6px 4px; text-align: center; vertical-align: middle; width: 9%;'>최근1년<br>수익률</th>
                        </tr>
                    </thead>
                    <tbody>{rows_html}</tbody>
                </table>"""
                st.markdown(tbl_corr_html, unsafe_allow_html=True)
            else:
                st.info("선택된 기간의 상관관계 분석 데이터가 충분하지 않습니다.")
        else:
            st.info("데이터를 불러오는 중이거나 데이터가 부족합니다.")


    with sub_tabs[2]:
        st.markdown("### 국내 증시 자금 및 매매동향 모니터링")

        # 1. 3대 모니터링 요약 표 (상단 가로 배치)
        if not df_mon.empty:
            _mon_ffill_cols = [c for c in ['Margin', 'Deposit', 'TradingValue', 'SEC_HYNIX_Val', 'KOSPI_ex_SEC_HYNIX_Val', 'Retail', 'Foreign', 'Institution'] if c in df_mon.columns]
            df_mon_filled = df_mon.copy()
            df_mon_filled[_mon_ffill_cols] = df_mon_filled[_mon_ffill_cols].ffill()
            df_mon_latest = df_mon_filled.dropna(subset=['KOSPI']).tail(6)

            def format_change_cell(val_today, val_yesterday, divisor, unit):
                if pd.isna(val_today) or pd.isna(val_yesterday):
                    return "<td style='padding:3px 6px;border:1px solid #444;text-align:center;'>-</td>"
                diff = val_today - val_yesterday
                pct = (diff / abs(val_yesterday)) * 100 if val_yesterday != 0 else 0

                color = "red" if diff > 0 else "blue" if diff < 0 else "#ccc"
                diff_val = diff / divisor

                if divisor != 1:
                    diff_str = f"{diff_val:.2f}{unit}"
                else:
                    diff_str = f"{int(diff_val):,d}{unit}"

                display_str = f"{diff_str} ({pct:.2f}%)"
                return f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;font-weight:bold;color:{color};'>{display_str}</td>"

            def build_monitoring_table_1(df):
                rows = []
                for i in range(len(df) - 1, 0, -1):
                    row_today = df.iloc[i]
                    row_yesterday = df.iloc[i - 1]
                    date_str = df.index[i].strftime('%Y-%m-%d')

                    margin_today = f"{row_today['Margin']/10000:.2f}조" if pd.notna(row_today['Margin']) else "-"
                    deposit_today = f"{row_today['Deposit']/10000:.2f}조" if pd.notna(row_today['Deposit']) else "-"

                    margin_change_td = format_change_cell(row_today['Margin'], row_yesterday['Margin'], 10000, "조")
                    deposit_change_td = format_change_cell(row_today['Deposit'], row_yesterday['Deposit'], 10000, "조")

                    rows.append(
                        f"<tr>"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;font-weight:bold;'>{date_str}</td>"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;'>{margin_today}</td>"
                        f"{margin_change_td}"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;'>{deposit_today}</td>"
                        f"{deposit_change_td}"
                        f"</tr>"
                    )
                return (
                    f"<div style='margin-bottom: 0.5rem;'>"
                    f"<span style='font-size:0.75rem; font-weight:600;'>📊 1. 신용잔고 · 고객예탁금 (최근 5일)</span>"
                    f"<table style='border-collapse:collapse;width:100%;margin-top:2px;font-size:0.7rem;line-height:1.2;text-align:center;'>"
                    f"<thead>"
                    f"<tr style='background:#1F4E79;color:white;'>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>날짜</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>신용잔고</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>신용잔고 증감</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>예탁금</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>예탁금 증감</th>"
                    f"</tr>"
                    f"</thead>"
                    f"<tbody>{''.join(rows)}</tbody>"
                    f"</table>"
                    f"</div>"
                )

            def build_monitoring_table_2(df):
                rows = []
                for i in range(len(df) - 1, 0, -1):
                    row_today = df.iloc[i]
                    row_yesterday = df.iloc[i - 1]
                    date_str = df.index[i].strftime('%Y-%m-%d')

                    val_today = f"{row_today['TradingValue']/1000000:.2f}조" if pd.notna(row_today['TradingValue']) else "-"
                    change_td = format_change_cell(row_today['TradingValue'], row_yesterday['TradingValue'], 1000000, "조")

                    rows.append(
                        f"<tr>"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;font-weight:bold;'>{date_str}</td>"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;'>{val_today}</td>"
                        f"{change_td}"
                        f"</tr>"
                    )
                return (
                    f"<div style='margin-bottom: 0.5rem;'>"
                    f"<span style='font-size:0.75rem; font-weight:600;'>📊 2. 일일거래대금 (최근 5일)</span>"
                    f"<table style='border-collapse:collapse;width:100%;margin-top:2px;font-size:0.7rem;line-height:1.2;text-align:center;'>"
                    f"<thead>"
                    f"<tr style='background:#1F4E79;color:white;'>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>날짜</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>거래대금</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>거래대금 증감</th>"
                    f"</tr>"
                    f"</thead>"
                    f"<tbody>{''.join(rows)}</tbody>"
                    f"</table>"
                    f"</div>"
                )

            def build_monitoring_table_3(df):
                rows = []
                for i in range(len(df) - 1, 0, -1):
                    row_today = df.iloc[i]
                    row_yesterday = df.iloc[i - 1]
                    date_str = df.index[i].strftime('%Y-%m-%d')

                    def val_str(v):
                        if pd.isna(v): return "-"
                        return f"{int(v):,d}억"

                    r_today = val_str(row_today['Retail'])
                    f_today = val_str(row_today['Foreign'])
                    i_today = val_str(row_today['Institution'])

                    r_change = format_change_cell(row_today['Retail'], row_yesterday['Retail'], 1, "억")
                    f_change = format_change_cell(row_today['Foreign'], row_yesterday['Foreign'], 1, "억")
                    i_change = format_change_cell(row_today['Institution'], row_yesterday['Institution'], 1, "억")

                    rows.append(
                        f"<tr>"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;font-weight:bold;'>{date_str}</td>"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;'>{r_today}</td>"
                        f"{r_change}"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;'>{f_today}</td>"
                        f"{f_change}"
                        f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;'>{i_today}</td>"
                        f"{i_change}"
                        f"</tr>"
                    )
                return (
                    f"<div style='margin-bottom: 0.5rem;'>"
                    f"<span style='font-size:0.75rem; font-weight:600;'>📊 3. 투자자별 일일 순매수 (최근 5일)</span>"
                    f"<table style='border-collapse:collapse;width:100%;margin-top:2px;font-size:0.7rem;line-height:1.2;text-align:center;'>"
                    f"<thead>"
                    f"<tr style='background:#1F4E79;color:white;'>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>날짜</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>개인</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>개인증감</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>외국인</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>외국인 증감</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>기관</th>"
                    f"<th style='padding:3px 6px;border:1px solid #444;'>기관 증감</th>"
                    f"</tr>"
                    f"</thead>"
                    f"<tbody>{''.join(rows)}</tbody>"
                    f"</table>"
                    f"</div>"
                )
            if not df_mon.empty:
                df_mon_plot = df_mon.dropna(subset=['KOSPI']).copy()
                hd_mon = [fmt_date_kor(d) for d in df_mon_plot.index]
                if active_period_days:
                    target_start = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                    detected_indices = [i for i, d in enumerate(df_mon_plot.index) if d >= target_start]
                    initial_x_range_mon = [detected_indices[0], len(hd_mon) - 1] if detected_indices else None
                else:
                    initial_x_range_mon = None

                if active_period_days and detected_indices:
                    k_prices = df_mon_plot['KOSPI'].iloc[detected_indices[0]:]
                    if not k_prices.dropna().empty:
                        kmin, kmax = float(k_prices.dropna().min()), float(k_prices.dropna().max())
                    else:
                        kmin, kmax = 0, 100
                else:
                    k_prices_all = df_mon_plot['KOSPI'].dropna()
                    if not k_prices_all.empty:
                        kmin, kmax = float(k_prices_all.min()), float(k_prices_all.max())
                    else:
                        kmin, kmax = 0, 100

                # ── 통합 요약 표 (차트 위에 배치) ──
                _tbl_ffill_cols = [c for c in ['Margin', 'Deposit', 'TradingValue', 'SEC_HYNIX_Val', 'KOSPI_ex_SEC_HYNIX_Val', 'Retail', 'Foreign', 'Institution'] if c in df_mon_plot.columns]
                df_tbl_src = df_mon_plot.copy()
                df_tbl_src[_tbl_ffill_cols] = df_tbl_src[_tbl_ffill_cols].ffill()
                df_tbl = df_tbl_src.dropna(subset=['KOSPI']).tail(6).copy()

                def _fc(v_t, v_y, div, unit):
                    if pd.isna(v_t) or pd.isna(v_y):
                        return "<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>-</td>"
                    diff = v_t - v_y
                    pct = (diff / abs(v_y)) * 100 if v_y != 0 else 0
                    color = 'red' if diff > 0 else 'blue' if diff < 0 else '#ccc'
                    dv = diff / div
                    ds = f"{dv:.2f}{unit}" if div != 1 else f"{int(dv):,d}{unit}"
                    return f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;font-weight:bold;color:{color};'>{ds}<br><span style='font-size:0.65em;'>({pct:.1f}%)</span></td>"

                def _v(v, div, unit, fmt='.2f'):
                    if pd.isna(v): return "-"
                    vv = v / div
                    if fmt == 'd': return f"{int(vv):,d}{unit}"
                    return f"{vv:{fmt}}{unit}"

                tbl_rows = []
                for i in range(len(df_tbl) - 1, 0, -1):
                    rt = df_tbl.iloc[i]
                    ry = df_tbl.iloc[i - 1]
                    ds = df_tbl.index[i].strftime('%Y-%m-%d')
                    kospi_str = _v(rt.get('KOSPI', float('nan')), 1, '', '.2f')
                    margin_str = _v(rt.get('Margin', float('nan')), 10000, '조')
                    deposit_str = _v(rt.get('Deposit', float('nan')), 10000, '조')
                    trading_str = _v(rt.get('TradingValue', float('nan')), 1000000, '조')
                    retail_str = _v(rt.get('Retail', float('nan')), 1, '억', 'd')
                    foreign_str = _v(rt.get('Foreign', float('nan')), 1, '억', 'd')
                    inst_str = _v(rt.get('Institution', float('nan')), 1, '억', 'd')

                    margin_chg = _fc(rt.get('Margin', float('nan')), ry.get('Margin', float('nan')), 10000, '조')
                    deposit_chg = _fc(rt.get('Deposit', float('nan')), ry.get('Deposit', float('nan')), 10000, '조')
                    trading_chg = _fc(rt.get('TradingValue', float('nan')), ry.get('TradingValue', float('nan')), 1000000, '조')
                    retail_chg = _fc(rt.get('Retail', float('nan')), ry.get('Retail', float('nan')), 1, '억')
                    foreign_chg = _fc(rt.get('Foreign', float('nan')), ry.get('Foreign', float('nan')), 1, '억')
                    inst_chg = _fc(rt.get('Institution', float('nan')), ry.get('Institution', float('nan')), 1, '억')

                    tbl_rows.append(
                        f"<tr>"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;font-weight:bold;'>{ds}</td>"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>{kospi_str}</td>"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>{margin_str}</td>"
                        f"{margin_chg}"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>{deposit_str}</td>"
                        f"{deposit_chg}"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>{trading_str}</td>"
                        f"{trading_chg}"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>{retail_str}</td>"
                        f"{retail_chg}"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>{foreign_str}</td>"
                        f"{foreign_chg}"
                        f"<td style='padding:2px 5px;border:1px solid #444;text-align:center;'>{inst_str}</td>"
                        f"{inst_chg}"
                        f"</tr>"
                    )

                th_style = "padding:3px 5px;border:1px solid #444;text-align:center;"
                unified_table_html = (
                    "<div style='margin-bottom:0.8rem;'>"
                    "<span style='font-size:0.75rem;font-weight:600;'>📊 국내 증시 일일 지표 요약 (최근 5일)</span>"
                    "<div style='overflow-x:auto;'>"
                    "<table style='border-collapse:collapse;width:100%;margin-top:4px;font-size:0.68rem;line-height:1.2;text-align:center;'>"
                    "<thead>"
                    "<tr style='background:#1F4E79;color:white;'>"
                    f"<th style='{th_style}'>날짜</th>"
                    f"<th style='{th_style}'>코스피</th>"
                    f"<th style='{th_style}'>신용잔고</th>"
                    f"<th style='{th_style}'>신용잔고 증감</th>"
                    f"<th style='{th_style}'>예탁금</th>"
                    f"<th style='{th_style}'>예탁금 증감</th>"
                    f"<th style='{th_style}'>거래대금</th>"
                    f"<th style='{th_style}'>거래대금 증감</th>"
                    f"<th style='{th_style}'>개인 순매수</th>"
                    f"<th style='{th_style}'>개인 증감</th>"
                    f"<th style='{th_style}'>외국인 순매수</th>"
                    f"<th style='{th_style}'>외국인 증감</th>"
                    f"<th style='{th_style}'>기관 순매수</th>"
                    f"<th style='{th_style}'>기관 증감</th>"
                    "</tr></thead>"
                    f"<tbody>{''.join(tbl_rows)}</tbody>"
                    "</table></div></div>"
                )
                st.markdown(unified_table_html, unsafe_allow_html=True)

                # ── Helper: KOSPI 트레이스 추가 ──
                def add_kospi_trace(fig, row=1, show_leg=False):
                    fig.add_trace(go.Scatter(
                        x=hd_mon, y=df_mon_plot['KOSPI'],
                        name="코스피 지수", mode='lines+markers',
                        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                        showlegend=show_leg,
                        connectgaps=True,
                        hovertemplate='코스피: %{y:,.2f}<extra></extra>'
                    ), row=row, col=1, secondary_y=False)

                # 신용잔고 스케일 조정
                valid_dep = df_mon_plot['Deposit'].dropna()
                valid_mar = df_mon_plot['Margin'].dropna()

                dep_min = float(valid_dep.min()) / 10000.0 if not valid_dep.empty else 0
                dep_max = float(valid_dep.max()) / 10000.0 if not valid_dep.empty else 1
                mar_min = float(valid_mar.min()) / 10000.0 if not valid_mar.empty else 0
                mar_max = float(valid_mar.max()) / 10000.0 if not valid_mar.empty else 1
                if mar_max > mar_min:
                    df_mon_plot['Margin_Scaled'] = dep_min + (df_mon_plot['Margin']/10000.0 - mar_min) * (dep_max - dep_min) / (mar_max - mar_min)
                else:
                    df_mon_plot['Margin_Scaled'] = df_mon_plot['Margin']/10000.0

                # 외국인 순매수 막대 스케일 조정
                raw_flow = df_mon_plot['Foreign'] / 10000.0
                max_abs_flow = float(raw_flow.abs().max())
                max_abs_cum = float(pd.concat([
                    (df_mon_plot['Retail_Cum']/10000.0).abs(),
                    (df_mon_plot['Foreign_Cum']/10000.0).abs(),
                    (df_mon_plot['Institution_Cum']/10000.0).abs()
                ]).max())
                factor = (max_abs_cum * 0.7) / max_abs_flow if max_abs_flow > 0 else 1.0
                sq_val = raw_flow * factor
                bar_colors = ['rgba(255, 105, 180, 0.25)' if val >= 0 else 'rgba(129, 212, 250, 0.25)' for val in df_mon_plot['Foreign']]

                # ── 4개 서브플롯으로 통합 (shared_xaxes=True → X축 연동) ──
        # 미수금 반대매매 비중 및 정기예금 잔액 파생 지표 및 패닉셀 감지 생성
        # 1. 실제 금융투자협회(KOFIA) 데이터 연결 및 스케일링 (0~100 스케일링, 호버에는 실제 원본 수치 표시)
        def min_max_scale(series):
            s = series.dropna()
            if s.empty:
                return series * 0
            s_min, s_max = float(s.min()), float(s.max())
            if s_max > s_min:
                return (series - s_min) / (s_max - s_min) * 100.0
            return series * 0

        mar_raw = df_mon_plot["Margin"] / 10000.0 if "Margin" in df_mon_plot.columns else pd.Series(dtype=float)
        dep_raw = df_mon_plot["Deposit"] / 10000.0 if "Deposit" in df_mon_plot.columns else pd.Series(dtype=float)
        liq_raw = df_mon_plot["Margin_Liquidation_Ratio"] if "Margin_Liquidation_Ratio" in df_mon_plot.columns else pd.Series(dtype=float)
        cma_raw = df_mon_plot["CMA_Balance"] if "CMA_Balance" in df_mon_plot.columns else pd.Series(dtype=float)
        loan_raw = df_mon_plot["Loan_Balance"] if "Loan_Balance" in df_mon_plot.columns else pd.Series(dtype=float)

        df_mon_plot["Margin_Full_Scaled"] = min_max_scale(mar_raw)
        df_mon_plot["Deposit_Full_Scaled"] = min_max_scale(dep_raw)
        df_mon_plot["Liquidation_Full_Scaled"] = min_max_scale(liq_raw) / 3.0  # 1/3 크기 조절
        df_mon_plot["CMA_Full_Scaled"] = min_max_scale(cma_raw)
        df_mon_plot["Loan_Full_Scaled"] = min_max_scale(loan_raw)

        # 2. 투매/패닉셀 저점 포착 신호 (실제 미수금 반대매매비중 2.0% 이상 AND KOSPI 급락 -1.5% 이하)
        kospi_ret_series = df_mon_plot["KOSPI"].pct_change().fillna(0) * 100
        panic_sell_cond = (liq_raw >= 2.0) & (kospi_ret_series <= -1.5)
        max_kospi_val = float(df_mon_plot["KOSPI"].max())

        fig_mon_all = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=(round(35.0 / max(640, 4 * 640), 4) if 4 > 1 else 0.0),
            subplot_titles=(
                "코스피 & 신용잔고 / 고객예탁금",
                "코스피 & 일일거래대금 추이",
                "코스피 & 삼성전자+하이닉스 비율",
                "코스피 & 투자자별 누적 및 일일 외국인 순매수"
            ),
            specs=[[{"secondary_y": True}]] * 4
        )

        # Row 1: 패닉셀 저점 포착 막대 + KOSPI + 5대 보조지표 (0~100 스케일링 + 호버 실제수치)
        # 1. 패닉셀/투매 저점 포착 막대 (규칙 6번 준수)
        fig_mon_all.add_trace(
            go.Bar(
                x=hd_mon,
                y=np.where(panic_sell_cond, max_kospi_val * 1.2, np.nan),
                name="투매/패닉셀 저점 포착",
                marker_color="rgba(255, 0, 0, 0.25)",
                marker_line_width=0.5,
                marker_line_color="white",
                showlegend=False,
                hovertemplate="투매/패닉셀 저점 포착 신호 감지<extra></extra>"
            ),
            row=1, col=1, secondary_y=False
        )
        add_kospi_trace(fig_mon_all, row=1)

        # 보조지표 1: 신용잔고 (빨간색 - 규칙 1번)
        fig_mon_all.add_trace(go.Scatter(
            x=hd_mon, y=df_mon_plot["Margin_Full_Scaled"],
            name="신용잔고",
            line=dict(color="rgba(213, 0, 0, 0.95)", width=0.7),
            customdata=mar_raw,
            hovertemplate="신용잔고: %{customdata:.2f}조원<extra></extra>",
            connectgaps=True, showlegend=False
        ), row=1, col=1, secondary_y=True)

        # 보조지표 2: 고객예탁금 (노란색 - 규칙 1번)
        fig_mon_all.add_trace(go.Scatter(
            x=hd_mon, y=df_mon_plot["Deposit_Full_Scaled"],
            name="고객예탁금",
            line=dict(color="rgba(235, 170, 0, 0.95)", width=0.7),
            customdata=dep_raw,
            hovertemplate="고객예탁금: %{customdata:.2f}조원<extra></extra>",
            connectgaps=True, showlegend=False
        ), row=1, col=1, secondary_y=True)

        # 보조지표 3: 미수금 반대매매 비중(%) (초록색 - 두 번째 Y보조축 yaxis9 독립 바인딩)
        fig_mon_all.add_trace(go.Scatter(
            x=hd_mon, y=liq_raw,
            name="미수금 반대매매 비중(%)",
            line=dict(color="rgba(0, 128, 0, 0.7)", width=0.7),
            hovertemplate="미수금 반대매매비중: %{y:.2f}%<extra></extra>",
            connectgaps=True, showlegend=False,
            xaxis='x', yaxis='y9'
        ))

        # 보조지표 4: CMA 잔고 (남색 - 규칙 1번, 실제 KOFIA 데이터)
        fig_mon_all.add_trace(go.Scatter(
            x=hd_mon, y=df_mon_plot["CMA_Full_Scaled"],
            name="CMA 잔고(조원)",
            line=dict(color="rgba(0, 0, 128, 0.7)", width=0.7),
            customdata=cma_raw,
            hovertemplate="CMA잔고: %{customdata:.2f}조원<extra></extra>",
            connectgaps=True, showlegend=False
        ), row=1, col=1, secondary_y=True)

        # 보조지표 5: 대차잔고 (보라색 - 규칙 1번, 실제 KOFIA 데이터)
        fig_mon_all.add_trace(go.Scatter(
            x=hd_mon, y=df_mon_plot["Loan_Full_Scaled"],
            name="대차잔고(조원)",
            line=dict(color="rgba(128, 0, 128, 0.7)", width=0.7),
            customdata=loan_raw,
            hovertemplate="대차잔고: %{customdata:.2f}조원<extra></extra>",
            connectgaps=True, showlegend=False
        ), row=1, col=1, secondary_y=True)

        # Row 2: 거래대금
        add_kosPI_trace = add_kospi_trace(fig_mon_all, row=2)
        fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=df_mon_plot['TradingValue']/1000000.0, name="코스피 거래대금", line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), connectgaps=True, hovertemplate="코스피 거래대금: %{y:.2f}조<extra></extra>"), row=2, col=1, secondary_y=True)
        fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=df_mon_plot['SEC_HYNIX_Val']/1000000.0, name="삼닉 거래대금", line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7), connectgaps=True, hovertemplate="삼닉 거래대금: %{y:.2f}조<extra></extra>"), row=2, col=1, secondary_y=True)
        fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=df_mon_plot['KOSPI_ex_SEC_HYNIX_Val']/1000000.0, name="코스피-삼닉", line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate="코스피-삼닉 거래대금: %{y:.2f}조<extra></extra>"), row=2, col=1, secondary_y=True)

        # Row 3: 삼닉/그외 비율
        add_kospi_trace(fig_mon_all, row=3)
        raw_ratio = df_mon_plot['SEC_HYNIX_Val'] / (df_mon_plot['KOSPI_ex_SEC_HYNIX_Val'] + 1e-10)
        fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=raw_ratio, name="삼닉/그외 비율", line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), connectgaps=True, hovertemplate="삼닉/그외 비율: %{y:.4f}<extra></extra>"), row=3, col=1, secondary_y=True)

        # Row 4: 투자자별 누적 순매수 + 일일 외국인 순매수 막대 병합 (일일 외국인 순매수 막대: yaxis10 독립 바인딩)
        add_kospi_trace(fig_mon_all, row=4)
        fig_mon_all.add_trace(go.Bar(
            x=hd_mon, y=raw_flow,
            name="일일 외국인순매수",
            marker_color=bar_colors,
            marker_line_width=0.5,
            marker_line_color='white',
            hovertemplate='일일 외국인순매수: %{y:+.4f}조<extra></extra>',
            xaxis='x4', yaxis='y10'
        ))
        fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=df_mon_plot['Retail_Cum']/10000, name="개인 누적", line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7), connectgaps=True, hovertemplate='개인 누적: %{y:.2f}조<extra></extra>'), row=4, col=1, secondary_y=True)
        fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=df_mon_plot['Foreign_Cum']/10000, name="외국인 누적", line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), connectgaps=True, hovertemplate='외국인 누적: %{y:.2f}조<extra></extra>'), row=4, col=1, secondary_y=True)
        fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=df_mon_plot['Institution_Cum']/10000, name="기관 누적", line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate='기관 누적: %{y:.2f}조<extra></extra>'), row=4, col=1, secondary_y=True)

        # 레이아웃 통합
        fig_mon_all.update_layout(
            **COMMON_LAYOUT,
            height=2560,
            margin=dict(l=0, r=65, t=45, b=42),
            showlegend=False,
            yaxis9=dict(
                overlaying='y',
                side='right',
                position=1.0,
                showticklabels=True,
                tickfont=dict(size=6)
            ),
            yaxis10=dict(
                overlaying='y7',
                side='right',
                position=1.0,
                showticklabels=True,
                tickfont=dict(size=6)
            )
        )
        fig_mon_all.update_annotations(font_size=10, yshift=8, yanchor='bottom')

        # 각 서브플롯 테두리 + Y축 범위 + X축 category
        for r_idx in range(1, 5):
            fig_mon_all.update_yaxes(range=[kmin*0.95, kmax*1.05], **crosshair_yaxis(), secondary_y=False, row=r_idx, col=1)

        # 보조 Y축 범위 개별 설정
        fig_mon_all.update_yaxes(**crosshair_yaxis(), secondary_y=True, row=1, col=1)
        fig_mon_all.update_yaxes(range=[0, 120], **crosshair_yaxis(), secondary_y=True, row=2, col=1)
        fig_mon_all.update_yaxes(range=[0, 5], **crosshair_yaxis(), secondary_y=True, row=3, col=1)

        # 누적 Y축 범위 (Row 4)
        sec_y_series = pd.concat([
        df_mon_plot['Retail_Cum']/10000,
        df_mon_plot['Foreign_Cum']/10000,
        df_mon_plot['Institution_Cum']/10000,
        sq_val
        ]).replace([np.inf, -np.inf], np.nan).dropna()
        if not sec_y_series.empty:
            sec_ymin, sec_ymax = float(sec_y_series.min()), float(sec_y_series.max())
            fig_mon_all.update_yaxes(range=[sec_ymin - abs(sec_ymin)*0.1, sec_ymax * 1.1], **crosshair_yaxis(), secondary_y=True, row=4, col=1)

        # X축: shared_xaxes 하단 하나만 category + 범위 설정
        for r_idx in range(1, 5):
            fig_mon_all.update_xaxes(type='category', **crosshair_xaxis(), row=r_idx, col=1)

        if initial_x_range_mon:
            fig_mon_all.update_xaxes(range=initial_x_range_mon, row=4, col=1)

            fig_mon_all.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_mon_all.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_mon_all.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_mon_all, use_container_width=True, config=COMMON_CONFIG)
        else:
            st.info("모니터링 데이터가 부족합니다.")



    # ── 소분류 3: 등락현황 ──
    with sub_tabs[3]:
        st.markdown("### 국내외 증시 등락 현황")
        with st.spinner("국내외 등락현황 데이터를 가져오는 중..."):
            kp_b, kd_b, ndx_b = fetch_historical_breadth()
            kp_p, kd_p, qqq_p = fetch_index_prices()
        def build_historical_breadth_table(df_b, title, is_us=False, ps=None):
            if df_b.empty:
                return f"<b>{title}</b><br>데이터를 가져올 수 없습니다."
            if ps is not None and len(ps) > 0:
                try:
                    df_b = df_b.reindex(ps.index, method='ffill')
                except Exception:
                    pass
            df_sub = df_b.tail(5)
            headers = ["<th style='padding:3px 6px;border:1px solid #444;color:white;background:#1F4E79;text-align:center;'>날짜</th>"]
            cols = ['상한가', '상승', '보합', '하락', '하한가'] if not is_us else ['상승', '보합', '하락']
            for col in cols:
                headers.append(f"<th style='padding:3px 6px;border:1px solid #444;color:white;background:#1F4E79;text-align:center;'>{col}</th>")
            headers.append("<th style='padding:3px 6px;border:1px solid #444;color:white;background:#1F4E79;text-align:center;'>상하비율</th>")

            rows = []
            CM = {'상한가':'#CC0000','상승':'#FF6B9D','보합':'#DDDDDD','하락':'#81D4FA','하한가':'#3399FF'}
            for idx, row in df_sub.iloc[::-1].iterrows():
                date_str = pd.to_datetime(idx).strftime('%Y-%m-%d')
                row_html = [f"<td style='padding:3px 6px;border:1px solid #444;text-align:center;font-weight:bold;'>{date_str}</td>"]
                for col in cols:
                    val = row.get(col, 0)
                    c = CM.get(col, '#FFF')
                    row_html.append(f"<td style='padding:3px 6px;border:1px solid #444;font-weight:bold;color:{c};text-align:center;'>{int(val) if pd.notna(val) else '0'}</td>")

                # 상하비율 계산
                if not is_us:
                    up_val = row.get('상한가', 0) + row.get('상승', 0)
                    dn_val = row.get('하락', 0) + row.get('하한가', 0)
                else:
                    up_val = row.get('상승', 0)
                    dn_val = row.get('하락', 0)

                tot_val = up_val + dn_val
                ratio = ((up_val - dn_val) / tot_val * 100) if tot_val > 0 else 0.0
                r_color = '#FF6B9D' if ratio >= 0 else '#81D4FA'
                row_html.append(f"<td style='padding:3px 6px;border:1px solid #444;font-weight:bold;color:{r_color};text-align:center;'>{ratio:.2f}</td>")

                rows.append(f"<tr>{''.join(row_html)}</tr>")
            return f"""
            <div style='margin-bottom: 0.5rem;'>
                <span style='font-size:0.75rem; font-weight:600;'>{title}</span>
                <table style='border-collapse:collapse;width:100%;margin-top:2px;font-size:0.7rem;text-align:center;'>
                    <thead><tr>{''.join(headers)}</tr></thead>
                    <tbody>{''.join(rows)}</tbody>
                </table>
            </div>
            """

        c1, c2, c3 = st.columns(3, gap="small")
        with c1:
            st.markdown(build_historical_breadth_table(kp_b, "🇰🇷 코스피 등락 현황 (최근 5일)", ps=kp_p), unsafe_allow_html=True)
        with c2:
            st.markdown(build_historical_breadth_table(kd_b, "🇰🇷 코스닥 등락 현황 (최근 5일)", ps=kd_p), unsafe_allow_html=True)
        with c3:
            st.markdown(build_historical_breadth_table(ndx_b, "🇺🇸 나스닥 100 등락 현황 (최근 5일 - 상하한가 제외)", is_us=True, ps=qqq_p), unsafe_allow_html=True)


        st.markdown("### 📈 대표 종목 기준 등락현황 시계열 추이 (최근 90영업일)")

        # ★ 3개 시장(코스피/코스닥/나스닥)의 날짜를 합쳐서 통합 category 배열 생성
        # 한국/미국 거래일이 달라 shared_xaxes + category에서 충돌 방지용
        all_breadth_dates = set()
        for _df_tmp in [kp_b, kd_b, ndx_b]:
            if not _df_tmp.empty:
                all_breadth_dates.update(pd.to_datetime(_df_tmp.index))
        for _ps_tmp in [kp_p, kd_p, qqq_p]:
            if _ps_tmp is not None and not _ps_tmp.empty:
                all_breadth_dates.update(pd.to_datetime(_ps_tmp.index))
        unified_breadth_dates = sorted(list(all_breadth_dates))
        unified_breadth_hd = [fmt_date_kor(d) for d in unified_breadth_dates]

        fig_breadth = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            vertical_spacing=(round(35.0 / max(640, 3 * 640), 4) if 3 > 1 else 0.0),
            subplot_titles=(
                "코스피 대표 종목 등락현황 추이 (꺾은선형)",
                "코스닥 대표 종목 등락현황 추이 (꺾은선형)",
                "나스닥 100 대표 종목 등락현황 추이 (꺾은선형 - 상하한 제외)"
            ),
            specs=[[{"secondary_y": True}], [{"secondary_y": True}], [{"secondary_y": True}]]
        )

        def add_breadth_traces(row_idx, df_b, ps, pname, is_us):
            if df_b.empty: return
            dfp = df_b.copy()
            dfp.index = pd.to_datetime(dfp.index)

            if ps is not None and len(ps) > 0:
                # ps에 있는 최신 날짜를 반영하기 위해 dfp를 ps.index 기준으로 병합 (과거 데이터는 ffill)
                dfp = dfp.reindex(ps.index, method='ffill')
                ps_aligned = ps
            else:
                ps_aligned = pd.Series(dtype=float)

            hd = [fmt_date_kor(d) for d in dfp.index]

            if ps is not None and len(ps) > 0:
                fig_breadth.add_trace(go.Scatter(
                    x=hd, y=ps_aligned.values, name=pname,
                    mode='lines+markers',
                    line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                    marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                    hovertemplate=f'{pname}: %{{y:,.2f}}<extra></extra>',
                    showlegend=False
                ), row=row_idx, col=1, secondary_y=False)

            if not is_us:
                up_val = dfp.get('상한가', 0).fillna(0) + dfp.get('상승', 0).fillna(0)
                dn_val = dfp.get('하락', 0).fillna(0) + dfp.get('하한가', 0).fillna(0)
            else:
                up_val = dfp.get('상승', 0).fillna(0)
                dn_val = dfp.get('하락', 0).fillna(0)

            tot_val = up_val + dn_val
            ratio_s = pd.Series(np.where(tot_val > 0, ((up_val - dn_val) / tot_val) * 100, 0.0), index=dfp.index)

            fig_breadth.add_trace(go.Scatter(
                x=hd, y=ratio_s.values, name='상하비율',
                mode='lines',
                line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                hovertemplate='상하비율: %{y:.2f}<extra></extra>',
                showlegend=False
            ), row=row_idx, col=1, secondary_y=True)

            fig_breadth.add_hline(y=0.0, line_dash='dash', line_color='gray', line_width=0.7, row=row_idx, col=1, secondary_y=True)

            if ps is not None and len(ps) > 0:
                p_min, p_max = float(ps_aligned.min()), float(ps_aligned.max())
                fig_breadth.update_yaxes(range=[p_min*0.95, p_max*1.05], **crosshair_yaxis(), secondary_y=False, row=row_idx, col=1)

            fig_breadth.update_yaxes(range=[-100, 100], **crosshair_yaxis(), secondary_y=True, row=row_idx, col=1)
            fig_breadth.update_xaxes(type='category', **crosshair_yaxis(), row=row_idx, col=1)

        # rect shape removed
        add_breadth_traces(1, kp_b, kp_p, "코스피", is_us=False)
        add_breadth_traces(2, kd_b, kd_p, "코스닥", is_us=False)
        add_breadth_traces(3, ndx_b, qqq_p, "QQQ", is_us=True)

        # X범위 계산 (통합 category 인덱스 기반)
        initial_x_range_3 = None
        if unified_breadth_dates and active_period_days:
            target_date_3 = pd.Timestamp(datetime.date.today() - datetime.timedelta(days=active_period_days))
            detected_3 = [i for i, d in enumerate(unified_breadth_dates) if d >= target_date_3]
            initial_x_range_3 = [detected_3[0], len(unified_breadth_hd) - 1] if detected_3 else None

        fig_breadth.update_layout(
            **COMMON_LAYOUT,
            height=1920,
            margin=dict(l=0, r=65, t=45, b=42),
            showlegend=False
        )
        fig_breadth.update_annotations(font_size=10, yshift=8, yanchor='bottom')

        for i in range(1, 4):
        # rect shape removed
            fig_breadth.update_yaxes(**crosshair_yaxis(), secondary_y=False, row=i, col=1)
            fig_breadth.update_yaxes(**crosshair_yaxis(), secondary_y=True, row=i, col=1)
            # ★ 통합 categoryarray 명시 지정으로 shared_xaxes 충돌 방지
            fig_breadth.update_xaxes(
                type='category',
                categoryorder='array',
                categoryarray=unified_breadth_hd,
                **crosshair_xaxis(),
                row=i, col=1
            )

        if initial_x_range_3:
            fig_breadth.update_xaxes(range=initial_x_range_3, row=3, col=1)

        fig_breadth.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_breadth.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_breadth.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_breadth, use_container_width=True, config=COMMON_CONFIG, key="tab5_breadth_subplots_v400")

    with sub_tabs[4]: # 채권/환율 탭
        if not df.empty and 'IEF' in df.columns and 'TNX' in df.columns:
            from plotly.subplots import make_subplots
            import datetime
            import numpy as np

            # 미국 중앙 은행 공식 목표 기준금리(DFEDTARU / FEDFUNDS) 로드 및 일별 매핑
            @st.cache_data(ttl=86400, show_spinner=False)
            def get_fed_funds_rate_series_bond():
                try:
                    import pandas_datareader.data as web
                    df_fed = web.DataReader('DFEDTARU', 'fred', datetime.datetime(2019, 1, 1), datetime.datetime.today())
                    df_fed.rename(columns={'DFEDTARU': 'FED_RATE'}, inplace=True)
                    df_fed['FED_RATE'] = pd.to_numeric(df_fed['FED_RATE'], errors='coerce')
                    return df_fed
                except Exception:
                    try:
                        import pandas_datareader.data as web
                        df_fed = web.DataReader('FEDFUNDS', 'fred', datetime.datetime(2019, 1, 1), datetime.datetime.today())
                        df_fed.rename(columns={'FEDFUNDS': 'FED_RATE'}, inplace=True)
                        df_fed['FED_RATE'] = pd.to_numeric(df_fed['FED_RATE'], errors='coerce')
                        return df_fed
                    except Exception:
                        return pd.DataFrame()

            fed_data_raw_bond = get_fed_funds_rate_series_bond()
            if not fed_data_raw_bond.empty:
                df_full_fed_b = fed_data_raw_bond.ffill().bfill()
                current_col_b = 'rgba(0, 0, 255, 0.25)'
                color_list_b = []
                prev_rate_b = None
                for dt, row in df_full_fed_b.iterrows():
                    r_val = row['FED_RATE']
                    if prev_rate_b is not None:
                        diff_r = r_val - prev_rate_b
                        if diff_r > 1e-4:
                            current_col_b = 'rgba(255, 0, 0, 0.25)' # 인상: 빨간색
                        elif diff_r < -1e-4:
                            current_col_b = 'rgba(0, 0, 255, 0.25)' # 인하: 파란색
                    prev_rate_b = r_val
                    color_list_b.append(current_col_b)
                df_full_fed_b['Bar_Color'] = color_list_b
                fed_daily_bond = df_full_fed_b.reindex(df.index).ffill().bfill()
            else:
                fed_daily_bond = pd.DataFrame(index=df.index)
                fed_daily_bond['FED_RATE'] = 0.0
                fed_daily_bond['Bar_Color'] = 'rgba(0, 0, 255, 0.25)' 

            st.markdown("### 미국 채권·금리 및 원달러환율 종합 차트")

            fig = make_subplots(
                rows=3, cols=1, 
                shared_xaxes=True, 
                vertical_spacing=(round(35.0 / max(640, 3 * 640), 4) if 3 > 1 else 0.0),
                subplot_titles=[
                    "미국 QQQ vs 채권가격 ETF (10년물 IEF · 단기채 SHY · 장기채 TLT) & 미국 중앙 은행 기준금리", 
                    "미국 QQQ vs 국채금리 (2년물 · 10년물 · 30년물) 및 장단기금리차 (10Y-2Y)",
                    "한국 KOSPI vs 원달러환율 (KRW=X) & 10~70일 슬로프합 고점(7색)·저점(검정 단계별) 감지"
                ],
                specs=[[{"secondary_y": True}]] * 3
            )

            kor_days = ['월', '화', '수', '목', '금', '토', '일']
            hd_us = [f"{d.strftime('%Y-%m-%d')}({kor_days[d.weekday()]})" for d in df.index]

            # ── Row 1: QQQ (주축) vs IEF, SHY, TLT (보조 Y축) ──
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['QQQ'], name="QQQ",
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                mode='lines+markers', marker=dict(size=2.25, color='white', line=dict(width=0.375, color='black')),
                hovertemplate="QQQ: %{y:,.2f}<extra></extra>"
            ), row=1, col=1, secondary_y=False)
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['IEF'], name="10년물 채권가격(IEF)",
                line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                hovertemplate="10년물 IEF: %{y:,.2f}<extra></extra>"
            ), row=1, col=1, secondary_y=True)
            if 'SHY' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['SHY'], name="단기채(SHY)",
                    line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7),
                    hovertemplate="단기채 SHY: %{y:,.2f}<extra></extra>"
                ), row=1, col=1, secondary_y=True)
            if 'TLT' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['TLT'], name="장기채(TLT)",
                    line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7),
                    hovertemplate="장기채 TLT: %{y:,.2f}<extra></extra>"
                ), row=1, col=1, secondary_y=True)

            # ── [차트 1] Row 1: 두 번째 독립 보조축(Y8) - 미국 중앙 은행 기준금리 막대그래프 (xaxis='x', yaxis='y8' 직접 바인딩) ──
            fig.add_trace(
                go.Bar(
                    x=hd_us,
                    y=fed_daily_bond['FED_RATE'],
                    marker=dict(
                        color=fed_daily_bond['Bar_Color'].values,
                        line=dict(color='white', width=0.5)
                    ),
                    name="미국 중앙 은행 기준금리",
                    customdata=fed_daily_bond['FED_RATE'].values,
                    hovertemplate="미국 중앙 은행 기준금리: %{customdata:.2f}%<extra></extra>",
                    xaxis='x',
                    yaxis='y8',
                    showlegend=False
                )
            )

            # ── Row 2: QQQ (주축) vs 2년물/10년물/30년물 국채금리 & 장단기금리차 (보조 Y축) ──
            # 주축: QQQ 가격선 (규칙 2번)
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['QQQ'], name="QQQ",
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                mode='lines+markers', marker=dict(size=2.25, color='white', line=dict(width=0.375, color='black')),
                showlegend=False,
                hovertemplate="QQQ: %{y:,.2f}<extra></extra>"
            ), row=2, col=1, secondary_y=False)

            # 보조축 1: 10년물 국채금리 (빨강 - 규칙 1번)
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['TNX'], name="10년물 국채금리",
                line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                customdata=df['TNX'].round(3),
                hovertemplate="10년물 금리: %{customdata:.3f}%<extra></extra>"
            ), row=2, col=1, secondary_y=True)
            # 보조축 2: 2년물 국채금리 (노랑 - 규칙 1번)
            if 'US2Y' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['US2Y'], name="2년물 국채금리",
                    line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7),
                    customdata=df['US2Y'].round(3),
                    hovertemplate="2년물 금리: %{customdata:.3f}%<extra></extra>"
                ), row=2, col=1, secondary_y=True)
            # 보조축 3: 30년물 국채금리 (초록 - 규칙 1번)
            if 'US30Y' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['US30Y'], name="30년물 국채금리",
                    line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7),
                    customdata=df['US30Y'].round(3),
                    hovertemplate="30년물 금리: %{customdata:.3f}%<extra></extra>"
                ), row=2, col=1, secondary_y=True)
            # 보조축 4: 장단기금리차 (남색 - 두 번째 Y보조축 yaxis7 독립 바인딩)
            if 'US2Y' in df.columns:
                yield_spread = (df['TNX'] - df['US2Y']).round(3)
                fig.add_trace(go.Scatter(
                    x=hd_us, y=yield_spread, name="장단기금리차(10Y-2Y)",
                    line=dict(color='rgba(0, 0, 128, 0.7)', width=0.7),
                    customdata=yield_spread,
                    hovertemplate="장단기금리차(10Y-2Y): %{customdata:+.3f}%p<extra></extra>",
                    xaxis='x2', yaxis='y7'
                ))
                # 0선 기준선 (침체 역전 기준)
                fig.add_shape(
                    type="line", xref="x2 domain", yref="y7",
                    x0=0, x1=1, y0=0, y1=0,
                    line=dict(color="gray", width=0.7, dash="dash"), row=2, col=1
                )

            # ── Row 3: 한국 KOSPI (주축) vs 원달러환율 & 10~70일 슬로프합 고점(7색)·저점(진한회색) 감지 ──
            if not df_kr.empty and 'KRW=X' in df_kr.columns:
                df_kr_chart = df_kr.copy().reindex(df.index, method='ffill')
                daily_sl_krw = df_kr_chart['KRW=X'].diff().values
                max_kp_val = float(df_kr_chart['KOSPI'].dropna().max()) if not df_kr_chart['KOSPI'].dropna().empty else 3500.0

                # 1. 고점 감지 슬로프합 ([조건 2] 최적 지표: 24.5, 33.6, 40.6, 45.5, 51.8, 57.4, 61.6)
                c10_top = slope_sum_lagged(daily_sl_krw, 10) >= 24.5
                c20_top = slope_sum_lagged(daily_sl_krw, 20) >= 33.6
                c30_top = slope_sum_lagged(daily_sl_krw, 30) >= 40.6
                c40_top = slope_sum_lagged(daily_sl_krw, 40) >= 45.5
                c50_top = slope_sum_lagged(daily_sl_krw, 50) >= 51.8
                c60_top = slope_sum_lagged(daily_sl_krw, 60) >= 57.4
                c70_top = slope_sum_lagged(daily_sl_krw, 70) >= 61.6

                top_slope_cnt = (c10_top.astype(int) + c20_top.astype(int) + c30_top.astype(int) + 
                                 c40_top.astype(int) + c50_top.astype(int) + c60_top.astype(int) + c70_top.astype(int))

                # 7단계 고점 막대그래프 (공탐변동 탭과 동일한 투명도 0.60 적용)
                krw_top_color_map = [
                    (top_slope_cnt == 1, 'rgba(213, 0, 0, 1.0)', '1단계(빨강)'),
                    (top_slope_cnt == 2, 'rgba(239, 108, 0, 1.0)', '2단계(주황)'),
                    (top_slope_cnt == 3, 'rgba(251, 192, 45, 1.0)', '3단계(노랑)'),
                    (top_slope_cnt == 4, 'rgba(76, 175, 80, 1.0)', '4단계(초록)'),
                    (top_slope_cnt == 5, 'rgba(129, 212, 250, 1.0)', '5단계(하늘)'),
                    (top_slope_cnt == 6, 'rgba(40, 53, 147, 1.0)', '6단계(남색)'),
                    (top_slope_cnt == 7, 'rgba(156, 39, 176, 1.0)', '7단계(보라)')
                ]
                for cond_mask, bar_col, lbl in krw_top_color_map:
                    fig.add_trace(go.Bar(
                        x=hd_us,
                        y=np.where(cond_mask, max_kp_val * 1.2, np.nan),
                        name=f"환율 고점 감지 {lbl}",
                        marker_color=bar_col,
                        marker_line_width=0.5,
                        marker_line_color='white',
                        showlegend=False,
                        hovertemplate=get_color_hover(bar_col, cond_mask)
                    ), row=3, col=1, secondary_y=False)

                # 2. 저점 감지 슬로프합 ([조건 2] 최적 지표: -26.6, -38.5, -47.6, -52.5, -56.0, -59.5, -59.5)
                c10_bot = slope_sum_lagged(daily_sl_krw, 10) <= -26.6
                c20_bot = slope_sum_lagged(daily_sl_krw, 20) <= -38.5
                c30_bot = slope_sum_lagged(daily_sl_krw, 30) <= -47.6
                c40_bot = slope_sum_lagged(daily_sl_krw, 40) <= -52.5
                c50_bot = slope_sum_lagged(daily_sl_krw, 50) <= -56.0
                c60_bot = slope_sum_lagged(daily_sl_krw, 60) <= -59.5
                c70_bot = slope_sum_lagged(daily_sl_krw, 70) <= -59.5

                bot_slope_cnt = (c10_bot.astype(int) + c20_bot.astype(int) + c30_bot.astype(int) + 
                                 c40_bot.astype(int) + c50_bot.astype(int) + c60_bot.astype(int) + c70_bot.astype(int))

                # 저점 진한 회색(Dark Gray: rgba(70, 70, 70, ...)) 막대 1~7단계 투명도: 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7
                krw_bot_gray_map = [
                    (bot_slope_cnt == 1, 'rgba(70, 70, 70, 0.10)', '1단계(투명도 0.1)'),
                    (bot_slope_cnt == 2, 'rgba(70, 70, 70, 0.20)', '2단계(투명도 0.2)'),
                    (bot_slope_cnt == 3, 'rgba(70, 70, 70, 0.30)', '3단계(투명도 0.3)'),
                    (bot_slope_cnt == 4, 'rgba(70, 70, 70, 0.40)', '4단계(투명도 0.4)'),
                    (bot_slope_cnt == 5, 'rgba(70, 70, 70, 0.50)', '5단계(투명도 0.5)'),
                    (bot_slope_cnt == 6, 'rgba(70, 70, 70, 0.60)', '6단계(투명도 0.6)'),
                    (bot_slope_cnt == 7, 'rgba(70, 70, 70, 0.70)', '7단계(투명도 0.7)')
                ]
                for cond_mask, bar_col, lbl in krw_bot_gray_map:
                    fig.add_trace(go.Bar(
                        x=hd_us,
                        y=np.where(cond_mask, max_kp_val * 1.2, np.nan),
                        name=f"환율 저점 감지 {lbl}",
                        marker_color=bar_col,
                        marker_line_width=0.5,
                        marker_line_color='white',
                        showlegend=False,
                        customdata=[f"환율 저점 감지(진한회색): {lbl}" if c else "" for c in cond_mask],
                        hovertemplate="%{customdata}<extra></extra>"
                    ), row=3, col=1, secondary_y=False)

                # KOSPI 주축 (규칙 2번)
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df_kr_chart['KOSPI'], name="KOSPI",
                    line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                    mode='lines+markers', marker=dict(size=2.25, color='white', line=dict(width=0.375, color='black')),
                    hovertemplate="KOSPI: %{y:,.2f}<extra></extra>"
                ), row=3, col=1, secondary_y=False)

                # 원달러환율 보조축 1 (빨강 - 규칙 1번)
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df_kr_chart['KRW=X'], name="원달러환율",
                    line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                    hovertemplate="원달러환율: %{y:,.2f}원<extra></extra>"
                ), row=3, col=1, secondary_y=True)

            fig.update_layout(
                **COMMON_LAYOUT,
                height=1920,
                showlegend=False,
                barmode='overlay',
                margin=dict(l=0, r=65, t=45, b=42),
                yaxis7=dict(
                    overlaying='y3',
                    side='right',
                    position=1.0,
                    showticklabels=True,
                    tickfont=dict(size=6)
                ),
                yaxis8=dict(
                    overlaying='y',
                    side='right',
                    position=1.0,
                    showgrid=False,
                    showticklabels=True,
                    tickfont=dict(size=6),
                    range=[0, 6.25]
                )
            )

            fig.update_annotations(font_size=10, yshift=8, yanchor='bottom')

            for r in range(1, 4):
                fig.update_xaxes(type='category', categoryorder='array', categoryarray=hd_us, **crosshair_xaxis(), row=r, col=1)
        # rect shape removed

            # 슬라이스 기간에 맞춘 주축/보조축 Y축 꽉 차게 자동 계산
            if active_period_days:
                target_date = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                detected = [i for i, d in enumerate(df.index) if d >= target_date]
                if detected:
                    fig.update_xaxes(range=[detected[0], len(hd_us) - 1], row=3, col=1)
                    df_slice_b = df.iloc[detected[0]:]

                    # Row 1 & Row 2 (QQQ 주축)
                    if 'QQQ' in df_slice_b:
                        q_min, q_max = float(df_slice_b['QQQ'].min()), float(df_slice_b['QQQ'].max())
                        fig.update_yaxes(range=[q_min * 0.98, q_max * 1.02], row=1, col=1, secondary_y=False)
                        fig.update_yaxes(range=[q_min * 0.98, q_max * 1.02], row=2, col=1, secondary_y=False)

                    # Row 1 보조축 (채권 ETF들)
                    bond_vals = []
                    for b_col in ['IEF', 'SHY', 'TLT']:
                        if b_col in df_slice_b:
                            bond_vals.append(df_slice_b[b_col].dropna())
                    if bond_vals:
                        comb_b = pd.concat(bond_vals)
                        if not comb_b.empty:
                            fig.update_yaxes(range=[float(comb_b.min()) * 0.98, float(comb_b.max()) * 1.02], row=1, col=1, secondary_y=True)

                    # Row 2 보조축 (국채금리들 & 스프레드)
                    yield_vals = []
                    for y_col in ['TNX', 'US2Y', 'US30Y']:
                        if y_col in df_slice_b:
                            yield_vals.append(df_slice_b[y_col].dropna())
                    if 'US2Y' in df_slice_b:
                        spr_slice = (df_slice_b['TNX'] - df_slice_b['US2Y']).dropna()
                        if not spr_slice.empty:
                            yield_vals.append(spr_slice)
                    if yield_vals:
                        comb_y = pd.concat(yield_vals)
                        if not comb_y.empty:
                            y_min_val, y_max_val = float(comb_y.min()), float(comb_y.max())
                            pad_y = max(abs(y_max_val - y_min_val) * 0.05, 0.2)
                            fig.update_yaxes(range=[y_min_val - pad_y, y_max_val + pad_y], row=2, col=1, secondary_y=True)

                    # Row 3 (KOSPI & KRW=X / 기울기)
                    if not df_kr.empty and 'KRW=X' in df_kr.columns:
                        df_kr_slice_b = df_kr_chart.iloc[detected[0]:]
                        if 'KOSPI' in df_kr_slice_b:
                            kp_min, kp_max = float(df_kr_slice_b['KOSPI'].min()), float(df_kr_slice_b['KOSPI'].max())
                            fig.update_yaxes(range=[kp_min * 0.98, kp_max * 1.02], row=3, col=1, secondary_y=False)
                        if 'KRW=X' in df_kr_slice_b:
                            krw_s = df_kr_slice_b['KRW=X'].dropna()
                            if not krw_s.empty:
                                fig.update_yaxes(range=[float(krw_s.min()) * 0.98, float(krw_s.max()) * 1.02], row=3, col=1, secondary_y=True)

            # 채권 차트 각 행별 주축/보조축에 crosshair 테두리 및 눈금 완벽 적용
            for r in range(1, 4):
                fig.update_yaxes(**crosshair_yaxis(), row=r, col=1, secondary_y=False)
                fig.update_yaxes(**crosshair_yaxis(), row=r, col=1, secondary_y=True)

            fig.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG)

            # ──────────────────────────────────────────────────────────
            # ── 3. 차트 하단 서랍창(Expander) 검증표 ──
            # ──────────────────────────────────────────────────────────
            st.markdown("<div style='margin-top:15px;'></div>", unsafe_allow_html=True)
            bot_s_series = pd.Series(bot_slope_cnt, index=df_kr_chart.index)
            top_s_series = pd.Series(top_slope_cnt, index=df_kr_chart.index)

            # [서랍창 1] 환율 저점 감지검증표 (원달러 환율 KRW=X 기준)
            krw_bot_conditions = {
                "**[1단계] 저점 1개 감지 (빨강)**": (bot_s_series == 1, "7개 기간 중 1개 단독 감지"),
                "**[2단계] 저점 2개 감지 (주황)**": (bot_s_series == 2, "7개 기간 중 2개 동시 감지"),
                "**[3단계] 저점 3개 감지 (노랑)**": (bot_s_series == 3, "7개 기간 중 3개 동시 감지"),
                "**[4단계] 저점 4개 감지 (초록)**": (bot_s_series == 4, "7개 기간 중 4개 동시 감지 (150만원)"),
                "**[5단계] 저점 5개 감지 (하늘)**": (bot_s_series == 5, "7개 기간 중 5개 동시 감지 (200만원)"),
                "**[6단계] 저점 6개 감지 (남색)**": (bot_s_series == 6, "7개 기간 중 6개 동시 감지 (250만원)"),
                "**[7단계] 저점 7개 감지 (보라)**": (bot_s_series >= 7, "7개 기간 전체 동시 감지 (300만원)"),
                "**종합감지(1단계이상)**": (bot_s_series >= 1, "7개 기간 중 1개 이상 감지"),
                "**강력돌파(5단계이상)**": (bot_s_series >= 5, "7개 기간 중 5개 이상 동시 감지 (5~7단계)"),
        }
            stats_krw_bot = calculate_indicator_stats(df_kr_chart, 'KRW=X', krw_bot_conditions, dd_threshold=0.03)
            render_stats_table(stats_krw_bot, "📊 환율 저점 슬로프합 지표검증결과 (원달러환율 기준)", target_type="저점")

            # [서랍창 2] 환율 고점 감지검증표 (원달러 환율 KRW=X 기준)
            krw_top_conditions = {
                "**[1단계] 고점 1개 감지 (빨강)**": (top_s_series == 1, "7개 기간 중 1개 단독 감지"),
                "**[2단계] 고점 2개 감지 (주황)**": (top_s_series == 2, "7개 기간 중 2개 동시 감지"),
                "**[3단계] 고점 3개 감지 (노랑)**": (top_s_series == 3, "7개 기간 중 3개 동시 감지"),
                "**[4단계] 고점 4개 감지 (초록)**": (top_s_series == 4, "7개 기간 중 4개 동시 감지"),
                "**[5단계] 고점 5개 감지 (하늘)**": (top_s_series == 5, "7개 기간 중 5개 동시 감지 (150만원상당)"),
                "**[6단계] 고점 6개 감지 (남색)**": (top_s_series == 6, "7개 기간 중 6개 동시 감지 (250만원상당)"),
                "**[7단계] 고점 7개 감지 (보라)**": (top_s_series >= 7, "7개 기간 전체 동시 감지 (350만원상당)"),
                "**종합감지(1단계이상)**": (top_s_series >= 1, "7개 기간 중 1개 이상 감지"),
                "**강력돌파(5단계이상)**": (top_s_series >= 5, "7개 기간 중 5개 이상 동시 감지 (5~7단계)"),
        }
            stats_krw_top = calculate_top_stats(df_kr_chart, 'KRW=X', krw_top_conditions, ru_threshold=0.03)
            render_top_stats_table(stats_krw_top, "📊 환율 고점 슬로프합 지표검증결과 (원달러환율 기준)")

        else:
            st.info("데이터가 부족합니다.")

    with sub_tabs[5]:
            dram_data = fetch_dram_dashboard_data()
            if not dram_data:
                try:
                    hist_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dram_price_history.json")
                    if os.path.exists(hist_path):
                        with open(hist_path, "r", encoding="utf-8") as f:
                            dram_data = json.load(f)
                except Exception:
                    pass
            if dram_data:
                as_of = dram_data.get('as_of', '')
                st.markdown(f"### 메모리 가격 · DRAM <span style='font-size:0.75rem;color:#8b93a3;float:right;'>기준일: {as_of}</span>", unsafe_allow_html=True)
        
                dxi = dram_data.get('dxi', {'value': 0, 'chg': 0})
                spot_groups = dram_data.get('spot', [])
        
                def get_chg_badge(chg):
                    if chg is None: return "-"
                    color = "#ff5b5b" if chg >= 0 else "#3b82f6"
                    arrow = "▲" if chg >= 0 else "▼"
                    bg = "rgba(255,91,91,.12)" if chg >= 0 else "rgba(59,130,246,.12)"
                    return f"<span style='color:{color};background:{bg};padding:1px 5px;border-radius:4px;font-weight:600;'>{arrow} {abs(chg):.2f}%</span>"
            
                st.markdown(
                    f"<div style='background:#171a21;border:1px solid #262b36;border-radius:10px;padding:6px 12px;margin-bottom:6px;'>"
                    f"<table style='width:100%;border-collapse:collapse;border:none !important;margin:0 !important;text-align:center;'>"
                    f"<tr style='background:transparent !important;border:none !important;'>"
                    f"  <td style='border:none !important;padding:2px 4px !important;text-align:left;'><span style='font-size:0.75rem; color:#ffffff; font-weight:bold;'>DXI 지수</span></td>"
                    f"  <td style='border:none !important;padding:2px 4px !important;text-align:right;'><span style='font-size:0.85rem; font-weight:700; color:#ffffff;'>{int(round(dxi.get('value', 0))):,}</span></td>"
                    f"  <td style='border:none !important;padding:2px 4px !important;text-align:right;'><span style='font-size:0.75rem;'>{get_chg_badge(dxi.get('chg', 0))}</span></td>"
                    f"</tr>"
                    f"</table>"
                    f"</div>", unsafe_allow_html=True
                )
        
                dxi_series = dram_data.get('index', {}).get('series', {})
                if dxi_series and 'd' in dxi_series and 'v' in dxi_series:
                    dxi_dates = []
                    kospi_vals = []
                    dxi_vals = []
                    for dt_str, val in zip(dxi_series['d'], dxi_series['v']):
                        try:
                            dt = pd.to_datetime(dt_str)
                            if dt in df_kr.index:
                                dxi_dates.append(dt)
                                # 중복 인덱스 방지를 위해 .mean() 혹은 첫번째 값을 선택 (일반적으로 단일 값)
                                k_val = df_kr.loc[dt, 'KOSPI']
                                kospi_vals.append(k_val.mean() if isinstance(k_val, pd.Series) else k_val)
                                dxi_vals.append(val)
                        except:
                            pass
                    
                    # DXI data extracted for fig_mem (moved below)
        
                st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
                st.markdown("#### 현물가 장기 추이")
        
                # ETF KPI Data
                net_flow = 0
                flow_color = "#ff5b5b"
                flow_arrow = "+"
                price = 0
                premium = 0
                etf_tmp = dram_data.get('etf', {})
                if etf_tmp:
                    net_flow = etf_tmp.get('net_flow', 0)
                    flow_color = "#ff5b5b" if net_flow >= 0 else "#3b82f6"
                    flow_arrow = "+" if net_flow >= 0 else ""
                    price = etf_tmp.get('price', 0)
                    nav = etf_tmp.get('nav', 1)
                    premium = ((price - nav) / nav) * 100
        
                # Data parsing
                monthly_data = dram_data.get('monthly', {})
                dr_m = monthly_data.get('dram', {}) or monthly_data.get('ddr4_8gb', {}) or {'m': [], 'v': []}
                na_m = monthly_data.get('nand', {}) or {'m': [], 'v': []}
        
                customs = dram_data.get('customs', {})
                dr_c = customs.get('dram', {}) if customs else {'m': [], 'v': []}
                na_c = customs.get('nand', {}) if customs else {'m': [], 'v': []}
        
                etf = dram_data.get('etf', {})
                etf_series = etf.get('series', {}) if etf else {'d': [], 'px': []}
        
                five_years_ago_kr = pd.to_datetime('2020-01-01')
                df1_kr = df_kr[df_kr.index >= five_years_ago_kr]
        
                year_prefix = as_of[:4] if as_of else "2026"
                kospi_prices_for_etf = []
                for d_str in etf_series.get('d', []):
                    target_dt = pd.to_datetime(f"{year_prefix}-{d_str}")
                    if target_dt in df1_kr.index:
                        kospi_prices_for_etf.append(df1_kr.loc[target_dt, 'KOSPI'])
                    else:
                        avail_dates = df1_kr.index[df1_kr.index <= target_dt]
                        if not avail_dates.empty:
                            kospi_prices_for_etf.append(df1_kr.loc[avail_dates[-1], 'KOSPI'])
                        else:
                            kospi_prices_for_etf.append(None)
        
                if active_period_days:
                    start_date = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                else:
                    start_date = pd.to_datetime('2025-01-01')
            
                df_filtered = df1_kr[df1_kr.index >= start_date]
                if not df_filtered.empty:
                    k_min, k_max = df_filtered['KOSPI'].min(), df_filtered['KOSPI'].max()
                    kospi_y_range = [k_min * 0.95, k_max * 1.05]
                else:
                    kospi_y_range = None
    
                # 1) 개요 (Overview)
                st.markdown("##### 메모리 차트")
        
                # Collect all unique dates to form a sorted category array for x-axis (starting from 2020-01-01)
                start_date_2020 = pd.to_datetime('2020-01-01')
                monthly_dates = [pd.to_datetime(m + "-01") for m in dr_m.get('m', []) if pd.to_datetime(m + "-01") >= start_date_2020]
                customs_dates = [pd.to_datetime(m + "-01") for m in dr_c.get('m', []) if pd.to_datetime(m + "-01") >= start_date_2020]
                dr_m_vals = [v for m, v in zip(dr_m.get('m', []), dr_m.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]
                na_m_vals = [v for m, v in zip(na_m.get('m', []), na_m.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]
                dr_c_vals = [v for m, v in zip(dr_c.get('m', []), dr_c.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]
                na_c_vals = [v for m, v in zip(na_c.get('m', []), na_c.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]
    
                all_dates = {d for d in df1_kr.index if d >= start_date_2020}
                all_dates.update(monthly_dates)
                all_dates.update(customs_dates)
        
                # Spot dates
                parsed_spot_dict = {}
                for grp in spot_groups:
                    for row in grp[2]:
                        tid = row[3]
                        series_data = dram_data.get('series', {}).get(str(tid), {'d': [], 'v': []})
                        spot_d = series_data.get('d', [])
                        spot_v_raw = series_data.get('v', [])
                        parsed = []
                        parsed_v = []
                        for dt_str, val in zip(spot_d, spot_v_raw):
                            if len(dt_str) == 5:
                                d_obj = pd.to_datetime(f"{datetime.date.today().year}-{dt_str}")
                            else:
                                d_obj = pd.to_datetime(dt_str)
                            if d_obj >= start_date_2020:
                                parsed.append(d_obj)
                                parsed_v.append(val)
                                all_dates.add(d_obj)
                        parsed_spot_dict[tid] = (parsed, parsed_v)
            
                sorted_dates = sorted(list(all_dates))
                hd_mem = [fmt_date_kor(d) for d in sorted_dates]
        
                # Determine initial range indices based on active_period_days or 2025-01-01
                if active_period_days:
                    target_start = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                else:
                    target_start = pd.to_datetime('2025-01-01')
            
                detected_indices = [i for i, d in enumerate(sorted_dates) if d >= target_start]
                initial_x_range_idx = [detected_indices[0], len(sorted_dates)-1] if detected_indices else [0, len(sorted_dates)-1]
        
                titles = ["DXI 지수 vs KOSPI", "Overview: KOSPI vs DRAM/NAND Monthly Price (2020~)"] + [grp[1] for grp in spot_groups]
                total_rows = 2 + len(spot_groups)
                fig_mem = make_subplots(
                    rows=total_rows, cols=1, 
                    shared_xaxes=True, vertical_spacing=(round(35.0 / max(640, total_rows * 640), 4) if total_rows > 1 else 0.0),
                    subplot_titles=titles, 
                    specs=[[{"secondary_y": True}]] * total_rows
                )
        
                # 0) DXI Row
                if 'dxi_dates' in locals() and dxi_dates:
                    hd_dxi = [fmt_date_kor(d) for d in dxi_dates]
                    fig_mem.add_trace(go.Scatter(
                        x=hd_dxi, y=kospi_vals, name='KOSPI',
                        mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                        hovertemplate='KOSPI: %{y:.2f}<extra></extra>', showlegend=False
                    ), row=1, col=1, secondary_y=False)
                    fig_mem.add_trace(go.Scatter(
                        x=hd_dxi, y=dxi_vals, name='DXI 지수', mode='lines', line=dict(color='rgba(213, 0, 0, 0.95)', width=1),
                        hovertemplate='DXI 지수: %{y:.2f}<extra></extra>', showlegend=False
                    ), row=1, col=1, secondary_y=True)
    
                # 1) Overview Row
                kospi_hd = [fmt_date_kor(d) for d in df1_kr.index if d >= start_date_2020]
                df1_kr_overview = df1_kr[df1_kr.index >= start_date_2020]
                fig_mem.add_trace(go.Scatter(
                    x=kospi_hd, y=df1_kr_overview['KOSPI'], name='KOSPI 지수',
                    mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                    marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                    hovertemplate='KOSPI: %{y:.2f}<extra></extra>'
                ), row=2, col=1, secondary_y=False)
        
                m_hd = [fmt_date_kor(d) for d in monthly_dates]
                fig_mem.add_trace(go.Scatter(
                    x=m_hd, y=dr_m_vals, name='DRAM 현물 ($)', mode='lines', line=dict(color='rgba(213, 0, 0, 0.95)', width=1),
                    hovertemplate='DRAM 현물: $%{y:.2f}<extra></extra>'
                ), row=2, col=1, secondary_y=True)
                fig_mem.add_trace(go.Scatter(
                    x=m_hd, y=na_m_vals, name='NAND 웨이퍼 ($)', mode='lines', line=dict(color='rgba(235, 170, 0, 0.95)', width=1),
                    hovertemplate='NAND 웨이퍼: $%{y:.2f}<extra></extra>'
                ), row=2, col=1, secondary_y=True)
        
                c_hd = [fmt_date_kor(d) for d in customs_dates]
                fig_mem.add_trace(go.Scatter(
                    x=c_hd, y=dr_c_vals, name='수출 DRAM (k$/kg)', mode='lines', line=dict(color='rgba(0, 128, 0, 0.8)', width=1),
                    hovertemplate='수출 DRAM: %{y:.2f}k/kg<extra></extra>'
                ), row=2, col=1, secondary_y=True)
                fig_mem.add_trace(go.Scatter(
                    x=c_hd, y=na_c_vals, name='수출 NAND (k$/kg)', mode='lines', line=dict(color='rgba(0, 0, 128, 0.8)', width=1),
                    hovertemplate='수출 NAND: %{y:.2f}k/kg<extra></extra>'
                ), row=2, col=1, secondary_y=True)

                # NAND Flash / Memory Card 현물가 (spot_groups 내 NAND/Flash 그룹 자동 추출 및 Overview 차트 추가)
                nand_overview_idx = 0
                nand_overview_colors = ['rgba(128, 0, 128, 0.7)', 'rgba(165, 42, 42, 0.7)', 'rgba(135, 206, 235, 0.7)']
                for grp in spot_groups:
                    grp_title = str(grp[1]) if len(grp) > 1 else ""
                    if any(k in grp_title.upper() for k in ['NAND', 'FLASH', 'MEMORY CARD', 'SSD', 'EMMC']):
                        for r_item in grp[2][:3]:
                            item_lbl = r_item[0]
                            tid_val = r_item[3]
                            if tid_val in parsed_spot_dict:
                                p_dates, p_vals = parsed_spot_dict[tid_val]
                                if p_dates and p_vals:
                                    p_hd = [fmt_date_kor(d) for d in p_dates]
                                    col_use = nand_overview_colors[nand_overview_idx % len(nand_overview_colors)]
                                    nand_overview_idx += 1
                                    fig_mem.add_trace(go.Scatter(
                                        x=p_hd, y=p_vals, name=f'NAND/Card ({item_lbl})', mode='lines',
                                        line=dict(color=col_use, width=0.7),
                                        hovertemplate=f'{item_lbl}: $%{{y:.3f}}<extra></extra>', showlegend=False
                                    ), row=2, col=1, secondary_y=True)
        
                # 2) 6 Spot Group Rows
                colors = ['#ff5b5b', '#3b82f6', '#d99a2b', '#10b981', '#8b5cf6', '#f43f5e', '#f59e0b', '#06b6d4', '#6366f1']
                for idx, grp in enumerate(spot_groups):
                    row_idx = idx + 3
            
                    # KOSPI on left
                    fig_mem.add_trace(go.Scatter(
                        x=kospi_hd, y=df1_kr['KOSPI'], name=f'KOSPI ({grp[1]})',
                        mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                        hovertemplate='KOSPI: %{y:.2f}<extra></extra>', showlegend=False
                    ), row=row_idx, col=1, secondary_y=False)
            
                    # Series items on right
                    for c_idx, row in enumerate(grp[2]):
                        item_name = row[0]
                        tid = row[3]
                        parsed_dates, spot_v = parsed_spot_dict[tid]
                        s_hd = [fmt_date_kor(d) for d in parsed_dates]
                        c = colors[c_idx % len(colors)]
            
                        mem_palette = ['rgba(213, 0, 0, 0.95)', 'rgba(235, 170, 0, 0.95)', 'rgba(0, 128, 0, 0.8)', 'rgba(0, 0, 128, 0.8)', 'rgba(128, 0, 128, 0.8)', 'rgba(165, 42, 42, 0.8)', 'rgba(135, 206, 235, 0.8)']
                        fig_mem.add_trace(go.Scatter(
                            x=s_hd, y=spot_v, name=item_name, mode='lines', line=dict(color=mem_palette[c_idx % len(mem_palette)], width=1),
                            hovertemplate=f'{item_name}: %{{y:.3f}}<extra></extra>', showlegend=False
                        ), row=row_idx, col=1, secondary_y=True)
    
                fig_mem.update_layout(
                    **COMMON_LAYOUT,
                    height=4480,
                    margin=dict(l=0, r=65, t=30, b=42),
                    showlegend=False,
                )
                fig_mem.update_annotations(font_size=10, yshift=8, yanchor='bottom')
                # Set layout properties
        
                for i in range(1, total_rows + 1):
                    # Apply rectangle shape to each row
        # rect shape removed
            
                    # Apply crosshair configs to X and Y axes of each subplot
                    fig_mem.update_xaxes(type='category', categoryorder='array', categoryarray=hd_mem, **crosshair_xaxis(), row=i, col=1)
                    if kospi_y_range:
                        fig_mem.update_yaxes(title_text="", range=kospi_y_range, **crosshair_yaxis(), secondary_y=False, row=i, col=1)
                    else:
                        fig_mem.update_yaxes(title_text="", **crosshair_yaxis(), secondary_y=False, row=i, col=1)
                    fig_mem.update_yaxes(title_text="", **crosshair_yaxis(), secondary_y=True, row=i, col=1)
    
                # Set initial range for the shared x-axis
                fig_mem.update_xaxes(range=initial_x_range_idx, row=total_rows, col=1)
        
                fig_mem.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
                fig_mem.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
                fig_mem.update_annotations(font_size=10, yshift=8, yanchor='bottom')
                st.plotly_chart(fig_mem, use_container_width=True, config=COMMON_CONFIG, key="tab4_merged_all_chart")
        
                # 3. 현물가 상세 표
                def format_price(p):
                    if p is None: return "-"
                    return f"${p:,.2f}" if p >= 100 else f"${p:.3f}" if p < 20 else f"${p:.2f}"
            
                st.markdown("<br>\n\n#### 현물가 상세", unsafe_allow_html=True)
                tbl_html = """
                <table style="width:100%;border-collapse:collapse;font-size:0.6rem !important;text-align:center;">
                    <thead>
                        <tr style="background:#1F4E79;color:white;">
                            <th style="padding:2px;border:1px solid #444;">품목명</th>
                            <th style="padding:2px;border:1px solid #444;text-align:right;">가격</th>
                            <th style="padding:2px;border:1px solid #444;text-align:right;">변동률</th>
                        </tr>
                    </thead>
                    <tbody>
                """
                for grp in spot_groups:
                    tbl_html += f"<tr><td colspan='3' style='background:#171a21;color:white;font-weight:bold;padding:3px;border:1px solid #444;font-size:0.65rem !important;'>{grp[1]}</td></tr>"
                    for row in grp[2]:
                        tbl_html += f"<tr>"
                        tbl_html += f"<td style='padding:2px;border:1px solid #444;'>{row[0]}</td>"
                        tbl_html += f"<td style='padding:2px;border:1px solid #444;text-align:right;font-weight:bold;'>{format_price(row[1])}</td>"
                        tbl_html += f"<td style='padding:2px;border:1px solid #444;text-align:right;'>{get_chg_badge(row[2])}</td>"
                        tbl_html += f"</tr>"
                tbl_html += "</tbody></table>"
                st.markdown(tbl_html, unsafe_allow_html=True)
            else:
                st.info("메모리 데이터를 가져오는 데 실패했습니다. 나중에 다시 시도해 주세요.")
    




def render_top_us():
    top_sub_tabs = st.tabs(['7대지표', '공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'])
    with top_sub_tabs[0]:
        _render_unified_7cat_score_tab(df, "QQQ", "top", SUITE_QQQ_TOP, "tab_test_top_score_chart_v500_qqq")
    with top_sub_tabs[1]:
        _render_unified_panic_tab(df, "QQQ", "top", SUITE_QQQ_TOP, "tab_top1_dsi_chart_v500_qqq", show_crash_events=False)
    with top_sub_tabs[2]:
        _render_unified_slope_or_angle_tab(df, "QQQ", "top", SUITE_QQQ_TOP, "2_slope", "top_tab_slope_chart_v500_qqq")
    with top_sub_tabs[3]:
        _render_unified_slope_or_angle_tab(df, "QQQ", "top", SUITE_QQQ_TOP, "3_angle", "top_tab_slope_test_chart_v500_qqq")
    with top_sub_tabs[4]:
        _render_unified_multi_tab(df, "QQQ", "top", SUITE_QQQ_TOP, "top_tab_multi_chart_v500_qqq")
    with top_sub_tabs[5]:
        _render_unified_combo_tab(df, "QQQ", "top", SUITE_QQQ_TOP, "top_tab_final_chart_v500_qqq")


def render_bottom_test_soxx():
    _render_unified_7cat_score_tab(df_soxx, "SOXX", "bottom", SUITE_SOXX_BOT, "tab_test_bottom_score_chart_v500_soxx")


def render_bottom_panic_soxx():
    _render_unified_panic_tab(df_soxx, "SOXX", "bottom", SUITE_SOXX_BOT, "tab1_us_fgi_chart_v500_soxx", show_crash_events=True)


def render_bottom_slope_soxx():
    _render_unified_slope_or_angle_tab(df_soxx, "SOXX", "bottom", SUITE_SOXX_BOT, "2_slope", "tab2_us_slope_new_chart_v500_soxx")


def render_bottom_multi_soxx():
    _render_unified_multi_tab(df_soxx, "SOXX", "bottom", SUITE_SOXX_BOT, "tab5_multi_chart_v500_soxx")


def render_bottom_unified_soxx():
    _render_unified_combo_tab(df_soxx, "SOXX", "bottom", SUITE_SOXX_BOT, "pre_chart_final_or_v500_soxx")


def render_bottom_angle_soxx():
    _render_unified_slope_or_angle_tab(df_soxx, "SOXX", "bottom", SUITE_SOXX_BOT, "3_angle", "tab2_us_slope_test_chart_v500_soxx")


def render_top_soxx():
    top_sub_tabs = st.tabs(['7대지표', '공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'])
    with top_sub_tabs[0]:
        _render_unified_7cat_score_tab(df_soxx, "SOXX", "top", SUITE_SOXX_TOP, "tab_test_top_score_chart_v500_soxx")
    with top_sub_tabs[1]:
        _render_unified_panic_tab(df_soxx, "SOXX", "top", SUITE_SOXX_TOP, "tab_top1_dsi_chart_v500_soxx", show_crash_events=False)
    with top_sub_tabs[2]:
        _render_unified_slope_or_angle_tab(df_soxx, "SOXX", "top", SUITE_SOXX_TOP, "2_slope", "top_tab_slope_chart_v500_soxx")
    with top_sub_tabs[3]:
        _render_unified_slope_or_angle_tab(df_soxx, "SOXX", "top", SUITE_SOXX_TOP, "3_angle", "top_tab_slope_test_chart_v500_soxx")
    with top_sub_tabs[4]:
        _render_unified_multi_tab(df_soxx, "SOXX", "top", SUITE_SOXX_TOP, "top_tab_multi_chart_v500_soxx")
    with top_sub_tabs[5]:
        _render_unified_combo_tab(df_soxx, "SOXX", "top", SUITE_SOXX_TOP, "top_tab_final_chart_v500_soxx")



target_asset = "SOXX" if selected_country == "SOXX" else "QQQ"

if selected_country == "모니터링":
    with main_ui:
        render_monitoring()
    st.stop()

# [KR_DISABLED] elif selected_country == "한국":
# [KR_DISABLED]     main_tabs = main_ui.tabs(["한국저점", "한국고점"])
# [KR_DISABLED]     with main_tabs[0]:
# [KR_DISABLED]         bottom_sub_tabs_kr = st.tabs(['공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'])
# [KR_DISABLED]         with bottom_sub_tabs_kr[0]:
# [KR_DISABLED]             render_bottom_panic_kr()
# [KR_DISABLED]         with bottom_sub_tabs_kr[1]:
# [KR_DISABLED]             render_bottom_slope_kr()
# [KR_DISABLED]         with bottom_sub_tabs_kr[2]:
# [KR_DISABLED]             render_bottom_angle_kr()
# [KR_DISABLED]         with bottom_sub_tabs_kr[3]:
# [KR_DISABLED]             render_bottom_multi_kr()
# [KR_DISABLED]         with bottom_sub_tabs_kr[4]:
# [KR_DISABLED]             render_bottom_unified_kr()
# [KR_DISABLED]     with main_tabs[1]:
# [KR_DISABLED]         render_top_kr()
# [KR_DISABLED]     st.stop()

def _render_org_test_tab(df_asset, asset_col, suite, target_type, key_prefix):
    """
    지표정리테스트 하위 테스트 탭 (Requirements 2, 3, 4, 5, 6):
    - 4개 설명탭 완전 삭제 & '세부지표 개별 차트 전체 보기' 펼치기 단추 완전 삭제
    - 36개 정예 실데이터 로그스케일 세부지표 합산 점수 (총 252점 만점)
    - 상단 감지신호표 + 중단 단일 차트(거래량 막대 포함) + 하단 로그 스윙반전 검증결과표
    """
    sub_indicators, score36_summary = suite[0], suite[1]
    num_rows = len(sub_indicators)
    max_total_pts = num_rows * 7
    hd_all, start_i, x_range, y_range, bar_h = _get_period_slice_and_y(df_asset, asset_col)

    sc_arr = score36_summary["score_arr"]
    st_arr = score36_summary["stage_arr"]

    # 1) 상단 색깔 감지신호표 (최근 100개)
    _render_7stage_signal_table(
        df_asset, sc_arr, st_arr,
        f"📊 {asset_col} {num_rows}개 정예 세부지표 점수합산({max_total_pts}점 만점) {target_type} 신호 (최근 100개)",
        row_label="점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    # 2) 36개 정예 세부지표 점수합산 단일 차트 (거래량 0~19% · 감지막대 20~100% · 점수선 20~50% 고정)
    fig_sc = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {target_type} {num_rows}개 세부지표 점수합산 ({max_total_pts}점 만점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig_sc, df_asset, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig_sc.add_trace(
        go.Scatter(
            x=hd_all, y=df_asset[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig_sc.add_trace(
        go.Scatter(
            x=hd_all, y=score36_summary["score_series"], name=f"{num_rows}개 점수합",
            line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7),
            showlegend=False, hovertemplate=f"{num_rows}개 점수합: %{{y:.0f}}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo_sc, hi_sc = _slice_bounds([score36_summary["score_series"]], start_i, floor_val=0.0, ceil_val=max(50.0, float(score36_summary["th_ref_5"]) * 1.15), pad_pct=0.05)
    y2_sc = qe.compute_pinned_band_axis(lo_sc, min(float(max_total_pts), hi_sc), frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=True)
    _finalize_standard_chart(
        fig_sc, df_asset, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_sc, stage_conds=score36_summary["stage_conds"], y2_ticks=True, height=640, t_margin=24,
    )
    st.plotly_chart(fig_sc, use_container_width=True, config=COMMON_CONFIG, key=f"{key_prefix}_score{num_rows}_chart_v2")

    # 3) 하단 검증결과표
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(
        score36_summary["stats_list"],
        f"{num_rows}개 정예 세부지표 점수합산 검증결과 (2020.01 ~ 현재 {asset_col} 로그 스윙반전 {target_type} 기준)",
        target_type=target_type,
    )

    # 4) 탭 최하단: 36개 세부지표 이름·조건식·단계별 임계값 통합표 (숨김 처리)
    mode_org = "bottom" if target_type == "저점" else "top"
    rows_36 = [
        _build_cat_summary_row("합산", f"{asset_col} {target_type} {num_rows}개 정예 세부지표 총합 (만점 {max_total_pts}점)", f"{num_rows}개 세부지표 단계점수(각 0~7점) 총합", score36_summary["thresholds"], is_int=True)
    ] + [
        {"id": f"#{s['no']:02d}", "name": s["name"], "formula": s["formula"], "ths_7": _format_sub_thresholds(s, mode_org)}
        for s in sub_indicators
    ]
    _render_indicator_spec_expander(
        f"{asset_col} {target_type} {num_rows}개 정예 세부지표 이름·조건식·단계별 임계값 전체 보기",
        rows_36,
        _get_ma_filter_desc(asset_col, mode_org),
    )


def render_indicator_test_and_desc_us():
    """Requirement 2: 4개의 하위 설명탭 모두 삭제 -> 4개 테스트탭만 표시."""
    org_sub_tabs = st.tabs([
        "QQQ저점테스트",
        "QQQ고점테스트",
        "SOXX저점테스트",
        "SOXX고점테스트",
    ])
    with org_sub_tabs[0]:
        _render_org_test_tab(df, "QQQ", SUITE_QQQ_BOT, "저점", "tab_org_qqq_bottom")
    with org_sub_tabs[1]:
        _render_org_test_tab(df, "QQQ", SUITE_QQQ_TOP, "고점", "tab_org_qqq_top")
    with org_sub_tabs[2]:
        _render_org_test_tab(df_soxx, "SOXX", SUITE_SOXX_BOT, "저점", "tab_org_soxx_bottom")
    with org_sub_tabs[3]:
        _render_org_test_tab(df_soxx, "SOXX", SUITE_SOXX_TOP, "고점", "tab_org_soxx_top")



if selected_country == "미국":
    main_tabs = main_ui.tabs(["지표정리테스트", "QQQ 저점", "QQQ 고점", "SOXX 저점", "SOXX 고점", "감마풋콜"])

    # ── [미국 0] 지표정리테스트 (QQQ저점/고점 · SOXX저점/고점 테스트 및 설명, 각 78개 대칭 세부지표) ──
    with main_tabs[0]:
        render_indicator_test_and_desc_us()

    # ── [미국 1] QQQ 저점 ──
    with main_tabs[1]:
        bottom_sub_tabs_us = st.tabs(['7대지표', '공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'])
        with bottom_sub_tabs_us[0]:
            render_bottom_test_us()
        with bottom_sub_tabs_us[1]:
            render_bottom_panic_us()
        with bottom_sub_tabs_us[2]:
            render_bottom_slope_us()
        with bottom_sub_tabs_us[3]:
            render_bottom_angle_us()
        with bottom_sub_tabs_us[4]:
            render_bottom_multi_us()
        with bottom_sub_tabs_us[5]:
            render_bottom_unified_us()
            
    # ── [미국 2] QQQ 고점 ──
    with main_tabs[2]:
        render_top_us()
        
    # ── [미국 3] SOXX 저점 ──
    with main_tabs[3]:
        bottom_sub_tabs_soxx = st.tabs(['7대지표', '공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'])
        with bottom_sub_tabs_soxx[0]:
            render_bottom_test_soxx()
        with bottom_sub_tabs_soxx[1]:
            render_bottom_panic_soxx()
        with bottom_sub_tabs_soxx[2]:
            render_bottom_slope_soxx()
        with bottom_sub_tabs_soxx[3]:
            render_bottom_angle_soxx()
        with bottom_sub_tabs_soxx[4]:
            render_bottom_multi_soxx()
        with bottom_sub_tabs_soxx[5]:
            render_bottom_unified_soxx()

    # ── [미국 4] SOXX 고점 ──
    with main_tabs[4]:
        render_top_soxx()
        
    # ── [미국 5] 감마풋콜 ──
    with main_tabs[5]:
        render_gamma_us()
        
    st.stop()


