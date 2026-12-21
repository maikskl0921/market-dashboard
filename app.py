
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

# Universal automatic pan/layer sanitizer for ALL existing & future st.plotly_chart calls
if not getattr(st.plotly_chart, "_pan_sanitized_v1", False):
    _orig_st_plotly_chart = st.plotly_chart

    def _sanitized_st_plotly_chart(figure_or_data, *args, **kwargs):
        _qe_mod = sys.modules.get("quant_engine")
        if _qe_mod is not None and hasattr(_qe_mod, "sanitize_plotly_chart_pan_layers") and hasattr(figure_or_data, "data") and hasattr(figure_or_data, "layout"):
            _qe_mod.sanitize_plotly_chart_pan_layers(figure_or_data)
        return _orig_st_plotly_chart(figure_or_data, *args, **kwargs)

    _sanitized_st_plotly_chart._pan_sanitized_v1 = True
    st.plotly_chart = _sanitized_st_plotly_chart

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
            line=dict(color=c, width=0.35),
            showlegend=False,
            hoverinfo='skip'
        )
        if row is not None and col is not None:
            fig.add_trace(trace, row=row, col=col, secondary_y=secondary_y)
        else:
            fig.add_trace(trace, secondary_y=secondary_y)

def add_fv5_ema_lines_to_chart(fig, df_source, hd_dates, row=None, col=None, secondary_y=True, yaxis_name=None):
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
        tr_kw = dict(
            x=hd_dates,
            y=ema_s,
            name=f'FV5 {w}일 지수이평',
            mode='lines',
            line=dict(color=c, width=0.35),
            showlegend=False,
            hoverinfo='skip'
        )
        if yaxis_name:
            tr_kw['xaxis'] = 'x'
            tr_kw['yaxis'] = yaxis_name
            fig.add_trace(go.Scatter(**tr_kw))
        elif row is not None and col is not None:
            fig.add_trace(go.Scatter(**tr_kw), row=row, col=col, secondary_y=secondary_y)
        else:
            fig.add_trace(go.Scatter(**tr_kw), secondary_y=secondary_y)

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

    /* 2. 세로 블록 간격 초압축 (메뉴~본문 공백 제거 + Streamlit 1.56 stMarkdownContainer 음수 마진 -1rem 겹침 원천 차단) */
    div[data-testid="stVerticalBlock"] {
        gap: 0.12rem !important;
    }
    div[data-testid="element-container"], div[data-testid="stElementContainer"] {
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        padding-top: 0 !important;
        padding-bottom: 0 !important;
    }
    div[data-testid="stElementContainer"]:has(> div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] > style:only-child) {
        display: none !important;
    }
    div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] {
        margin-bottom: 0 !important;
    }
    div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] > p:last-child,
    div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] > ul:last-child,
    div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] > ol:last-child {
        margin-bottom: 0.2rem !important;
    }
    div[data-testid="stHorizontalBlock"] {
        column-gap: 0.15rem !important;
    }

    /* 3. 단일 1행 라디오 바 (미국 · 모니터링 | 3M · 12M · 24M · 48M) 및 차트 하단 국면 지표 모드 바 줄바꿈 방지 및 높이 최소화 */
    .st-key-top_nav_bar,
    .st-key-top_nav_bar > div:not([data-testid="stElementContainer"]),
    [class*="st-key-us_regime_bar_"],
    [class*="st-key-us_regime_bar_"] > div:not([data-testid="stElementContainer"]) {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        overflow-x: auto !important;
        align-items: center !important;
        gap: 6px !important;
    }
    [class*="st-key-us_regime_bar_"] {
        margin: 4px 0 6px 0 !important;
        padding: 3px 8px !important;
        background: #F8FAFC !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 6px !important;
    }
    .st-key-top_nav_bar div[data-testid="stElementContainer"],
    [class*="st-key-us_regime_bar_"] div[data-testid="stElementContainer"],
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
    div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] h3,
    h3 { font-size: 0.80rem !important; margin: 0.12rem 0 0.08rem 0 !important; padding: 0.10rem 0 0.10rem 0 !important; line-height: 1.2 !important; }
    div[data-testid="stMarkdown"] > div[data-testid="stMarkdownContainer"] h4,
    h4 { font-size: 0.72rem !important; margin: 0.08rem 0 0.06rem 0 !important; padding: 0.08rem 0 0.08rem 0 !important; line-height: 1.2 !important; }
    .stButton > button {
        margin: 0 !important;
        padding: 2px 8px !important;
        min-height: 24px !important;
        height: auto !important;
        font-size: 0.70rem !important;
        line-height: 1.15 !important;
    }
    div[data-testid="stExpander"] {
        margin-top: 4px !important;
        margin-bottom: 2px !important;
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
        margin: 0 0 6px 0 !important;
    }
    table, th, td {
        font-size: 0.60rem !important;
        padding: 1px 3px !important;
        line-height: 1.10 !important;
        text-align: center !important;
        vertical-align: middle !important;
    }
    .section-tbl-wrap {
        display: block !important;
        width: 100% !important;
        margin: 6px 0 10px 0 !important;
        padding: 0 !important;
    }
    .section-tbl-title {
        font-size: 0.74rem !important;
        font-weight: 700 !important;
        color: inherit !important;
        line-height: 1.35 !important;
        margin: 0 0 4px 0 !important;
        padding: 0 !important;
        text-align: left !important;
    }
    .section-tbl-scroll {
        display: block !important;
        width: 100% !important;
        overflow-x: auto !important;
        margin: 0 !important;
        padding: 0 0 2px 0 !important;
    }
    table.info-tbl {
        width: 100% !important;
        border-collapse: collapse !important;
        margin: 0 !important;
    }
    table.info-tbl th,
    table.info-tbl td {
        font-size: 0.66rem !important;
        padding: 3px 5px !important;
        line-height: 1.30 !important;
        text-align: center !important;
        vertical-align: middle !important;
    }

    /* 6-1. 신호표 가로 스크롤바 고정(상시 표시 · 커서 1:1 일치 · 하단 차트 겹침 차단) */
    .sig-scroll-wrap {
        display: block !important;
        width: 100% !important;
        max-width: 100% !important;
        overflow-x: scroll !important;
        overflow-y: hidden !important;
        padding-bottom: 4px !important;
        margin: 0 0 4px 0 !important;
        position: relative !important;
        z-index: 30 !important;
        scrollbar-width: thin !important;
        scrollbar-color: #6b7280 #e5e7eb !important;
        -webkit-overflow-scrolling: touch !important;
    }
    .sig-scroll-wrap::-webkit-scrollbar {
        height: 11px !important;
        display: block !important;
    }
    .sig-scroll-wrap::-webkit-scrollbar-track {
        background: #e5e7eb !important;
        border-radius: 5px !important;
    }
    .sig-scroll-wrap::-webkit-scrollbar-thumb {
        background: #6b7280 !important;
        border-radius: 5px !important;
        border: 2px solid #e5e7eb !important;
    }
    .sig-scroll-wrap::-webkit-scrollbar-thumb:hover {
        background: #1F4E79 !important;
    }
    .sig-scroll-wrap table {
        width: max-content !important;
        min-width: 100% !important;
        max-width: none !important;
        margin: 0 !important;
    }

    /* 6-2. 저점·고점 통합표 전용 테두리 및 굵은 검은색 경계선 (감지막대 테두리 0.15와 1:1 연동) */
    table.dual-tbl {
        border-collapse: collapse !important;
        border: none !important;
    }
    table.dual-tbl tr.bot-row th,
    table.dual-tbl tr.bot-row td {
        border: 1px solid rgba(0, 0, 255, 0.15) !important;
    }
    table.dual-tbl tr.top-row th,
    table.dual-tbl tr.top-row td {
        border: 1px solid rgba(255, 0, 0, 0.15) !important;
    }
    table.dual-tbl tr.blk-row th,
    table.dual-tbl tr.blk-row td {
        border: 1px solid #000000 !important;
    }
    table.dual-tbl tr.dual-sep-row,
    table.dual-tbl tr.dual-sep-row td {
        height: 3px !important;
        min-height: 3px !important;
        max-height: 3px !important;
        padding: 0 !important;
        margin: 0 !important;
        background-color: #000000 !important;
        border: none !important;
        line-height: 0 !important;
        font-size: 0 !important;
    }

    /* 7. Plotly 차트 터치스크롤 및 차트 툴바(토글) 고정 (오른쪽 여백 차트와 일치 + 스크롤바 깜빡임 차단) */
    .stPlotlyChart,
    div[data-testid="stPlotlyChart"],
    .stPlotlyChart > div,
    .js-plotly-plot,
    .js-plotly-plot .plot-container,
    .js-plotly-plot .svg-container {
        touch-action: pan-y !important;
        overflow: hidden !important;
        position: relative !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-panel"],
    div[data-testid="stTabs"] [role="tabpanel"] {
        overflow: visible !important;
    }
    .js-plotly-plot .plotly .modebar-container {
        position: absolute !important;
        top: auto !important;
        bottom: 5px !important;
        left: auto !important;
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
        position: relative !important;
        height: 18px !important;
        padding: 1px 3px !important;
        opacity: 1 !important;
    }
    .js-plotly-plot .plotly .modebar-btn::before,
    .js-plotly-plot .plotly .modebar-btn::after {
        top: auto !important;
        bottom: calc(100% + 4px) !important;
        right: 0 !important;
        left: auto !important;
        margin-top: 0 !important;
        pointer-events: none !important;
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

    /* 8. 모바일(갤럭시 S26+ 세로·가로 포함) 화면 폭 최대화 및 1·2단 탭 글씨·행간 초압축 */
    @media (max-width: 1024px), (hover: none) and (pointer: coarse) {
        .block-container, section.main .block-container, div[data-testid="stMainBlockContainer"] {
            padding-top: 0.04rem !important;
            padding-left: 0.22rem !important;
            padding-right: 0.22rem !important;
        }
        div[data-testid="stVerticalBlock"],
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-panel"] div[data-testid="stVerticalBlock"] {
            gap: 1px !important;
            row-gap: 1px !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-list"],
        div[data-testid="stTabs"] [data-baseweb="tab-list"] {
            gap: 5px !important;
            margin: 0 !important;
            padding: 0 !important;
            min-height: 18px !important;
            height: 18px !important;
            max-height: 18px !important;
            align-items: center !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-list"] button[role="tab"],
        div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"],
        div[data-testid="stTabs"] button[data-testid="stTab"] {
            padding: 0px 2px !important;
            margin: 0 !important;
            min-height: 18px !important;
            height: 18px !important;
            max-height: 18px !important;
            line-height: 1.0 !important;
            font-size: 10px !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-list"] button[role="tab"] div[data-testid="stMarkdownContainer"],
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-list"] button[role="tab"] div[data-testid="stMarkdownContainer"] p,
        div[data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"] p,
        div[data-testid="stTabs"] button[data-testid="stTab"] p {
            font-size: 10px !important;
            line-height: 1.0 !important;
            margin: 0 !important;
            padding: 0 !important;
            min-height: 0 !important;
            letter-spacing: -0.03em !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-highlight"],
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-border"],
        div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
        div[data-testid="stTabs"] [data-baseweb="tab-border"] {
            height: 1.5px !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tabs"] [data-baseweb="tab-panel"],
        div[data-testid="stTabs"] [data-baseweb="tab-panel"],
        div[data-testid="stTabs"] [role="tabpanel"] {
            padding: 1px 0 0 0 !important;
            margin: 0 !important;
        }
        button[data-testid="stTabsScrollLeft"],
        button[data-testid="stTabsScrollRight"] {
            height: 18px !important;
            min-height: 18px !important;
            width: 15px !important;
            padding: 0 !important;
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] {
            gap: 2px !important;
            min-height: 17px !important;
        }
        div[data-testid="stRadio"] label {
            padding: 0px 2px !important;
            min-height: 17px !important;
            height: 17px !important;
        }
        div[data-testid="stRadio"] label div[data-testid="stMarkdownContainer"] p,
        div[data-testid="stRadio"] label p {
            font-size: 10px !important;
            line-height: 1.0 !important;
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
    elif color == qe.USER_GT_BOT_RGBA: t = '🩵 [저점] 저점 기준 기간<extra></extra>'
    elif color == qe.USER_GT_TOP_RGBA: t = '🩷 [고점] 고점 기준 기간<extra></extra>'
    else: t = '감지<extra></extra>'
    
    return t

def escape_markdown_tilde(text):
    if not isinstance(text, str):
        return text
    return str(text).replace('~~', '〜〜').replace('~', '〜')

def crosshair_xaxis(**kwargs):
    cfg = dict(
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
        unifiedhovertitle=dict(text="<b>%{x}</b>"),
    )
    cfg.update(kwargs)
    return cfg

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

@st.cache_data(ttl=300, show_spinner=False)
def get_monitoring_pack():
    """Unified incremental local cache pack for ALL Monitoring tabs (monitoring_data_cache.pkl.gz)."""
    _base = os.path.dirname(os.path.abspath(__file__))
    return qe.fetch_incremental_monitoring_raw(
        cache_path=os.path.join(_base, "monitoring_data_cache.pkl.gz"),
        tickers_json_path=os.path.join(_base, "tickers.json"),
        legacy_inv_json=os.path.join(_base, "kospi_investor_history.json"),
    )

def fetch_dram_dashboard_data():
    pack = get_monitoring_pack()
    return pack.get("dram") if isinstance(pack, dict) else None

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

def fetch_historical_breadth():
    pack = get_monitoring_pack()
    br = pack.get("breadth", {}) if isinstance(pack, dict) else {}
    kp_b = br.get("kospi", pd.DataFrame(columns=['상한가','상승','보합','하락','하한가']))
    kd_b = br.get("kosdaq", pd.DataFrame(columns=['상한가','상승','보합','하락','하한가']))
    ndx_b = br.get("ndx", pd.DataFrame(columns=['상승','보합','하락']))
    return kp_b, kd_b, ndx_b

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

def fetch_index_prices():
    pack = get_monitoring_pack()
    kr_yf = pack.get("kr_yf", {}) if isinstance(pack, dict) else {}
    ks_df = kr_yf.get("^KS11", pd.DataFrame())
    kq_df = kr_yf.get("^KQ11", pd.DataFrame())
    kp_s = ks_df["Close"].loc["2020-01-01":].dropna() if (not ks_df.empty and "Close" in ks_df.columns) else pd.Series(dtype=float)
    kd_s = kq_df["Close"].loc["2020-01-01":].dropna() if (not kq_df.empty and "Close" in kq_df.columns) else pd.Series(dtype=float)
    qqq_s = df["QQQ"].dropna() if ("QQQ" in df.columns and not df.empty) else pd.Series(dtype=float)
    return kp_s, kd_s, qqq_s

def fetch_index_volumes():
    pack = get_monitoring_pack()
    kr_yf = pack.get("kr_yf", {}) if isinstance(pack, dict) else {}
    ks_df = kr_yf.get("^KS11", pd.DataFrame())
    kq_df = kr_yf.get("^KQ11", pd.DataFrame())
    kp_v = ks_df["Volume"].loc["2020-01-01":] if (not ks_df.empty and "Volume" in ks_df.columns) else pd.Series(dtype=float)
    kd_v = kq_df["Volume"].loc["2020-01-01":] if (not kq_df.empty and "Volume" in kq_df.columns) else pd.Series(dtype=float)
    qqq_v = df["QQQ_Volume"] if ("QQQ_Volume" in df.columns and not df.empty) else pd.Series(dtype=float)
    return kp_v, kd_v, qqq_v

@st.cache_data(ttl=300, show_spinner=False)
def fetch_and_process_data(engine_ver=""):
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
            if sym == "XLK" and "Volume" in d_sym.columns:
                col_series["XLK_Volume"] = d_sym["Volume"]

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
def compute_def_processed_data(_df_main, cache_sig=""):
    if 'PORT_DEF_50_25_25' not in _df_main.columns:
        return _df_main
    df_d = qe.enrich_asset_log_features(_df_main, "PORT_DEF_50_25_25")
    return df_d[~df_d.index.duplicated(keep='first')]


@st.cache_data(ttl=300, show_spinner=False)
def compute_asset_dual_suite_cached(_df_asset_raw, asset_col, cache_sig="", regime_mode="혼합"):
    """Cache Bottom & Top unified 36-indicator suites for a SINGLE asset per regime_mode (3x faster cold switches)."""
    if not isinstance(_df_asset_raw, pd.DataFrame) or _df_asset_raw.empty or asset_col not in _df_asset_raw.columns:
        return pd.DataFrame(), None, None
    df_a = _df_asset_raw.loc[_df_asset_raw.index >= pd.to_datetime('2020-01-01')].copy()
    sb = qe.build_unified_36_suite(df_a, asset_col, "bottom", regime_mode=regime_mode)
    st_ = qe.build_unified_36_suite(df_a, asset_col, "top", regime_mode=regime_mode)
    if asset_col in ("QQQ", "SOXX"):
        _cb, _ct = sb[3], st_[3]
        df_a['slope_detect_count'] = _cb['2_slope']['score_arr']
        df_a['slope_detect_count_new'] = _cb['2_slope']['score_arr']
        df_a['angle_detect_count'] = _cb['3_angle']['score_arr']
        df_a['slope_detect_count_test'] = _cb['3_angle']['score_arr']
        df_a['top_slope_detect_count'] = _ct['2_slope']['score_arr']
        df_a['top_angle_detect_count'] = _ct['3_angle']['score_arr']
        df_a['c_or_final'] = (_cb['5_unified']['score_arr'] >= 5)
        df_a['GammaPutCall_Bottom_Score'] = _cb['6_gamma_single']['score_arr']
        df_a['GammaPutCall_Bottom_Signal'] = (_cb['6_gamma_single']['score_arr'] >= 1)
        df_a['GammaPutCall_Top_Score'] = _ct['6_gamma_single']['score_arr']
        df_a['GammaPutCall_Top_Signal'] = (_ct['6_gamma_single']['score_arr'] >= 1)
        df_a['Hybrid_Bottom_Score'] = _cb['7_gamma_hybrid']['score_arr']
        df_a['Hybrid_Bottom_Signal'] = (_cb['7_gamma_hybrid']['score_arr'] >= 1)
        df_a['Hybrid_Top_Score'] = _ct['7_gamma_hybrid']['score_arr']
        df_a['Hybrid_Top_Signal'] = (_ct['7_gamma_hybrid']['score_arr'] >= 1)
    return df_a, sb, st_


@st.cache_data(ttl=300, show_spinner=False)
def compute_single_regime_forecast_cached(_df_asset_raw, asset_col, cache_sig=""):
    """Cache 100% causal 7-day regime forecast for a SINGLE asset lazily on demand."""
    if not isinstance(_df_asset_raw, pd.DataFrame) or _df_asset_raw.empty or asset_col not in _df_asset_raw.columns:
        return {}
    return qe.compute_regime_forecast_1m(_df_asset_raw, asset_col)


@st.cache_data(ttl=300, show_spinner=False)
def compute_all_6_suites_cached(_df_raw, _df_soxx_raw, _df_def_raw, cache_sig="", regime_mode="혼합"):
    """Cache all 6 unified 36-indicator suites (QQQ, SOXX, PORT_DEF_50_25_25 Bottom & Top) per regime_mode for instant switching."""
    df_q = _df_raw.loc[_df_raw.index >= pd.to_datetime('2020-01-01')].copy()
    df_s = _df_soxx_raw.loc[_df_soxx_raw.index >= pd.to_datetime('2020-01-01')].copy()
    df_d = _df_def_raw.loc[_df_def_raw.index >= pd.to_datetime('2020-01-01')].copy()

    sb_q = qe.build_unified_36_suite(df_q, "QQQ", "bottom", regime_mode=regime_mode)
    st_q = qe.build_unified_36_suite(df_q, "QQQ", "top", regime_mode=regime_mode)
    sb_s = qe.build_unified_36_suite(df_s, "SOXX", "bottom", regime_mode=regime_mode)
    st_s = qe.build_unified_36_suite(df_s, "SOXX", "top", regime_mode=regime_mode)
    sb_d = qe.build_unified_36_suite(df_d, "PORT_DEF_50_25_25", "bottom", regime_mode=regime_mode) if 'PORT_DEF_50_25_25' in df_d.columns else None
    st_d = qe.build_unified_36_suite(df_d, "PORT_DEF_50_25_25", "top", regime_mode=regime_mode) if 'PORT_DEF_50_25_25' in df_d.columns else None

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

    return df_q, df_s, df_d, sb_q, st_q, sb_s, st_s, sb_d, st_d


@st.cache_data(ttl=300, show_spinner=False)
def compute_regime_forecasts_cached(_df_raw, _df_soxx_raw, _df_def_raw, cache_sig=""):
    """Cache 100% causal 1-month (20 trading days) regime direction forecasts & cumulative hit rates per asset."""
    out = {}
    if isinstance(_df_raw, pd.DataFrame) and not _df_raw.empty:
        out["QQQ"] = qe.compute_regime_forecast_1m(_df_raw, "QQQ")
    if isinstance(_df_soxx_raw, pd.DataFrame) and not _df_soxx_raw.empty:
        out["SOXX"] = qe.compute_regime_forecast_1m(_df_soxx_raw, "SOXX")
    if isinstance(_df_def_raw, pd.DataFrame) and not _df_def_raw.empty and "PORT_DEF_50_25_25" in _df_def_raw.columns:
        out["PORT_DEF_50_25_25"] = qe.compute_regime_forecast_1m(_df_def_raw, "PORT_DEF_50_25_25")
    return out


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


def fetch_monitoring_kospi_fx():
    pack = get_monitoring_pack()
    kr_yf = pack.get("kr_yf", {}) if isinstance(pack, dict) else {}
    ks_df = kr_yf.get("^KS11", pd.DataFrame())
    fx_df = kr_yf.get("KRW=X", pd.DataFrame())
    if ks_df.empty:
        return pd.DataFrame(columns=['KOSPI', 'KOSPI_Volume', 'KRW=X'])
    out = pd.DataFrame(index=ks_df.index)
    out['KOSPI'] = pd.to_numeric(ks_df['Close'], errors='coerce')
    out['KOSPI_Volume'] = pd.to_numeric(ks_df['Volume'], errors='coerce') if 'Volume' in ks_df.columns else 0.0
    if not fx_df.empty and 'Close' in fx_df.columns:
        out = out.join(fx_df[['Close']].rename(columns={'Close': 'KRW=X'}), how='left')
    else:
        out['KRW=X'] = np.nan
    out = out.sort_index().ffill().bfill()
    out = out[~out.index.duplicated(keep='last')]
    return out.loc[out.index >= pd.to_datetime('2020-01-01')]


def fetch_monitoring_data_v2(num_pages=25):
    pack = get_monitoring_pack()
    if not isinstance(pack, dict):
        return pd.DataFrame()
    kr_yf = pack.get("kr_yf", {})
    df_merged = pack.get("kofia", pd.DataFrame()).copy()
    for col_req in ['KOSPI', 'TradingValue', 'Deposit', 'Margin_Liquidation_Ratio', 'Margin', 'Loan_Balance', 'CMA_Balance']:
        if col_req not in df_merged.columns:
            df_merged[col_req] = np.nan

    ks_df = kr_yf.get("^KS11", pd.DataFrame())
    kq_df = kr_yf.get("^KQ11", pd.DataFrame())
    if not ks_df.empty and 'Close' in ks_df.columns:
        df_merged = df_merged.join(ks_df[['Close']].rename(columns={'Close': 'yf_KOSPI'}), how='outer')
        df_merged['KOSPI'] = df_merged['KOSPI'].combine_first(df_merged['yf_KOSPI'])
        df_merged.drop(columns=['yf_KOSPI'], inplace=True)
        if 'Volume' in ks_df.columns:
            df_merged = df_merged.join(ks_df[['Volume']].rename(columns={'Volume': 'KOSPI_Volume'}), how='left')
    if 'KOSPI_Volume' not in df_merged.columns:
        df_merged['KOSPI_Volume'] = 0.0

    if not kq_df.empty and 'Close' in kq_df.columns:
        df_merged = df_merged.join(kq_df[['Close']].rename(columns={'Close': 'KOSDAQ'}), how='outer')

    inv_history = pack.get("inv_history", {})
    if inv_history:
        inv_rows = []
        for dt_str, vals in inv_history.items():
            inv_rows.append({
                'Date': pd.to_datetime(dt_str, format='%Y%m%d', errors='coerce'),
                'Retail': float(vals.get('Retail', np.nan)),
                'Foreign': float(vals.get('Foreign', np.nan)),
                'Institution': float(vals.get('Institution', np.nan)),
            })
        df_inv = pd.DataFrame(inv_rows).dropna(subset=['Date']).drop_duplicates('Date', keep='last').set_index('Date')
        df_merged = df_merged.join(df_inv[['Retail', 'Foreign', 'Institution']], how='outer')
    else:
        df_merged['Retail'] = np.nan
        df_merged['Foreign'] = np.nan
        df_merged['Institution'] = np.nan

    df_merged = df_merged.loc[df_merged.index >= pd.to_datetime('2020-01-01')].sort_index()
    first_inv_date = df_merged[['Retail', 'Foreign', 'Institution']].dropna(how='all').index.min()
    if pd.notna(first_inv_date):
        df_merged.loc[df_merged.index < first_inv_date, ['Retail', 'Foreign', 'Institution']] = np.nan
    df_merged['Retail_Cum'] = df_merged['Retail'].fillna(0).cumsum()
    df_merged['Foreign_Cum'] = df_merged['Foreign'].fillna(0).cumsum()
    df_merged['Institution_Cum'] = df_merged['Institution'].fillna(0).cumsum()

    try:
        sec = kr_yf.get("005930.KS", pd.DataFrame()).copy()
        hynix = kr_yf.get("000660.KS", pd.DataFrame()).copy()
        if not sec.empty and 'Volume' in sec.columns:
            sec.loc[sec['Volume'] < 10000, 'Volume'] = np.nan
            sec['Volume'] = sec['Volume'].ffill()
        if not hynix.empty and 'Volume' in hynix.columns:
            hynix.loc[hynix['Volume'] < 10000, 'Volume'] = np.nan
            hynix['Volume'] = hynix['Volume'].ffill()
        sec_val = (sec['Close'] * sec['Volume']) / 1000000.0 if (not sec.empty and 'Close' in sec.columns and 'Volume' in sec.columns) else pd.Series(dtype='float64')
        hynix_val = (hynix['Close'] * hynix['Volume']) / 1000000.0 if (not hynix.empty and 'Close' in hynix.columns and 'Volume' in hynix.columns) else pd.Series(dtype='float64')
        df_merged['SEC_HYNIX_Val'] = sec_val.reindex(df_merged.index).ffill().bfill().fillna(0) + hynix_val.reindex(df_merged.index).ffill().bfill().fillna(0)
        df_merged['KOSPI_ex_SEC_HYNIX_Val'] = df_merged['TradingValue'] - df_merged['SEC_HYNIX_Val']
    except Exception:
        df_merged['SEC_HYNIX_Val'] = 0.0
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

_qe_ver_sig = f"v6planAB26p5_{round(float(getattr(qe, '__loaded_mtime__', 0.0)), 2)}"
with st.spinner('증분 캐시 데이터 확인 및 정예 지표 연산 중...'):
    df_raw = fetch_and_process_data(engine_ver=_qe_ver_sig)

if "us_regime_mode_v4" not in st.session_state or st.session_state["us_regime_mode_v4"] not in qe.REGIME_MODES:
    st.session_state["us_regime_mode_v4"] = "혼합"
active_regime_mode = st.session_state["us_regime_mode_v4"]

_data_sig = (
    f"{_qe_ver_sig}_{len(df_raw)}_{df_raw.index[-1]}_{round(float(df_raw['QQQ'].iloc[-1]), 4)}"
    f"_{round(float(df_raw['SOXX'].iloc[-1]), 4) if 'SOXX' in df_raw.columns else 0}"
    f"_{round(float(df_raw['PORT_DEF_50_25_25'].iloc[-1]), 4) if 'PORT_DEF_50_25_25' in df_raw.columns else 0}"
    if not df_raw.empty else "empty"
)

# [지연 로딩(Lazy Per-Asset) 캐시 헬퍼 — 보고 있는 활성 탭의 자산만 계산·렌더링하여 부하 95% 절감]
df = df_raw.loc[df_raw.index >= pd.to_datetime('2020-01-01')].copy() if not df_raw.empty else pd.DataFrame()
_ASSET_RAW_MEMO = {"QQQ": df_raw}
_ASSET_SUITE_MEMO = {}
_ASSET_FORECAST_MEMO = {}


def _get_raw_asset_df(asset_col):
    if asset_col not in _ASSET_RAW_MEMO:
        if asset_col == "SOXX":
            _ASSET_RAW_MEMO[asset_col] = compute_soxx_processed_data(df_raw, cache_sig=_data_sig)
        elif asset_col == "PORT_DEF_50_25_25":
            _ASSET_RAW_MEMO[asset_col] = compute_def_processed_data(df_raw, cache_sig=_data_sig)
        else:
            _ASSET_RAW_MEMO[asset_col] = df_raw
    return _ASSET_RAW_MEMO[asset_col]


def _get_asset_suite(asset_col):
    if asset_col not in _ASSET_SUITE_MEMO:
        _raw_a = _get_raw_asset_df(asset_col)
        _ASSET_SUITE_MEMO[asset_col] = compute_asset_dual_suite_cached(
            _raw_a, asset_col, cache_sig=_data_sig, regime_mode=active_regime_mode
        )
    return _ASSET_SUITE_MEMO[asset_col]


def _get_regime_forecast(asset_col):
    if selected_country != "미국":
        return {}
    if asset_col not in _ASSET_FORECAST_MEMO:
        _raw_a = _get_raw_asset_df(asset_col)
        _ASSET_FORECAST_MEMO[asset_col] = compute_single_regime_forecast_cached(
            _raw_a, asset_col, cache_sig=_data_sig
        )
    return _ASSET_FORECAST_MEMO[asset_col]


def _make_lazy_tabs(container, labels, key):
    """Streamlit 1.56+ native lazy tabs (`on_change='rerun'` + `.open`), with graceful fallback."""
    try:
        return container.tabs(labels, key=key, on_change="rerun")
    except TypeError:
        return container.tabs(labels)


def _is_tab_open(tab_obj):
    return bool(getattr(tab_obj, "open", True))


def _make_lazy_expander(label, key, expanded=False):
    """Streamlit 1.56+ native lazy expander (`on_change='rerun'` + `.open`), with graceful fallback."""
    try:
        return st.expander(label, expanded=expanded, key=key, on_change="rerun")
    except TypeError:
        return st.expander(label, expanded=expanded)

if selected_country == "모니터링":
    df_kr = fetch_monitoring_kospi_fx()
    df_dram = None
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
    y_range = qe.compute_tight_price_range(sl, pad_frac=0.02)
    if y_range is None:
        pmin, pmax = float(sl.min()), float(sl.max())
        y_range = [pmin * 0.98, pmax * 1.02]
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
        f"<div class='sig-scroll-wrap'>"
        f"<table style='border-collapse:collapse;font-size:0.55rem;text-align:center;vertical-align:middle;margin:0 !important;'>"
        f"<tbody>"
        f"<tr><th style='{TH_SIG}'>날짜</th>{''.join(dates_cells)}</tr>"
        f"<tr><th style='{TH_SIG}'>{row_label}</th>{''.join(vals_cells)}</tr>"
        f"</tbody></table></div></div>"
    )
    st.markdown(html_tbl, unsafe_allow_html=True)


def _render_dual_signal_table(df_src, bot_val_arr, bot_st_arr, top_val_arr, top_st_arr, title, row_label="점수", fmt_fn=None):
    """
    Unified Top + Bottom 4-row signal table:
    - Top (고점) rows on TOP, Bottom (저점) rows on BOTTOM (matches chart 63~98% Top / 28~63% Bottom!)
    - Guaranteed 3px solid black separator row (`tr.dual-sep-row`) between 고점 and 저점
    - Top borders: `1px solid rgba(255, 0, 0, 0.3)` / Bottom borders: `1px solid rgba(0, 0, 255, 0.3)`
    - Always-visible desktop horizontal scrollbar via `.sig-scroll-wrap`
    """
    b_st = np.asarray(bot_st_arr, dtype=int)
    t_st = np.asarray(top_st_arr, dtype=int)
    det_idx = np.flatnonzero((b_st >= 1) | (t_st >= 1))[::-1][:100]
    if len(det_idx) == 0:
        return
    if fmt_fn is None:
        fmt_fn = lambda v: f"{int(round(v))}점"

    BASE = "padding:2px 4px;text-align:center;vertical-align:middle;font-size:0.55rem;white-space:nowrap;"
    TH_TOP_GRP = f"background:{qe.TOP_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"
    TH_TOP_SUB = f"background:{qe.TOP_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"
    TH_BOT_GRP = f"background:{qe.BOT_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"
    TH_BOT_SUB = f"background:{qe.BOT_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"

    t_date_cells, t_val_cells = [], []
    b_date_cells, b_val_cells = [], []
    for i_dt in det_idx:
        dt_str = fmt_date_kor(df_src.index[i_dt])
        bl = int(b_st[i_dt])
        tl = int(t_st[i_dt])

        if tl >= 1:
            bg_t_fill = qe.STAGE_FILL_RGBA.get(tl, "rgba(213, 0, 0, 0.30)")
            fg_t_hex = qe.STAGE_HEX.get(tl, "#D50000")
            t_date_cells.append(f"<td style='background:{bg_t_fill};color:#111111;font-weight:bold;{BASE}'>{dt_str}</td>")
            t_val_cells.append(f"<td style='color:{fg_t_hex};font-weight:bold;{BASE}'>{fmt_fn(top_val_arr[i_dt])}</td>")
        else:
            t_date_cells.append(f"<td style='background:#ffffff;{BASE}'>&nbsp;</td>")
            t_val_cells.append(f"<td style='background:#ffffff;{BASE}'>&nbsp;</td>")

        if bl >= 1:
            bg_b_fill = qe.STAGE_FILL_RGBA.get(bl, "rgba(213, 0, 0, 0.30)")
            fg_b_hex = qe.STAGE_HEX.get(bl, "#D50000")
            b_date_cells.append(f"<td style='background:{bg_b_fill};color:#111111;font-weight:bold;{BASE}'>{dt_str}</td>")
            b_val_cells.append(f"<td style='color:{fg_b_hex};font-weight:bold;{BASE}'>{fmt_fn(bot_val_arr[i_dt])}</td>")
        else:
            b_date_cells.append(f"<td style='background:#ffffff;{BASE}'>&nbsp;</td>")
            b_val_cells.append(f"<td style='background:#ffffff;{BASE}'>&nbsp;</td>")

    total_cols = len(det_idx) + 2
    html_tbl = (
        f"<div style='margin:0 0 4px 0;'>"
        f"<div style='font-size:0.68rem;color:#1F4E79;font-weight:700;line-height:1.35;padding:2px 0 3px 0;margin:0 0 2px 0;display:block;'>{title}</div>"
        f"<div class='sig-scroll-wrap'>"
        f"<table class='dual-tbl' style='font-size:0.55rem;text-align:center;vertical-align:middle;margin:0 !important;'>"
        f"<tbody>"
        f"<tr class='top-row'><th rowspan='2' style='{TH_TOP_GRP}'>고점</th><th style='{TH_TOP_SUB}'>날짜</th>{''.join(t_date_cells)}</tr>"
        f"<tr class='top-row'><th style='{TH_TOP_SUB}'>{row_label}</th>{''.join(t_val_cells)}</tr>"
        f"<tr class='dual-sep-row'><td colspan='{total_cols}'></td></tr>"
        f"<tr class='bot-row'><th rowspan='2' style='{TH_BOT_GRP}'>저점</th><th style='{TH_BOT_SUB}'>날짜</th>{''.join(b_date_cells)}</tr>"
        f"<tr class='bot-row'><th style='{TH_BOT_SUB}'>{row_label}</th>{''.join(b_val_cells)}</tr>"
        f"</tbody></table></div></div>"
    )
    st.markdown(html_tbl, unsafe_allow_html=True)


def _render_dual_panic_signal_table(df_src, bot_st_arr, top_st_arr, title):
    """
    Special 5-row unified signal table for 공탐변동:
    - Row 1 (TOP): 고점 | 날짜 (red border rgba(255,0,0,0.3), blank on bottom-only dates)
    - 3px solid black separator row (`tr.dual-sep-row`)
    - Row 2 (BOTTOM): 저점 | 날짜 (blue border rgba(0,0,255,0.3), blank on top-only dates)
    - Rows 3~5: VIX, FGI, FV5 shared in ONE table with black borders (`1px solid #000000`)
    """
    b_st = np.asarray(bot_st_arr, dtype=int)
    t_st = np.asarray(top_st_arr, dtype=int)
    det_idx = np.flatnonzero((b_st >= 1) | (t_st >= 1))[::-1][:100]
    if len(det_idx) == 0:
        return

    BASE = "padding:2px 4px;text-align:center;vertical-align:middle;font-size:0.55rem;white-space:nowrap;"
    TH_TOP_G = f"background:{qe.TOP_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"
    TH_TOP_D = f"background:{qe.TOP_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"
    TH_BOT_G = f"background:{qe.BOT_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"
    TH_BOT_D = f"background:{qe.BOT_ACCENT_RGBA};color:#111111;font-weight:bold;{BASE}"
    TH_MET = f"background:#1F4E79;color:white;font-weight:bold;{BASE}"

    t_d_c, b_d_c, v_c, f_c, fv_c = [], [], [], [], []
    for i_dt in det_idx:
        dt_str = fmt_date_kor(df_src.index[i_dt])
        bl = int(b_st[i_dt])
        tl = int(t_st[i_dt])
        bg_active = qe.STAGE_HEX.get(tl if tl >= 1 else bl, "#D50000")

        if tl >= 1:
            bg_t_fill = qe.STAGE_FILL_RGBA.get(tl, "rgba(213, 0, 0, 0.30)")
            t_d_c.append(f"<td style='background:{bg_t_fill};color:#111111;font-weight:bold;{BASE}'>{dt_str}</td>")
        else:
            t_d_c.append(f"<td style='background:#ffffff;{BASE}'>&nbsp;</td>")

        if bl >= 1:
            bg_b_fill = qe.STAGE_FILL_RGBA.get(bl, "rgba(213, 0, 0, 0.30)")
            b_d_c.append(f"<td style='background:{bg_b_fill};color:#111111;font-weight:bold;{BASE}'>{dt_str}</td>")
        else:
            b_d_c.append(f"<td style='background:#ffffff;{BASE}'>&nbsp;</td>")

        v_c.append(f"<td style='color:{bg_active};font-weight:bold;{BASE}'>{df_src['VIX'].iloc[i_dt]:.2f}</td>")
        f_c.append(f"<td style='color:{bg_active};font-weight:bold;{BASE}'>{df_src['FearGreedIndex'].iloc[i_dt]:.1f}</td>")
        fv_c.append(f"<td style='color:{bg_active};font-weight:bold;{BASE}'>{df_src['(FGI-VIX)/5'].iloc[i_dt]:.2f}</td>")

    total_cols = len(det_idx) + 2
    html_tbl = (
        f"<div style='margin:0 0 4px 0;'>"
        f"<div style='font-size:0.68rem;color:#1F4E79;font-weight:700;line-height:1.35;padding:2px 0 3px 0;margin:0 0 2px 0;display:block;'>{title}</div>"
        f"<div class='sig-scroll-wrap'>"
        f"<table class='dual-tbl' style='font-size:0.55rem;text-align:center;vertical-align:middle;margin:0 !important;'>"
        f"<tbody>"
        f"<tr class='top-row'><th style='{TH_TOP_G}'>고점</th><th style='{TH_TOP_D}'>날짜</th>{''.join(t_d_c)}</tr>"
        f"<tr class='dual-sep-row'><td colspan='{total_cols}'></td></tr>"
        f"<tr class='bot-row'><th style='{TH_BOT_G}'>저점</th><th style='{TH_BOT_D}'>날짜</th>{''.join(b_d_c)}</tr>"
        f"<tr class='blk-row'><th colspan='2' style='{TH_MET}'>VIX</th>{''.join(v_c)}</tr>"
        f"<tr class='blk-row'><th colspan='2' style='{TH_MET}'>FGI</th>{''.join(f_c)}</tr>"
        f"<tr class='blk-row'><th colspan='2' style='{TH_MET}'>FV5</th>{''.join(fv_c)}</tr>"
        f"</tbody></table></div></div>"
    )
    st.markdown(html_tbl, unsafe_allow_html=True)


def _render_dual_stats_table(bot_stats, top_stats, title):
    """
    Unified Bottom + Top verification result table inside ONE expander:
    - Left-most merged column (`저점` rowspan=len(bot_stats), `고점` rowspan=len(top_stats))
    - Bottom cells: blue border `1px solid rgba(0, 0, 255, 0.3)`
    - Top cells: red border `1px solid rgba(255, 0, 0, 0.3)`
    - Guaranteed 3px solid black separator row (`tr.dual-sep-row`) between 저점 & 고점
    """
    TH_H = "border:1px solid #555;padding:5px 6px;text-align:center;vertical-align:middle;background:#1F4E79;color:white;white-space:nowrap;"
    TD_BASE = "padding:5px 6px;text-align:center;vertical-align:middle;font-size:0.80rem;"

    def _fmt_md(s):
        out = escape_markdown_tilde(str(s))
        for _ in range(3):
            out = out.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
        return out

    rows_html = []
    n_b = len(bot_stats)
    for idx, item in enumerate(bot_stats):
        grp_td = (
            f"<td rowspan='{n_b}' style='background:{qe.BOT_ACCENT_RGBA};color:#111111;font-weight:bold;padding:5px 6px;text-align:center;vertical-align:middle;white-space:nowrap;'>저점</td>"
            if idx == 0 else ""
        )
        rows_html.append(
            f"<tr class='bot-row'>{grp_td}"
            f"<td style='{TD_BASE}'>{_fmt_md(item['name'])}</td>"
            f"<td style='{TD_BASE}'>{_fmt_md(item['desc'])}</td>"
            f"<td style='{TD_BASE}'>{item['triggered']}</td>"
            f"<td style='{TD_BASE}'>{_fmt_md(item['hit_rate'])}</td>"
            f"<td style='{TD_BASE}'>{item['recall']}</td>"
            f"<td style='{TD_BASE}'>{item['score']}</td></tr>"
        )

    rows_html.append("<tr class='dual-sep-row'><td colspan='7'></td></tr>")

    n_t = len(top_stats)
    for idx, item in enumerate(top_stats):
        grp_td = (
            f"<td rowspan='{n_t}' style='background:{qe.TOP_ACCENT_RGBA};color:#111111;font-weight:bold;padding:5px 6px;text-align:center;vertical-align:middle;white-space:nowrap;'>고점</td>"
            if idx == 0 else ""
        )
        rows_html.append(
            f"<tr class='top-row'>{grp_td}"
            f"<td style='{TD_BASE}'>{_fmt_md(item['name'])}</td>"
            f"<td style='{TD_BASE}'>{_fmt_md(item['desc'])}</td>"
            f"<td style='{TD_BASE}'>{item['triggered']}</td>"
            f"<td style='{TD_BASE}'>{_fmt_md(item['hit_rate'])}</td>"
            f"<td style='{TD_BASE}'>{item['recall']}</td>"
            f"<td style='{TD_BASE}'>{item['score']}</td></tr>"
        )

    with st.expander(f"💡 {escape_markdown_tilde(title)}"):
        tbl_html = (
            f"<div style='overflow-x:auto;padding-top:4px;'>"
            f"<table class='dual-tbl' style='width:100%;margin-top:2px;text-align:center;vertical-align:middle;'>"
            f"<thead><tr>"
            f"<th style='width:6%;{TH_H}'>구분</th>"
            f"<th style='width:18%;{TH_H}'>감지 조건</th>"
            f"<th style='width:30%;{TH_H}'>조건 세부 내용</th>"
            f"<th style='width:11%;{TH_H}'>발생 횟수</th>"
            f"<th style='width:12%;{TH_H}'>적중 (Hit Rate)</th>"
            f"<th style='width:12%;{TH_H}'>포착 (Recall)</th>"
            f"<th style='width:11%;{TH_H}'>종합 점수</th>"
            f"</tr></thead><tbody>{''.join(rows_html)}</tbody></table></div>"
        )
        st.markdown(tbl_html, unsafe_allow_html=True)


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


def _build_regime_hover_labels(df_src, regime_mode=None):
    """Build per-day hover indicator label ('지표: 상승/하락/횡보/공통' in 혼합 mode, or fixed mode + current regime)."""
    mode_cur = regime_mode or globals().get("active_regime_mode", "혼합")
    if isinstance(df_src, pd.DataFrame) and "V4_REGIME" in df_src.columns:
        regs = df_src["V4_REGIME"].fillna("공통").astype(str).values
    else:
        regs = ["공통"] * len(df_src)
    if mode_cur == "혼합":
        return [f"지표: {r}" for r in regs]
    return [f"지표: {mode_cur} (국면:{r})" for r in regs]


def _on_chart_regime_mode_change(widget_key):
    val = st.session_state.get(widget_key)
    if val in qe.REGIME_MODES:
        st.session_state["us_regime_mode_v4"] = val
        # Atomically sync all existing regime radio keys BEFORE rerun starts -> zero stale-state bounce!
        for _k in list(st.session_state.keys()):
            if isinstance(_k, str) and _k.startswith("us_regime_radio_") and _k != widget_key:
                st.session_state[_k] = val


def _render_chart_regime_mode_bar(bar_id, asset_col="QQQ"):
    """
    Globally-synced inline Regime Mode selector placed immediately below the active US chart:
    - Clicking any option (`혼합` · `공통` · `상승` · `하락` · `횡보`) updates `us_regime_mode_v4` atomically.
    - Combined with lazy tabs, only 1 chart (2 on 감마풋콜) renders per rerun -> zero lag & zero radio collision.
    - Displays asset-specific 7-trading-day causal regime forecast probabilities & confirmed hit rates.
    """
    widget_key = f"us_regime_radio_{bar_id}"
    cur_mode = st.session_state.get("us_regime_mode_v4", "혼합")
    if cur_mode not in qe.REGIME_MODES:
        cur_mode = "혼합"
    if st.session_state.get(widget_key) != cur_mode:
        st.session_state[widget_key] = cur_mode

    fc = _get_regime_forecast(asset_col)
    fc_html = ""
    if isinstance(fc, dict) and fc.get("valid"):
        p_up, p_dn, p_sw = fc["probs_pct"]
        top_p = fc["top_pred"]
        h_days = int(fc.get("horizon", qe.REGIME_FORECAST_HORIZON))
        w_up, b_up = ("800", "rgba(255,0,0,0.65)") if top_p == "상승" else ("600", "rgba(255,0,0,0.20)")
        w_dn, b_dn = ("800", "rgba(0,102,255,0.65)") if top_p == "하락" else ("600", "rgba(0,102,255,0.20)")
        w_sw, b_sw = ("800", "rgba(0,176,80,0.65)") if top_p == "횡보" else ("600", "rgba(0,176,80,0.20)")
        chg_prec = float(fc.get("change_prec_pct", 0.0))
        chg_hit = int(fc.get("change_hit_count", 0))
        chg_tot = int(fc.get("change_total_count", 0))
        tip = (
            f"{h_days}영업일 후 국면 블라인드 일치실적 ({fc['as_of_date']} 기준 · 진행중 {h_days}일 제외) | "
            f"누적 일치율 {fc['accuracy_pct']:.1f}% ({fc['hit_count']:,}/{fc['total_count']:,}) · "
            f"단순유지({fc['persist_acc_pct']:.1f}%) 대비 {fc['edge_vs_persist_pp']:+.1f}%p | "
            f"최근 1년 {fc['recent_1y_acc_pct']:.1f}% · "
            f"국면전환 적중률 {fc['change_acc_pct']:.1f}% ({chg_hit:,}/{chg_tot:,}, 전환정밀도 {chg_prec:.1f}%)"
        )
        fc_html = (
            f"<span style='color:#94A3B8;margin:0 4px;'>|</span>"
            f"<span title='{tip}' style='cursor:help;'>"
            f"<strong style='color:#1F4E79;'>{h_days}일 예상:</strong> "
            f"<span style='background:rgba(255,0,0,0.15);border:1px solid {b_up};padding:0 4px;border-radius:3px;color:#111;font-weight:{w_up};'>상승 {p_up}%</span> "
            f"<span style='background:rgba(0,102,255,0.15);border:1px solid {b_dn};padding:0 4px;border-radius:3px;color:#111;font-weight:{w_dn};'>하락 {p_dn}%</span> "
            f"<span style='background:rgba(0,176,80,0.15);border:1px solid {b_sw};padding:0 4px;border-radius:3px;color:#111;font-weight:{w_sw};'>횡보 {p_sw}%</span> "
            f"<span style='background:#EFF6FF;border:1px solid #93C5FD;padding:0 5px;border-radius:3px;color:#1E3A8A;font-weight:700;margin-left:2px;'>누적 {fc['accuracy_pct']:.1f}%</span> "
            f"<span style='background:#F0FDF4;border:1px solid #86EFAC;padding:0 5px;border-radius:3px;color:#166534;font-weight:700;'>1년 {fc['recent_1y_acc_pct']:.1f}%</span> "
            f"<span style='background:#FEF3C7;border:1px solid #FCD34D;padding:0 5px;border-radius:3px;color:#92400E;font-weight:700;'>전환 {fc['change_acc_pct']:.1f}%</span>"
            f"</span>"
        )

    with st.container(key=f"us_regime_bar_{bar_id}", horizontal=True, gap=None):
        st.markdown(
            "<span style='font-size:0.70rem;font-weight:700;color:#1F4E79;white-space:nowrap;'>🎛️ 지표 모드:</span>",
            unsafe_allow_html=True,
        )
        st.radio(
            "지표 모드",
            list(qe.REGIME_MODES),
            horizontal=True,
            key=widget_key,
            on_change=_on_chart_regime_mode_change,
            args=(widget_key,),
            label_visibility="collapsed",
        )
        st.markdown(
            "<span style='font-size:0.65rem;color:#334155;white-space:nowrap;'>"
            "<span style='background:rgba(255,0,0,0.15);border:1px solid rgba(255,0,0,0.15);padding:0 4px;border-radius:3px;color:#111;font-weight:600;'>상승</span> "
            "<span style='background:rgba(0,102,255,0.15);border:1px solid rgba(0,102,255,0.15);padding:0 4px;border-radius:3px;color:#111;font-weight:600;'>하락</span> "
            "<span style='background:rgba(0,176,80,0.15);border:1px solid rgba(0,176,80,0.15);padding:0 4px;border-radius:3px;color:#111;font-weight:600;'>횡보</span> "
            "<span style='background:#F1F5F9;border:1px solid #CBD5E1;padding:0 4px;border-radius:3px;color:#334155;font-weight:600;'>공통(배경없음)</span>"
            f"{fc_html}"
            "</span>",
            unsafe_allow_html=True,
        )


def _finalize_standard_chart(
    fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
    y2_range=None, y2_band=None, stage_conds=None,
    bot_stage_conds=None, top_stage_conds=None,
    y2_ticks=True, height=640, t_margin=34, vol_asset_col=None,
    show_regime_bg=True, top_score_series=None, forecast_asset_col=None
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
    fig.update_annotations(font_size=10, yshift=8, yanchor="bottom")
    # Layer 0a (back-most layer="below", 0~28% behind Volume): Market Regime Background Bars synced to active 지표 모드
    # - 혼합: 날짜별 분류 국면 막대(상승:빨강, 하락:파랑, 횡보:초록, 공통:없음)
    # - 상승/하락/횡보: 선택 국면 색상(빨강/파랑/초록)으로 차트 전 구간 표시
    # - 공통: 국면 막대그래프 없음
    if show_regime_bg and isinstance(df_src, pd.DataFrame) and "V4_REGIME" in df_src.columns:
        _mode_bg = st.session_state.get("us_regime_mode_v4", "혼합")
        if _mode_bg == "혼합":
            _reg_bg_arr = df_src["V4_REGIME"].values
        elif _mode_bg in ("상승", "하락", "횡보"):
            _reg_bg_arr = np.full(len(hd_all), _mode_bg, dtype=object)
        else:
            _reg_bg_arr = None
        if _reg_bg_arr is not None:
            qe.add_regime_bg_bars_to_chart(fig, hd_all, _reg_bg_arr, row=1, base_frac=0.0, top_frac=0.28)
    # Layer 0b (layer="below"): Dual detection bars (Bottom 28~63% blue border, Top 63~98% red border, fill 0.30 & border 0.15 synced)
    if bot_stage_conds:
        qe.add_detection_bars_to_chart(
            fig, hd_all, bot_stage_conds, get_color_hover, row=1,
            base_frac=0.28, top_frac=0.63,
            border_color=qe.BOT_ACCENT_RGBA, signal_prefix="[저점] ", carrier_name="저점감지",
        )
    if top_stage_conds:
        qe.add_detection_bars_to_chart(
            fig, hd_all, top_stage_conds, get_color_hover, row=1,
            base_frac=0.63, top_frac=0.98,
            border_color=qe.TOP_ACCENT_RGBA, signal_prefix="[고점] ", carrier_name="고점감지",
        )
    if stage_conds and not bot_stage_conds and not top_stage_conds:
        qe.add_detection_bars_to_chart(
            fig, hd_all, stage_conds, get_color_hover, row=1,
            base_frac=0.28, top_frac=0.63,
            border_color=qe.BOT_ACCENT_RGBA,
        )
    # Layer 1 (0~28%, default barlayer behind scatterlayer, in front of layer="below" regime bars): Semi-transparent black Volume bars
    qe.add_volume_bars_to_chart(fig, df_src, hd_all, asset_col=(vol_asset_col or asset_col), start_idx=start_i, max_frac=0.28)
    # Layer 2 (outer black outline on 0~28% regime band): Top score sum start>=35, base=5, end<=80 (1 dip to 5 allowed), area>=150 (Bottom excluded)
    if show_regime_bg and top_score_series is not None:
        qe.add_top_score_area_borders_to_chart(
            fig, hd_all, top_score_series, row=1, base_frac=0.0, top_frac=0.28,
        )
    # Layer 3 (hover-only carrier): Daily causal 7-day regime forecast + realized outcome + confirmed hit rates
    if show_regime_bg and isinstance(df_src, pd.DataFrame) and not df_src.empty:
        _fc_obj = _get_regime_forecast(forecast_asset_col or asset_col)
        if isinstance(_fc_obj, dict) and _fc_obj.get("valid"):
            qe.add_regime_forecast_hover_to_chart(fig, hd_all, df_src.index, _fc_obj, row=1)
    qe.sanitize_plotly_chart_pan_layers(fig)


def _format_sub_thresholds(sub, mode):
    """Format a single sub-indicator's 7 active V4 thresholds (all positive-conviction >= th)."""
    ths = sub.get("thresholds", [0.0] * 7)
    return [f"≥ {float(t):.2f}" for t in ths]


_REGIME_BADGE_STYLE = {
    "공통": "background:#E5E7EB;color:#111827;padding:0 3px;border-radius:2px;font-weight:700;",
    "상승": "background:rgba(255,0,0,0.22);color:#991B1B;padding:0 3px;border-radius:2px;font-weight:700;",
    "하락": "background:rgba(0,102,255,0.22);color:#1E3A8A;padding:0 3px;border-radius:2px;font-weight:700;",
    "횡보": "background:rgba(0,176,80,0.22);color:#065F46;padding:0 3px;border-radius:2px;font-weight:700;",
}


def _build_sub_spec_row(sub, mode_s, id_prefix=None):
    """
    Build a spec table row for a sub-indicator.
    - In `혼합` mode: clearly separates all 4 genuinely distinct regime-specialized indicators (`공통/상승/하락/횡보`)
      with color-coded badges, exact OOS weights, formulas, and 1~7 thresholds!
    - In single-regime mode (`공통`/`상승`/`하락`/`횡보`): shows that regime's exact indicator cleanly.
    """
    import html as _html
    r_mode = sub.get("regime_mode", "공통")
    r_specs = sub.get("regime_specs", {})
    base_id = id_prefix if id_prefix is not None else f"#{sub['no']:02d}"

    if r_mode == "혼합" and all(k in r_specs for k in ("공통", "상승", "하락", "횡보")):
        order = ("공통", "상승", "하락", "횡보")
        id_lines = [f"<strong>{_html.escape(base_id)}</strong>"]
        nm_lines = []
        fm_lines = []
        ths_cols = [[] for _ in range(7)]
        for rk in order:
            sp = r_specs[rk]
            bst = _REGIME_BADGE_STYLE[rk]
            w_s = f"×{float(sp.get('weight', 1.0)):.1f}"
            id_lines.append(f"<span style='{bst}'>{rk} {w_s}</span>")
            nm_clean = str(sp.get("name", "")).replace(f"[{rk}] ", "")
            nm_lines.append(f"<span style='{bst}'>{rk}</span> {_html.escape(nm_clean)}")
            fm_lines.append(f"<span style='{bst}'>{rk}</span> {_html.escape(str(sp.get('formula', '')))}")
            ths_r = sp.get("thresholds", [0.0] * 7)
            for j in range(7):
                ths_cols[j].append(f"≥ {float(ths_r[j]):.2f}")
        return {
            "id": "<br>".join(id_lines),
            "name": "<br>".join(nm_lines),
            "formula": "<br>".join(fm_lines),
            "ths_7": ["<br>".join(c) for c in ths_cols],
            "is_html": True,
        }

    return {
        "id": f"{base_id} (×{sub.get('weight', 1.0):.1f})",
        "name": sub["name"],
        "formula": sub["formula"],
        "ths_7": _format_sub_thresholds(sub, mode_s),
    }


def _render_indicator_spec_expander(title, rows_spec, ma_filter_desc):
    """
    Requirement (Turn 8 #2): Render ONE single centered table of active indicator names, formulas,
    and 1~7 stage thresholds inside a collapsed st.expander at the very bottom of each tab.
    rows_spec: list of dicts {id, name, formula, ths_7 (list of 7 strings), is_summary (optional bool)}
    """
    import html as _html
    with st.expander(f"📋 {title}", expanded=False):
        st.markdown(
            f"<div style='font-size:0.75rem;margin-bottom:4px;text-align:center;'>"
            f"<strong>공통 사전 필터:</strong> {_html.escape(str(ma_filter_desc))} &nbsp;|&nbsp; "
            f"<em>(모든 수치는 현재 차트에 실시간 적용 중인 2020~현재 실데이터 로그스케일 임계값)</em>"
            f"</div>",
            unsafe_allow_html=True,
        )
        stage_hdrs = [
            ("1단계(빨강)", qe.STAGE_FILL_RGBA[1], "#111111"),
            ("2단계(주황)", qe.STAGE_FILL_RGBA[2], "#111111"),
            ("3단계(노랑)", qe.STAGE_FILL_RGBA[3], "#111111"),
            ("4단계(초록)", qe.STAGE_FILL_RGBA[4], "#111111"),
            ("5단계(하늘)", qe.STAGE_FILL_RGBA[5], "#111111"),
            ("6단계(남색)", qe.STAGE_FILL_RGBA[6], "#111111"),
            ("7단계(보라)", qe.STAGE_FILL_RGBA[7], "#111111"),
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


def _render_dual_indicator_spec_expander(title, bot_rows, top_rows, bot_ma_desc, top_ma_desc):
    """
    Unified Bottom + Top Indicator Spec Table inside ONE collapsed st.expander:
    - Single combined HTML block so filter header NEVER overlaps table header
    - Left-most merged column (`저점` rowspan=len(bot_rows), `고점` rowspan=len(top_rows))
    - Guaranteed 3px solid black separator row (`tr.dual-sep-row`) between 저점 & 고점
    """
    import html as _html
    with st.expander(f"📋 {title}", expanded=False):
        stage_hdrs = [
            ("1단계(빨강)", qe.STAGE_FILL_RGBA[1], "#111111"),
            ("2단계(주황)", qe.STAGE_FILL_RGBA[2], "#111111"),
            ("3단계(노랑)", qe.STAGE_FILL_RGBA[3], "#111111"),
            ("4단계(초록)", qe.STAGE_FILL_RGBA[4], "#111111"),
            ("5단계(하늘)", qe.STAGE_FILL_RGBA[5], "#111111"),
            ("6단계(남색)", qe.STAGE_FILL_RGBA[6], "#111111"),
            ("7단계(보라)", qe.STAGE_FILL_RGBA[7], "#111111"),
        ]
        th_base = "border:1px solid #555;padding:4px 5px;text-align:center;vertical-align:middle;white-space:nowrap;font-size:0.70rem;"
        td_pad = "padding:4px 5px;text-align:center;vertical-align:middle;font-size:0.70rem;"

        hdr_cells = (
            f"<th style='{th_base}background:#1F4E79;color:white;'>방향</th>"
            f"<th style='{th_base}background:#1F4E79;color:white;'>구분</th>"
            f"<th style='{th_base}background:#1F4E79;color:white;'>지표명</th>"
            f"<th style='{th_base}background:#1F4E79;color:white;'>적용 조건식</th>"
            + "".join(
                f"<th style='{th_base}background:{bg};color:{fg};'>{lbl}</th>"
                for lbl, bg, fg in stage_hdrs
            )
        )

        def _cell_val(r, v):
            return str(v) if r.get("is_html") else _html.escape(str(v))

        body_rows = []
        n_b = len(bot_rows)
        for idx, r in enumerate(bot_rows):
            row_bg = "background:#EEF5FB;font-weight:bold;" if r.get("is_summary") else ""
            grp_td = (
                f"<td rowspan='{n_b}' style='background:{qe.BOT_ACCENT_RGBA};color:#111111;font-weight:bold;{td_pad}white-space:nowrap;'>저점</td>"
                if idx == 0 else ""
            )
            c_st = f"{td_pad}{row_bg}"
            th_cells = "".join(
                f"<td style='{c_st}white-space:nowrap;'>{_cell_val(r, v)}</td>"
                for v in r.get("ths_7", ["-"] * 7)
            )
            body_rows.append(
                f"<tr class='bot-row'>{grp_td}"
                f"<td style='{c_st}white-space:nowrap;'>{_cell_val(r, r.get('id', ''))}</td>"
                f"<td style='{c_st}'>{_cell_val(r, r.get('name', ''))}</td>"
                f"<td style='{c_st}'>{_cell_val(r, r.get('formula', ''))}</td>"
                f"{th_cells}</tr>"
            )

        body_rows.append("<tr class='dual-sep-row'><td colspan='11'></td></tr>")

        n_t = len(top_rows)
        for idx, r in enumerate(top_rows):
            row_bg = "background:#FDF2F2;font-weight:bold;" if r.get("is_summary") else ""
            grp_td = (
                f"<td rowspan='{n_t}' style='background:{qe.TOP_ACCENT_RGBA};color:#111111;font-weight:bold;{td_pad}white-space:nowrap;'>고점</td>"
                if idx == 0 else ""
            )
            c_st = f"{td_pad}{row_bg}"
            th_cells = "".join(
                f"<td style='{c_st}white-space:nowrap;'>{_cell_val(r, v)}</td>"
                for v in r.get("ths_7", ["-"] * 7)
            )
            body_rows.append(
                f"<tr class='top-row'>{grp_td}"
                f"<td style='{c_st}white-space:nowrap;'>{_cell_val(r, r.get('id', ''))}</td>"
                f"<td style='{c_st}'>{_cell_val(r, r.get('name', ''))}</td>"
                f"<td style='{c_st}'>{_cell_val(r, r.get('formula', ''))}</td>"
                f"{th_cells}</tr>"
            )

        _cur_m = globals().get("active_regime_mode", "혼합")
        _mode_desc = "혼합 [A+B안 · IS 2020~2026] (부합 1.00× · 비부합 0.70× 역가중치 + 국면 연속 동역학 + VXN/VIX 편중 완화 · ≤4영업일 반짝임 무시 / 검증 전환일 ×1.15 가중치)" if _cur_m == "혼합" else f"{_cur_m} 전용지표 고정 적용 (IS 2020~2026 가중치)"
        tbl_html = (
            f"<div style='padding:4px 2px 2px 2px;'>"
            f"<div style='font-size:0.72rem;line-height:1.45;padding:4px 6px 6px 6px;margin:0 0 8px 0;text-align:center;display:block;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:4px;'>"
            f"<strong>국면 모드:</strong> {_html.escape(_mode_desc)} &nbsp;|&nbsp; "
            f"<strong>사전 필터:</strong> [저점] {_html.escape(str(bot_ma_desc))} &nbsp;/&nbsp; "
            f"[고점] {_html.escape(str(top_ma_desc))} &nbsp;|&nbsp; "
            f"<em>(B안 피크집중 · 2020~현재 실데이터 로그스케일 임계값)</em>"
            f"</div>"
            f"<div style='overflow-x:auto;margin-top:4px;'>"
            f"<table class='dual-tbl' style='width:100%;text-align:center;vertical-align:middle;'>"
            f"<thead><tr>{hdr_cells}</tr></thead>"
            f"<tbody>{''.join(body_rows)}</tbody>"
            f"</table></div></div>"
        )
        st.markdown(tbl_html, unsafe_allow_html=True)


def _get_ma_filter_desc(asset_col, mode):
    lbl = "XLP+XLE+XLV 50:25:25" if asset_col == "PORT_DEF_50_25_25" else asset_col
    if mode == "bottom":
        return f"{lbl} 소프트 하방게이트 (종가 ≤ 10일고점-0.8% OR 종가 < 10·20일 EMA) · 국면별 OOS 성능가중(0.5×~2.0×)"
    return f"{lbl} 소프트 상방게이트 (종가 ≥ 10일저점+0.8% OR 종가 > 10·20일 EMA) · 국면별 OOS 성능가중(0.5×~2.0×)"


def _gt_basis_label(asset_col):
    disp = "XLP+XLE+XLV 50:25:25" if asset_col == "PORT_DEF_50_25_25" else asset_col
    if getattr(qe, "ACTIVE_GT_MODE", "legacy_10d") == "legacy_10d":
        return f"2020.01 ~ 현재 {disp} 10일전 기준 (41일 로컬극값 ±3% · 252일 DD≥5%/RU≥10%)"
    if asset_col in ("QQQ", "SOXX"):
        return f"2020.01 ~ 현재 {asset_col} 사용자 고점·저점 기준 (±2일 허용 · 구간포착률)"
    return f"2020.01 ~ 현재 {disp} 로그 스윙반전 기준"


def _build_cat_summary_row(label_id, label_name, formula_txt, ths, is_int=True, unit="점"):
    if is_int:
        ths_fmt = [f"≥ {int(round(float(t)))}{unit}" for t in ths]
    else:
        ths_fmt = [f"≥ {float(t):.2f}{unit}" for t in ths]
    return {"id": label_id, "name": label_name, "formula": formula_txt, "ths_7": ths_fmt, "is_summary": True}


def _render_dual_7cat_score_tab(df_src, asset_col, bot_suite, top_suite, chart_key):
    """7대지표 점수기반 저점·고점 단일 통합 차트 (저점 28~63% 파란테두리 · 고점 63~98% 빨간테두리 · 점수선·거래량 0~28%)."""
    sc7_b, sc7_t = bot_suite[2], top_suite[2]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_dual_signal_table(
        df_src,
        sc7_b["score_arr"], sc7_b["stage_arr"],
        sc7_t["score_arr"], sc7_t["stage_arr"],
        f"📊 {asset_col} 7대 지표 점수합산 저점·고점 통합 신호 (49점 만점 · 최근 100개)",
        row_label="점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} 7대 지표 점수합산 저점(28~63%)·고점(63~98%) 통합 (49점 만점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_src, active_regime_mode),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}} | %{{customdata}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=sc7_b["score_series"], name="7대 저점점수합",
            line=dict(color=qe.SCORE_BOT_RGBA, width=1.05),
            showlegend=False, hovertemplate="7대 저점점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=sc7_t["score_series"], name="7대 고점점수합",
            line=dict(color=qe.SCORE_TOP_RGBA, width=1.05),
            showlegend=False, hovertemplate="7대 고점점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo2, hi2 = _slice_bounds([sc7_b["score_series"], sc7_t["score_series"]], 0, floor_val=0.0, pad_pct=0.0)
    y2_band = qe.compute_pinned_band_axis(lo2, max(1.0, hi2), frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=True)
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band,
        bot_stage_conds=sc7_b["stage_conds"],
        top_stage_conds=sc7_t["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
        top_score_series=sc7_t["score_series"],
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)
    _render_chart_regime_mode_bar(chart_key, asset_col)

    _render_dual_stats_table(
        sc7_b["stats_list"], sc7_t["stats_list"],
        f"7대 지표 점수합산 저점·고점 검증결과 [{active_regime_mode}] ({_gt_basis_label(asset_col)})",
    )

    def _build_7_rows(suite, lbl_dir):
        sc7 = suite[2]
        _m_tag = f"[{active_regime_mode}] "
        cat_meta = [
            ("1_panic", "1", "공탐변동 (2개 세부지표)", f"{_m_tag}국면 전용 공탐변동·VXN·VIX기간구조 2개 연속점수합산 (0~14점)", False, "점"),
            ("2_slope", "2", "로그 슬로프합 (7개 세부지표)", f"{_m_tag}국면 전용 ATR로그이격·급락/볼린저/과열 7개 점수합산 (0~49점)", True, "점"),
            ("3_angle", "3", "로그 기울기합 (7개 세부지표)", f"{_m_tag}국면 전용 로그 OLS 추세기울기·곡률 7개 점수합산 (0~49점)", True, "점"),
            ("4_multi", "4", "정예 다중지표 (14개 세부지표)", f"{_m_tag}국면 전용 오실레이터·거래량·시장폭·신용·금리 14개 합산 (0~98점)", True, "점"),
            ("5_unified", "5", "정예 통합지표 (4개 세부지표)", f"{_m_tag}국면 전용 AND·OR 구조반전 통합지표 4개 합산 (0~28점)", True, "점"),
            ("6_gamma_single", "6", "감마·다크풀 단독 (1개)", f"{_m_tag}국면 전용 감마(GEX)·다크풀(DIX)·VIX기간구조 연속점수 (0~7점)", False, "점"),
            ("7_gamma_hybrid", "7", "감마·다크풀 혼합 (1개)", f"{_m_tag}국면 전용 감마(GEX)·다크풀(DIX)·기술복합 연속점수 (0~7점)", False, "점"),
        ]
        rows = [_build_cat_summary_row("합산", f"{asset_col} {lbl_dir} 7대 지표 총합 [{active_regime_mode}] (49점 만점)", "7개 카테고리 단계점수(각 0~7점) 합산 · B안 피크집중", sc7["thresholds"], is_int=True)]
        for ck, cid, cnm, cfm, cis_int, cunit in cat_meta:
            c_obj = suite[3][ck]
            ths_c = [f"≥ {int(round(float(t)))}{cunit}" for t in c_obj["thresholds"]] if cis_int else [f"≥ {float(t):.2f}{cunit}" for t in c_obj["thresholds"]]
            rows.append({"id": cid, "name": cnm, "formula": cfm, "ths_7": ths_c})
        return rows

    _render_dual_indicator_spec_expander(
        f"{asset_col} 저점·고점 7대 지표 구성 및 단계별 임계값 전체 보기",
        _build_7_rows(bot_suite, "저점"),
        _build_7_rows(top_suite, "고점"),
        _get_ma_filter_desc(asset_col, "bottom"),
        _get_ma_filter_desc(asset_col, "top"),
    )


def _render_crash_events_section(df_src, asset_col):
    static_events = [dict(ev) for ev in load_historical_events_cache()]
    if asset_col == "SOXX":
        _raw_s = _get_raw_asset_df("SOXX")
        _full_s = _raw_s['SOXX'].dropna() if (isinstance(_raw_s, pd.DataFrame) and 'SOXX' in _raw_s.columns) else df_src['SOXX'].dropna()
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
        f"<tr><td style='border:1px solid #555;text-align:center;vertical-align:middle;white-space:nowrap;'>{ev['period']}</td>"
        f"<td style='border:1px solid #555;text-align:center;vertical-align:middle;white-space:nowrap;'>{calculate_duration(ev['period'])}</td>"
        f"<td style='border:1px solid #555;text-align:center;vertical-align:middle;white-space:nowrap;'>{ev['title']}</td>"
        f"<td style='border:1px solid #555;text-align:center;vertical-align:middle;white-space:nowrap;color:#FF6B9D;font-weight:bold;'>{ev['fall_rate']}</td></tr>"
        for ev in combined_events
    )
    st.markdown(
        f"<div class='section-tbl-wrap'>"
        f"<div class='section-tbl-title'>📌 역사적 대폭락/하락장 주요 사건 및 하락률</div>"
        f"<div class='section-tbl-scroll'>"
        f"<table class='info-tbl' style='width:100%;border-collapse:collapse;text-align:center;vertical-align:middle;'>"
        f"<thead style='background:#1F4E79;color:white;'><tr>"
        f"<th style='border:1px solid #555;text-align:center;vertical-align:middle;'>날짜</th>"
        f"<th style='border:1px solid #555;text-align:center;vertical-align:middle;'>하락기간</th>"
        f"<th style='border:1px solid #555;text-align:center;vertical-align:middle;'>사건 내용</th>"
        f"<th style='border:1px solid #555;text-align:center;vertical-align:middle;'>하락률</th>"
        f"</tr></thead><tbody>{rows_html}</tbody></table></div></div>",
        unsafe_allow_html=True,
    )


def _render_dual_panic_tab(df_src, asset_col, bot_suite, top_suite, chart_key, show_crash_events=True):
    """공탐변동 저점·고점 통합 탭: 특수 5행 신호표(저점·고점 날짜 + 공유 VIX·FGI·FV5) + 단일 통합 차트."""
    cat_b, cat_t = bot_suite[3]["1_panic"], top_suite[3]["1_panic"]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_dual_panic_signal_table(
        df_src, cat_b["score_arr"], cat_t["score_arr"],
        f"📊 {asset_col} 공탐변동(FV5 · FV5_VXN) 저점·고점 통합 감지 신호 (최근 100개)",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} 공탐변동 저점(28~63%)·고점(63~98%) 통합 [VIX · FGI · FV5 · FV5 10~70EMA]",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_src, active_regime_mode),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}} | %{{customdata}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(go.Scatter(x=hd_all, y=df_src['VIX'], name='VIX', line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='VIX: %{y:.2f}<extra></extra>'), row=1, col=1, secondary_y=True)
    fig.add_trace(go.Scatter(x=hd_all, y=df_src['FearGreedIndex'], name='FGI', line=dict(color='rgba(255, 255, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='FGI: %{y:.1f}<extra></extra>'), row=1, col=1, secondary_y=True)
    # VIX·FGI(y2) 및 FV5·FV5 10~70일 지수이평선(yaxis3): 미국단추 전 보조지표 거래량과 동일한 하단 0~28% 고정
    add_fv5_ema_lines_to_chart(fig, df_src, hd_all, yaxis_name='y3')
    fig.add_trace(go.Scatter(x=hd_all, y=df_src['(FGI-VIX)/5'], name='(FGI-VIX)/5', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='(FGI-VIX)/5: %{y:.2f}<extra></extra>', xaxis='x', yaxis='y3'))

    lo2, hi2 = _slice_bounds([df_src['VIX'], df_src['FearGreedIndex']], 0, pad_pct=0.0)
    y2_band = qe.compute_pinned_band_axis(lo2, hi2, frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=True)
    fv5_series_list = [df_src['(FGI-VIX)/5']] + [df_src[f'FV5_EMA{w}'] for w in [10, 20, 30, 40, 50, 60, 70] if f'FV5_EMA{w}' in df_src.columns]
    lo_fv, hi_fv = _slice_bounds(fv5_series_list, 0, pad_pct=0.0)
    y3_fv5_band = qe.compute_pinned_band_axis(lo_fv, hi_fv, frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=False)
    _y3_fv5_cfg = dict(
        overlaying='y',
        anchor='x',
        side='right',
        showticklabels=False,
        showline=False,
        mirror=False,
        showgrid=False,
        zeroline=False,
        **y3_fv5_band,
    )
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band,
        bot_stage_conds=cat_b["stage_conds"],
        top_stage_conds=cat_t["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
    )
    fig.update_layout(yaxis3=_y3_fv5_cfg)
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)
    _render_chart_regime_mode_bar(chart_key, asset_col)

    if show_crash_events:
        _render_crash_events_section(df_src, asset_col)
    _render_dual_stats_table(
        cat_b["stats_list"], cat_t["stats_list"],
        f"공탐변동(FV5 · VXN · VIX기간구조) 저점·고점 검증결과 [{active_regime_mode}] ({_gt_basis_label(asset_col)})",
    )

    def _panic_rows(suite, mode_s, dir_lbl):
        cat_c = suite[3]["1_panic"]
        subs = [s for s in suite[0] if s["cat_key"] == "1_panic"]
        return [
            _build_cat_summary_row("합산", f"{asset_col} {dir_lbl} 공탐변동 종합 [{active_regime_mode}] (만점 14점)", "세부지표 2개 연속 단계점수(각 0~7점) 가중합산 · B안 피크집중", cat_c["thresholds"], is_int=False, unit="점")
        ] + [
            _build_sub_spec_row(s, mode_s)
            for s in subs
        ]

    _render_dual_indicator_spec_expander(
        f"{asset_col} 저점·고점 공탐변동 사용 지표 및 단계별 임계값 전체 보기",
        _panic_rows(bot_suite, "bottom", "저점"),
        _panic_rows(top_suite, "top", "고점"),
        _get_ma_filter_desc(asset_col, "bottom"),
        _get_ma_filter_desc(asset_col, "top"),
    )


def _render_dual_slope_or_angle_tab(df_src, asset_col, bot_suite, top_suite, cat_key, chart_key):
    """로그스케일 슬로프합 / 기울기합 저점·고점 통합 탭 (10~70일 1선 통합 그래프 0~28% + 저점 28~63% 파란 / 고점 63~98% 빨간)."""
    is_slope = (cat_key == "2_slope")
    cat_title = "로그 슬로프합 (10~70일 통합 %)" if is_slope else "로그 기울기합 (10~70일 통합 %)"
    col_prefix = "LogRet_" if is_slope else "LogSlope_"
    line_lbl = "통합 슬로프(30일환산)" if is_slope else "통합 기울기(30일환산)"
    cat_b, cat_t = bot_suite[3][cat_key], top_suite[3][cat_key]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_dual_signal_table(
        df_src,
        cat_b["raw_series"].values, cat_b["score_arr"],
        cat_t["raw_series"].values, cat_t["score_arr"],
        f"📊 {asset_col} {cat_title} 저점·고점 통합 신호 (최근 100개)",
        row_label="합산점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {cat_title} 저점(28~63%)·고점(63~98%) 통합",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_src, active_regime_mode),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}} | %{{customdata}}<extra></extra>",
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
    lo2, hi2 = _slice_bounds([unified_curve], 0, pad_pct=0.0)
    y2_band = qe.compute_pinned_band_axis(lo2, hi2, frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=False, suffix="%")
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band,
        bot_stage_conds=cat_b["stage_conds"],
        top_stage_conds=cat_t["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)
    _render_chart_regime_mode_bar(chart_key, asset_col)

    _render_dual_stats_table(
        cat_b["stats_list"], cat_t["stats_list"],
        f"{cat_title} 저점·고점 검증결과 [{active_regime_mode}] ({_gt_basis_label(asset_col)})",
    )

    def _sa_rows(suite, mode_s, dir_lbl):
        cat_c = suite[3][cat_key]
        subs = [s for s in suite[0] if s["cat_key"] == cat_key]
        return [
            _build_cat_summary_row("합산", f"{asset_col} {dir_lbl} {cat_title} 종합 [{active_regime_mode}] (만점 49점)", "7개 세부지표 단계점수(각 0~7점) 가중합산 · B안 피크집중", cat_c["thresholds"], is_int=True)
        ] + [
            _build_sub_spec_row(s, mode_s)
            for s in subs
        ]

    _render_dual_indicator_spec_expander(
        f"{asset_col} 저점·고점 {cat_title} 사용 지표 및 단계별 임계값 전체 보기",
        _sa_rows(bot_suite, "bottom", "저점"),
        _sa_rows(top_suite, "top", "고점"),
        _get_ma_filter_desc(asset_col, "bottom"),
        _get_ma_filter_desc(asset_col, "top"),
    )


def _render_dual_multi_tab(df_src, asset_col, bot_suite, top_suite, chart_key):
    """정예 14대 다중지표 저점·고점 통합 탭."""
    cat_b, cat_t = bot_suite[3]["4_multi"], top_suite[3]["4_multi"]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_dual_signal_table(
        df_src,
        cat_b["raw_series"].values, cat_b["score_arr"],
        cat_t["raw_series"].values, cat_t["score_arr"],
        f"📊 {asset_col} 정예 14대 다중지표 저점·고점 통합 신호 (만점 98점 · 최근 100개)",
        row_label="합산점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} 정예 14대 다중지표 저점(28~63%)·고점(63~98%) 통합 (만점 98점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_src, active_regime_mode),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}} | %{{customdata}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=cat_b["raw_series"], name="다중14 저점점수합",
            line=dict(color=qe.SCORE_BOT_RGBA, width=1.05),
            showlegend=False, hovertemplate="다중14 저점점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=cat_t["raw_series"], name="다중14 고점점수합",
            line=dict(color=qe.SCORE_TOP_RGBA, width=1.05),
            showlegend=False, hovertemplate="다중14 고점점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo2, hi2 = _slice_bounds([cat_b["raw_series"], cat_t["raw_series"]], 0, floor_val=0.0, pad_pct=0.0)
    y2_band = qe.compute_pinned_band_axis(lo2, max(1.0, hi2), frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=True)
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band,
        bot_stage_conds=cat_b["stage_conds"],
        top_stage_conds=cat_t["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
        top_score_series=cat_t["raw_series"],
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)
    _render_chart_regime_mode_bar(chart_key, asset_col)

    _render_dual_stats_table(
        cat_b["stats_list"], cat_t["stats_list"],
        f"정예 14대 다중지표 저점·고점 검증결과 [{active_regime_mode}] ({_gt_basis_label(asset_col)})",
    )

    def _m_rows(suite, mode_s, dir_lbl):
        cat_c = suite[3]["4_multi"]
        subs = [s for s in suite[0] if s["cat_key"] == "4_multi"]
        return [
            _build_cat_summary_row("합산", f"{asset_col} {dir_lbl} 정예 14대 다중지표 종합 [{active_regime_mode}] (만점 98점)", "정예 다중지표 14개 단계점수(각 0~7점) 가중합산 · B안 피크집중", cat_c["thresholds"], is_int=True)
        ] + [
            _build_sub_spec_row(s, mode_s)
            for s in subs
        ]

    _render_dual_indicator_spec_expander(
        f"{asset_col} 저점·고점 정예 14대 다중지표 사용 조건 및 단계별 임계값 전체 보기",
        _m_rows(bot_suite, "bottom", "저점"),
        _m_rows(top_suite, "top", "고점"),
        _get_ma_filter_desc(asset_col, "bottom"),
        _get_ma_filter_desc(asset_col, "top"),
    )


def _render_dual_combo_tab(df_src, asset_col, bot_suite, top_suite, chart_key):
    """정예 4대 통합지표 저점·고점 통합 탭."""
    cat_b, cat_t = bot_suite[3]["5_unified"], top_suite[3]["5_unified"]
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_src, asset_col)

    _render_dual_signal_table(
        df_src,
        cat_b["raw_series"].values, cat_b["score_arr"],
        cat_t["raw_series"].values, cat_t["score_arr"],
        f"📊 {asset_col} 정예 4대 통합지표 저점·고점 통합 신호 (만점 28점 · 최근 100개)",
        row_label="통합점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    fig = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} 정예 4대 구조반전 통합지표 저점(28~63%)·고점(63~98%) 통합 (만점 28점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig, df_src, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=df_src[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_src, active_regime_mode),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}} | %{{customdata}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=cat_b["raw_series"], name="4대 저점통합점수",
            line=dict(color=qe.SCORE_BOT_RGBA, width=1.05),
            showlegend=False, hovertemplate="4대 저점통합점수: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=hd_all, y=cat_t["raw_series"], name="4대 고점통합점수",
            line=dict(color=qe.SCORE_TOP_RGBA, width=1.05),
            showlegend=False, hovertemplate="4대 고점통합점수: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo2, hi2 = _slice_bounds([cat_b["raw_series"], cat_t["raw_series"]], 0, floor_val=0.0, pad_pct=0.0)
    y2_band = qe.compute_pinned_band_axis(lo2, max(1.0, hi2), frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=True)
    _finalize_standard_chart(
        fig, df_src, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_band,
        bot_stage_conds=cat_b["stage_conds"],
        top_stage_conds=cat_t["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
        top_score_series=cat_t["raw_series"],
    )
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key=chart_key)
    _render_chart_regime_mode_bar(chart_key, asset_col)

    _render_dual_stats_table(
        cat_b["stats_list"], cat_t["stats_list"],
        f"정예 4대 통합지표 저점·고점 검증결과 [{active_regime_mode}] ({_gt_basis_label(asset_col)})",
    )

    def _u_rows(suite, mode_s, dir_lbl):
        cat_c = suite[3]["5_unified"]
        subs = [s for s in suite[0] if s["cat_key"] == "5_unified"]
        return [
            _build_cat_summary_row("합산", f"{asset_col} {dir_lbl} 정예 4대 통합지표 종합 [{active_regime_mode}] (만점 28점)", "정예 통합지표 4개 단계점수(각 0~7점) 가중합산 · B안 피크집중", cat_c["thresholds"], is_int=True)
        ] + [
            _build_sub_spec_row(s, mode_s)
            for s in subs
        ]

    _render_dual_indicator_spec_expander(
        f"{asset_col} 저점·고점 정예 4대 통합지표 사용 조건 및 단계별 임계값 전체 보기",
        _u_rows(bot_suite, "bottom", "저점"),
        _u_rows(top_suite, "top", "고점"),
        _get_ma_filter_desc(asset_col, "bottom"),
        _get_ma_filter_desc(asset_col, "top"),
    )


def render_gamma_us():
    """감마·다크풀 저점·고점 통합 탭: 2개 통합 차트(단독 [저점+고점], 혼합 [저점+고점])."""
    df, SUITE_QQQ_BOT, SUITE_QQQ_TOP = _get_asset_suite("QQQ")
    if df.empty or SUITE_QQQ_BOT is None or SUITE_QQQ_TOP is None:
        return
    asset_col = "QQQ"
    hd_gex, start_i, x_range, y_range, _ = _get_period_slice_and_y(df, asset_col)

    cat_sb = SUITE_QQQ_BOT[3]["6_gamma_single"]
    cat_st = SUITE_QQQ_TOP[3]["6_gamma_single"]
    cat_hb = SUITE_QQQ_BOT[3]["7_gamma_hybrid"]
    cat_ht = SUITE_QQQ_TOP[3]["7_gamma_hybrid"]

    # ── 1. 감마·다크풀 단독 [저점 + 고점 단일 통합 차트] ──
    _render_dual_signal_table(
        df,
        cat_sb["score_arr"], cat_sb["score_arr"],
        cat_st["score_arr"], cat_st["score_arr"],
        "📊 감마(GEX)·다크풀(DIX)·VIX기간구조 단독 저점·고점 통합 신호 (최근 100개)",
        row_label="단계", fmt_fn=lambda v: f"{int(round(v))}단계",
    )
    fig_single = make_subplots(
        rows=1, cols=1,
        subplot_titles=("실제 감마(GEX) · 다크풀(DIX) · VIX기간구조 단독 저점(28~63%)·고점(63~98%) 통합",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig_single, df, asset_col, hd_gex, row=1, col=1, secondary_y=False)
    fig_single.add_trace(
        go.Scatter(
            x=hd_gex, y=df[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df, active_regime_mode),
            showlegend=False, hovertemplate="QQQ: %{y:,.2f} | %{customdata}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    vix_term_10 = ((df["VIX_Term_Ratio"] - 0.90) * 10.0).round(3)
    fig_single.add_trace(go.Scatter(x=hd_gex, y=df["GEX_Z60"].round(3), name="GEX Z60", line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="GEX Z60: %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_single.add_trace(go.Scatter(x=hd_gex, y=df["DIX_Z60"].round(3), name="DIX Z60", line=dict(color="rgba(255, 255, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="DIX Z60: %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_single.add_trace(go.Scatter(x=hd_gex, y=vix_term_10, name="VIX기간구조", line=dict(color="rgba(0, 128, 0, 0.7)", width=0.7), showlegend=False, hovertemplate="VIX기간구조(×10): %{y:.2f}<extra></extra>"), row=1, col=1, secondary_y=True)
    fig_single.add_hline(y=0.0, line_dash="dash", line_color="gray", line_width=0.7, secondary_y=True)
    lo_s, hi_s = _slice_bounds([df["GEX_Z60"], df["DIX_Z60"], vix_term_10], 0, pad_pct=0.0)
    y2_s = qe.compute_pinned_band_axis(lo_s, hi_s, frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=False)
    _finalize_standard_chart(
        fig_single, df, hd_gex, asset_col, start_i, x_range, y_range,
        y2_band=y2_s,
        bot_stage_conds=cat_sb["stage_conds"],
        top_stage_conds=cat_st["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
    )
    st.plotly_chart(fig_single, use_container_width=True, config=COMMON_CONFIG, key="single_dual_chart_v600")
    _render_chart_regime_mode_bar("single_dual_chart_v600", "QQQ")
    _render_dual_stats_table(cat_sb["stats_list"], cat_st["stats_list"], f"실제 감마·다크풀 단독 저점·고점 지표 성능 검증 [{active_regime_mode}] ({_gt_basis_label('QQQ')})")

    rows_gs_bot = [
        _build_cat_summary_row("종합", f"감마·다크풀 단독 저점 [{active_regime_mode}] (만점 7점)", "국면 전용 #35 감마·다크풀 연속단계점수 · B안 피크집중", cat_sb["thresholds"], is_int=False, unit="점"),
        _build_sub_spec_row(SUITE_QQQ_BOT[0][34], "bottom", id_prefix="#35"),
    ]
    rows_gs_top = [
        _build_cat_summary_row("종합", f"감마·다크풀 단독 고점 [{active_regime_mode}] (만점 7점)", "국면 전용 #35 감마·다크풀 연속단계점수 · B안 피크집중", cat_st["thresholds"], is_int=False, unit="점"),
        _build_sub_spec_row(SUITE_QQQ_TOP[0][34], "top", id_prefix="#35"),
    ]
    _render_dual_indicator_spec_expander(
        "감마·다크풀 단독(GEX·DIX·VIX기간구조) 저점·고점 사용 지표 및 단계별 임계값 전체 보기",
        rows_gs_bot,
        rows_gs_top,
        _get_ma_filter_desc("QQQ", "bottom"),
        _get_ma_filter_desc("QQQ", "top"),
    )

    with st.expander("💡 실제 감마 익스포저(GEX) 및 다크풀 지수(DIX) 안내 (가짜 PCR 제거)", expanded=False):
        st.markdown("""
        - 기존 대시보드의 **가짜 합성 풋콜레이쇼(VIX·FGI 선형공식)**를 완전히 제거하고, **100% 실제 시장 데이터**로 교체했습니다.
        - **감마 익스포저 (SqueezeMetrics GEX)**: 옵션 딜러 헤지 압력. 음(-)의 감마 급락 시 변동성 폭발과 저점 투매를 포착하고, 양(+)의 감마 핀 구간은 고점 안일 구간을 포착합니다.
        - **다크풀 지수 (SqueezeMetrics DIX)**: 기관 장외(Dark Pool) 매수 비중. 저점에서는 기관 매집(`DIX` 급등)이, 고점에서는 기관 매수 고갈(`DIX` 하락)이 선행 나타납니다.
        - **VIX 기간구조 (`VIX/VIX3M`, `VIX9D/VIX3M`)**: CBOE 실제 옵션 내재변동성 기간구조 역전(저점 패닉) 및 극단 콘탱고(고점 안일)를 결합합니다.
        """)

    # ── 2. 감마·다크풀 혼합 [저점 + 고점 단일 통합 차트] ──
    _render_dual_signal_table(
        df,
        cat_hb["score_arr"], cat_hb["score_arr"],
        cat_ht["score_arr"], cat_ht["score_arr"],
        "📊 감마·다크풀 혼합 저점·고점 통합 신호 (최근 100개)",
        row_label="단계", fmt_fn=lambda v: f"{int(round(v))}단계",
    )
    fig_hyb = make_subplots(
        rows=1, cols=1,
        subplot_titles=("실제 감마·다크풀 혼합 저점(28~63%)·고점(63~98%) 통합 지표 (7단계)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig_hyb, df, asset_col, hd_gex, row=1, col=1, secondary_y=False)
    fig_hyb.add_trace(
        go.Scatter(
            x=hd_gex, y=df[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df, active_regime_mode),
            showlegend=False, hovertemplate="QQQ: %{y:,.2f} | %{customdata}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig_hyb.add_trace(
        go.Scatter(
            x=hd_gex, y=cat_hb["raw_series"].round(3), name="혼합저점지수",
            line=dict(color=qe.SCORE_BOT_RGBA, width=1.05),
            showlegend=False, hovertemplate="혼합저점지수: %{y:.2f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig_hyb.add_trace(
        go.Scatter(
            x=hd_gex, y=cat_ht["raw_series"].round(3), name="혼합고점지수",
            line=dict(color=qe.SCORE_TOP_RGBA, width=1.05),
            showlegend=False, hovertemplate="혼합고점지수: %{y:.2f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig_hyb.add_hline(y=0.0, line_dash="dash", line_color="gray", line_width=0.7, secondary_y=True)
    lo_h, hi_h = _slice_bounds([cat_hb["raw_series"], cat_ht["raw_series"]], 0, floor_val=0.0, pad_pct=0.0)
    y2_h = qe.compute_pinned_band_axis(lo_h, max(1.0, hi_h), frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=False)
    _finalize_standard_chart(
        fig_hyb, df, hd_gex, asset_col, start_i, x_range, y_range,
        y2_band=y2_h,
        bot_stage_conds=cat_hb["stage_conds"],
        top_stage_conds=cat_ht["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
        top_score_series=cat_ht["raw_series"],
    )
    st.plotly_chart(fig_hyb, use_container_width=True, config=COMMON_CONFIG, key="hybrid_dual_chart_v600")
    _render_chart_regime_mode_bar("hybrid_dual_chart_v600", "QQQ")
    _render_dual_stats_table(cat_hb["stats_list"], cat_ht["stats_list"], f"감마·다크풀 혼합 저점·고점 지표 성능 검증 [{active_regime_mode}] ({_gt_basis_label('QQQ')})")

    rows_gh_bot = [
        _build_cat_summary_row("종합", f"감마·다크풀 혼합 저점 [{active_regime_mode}] (만점 7점)", "국면 전용 #36 감마·다크풀·기술복합 연속단계점수 · B안 피크집중", cat_hb["thresholds"], is_int=False, unit="점"),
        _build_sub_spec_row(SUITE_QQQ_BOT[0][35], "bottom", id_prefix="#36"),
    ]
    rows_gh_top = [
        _build_cat_summary_row("종합", f"감마·다크풀 혼합 고점 [{active_regime_mode}] (만점 7점)", "국면 전용 #36 감마·다크풀·기술복합 연속단계점수 · B안 피크집중", cat_ht["thresholds"], is_int=False, unit="점"),
        _build_sub_spec_row(SUITE_QQQ_TOP[0][35], "top", id_prefix="#36"),
    ]
    _render_dual_indicator_spec_expander(
        "감마·다크풀 혼합(GEX·DIX·복합) 저점·고점 사용 지표 및 단계별 임계값 전체 보기",
        rows_gh_bot,
        rows_gh_top,
        _get_ma_filter_desc("QQQ", "bottom"),
        _get_ma_filter_desc("QQQ", "top"),
    )


@st.cache_data(ttl=3600, show_spinner=False)
def _compute_13f_quarter_diffs_cached(cache_file, file_mtime, file_size, _cik_info, _nasdaq_100_rules, _stock_splits):
    """Cached quarter-over-quarter 13F diff aggregator keyed by local cache file (mtime, size)."""
    import pickle as _pkl
    from collections import defaultdict as _dd

    if not os.path.exists(cache_file):
        return []
    try:
        with open(cache_file, 'rb') as f:
            raw_data = _pkl.load(f)
        raw_data = [item for item in raw_data if pd.to_datetime(item['report_date']) >= pd.to_datetime('2020-01-01')]
    except Exception:
        return []

    def _match_n100(name, report_date):
        name_upper = str(name).upper()
        for kw, start_d, end_d, kor in _nasdaq_100_rules:
            if kw in name_upper and start_d <= report_date <= end_d:
                return kor
        return None

    date_to_ciks = _dd(lambda: _dd(pd.DataFrame))
    for item in raw_data:
        date_to_ciks[item['report_date']][item['cik']] = item['df']

    sorted_dates = sorted(list(date_to_ciks.keys()), reverse=True)
    quarter_diffs = []

    for i in range(len(sorted_dates) - 1):
        date_new = sorted_dates[i]
        date_old = sorted_dates[i + 1]
        ciks_new = date_to_ciks[date_new]
        ciks_old = date_to_ciks[date_old]

        all_buy_records = []
        all_sell_records = []

        for cik in _cik_info.keys():
            if cik not in ciks_new or cik not in ciks_old:
                continue
            df_new = ciks_new[cik]
            df_old = ciks_old[cik]
            if df_new.empty and df_old.empty:
                continue

            df_merged = pd.merge(df_new, df_old, on='Name', how='outer', suffixes=('_new', '_old')).fillna(0)

            res_trades = []
            for _, r in df_merged.iterrows():
                kor_name = _match_n100(r['Name'], date_new)
                if not kor_name:
                    continue
                split_ratio = 1.0
                r_upper = str(r['Name']).upper()
                for (kw, dt), ratio in _stock_splits.items():
                    if dt == date_new and kw in r_upper:
                        split_ratio = ratio
                        break
                shrs_new = r['Shares_new']
                shrs_old_adj = r['Shares_old'] * split_ratio
                diff_shrs = shrs_new - shrs_old_adj
                if shrs_new > 0:
                    price = r['Value_new'] / shrs_new
                elif shrs_old_adj > 0:
                    price = r['Value_old'] / shrs_old_adj
                else:
                    price = 0.0
                t_val = diff_shrs * price
                if t_val != 0.0:
                    res_trades.append({'Name': kor_name, 'Trade_Value': t_val / 100000000.0, 'cik': cik})

            if res_trades:
                df_t = pd.DataFrame(res_trades)
                all_buy_records.append(df_t[df_t['Trade_Value'] > 0])
                all_sell_records.append(df_t[df_t['Trade_Value'] < 0])

        if not all_buy_records and not all_sell_records:
            continue

        buy_df = pd.concat(all_buy_records) if all_buy_records else pd.DataFrame(columns=['Name', 'Trade_Value', 'cik'])
        if not buy_df.empty:
            buy_df = buy_df.groupby(['Name', 'cik'], as_index=False)['Trade_Value'].sum()
        sell_df = pd.concat(all_sell_records) if all_sell_records else pd.DataFrame(columns=['Name', 'Trade_Value', 'cik'])
        if not sell_df.empty:
            sell_df = sell_df.groupby(['Name', 'cik'], as_index=False)['Trade_Value'].sum()

        def _agg_trades(df_sub, type_str):
            if df_sub.empty:
                return pd.DataFrame(columns=['종목명', '기관명', 'Trade_Value_num'])
            res = []
            for name, group in df_sub.groupby('Name'):
                total_val = group['Trade_Value'].sum()
                cnames = [_cik_info[c]['name'] for c in group['cik']]
                tooltip_text = f"{type_str} 기관: " + ", ".join(cnames)
                badges_inner = "".join(
                    f"<span style='display:inline-block; width:10px; height:10px; background-color:{_cik_info[c]['color']}; margin-left:3px; border-radius:2px; border:1px solid #000;'></span>"
                    for c in group['cik']
                )
                badges_html = f"<span title='{tooltip_text}' style='cursor:help;'>{badges_inner}</span>"
                res.append({'종목명': name, '기관명': badges_html, 'Trade_Value_num': total_val})
            return pd.DataFrame(res)

        buy_agg = _agg_trades(buy_df, '매수').sort_values('Trade_Value_num', ascending=False)
        sell_agg = _agg_trades(sell_df, '매도').sort_values('Trade_Value_num', ascending=True)

        buy_top10_list = [
            {'순번': str(idx + 1), '종목명': r['종목명'], '기관명': r['기관명'], '거래금액': f"{r['Trade_Value_num']:,.0f}억$"}
            for idx, r in enumerate(buy_agg.head(10).to_dict('records'))
        ]
        if len(buy_agg) > 10:
            buy_top10_list.append({
                '순번': str(len(buy_top10_list) + 1), '종목명': '[기타 종목]', '기관명': '',
                '거래금액': f"{buy_agg.iloc[10:]['Trade_Value_num'].sum():,.0f}억$",
            })
        sell_top10_list = [
            {'순번': str(idx + 1), '종목명': r['종목명'], '기관명': r['기관명'], '거래금액': f"{abs(r['Trade_Value_num']):,.0f}억$"}
            for idx, r in enumerate(sell_agg.head(10).to_dict('records'))
        ]
        if len(sell_agg) > 10:
            sell_top10_list.append({
                '순번': str(len(sell_top10_list) + 1), '종목명': '[기타 종목]', '기관명': '',
                '거래금액': f"{abs(sell_agg.iloc[10:]['Trade_Value_num'].sum()):,.0f}억$",
            })

        quarter_diffs.append({
            'report_date': date_new,
            'date_old': date_old,
            'buy_sum': buy_agg['Trade_Value_num'].sum() if not buy_agg.empty else 0,
            'sell_sum': abs(sell_agg['Trade_Value_num'].sum()) if not sell_agg.empty else 0,
            'buy_top10': pd.DataFrame(buy_top10_list),
            'sell_top10': pd.DataFrame(sell_top10_list),
        })

    return quarter_diffs


def render_alt_asset_us():
    """대체자산 탭 (미국 단추 감마풋콜 오른쪽): QQQ[검정·표식] vs XLP+XLE+XLV 50:25:25[빨강] 36개 정예 합산(저점·고점 통합)."""
    df_d, SUITE_DEF_BOT, SUITE_DEF_TOP = _get_asset_suite("PORT_DEF_50_25_25")
    if df_d.empty or 'PORT_DEF_50_25_25' not in df_d.columns or 'QQQ' not in df_d.columns or SUITE_DEF_BOT is None or SUITE_DEF_TOP is None:
        st.info("대체자산 데이터를 불러오는 중이거나 데이터가 부족합니다.")
        return

    asset_col = "PORT_DEF_50_25_25"
    disp_label = "XLP+XLE+XLV 50:25:25"
    sb_sub, sb_36 = SUITE_DEF_BOT[0], SUITE_DEF_BOT[1]
    st_sub, st_36 = SUITE_DEF_TOP[0], SUITE_DEF_TOP[1]
    num_rows = len(sb_sub)
    max_total_pts = num_rows * 7

    hd_all, start_i, x_range, qqq_y_range, _ = _get_period_slice_and_y(df_d, "QQQ")

    # ── 1. 상단 간략화 1줄 제목 + 통합 감지신호표 (고점 위 · 저점 아래 · 최근 100개) ──
    _render_dual_signal_table(
        df_d,
        sb_36["score_arr"], sb_36["stage_arr"],
        st_36["score_arr"], st_36["stage_arr"],
        f"📊 대체자산({disp_label}) {num_rows}개 정예 합산 저점·고점 통합 신호 ({max_total_pts}점 만점 · 최근 100개)",
        row_label="점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    # ── 2. QQQ[검정+흰원형마커] 주축 + XLP+XLE+XLV 50:25:25[빨강] 동일 주축 100% 연동 + 36개 저점·고점 점수합 통합 차트 ──
    fig_alt = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"QQQ vs {disp_label} 36개 정예 합산 저점(28~63%)·고점(63~98%) 통합 ({max_total_pts}점 만점)",),
        specs=[[{"secondary_y": True}]],
    )

    # XLP+XLE+XLV 50:25:25 및 10~70MA를 QQQ 주축 구간에 선형 연동 매핑
    port_vis = df_d[asset_col].iloc[start_i:].dropna()
    qqq_vis = df_d['QQQ'].iloc[start_i:].dropna()
    if not port_vis.empty and not qqq_vis.empty:
        p_min_v, p_max_v = float(port_vis.min()), float(port_vis.max())
        q_min_v, q_max_v = float(qqq_vis.min()), float(qqq_vis.max())
        p_span = max(p_max_v - p_min_v, 1e-9)
        scale_r = (q_max_v - q_min_v) / p_span
        port_aligned_y = q_min_v + (df_d[asset_col] - p_min_v) * scale_r
    else:
        p_min_v, q_min_v, scale_r = 0.0, 0.0, 1.0
        port_aligned_y = df_d[asset_col]

    # XLP+XLE+XLV 10~70일 이동평균선 (두께 0.35px, 호버 미표시)
    ma_cfgs = [
        (10, 'rgba(255, 0, 0, 0.7)'), (20, 'rgba(255, 165, 0, 0.7)'),
        (30, 'rgba(255, 255, 0, 0.7)'), (40, 'rgba(0, 128, 0, 0.7)'),
        (50, 'rgba(135, 206, 235, 0.7)'), (60, 'rgba(0, 0, 128, 0.7)'),
        (70, 'rgba(128, 0, 128, 0.7)'),
    ]
    for w_m, c_m in ma_cfgs:
        mc = f"{asset_col}_MA{w_m}"
        ms_raw = df_d[mc] if mc in df_d.columns else df_d[asset_col].rolling(w_m, min_periods=1).mean()
        ms_aligned = q_min_v + (ms_raw - p_min_v) * scale_r
        fig_alt.add_trace(
            go.Scatter(
                x=hd_all, y=ms_aligned, name=f"대체자산 {w_m}일선",
                mode="lines", line=dict(color=c_m, width=0.35),
                showlegend=False, hoverinfo="skip",
            ),
            row=1, col=1, secondary_y=False,
        )

    # QQQ: 검은색 반투명선 + 흰색 원형 마커 (규칙 2번)
    fig_alt.add_trace(
        go.Scatter(
            x=hd_all, y=df_d['QQQ'].round(2),
            name="QQQ",
            mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_d, active_regime_mode),
            hovertemplate="QQQ: $%{y:,.2f} | %{customdata}<extra></extra>",
            showlegend=False,
        ),
        row=1, col=1, secondary_y=False,
    )

    # XLP+XLE+XLV 50:25:25: 빨간색 그래프 (QQQ와 동일 주축 100% 연동, 호버는 실제 대체자산 지수 표시)
    fig_alt.add_trace(
        go.Scatter(
            x=hd_all, y=port_aligned_y, name=disp_label,
            mode="lines",
            line=dict(color="rgba(220, 0, 0, 0.85)", width=1.6),
            customdata=df_d[asset_col].round(2),
            hovertemplate=f"{disp_label}: %{{customdata:,.2f}}<extra></extra>",
            showlegend=False,
        ),
        row=1, col=1, secondary_y=False,
    )

    # 36개 정예 저점(파랑 불투명)·고점(빨강 불투명) 점수합 보조지표 (거래량과 동일 0~28% 고정)
    fig_alt.add_trace(
        go.Scatter(
            x=hd_all, y=sb_36["score_series"], name="36개 저점 점수합",
            line=dict(color=qe.SCORE_BOT_RGBA, width=1.05),
            showlegend=False, hovertemplate="36개 저점 점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig_alt.add_trace(
        go.Scatter(
            x=hd_all, y=st_36["score_series"], name="36개 고점 점수합",
            line=dict(color=qe.SCORE_TOP_RGBA, width=1.05),
            showlegend=False, hovertemplate="36개 고점 점수합: %{y:.0f}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo_sc, hi_sc = _slice_bounds([sb_36["score_series"], st_36["score_series"]], 0, floor_val=0.0, pad_pct=0.0)
    y2_sc = qe.compute_pinned_band_axis(lo_sc, max(1.0, hi_sc), frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=True)
    _finalize_standard_chart(
        fig_alt, df_d, hd_all, "QQQ", start_i, x_range, qqq_y_range,
        y2_band=y2_sc,
        bot_stage_conds=sb_36["stage_conds"],
        top_stage_conds=st_36["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
        vol_asset_col="QQQ",
        top_score_series=st_36["score_series"],
        forecast_asset_col="PORT_DEF_50_25_25",
    )
    st.plotly_chart(fig_alt, use_container_width=True, config=COMMON_CONFIG, key="us_alt_asset_chart_v600")
    _render_chart_regime_mode_bar("us_alt_asset_chart_v600", "PORT_DEF_50_25_25")

    # ── 3. 실시간 QQQ 대비 최저 상관관계 13대 자산/섹터 종합 분석 표 (검증결과표 위에 배치) ──
    sector_info = [
        ('XLP', 'XLP(필수소비재)'),
        ('XLV', 'XLV(헬스케어)'),
        ('XLRE', 'XLRE(부동산)'),
        ('XLU', 'XLU(유틸리티)'),
        ('XLF', 'XLF(금융)'),
        ('XLY', 'XLY(경기소비재)'),
        ('XLB', 'XLB(소재)'),
        ('XLE', 'XLE(에너지)'),
        ('XLC', 'XLC(커뮤니케이션)'),
        ('XLI', 'XLI(산업재)'),
        ('GLD', 'GLD(금)'),
        ('BRK-B', '버크셔해서웨이B(BRK-B)'),
        ('PORT_DEF_50_25_25', 'XLP+XLE+XLV(50%:25%:25%)'),
    ]
    sec_compare_tickers = [item[0] for item in sector_info]
    available_secs = [t for t in ['QQQ'] + sec_compare_tickers if t in df_d.columns]

    ret_full = df_d[available_secs].pct_change().dropna()
    ret_5d   = ret_full.iloc[-5:]   if len(ret_full) >= 5   else ret_full
    ret_10d  = ret_full.iloc[-10:]  if len(ret_full) >= 10  else ret_full
    ret_20d  = ret_full.iloc[-20:]  if len(ret_full) >= 20  else ret_full
    ret_60d  = ret_full.iloc[-60:]  if len(ret_full) >= 60  else ret_full
    ret_120d = ret_full.iloc[-120:] if len(ret_full) >= 120 else ret_full
    ret_240d = ret_full.iloc[-240:] if len(ret_full) >= 240 else ret_full
    ret_480d = ret_full.iloc[-480:] if len(ret_full) >= 480 else ret_full
    ret_960d = ret_full.iloc[-960:] if len(ret_full) >= 960 else ret_full

    corr_5d_map   = ret_5d.corr()['QQQ'].drop('QQQ').to_dict()   if 'QQQ' in ret_5d else {}
    corr_10d_map  = ret_10d.corr()['QQQ'].drop('QQQ').to_dict()  if 'QQQ' in ret_10d else {}
    corr_20d_map  = ret_20d.corr()['QQQ'].drop('QQQ').to_dict()  if 'QQQ' in ret_20d else {}
    corr_60d_map  = ret_60d.corr()['QQQ'].drop('QQQ').to_dict()  if 'QQQ' in ret_60d else {}
    corr_120d_map = ret_120d.corr()['QQQ'].drop('QQQ').to_dict() if 'QQQ' in ret_120d else {}
    corr_240d_map = ret_240d.corr()['QQQ'].drop('QQQ').to_dict() if 'QQQ' in ret_240d else {}
    corr_480d_map = ret_480d.corr()['QQQ'].drop('QQQ').to_dict() if 'QQQ' in ret_480d else {}
    corr_960d_map = ret_960d.corr()['QQQ'].drop('QQQ').to_dict() if 'QQQ' in ret_960d else {}

    df_2022_clean = df_d.loc[(df_d.index >= pd.to_datetime('2022-01-01')) & (df_d.index <= pd.to_datetime('2022-12-31')), available_secs].dropna()
    ret_2022_map = {}
    if len(df_2022_clean) > 200:
        for col in available_secs:
            ret_2022_map[col] = ((df_2022_clean[col].iloc[-1] / df_2022_clean[col].iloc[0]) - 1.0) * 100.0

    ret_1y_recent_map = {}
    df_clean_secs = df_d[available_secs].dropna()
    if len(df_clean_secs) >= 241:
        df_recent_240 = df_clean_secs.iloc[-241:]
        for col in available_secs:
            ret_1y_recent_map[col] = ((df_recent_240[col].iloc[-1] / df_recent_240[col].iloc[0]) - 1.0) * 100.0

    asset_scores = {}
    for t_sym in available_secs:
        c_list = [
            corr_5d_map.get(t_sym, 0.0), corr_10d_map.get(t_sym, 0.0), corr_20d_map.get(t_sym, 0.0),
            corr_60d_map.get(t_sym, 0.0), corr_120d_map.get(t_sym, 0.0), corr_240d_map.get(t_sym, 0.0),
        ]
        avg_c = sum(c_list) / 6.0
        pos_penalty = sum([max(0.0, val) * 1.5 for val in c_list])
        asset_scores[t_sym] = avg_c + pos_penalty

    all_ranked_series = pd.Series(asset_scores).drop('QQQ', errors='ignore').sort_values()

    if len(all_ranked_series) > 0:
        sec_kor_map = {item[0]: item[1] for item in sector_info}
        badge_colors = ["#E53935", "#FB8C00", "#FDD835", "#43A047", "#039BE5", "#7E57C2", "#8D6E63", "#78909C", "#5C6BC0", "#26A69A", "#66BB6A", "#FFA726", "#8E24AA"]
        text_colors = ["white", "white", "black", "white", "white", "white", "white", "white", "white", "white", "white", "black", "white"]

        rows_html = ""
        for rank_idx, (t_sym, c_val) in enumerate(all_ranked_series.items(), 1):
            kor_t_name = sec_kor_map.get(t_sym, t_sym)
            b_col = badge_colors[rank_idx - 1] if rank_idx <= len(badge_colors) else "#757575"
            t_col = text_colors[rank_idx - 1] if rank_idx <= len(text_colors) else "white"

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

            row_font_weight = "bold" if rank_idx == 1 else "normal"
            row_bg = "background-color: rgba(233, 30, 99, 0.06);" if rank_idx == 1 else ""

            rows_html += f"""<tr style='{row_bg}'>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle;'><span style='background-color: {b_col}; color: {t_col}; font-weight: bold; padding: 1px 6px; border-radius: 4px;'>{rank_idx}위</span></td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight};'>{kor_t_name}</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_5d};'>{c_5d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_10d};'>{c_10d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_20d};'>{c_20d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_60d};'>{c_60d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_120d};'>{c_120d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_240d};'>{c_240d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_480d};'>{c_480d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: {row_font_weight}; color: {color_960d};'>{c_960d:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: bold; color: {color_r2022};'>{r_2022:+.2f}%</td>
                <td style='border: 1px solid #555; text-align: center; vertical-align: middle; font-weight: bold; color: {color_r1y};'>{r_1y:+.2f}%</td>
            </tr>"""

        tbl_corr_html = f"""<div class='section-tbl-wrap'>
            <div class='section-tbl-title'>🎯 QQQ 대비 최저 상관관계 13대 자산/섹터 종합 분석 표 (8단계 기간 &amp; 2022 약세장·최근 1년 수익률)</div>
            <div class='section-tbl-scroll'>
            <table class='info-tbl' style='width: 100%; border-collapse: collapse; border: 1px solid #555; text-align: center; vertical-align: middle;'>
            <thead>
                <tr style='background-color: #1F4E79; color: white;'>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 5%;'>순위</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 19%;'>자산 / 섹터 (한글명)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>초단기<br>(1주/5일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>초단기<br>(2주/10일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>단기<br>(1개월/20일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>단기<br>(3개월/60일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>중기<br>(6개월/120일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>중기<br>(1년/240일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>장기<br>(2년/480일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 7%;'>장기<br>(4년/960일)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 10%;'>약세1년<br>수익률(2022)</th>
                    <th style='border: 1px solid #555; text-align: center; vertical-align: middle; width: 9%;'>최근1년<br>수익률</th>
                </tr>
            </thead>
            <tbody>{rows_html}</tbody>
        </table></div></div>"""
        st.markdown(tbl_corr_html, unsafe_allow_html=True)
    else:
        st.info("선택된 기간의 상관관계 분석 데이터가 충분하지 않습니다.")

    # ── 4. 저점·고점 36개 정예 세부지표 점수합산 검증결과 통합표 ──
    _render_dual_stats_table(
        sb_36["stats_list"], st_36["stats_list"],
        f"{num_rows}개 정예 세부지표 점수합산 저점·고점 검증결과 [{active_regime_mode}] ({_gt_basis_label(asset_col)})",
    )

    # ── 5. XLP+XLE+XLV 50:25:25 저점·고점 36개 정예 세부지표 이름·조건식·단계별 임계값 통합표 ──
    rows_def_bot = [
        _build_cat_summary_row("합산", f"{disp_label} 저점 {num_rows}개 정예 세부지표 총합 [{active_regime_mode}] (만점 {max_total_pts}점)", f"{num_rows}개 국면전용 세부지표 가중 단계점수(합 36.0) · B안 피크집중", sb_36["thresholds"], is_int=True)
    ] + [
        _build_sub_spec_row(s, "bottom")
        for s in sb_sub
    ]
    rows_def_top = [
        _build_cat_summary_row("합산", f"{disp_label} 고점 {num_rows}개 정예 세부지표 총합 [{active_regime_mode}] (만점 {max_total_pts}점)", f"{num_rows}개 국면전용 세부지표 가중 단계점수(합 36.0) · B안 피크집중", st_36["thresholds"], is_int=True)
    ] + [
        _build_sub_spec_row(s, "top")
        for s in st_sub
    ]
    _render_dual_indicator_spec_expander(
        f"{disp_label} 저점·고점 {num_rows}개 정예 세부지표 이름·조건식·단계별 임계값 전체 보기",
        rows_def_bot,
        rows_def_top,
        _get_ma_filter_desc(asset_col, "bottom"),
        _get_ma_filter_desc(asset_col, "top"),
    )


def render_monitoring():
    sub_tab_names = ['채권환율', '기관동향', '매매동향', '등락현황', '메모리']
    sub_tabs = st.tabs(sub_tab_names)


    # ── 소분류 1: 기관동향 (종목출입 업데이트 버튼 이동 배치) ──
    with sub_tabs[1]:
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

        def get_tic_data_v2(force=True):
            pack = get_monitoring_pack()
            tic_df = pack.get("tic", pd.DataFrame()) if isinstance(pack, dict) else pd.DataFrame()
            return tic_df.copy() if isinstance(tic_df, pd.DataFrame) else pd.DataFrame()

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
            cache_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), '13f_historical_cache.pkl')
            STOCK_SPLITS = {
                ('APPLE', '2020-09-30'): 4.0,
                ('TESLA', '2020-09-30'): 5.0,
                ('NVIDIA', '2021-09-30'): 4.0,
                ('AMAZON', '2022-06-30'): 20.0,
                ('ALPHABET', '2022-09-30'): 20.0,
                ('TESLA', '2022-09-30'): 3.0,
                ('NVIDIA', '2024-06-30'): 10.0,
                ('BROADCOM', '2024-09-30'): 10.0,
            }

            # 평소 방문 시: 로컬 13f_historical_cache.pkl만 100% 로드 (SEC 네트워크 호출 0회!)
            # 수동 [🔄 13F 데이터 업데이트] 버튼 클릭 시(force_update=True)에만 최신 누락 분기만 SEC 증분 조회!
            if (not force_update) and os.path.exists(cache_file) and os.path.getsize(cache_file) > 100:
                return _compute_13f_quarter_diffs_cached(
                    cache_file,
                    os.path.getmtime(cache_file),
                    os.path.getsize(cache_file),
                    CIK_INFO,
                    NASDAQ_100_RULES,
                    STOCK_SPLITS,
                )

            raw_data = []
            if os.path.exists(cache_file):
                try:
                    with open(cache_file, 'rb') as f:
                        raw_data = pickle.load(f)
                    raw_data = [item for item in raw_data if pd.to_datetime(item['report_date']) >= pd.to_datetime('2020-01-01')]
                except Exception:
                    raw_data = []

            new_data_found = False
            headers = {'User-Agent': 'Sample Company Name AdminContact@samplecompanydomain.com'}
            new_records_to_add = []
            existing_keys = {(item['cik'], item['report_date']) for item in raw_data}

            for cik in CIK_INFO.keys():
                url = f'https://data.sec.gov/submissions/CIK{cik}.json'
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=5) as response:
                        data = json.loads(response.read().decode())
                    df_13f = pd.DataFrame(data['filings']['recent'])
                    df_13f = df_13f[df_13f['form'].isin(['13F-HR', '13F-HR/A'])]
                    # 1년 이상 장기 미업데이트 시에도 누락 분기를 모두 잡도록 최근 4개 분기 확인
                    df_13f = df_13f.sort_values('reportDate', ascending=False).head(4)

                    for row_pos, (_, row) in enumerate(df_13f.iterrows()):
                        report_date = row['reportDate']
                        form_type = str(row.get('form', '13F-HR'))
                        # 이미 로컬에 저장된 과거 분기는 스킵하고, 신규 분기(또는 최최신 정정공시 13F-HR/A)만 증분 수집
                        if (cik, report_date) in existing_keys and not (row_pos == 0 and form_type == '13F-HR/A'):
                            continue
                        if any(it['cik'] == cik and it['report_date'] == report_date for it in new_records_to_add):
                            continue

                        acc_no = row['accessionNumber'].replace('-', '')
                        index_url = f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_no}/index.json'
                        req_idx = urllib.request.Request(index_url, headers=headers)
                        xml_names = []
                        try:
                            with urllib.request.urlopen(req_idx, timeout=5) as r_idx:
                                idx_data = json.loads(r_idx.read().decode())
                                xml_names = [i['name'] for i in idx_data['directory']['item'] if i['name'].endswith('.xml') and 'primary_doc' not in i['name']]
                        except Exception:
                            pass

                        if not xml_names:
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
                                    name_el = info.find('ns:nameOfIssuer', ns)
                                    name = name_el.text if name_el is not None else ''
                                    shrs_el = info.find('.//ns:shrsOrPrnAmt/ns:sshPrnamt', ns)
                                    shrs = int(shrs_el.text) if shrs_el is not None else 0
                                    val_el = info.find('ns:value', ns)
                                    val = int(val_el.text) if val_el is not None else 0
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
                            except Exception:
                                pass
                            time.sleep(0.1)
                except Exception:
                    pass

            if new_data_found:
                for new_item in new_records_to_add:
                    raw_data = [item for item in raw_data if not (item['cik'] == new_item['cik'] and item['report_date'] == new_item['report_date'])]
                    raw_data.append(new_item)
                try:
                    with open(cache_file, 'wb') as f:
                        pickle.dump(raw_data, f)
                except Exception:
                    pass
                st.warning('🚨 기관 신규 매매 업데이트 발생 🚨')
            elif force_update:
                st.info('이미 최신 13F 분기 데이터까지 반영되어 있습니다.')

            if os.path.exists(cache_file):
                return _compute_13f_quarter_diffs_cached(
                    cache_file,
                    os.path.getmtime(cache_file),
                    os.path.getsize(cache_file),
                    CIK_INFO,
                    NASDAQ_100_RULES,
                    STOCK_SPLITS,
                )
            return []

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

        # QQQ / TIC 트레이스 (df 없어도 직접 yfinance로 폴백 — 실제 미국 개장일 전용 카테고리 X축으로 주말·휴장일 0거래량 공백 원천 제거!)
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

        # 2020년 이전 데이터 제거 및 실제 개장일 카테고리 라벨 구성
        if qqq_series is not None and not qqq_series.empty:
            qqq_series = qqq_series[qqq_series.index >= pd.Timestamp('2020-01-01')]
            qqq_series = qqq_series[qqq_series.index.weekday < 5]
            if 'QQQ_Volume' in df.columns:
                _qv_chk = pd.to_numeric(df['QQQ_Volume'].reindex(qqq_series.index), errors='coerce')
                if (_qv_chk > 0).sum() > 200:
                    qqq_series = qqq_series[_qv_chk > 0]

        has_qqq_tic = (qqq_series is not None and not qqq_series.empty)
        _tic_idx = qqq_series.index if has_qqq_tic else pd.DatetimeIndex([])
        hd_tic = [fmt_date_kor(d) for d in _tic_idx]

        def _snap_tic_idx(dt_val):
            if len(_tic_idx) == 0:
                return 0
            ts_v = pd.Timestamp(dt_val)
            pos = int(np.searchsorted(_tic_idx.values, np.datetime64(ts_v)))
            if pos <= 0:
                return 0
            if pos >= len(_tic_idx):
                return len(_tic_idx) - 1
            if abs((_tic_idx[pos] - ts_v).days) <= abs((_tic_idx[pos - 1] - ts_v).days):
                return pos
            return pos - 1

        buy_dates_all = []
        buy_vals_all = []
        sell_vals_all = []
        net_vals_all = []
        buy_x_cat = []
        sell_x_cat = []
        net_x_cat = []
        if b_data is not None and has_qqq_tic:
            n_tic = len(hd_tic)
            for q in b_data:
                report_date = pd.to_datetime(q['report_date'])
                if report_date.year < 2020:
                    continue
                mid_date = report_date - pd.Timedelta(days=45)
                mid_i = _snap_tic_idx(mid_date)
                rep_i = _snap_tic_idx(report_date)

                buy_dates_all.append(mid_date)
                buy_vals_all.append(q['buy_sum'])
                sell_vals_all.append(q['sell_sum'])
                net_vals_all.append(q['buy_sum'] - q['sell_sum'])
                buy_x_cat.append(hd_tic[max(0, mid_i - 4)])
                sell_x_cat.append(hd_tic[min(n_tic - 1, mid_i + 4)])
                net_x_cat.append(hd_tic[mid_i])

                fig_tic.add_shape(type="line", x0=rep_i, y0=0, x1=rep_i, y1=1, xref='x', yref='paper', line=dict(color="rgba(0,0,0,0.5)", width=0.5, dash="solid"), layer="above")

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
                        b_i = _snap_tic_idx(boundary)
                        fig_tic.add_shape(type="line", x0=b_i, y0=0, x1=b_i, y1=1,
                            xref='x', yref='paper', line=dict(color="rgba(150,150,150,0.5)", width=0.7, dash="solid"), layer="below")

        # 1. 호버 최상단 헤더 날짜가 나오도록 QQQ 트레이스를 1순위로 추가
        if has_qqq_tic:
            fig_tic.add_trace(go.Scatter(
                x=hd_tic, y=qqq_series.values,
                name=target_asset, mode='lines+markers',
                marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                hovertemplate="QQQ: %{y:,.2f}<extra></extra>"
            ), secondary_y=False)

            # 2. 2순위: TIC 트레이스 추가
            if not tic_data.empty:
                combined_idx = qqq_series.index.union(tic_data.index).sort_values()
                tic_daily = tic_data.reindex(combined_idx).interpolate(method='linear')
                tic_daily = tic_daily.reindex(qqq_series.index)
                if 'TIC' in tic_daily.columns:
                    fig_tic.add_trace(go.Scatter(
                        x=hd_tic, y=tic_daily['TIC'].values,
                        name='TIC', line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                        hovertemplate="TIC: %{y:,.2f}<extra></extra>"
                    ), secondary_y=True)

        # 3. 3순위: 13F 순매수(Net) 실선 및 매수/매도대금 막대 (좌우 4영업일 오프셋 + 7영업일 폭으로 overlay 겹침 방지)
        if b_data is not None and has_qqq_tic and buy_vals_all:
            fig_tic.add_trace(go.Scatter(x=net_x_cat, y=net_vals_all, name='순매수(Net)', mode='lines', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), yaxis='y3', hovertemplate="순매수: %{y:,.0f}억$<extra></extra>"))
            fig_tic.add_trace(go.Bar(x=buy_x_cat, y=buy_vals_all, width=7, marker_color='rgba(255, 0, 0, 0.35)', name='매수대금', yaxis='y3', hovertemplate="매수대금: %{y:,.0f}억$<extra></extra>", marker_line_width=0.5, marker_line_color='white'))
            fig_tic.add_trace(go.Bar(x=sell_x_cat, y=sell_vals_all, width=7, marker_color='rgba(0, 0, 255, 0.35)', name='매도대금', yaxis='y3', hovertemplate="매도대금: %{y:,.0f}억$<extra></extra>", marker_line_width=0.5, marker_line_color='white'))

        # QQQ Y축 범위 설정 (선택 기간 최고~최저 꽉 채우기, 2% 최소 여유) & X축 기준선 산출
        _tic_min_date = None
        _tic_start_i = 0
        if has_qqq_tic:
            if active_period_days is not None:
                _tic_min_date = qqq_series.index.max() - pd.Timedelta(days=active_period_days)
                _tic_visible = qqq_series[qqq_series.index >= _tic_min_date]
                _tic_start_i = int((qqq_series.index < _tic_min_date).sum())
            else:
                _tic_min_date = qqq_series.index.min()
                _tic_visible = qqq_series
                _tic_start_i = 0
            _tic_yr = qe.compute_tight_price_range(_tic_visible, pad_frac=0.02)
            if _tic_yr:
                fig_tic.update_yaxes(range=_tic_yr, secondary_y=False, **crosshair_yaxis())
            else:
                fig_tic.update_yaxes(**crosshair_yaxis(), secondary_y=False)
        else:
            fig_tic.update_yaxes(**crosshair_yaxis(), secondary_y=False)

        # 보조 Y축 1 (TIC): 전체 기간(2020~현재) 기준 28~98% 고정 (과거 구간 이동 시 잘림 0%!)
        _tic_band = None
        if 'tic_daily' in locals() and isinstance(tic_daily, pd.DataFrame) and 'TIC' in tic_daily.columns:
            _t_all = tic_daily['TIC'].dropna()
            if not _t_all.empty:
                _tic_band = qe.compute_pinned_band_axis(float(_t_all.min()), float(_t_all.max()), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)
        if _tic_band:
            fig_tic.update_yaxes(secondary_y=True, **crosshair_yaxis(**_tic_band, showticklabels=False))
        else:
            fig_tic.update_yaxes(secondary_y=True, **crosshair_yaxis(showticklabels=False))

        layout_update = dict(
            **COMMON_LAYOUT,
            showlegend=False,
            height=640,
            margin=dict(l=0, r=65, t=45, b=42),
            barmode='overlay',
            bargap=0,
        )
        # 보조 Y축 2 (13F 매수/매도/순매수): 전체 기간 + 0 기준선 포함 28~98% 엄격 고정 (돌출 보조축선 숨김)
        _y3_cfg = None
        if b_data is not None and buy_vals_all:
            _y3_vals = list(buy_vals_all) + list(sell_vals_all) + list(net_vals_all) + [0.0]
            _y3_band = qe.compute_pinned_band_axis(min(_y3_vals), max(_y3_vals), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=True)
            _y3_cfg = dict(
                overlaying='y',
                anchor='x',
                side='right',
                showticklabels=False,
                showline=False,
                mirror=False,
                showgrid=False,
                zeroline=False,
                **_y3_band,
            )
            layout_update['yaxis3'] = _y3_cfg

        # 기간 라디오 버튼 연동 카테고리 X축 (실제 미국 개장일 전용 -> 주말·휴장일 0거래량 공백 0건!)
        x_tic_cfg = dict(type='category', categoryorder='array', categoryarray=hd_tic)
        if has_qqq_tic:
            x_tic_cfg['range'] = [_tic_start_i, len(hd_tic) - 1]

        if buy_dates_all and has_qqq_tic:
            q_tickvals = []
            q_ticktext = []
            seen_q = set()
            for d in sorted(buy_dates_all):
                q = (d.month - 1) // 3 + 1
                q_key = (d.year, q)
                if q_key not in seen_q:
                    seen_q.add(q_key)
                    q_tickvals.append(hd_tic[_snap_tic_idx(d)])
                    q_ticktext.append(f"{d.year}Q{q}")
            x_tic_cfg.update(dict(
                tickvals=q_tickvals,
                ticktext=q_ticktext,
                tickmode='array',
                tickangle=-45
            ))

        fig_tic.update_layout(layout_update)
        fig_tic.update_xaxes(**crosshair_xaxis(**x_tic_cfg))
        fig_tic.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_tic.update_yaxes(secondary_y=True, showticklabels=False, showline=False, mirror=False)
        if _y3_cfg is not None:
            fig_tic.update_layout(yaxis3=_y3_cfg)
        fig_tic.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        # QQQ 거래량 막대 (0~28%, zorder=-10, rgba(0, 0, 0, 0.10) — 실제 개장일 연속 배치, 공백 0건!)
        if has_qqq_tic and 'QQQ_Volume' in df.columns:
            _qv_aligned = df['QQQ_Volume'].reindex(qqq_series.index).fillna(0.0).values
            qe.add_custom_volume_series_to_chart(fig_tic, hd_tic, _qv_aligned, row=1, start_idx=_tic_start_i, max_frac=0.28, name="QQQ 거래량")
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


    # ── 소분류 2: 매매동향 (대체자산은 미국 단추로 이동) ──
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
            if not df_mon.empty and not df_mon['KOSPI'].dropna().empty:
                df_mon_plot = df_mon.dropna(subset=['KOSPI']).copy()
                df_mon_plot = df_mon_plot[df_mon_plot.index.weekday < 5]
                if 'KOSPI_Volume' in df_mon_plot.columns:
                    _kv_valid = pd.to_numeric(df_mon_plot['KOSPI_Volume'], errors='coerce')
                    if (_kv_valid > 0).sum() > 200:
                        df_mon_plot = df_mon_plot[_kv_valid > 0]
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

                # 2. 투매/패닉셀 저점 포착 신호 (로그스케일: KOSPI 로그수익률 <= -1.5% AND 실제 미수금 반대매매비중 >= 2.0%)
                kospi_log_ret = np.log(df_mon_plot["KOSPI"].clip(lower=1e-6)).diff().fillna(0.0) * 100.0
                panic_sell_cond = (liq_raw >= 2.0) & (kospi_log_ret <= -1.5)
                start_i_mon = detected_indices[0] if (active_period_days and detected_indices) else 0

                fig_mon_all = make_subplots(
                    rows=4, cols=1,
                    shared_xaxes=True,
                    vertical_spacing=(round(42.0 / max(640, 4 * 640), 4) if 4 > 1 else 0.0),
                    subplot_titles=(
                        "코스피 & 신용잔고 / 고객예탁금 / CMA / 대차잔고 / 반대매매비중 (로그 패닉셀 감지)",
                        "코스피 & 일일거래대금 추이",
                        "코스피 & 삼성전자+하이닉스 비율",
                        "코스피 & 투자자별 누적(2020~현재) 및 일일 외국인 순매수"
                    ),
                    specs=[[{"secondary_y": True}]] * 4
                )

                # Row 1: KOSPI + 5대 자금 보조지표 (보조축 28~98% 고정)
                add_kospi_trace(fig_mon_all, row=1)

                # 보조지표 1: 신용잔고 (빨간색 - 규칙 1번)
                fig_mon_all.add_trace(go.Scatter(
                    x=hd_mon, y=df_mon_plot["Margin_Full_Scaled"],
                    name="신용잔고",
                    line=dict(color="rgba(255, 0, 0, 0.7)", width=0.7),
                    customdata=mar_raw,
                    hovertemplate="신용잔고: %{customdata:.2f}조원<extra></extra>",
                    connectgaps=True, showlegend=False
                ), row=1, col=1, secondary_y=True)

                # 보조지표 2: 고객예탁금 (노란색 - 규칙 1번)
                fig_mon_all.add_trace(go.Scatter(
                    x=hd_mon, y=df_mon_plot["Deposit_Full_Scaled"],
                    name="고객예탁금",
                    line=dict(color="rgba(255, 255, 0, 0.7)", width=0.7),
                    customdata=dep_raw,
                    hovertemplate="고객예탁금: %{customdata:.2f}조원<extra></extra>",
                    connectgaps=True, showlegend=False
                ), row=1, col=1, secondary_y=True)

                # 보조지표 3: 미수금 반대매매 비중(%) (초록색 - 두 번째 Y보조축 yaxis9 독립 바인딩, 28~98% 고정)
                fig_mon_all.add_trace(go.Scatter(
                    x=hd_mon, y=liq_raw,
                    name="미수금 반대매매 비중(%)",
                    line=dict(color="rgba(0, 128, 0, 0.7)", width=0.7),
                    hovertemplate="미수금 반대매매비중: %{y:.2f}%<extra></extra>",
                    connectgaps=True, showlegend=False,
                    xaxis='x', yaxis='y9'
                ))

                # 보조지표 4: CMA 잔고 (남색 - 규칙 1번)
                fig_mon_all.add_trace(go.Scatter(
                    x=hd_mon, y=df_mon_plot["CMA_Full_Scaled"],
                    name="CMA 잔고(조원)",
                    line=dict(color="rgba(0, 0, 128, 0.7)", width=0.7),
                    customdata=cma_raw,
                    hovertemplate="CMA잔고: %{customdata:.2f}조원<extra></extra>",
                    connectgaps=True, showlegend=False
                ), row=1, col=1, secondary_y=True)

                # 보조지표 5: 대차잔고 (보라색 - 규칙 1번)
                fig_mon_all.add_trace(go.Scatter(
                    x=hd_mon, y=df_mon_plot["Loan_Full_Scaled"],
                    name="대차잔고(조원)",
                    line=dict(color="rgba(128, 0, 128, 0.7)", width=0.7),
                    customdata=loan_raw,
                    hovertemplate="대차잔고: %{customdata:.2f}조원<extra></extra>",
                    connectgaps=True, showlegend=False
                ), row=1, col=1, secondary_y=True)

                # Row 2: 거래대금
                add_kospi_trace(fig_mon_all, row=2)
                tv_tril = df_mon_plot['TradingValue'] / 1000000.0
                sh_tril = df_mon_plot['SEC_HYNIX_Val'] / 1000000.0
                ex_tril = df_mon_plot['KOSPI_ex_SEC_HYNIX_Val'] / 1000000.0
                fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=tv_tril, name="코스피 거래대금", line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate="코스피 거래대금: %{y:.2f}조<extra></extra>"), row=2, col=1, secondary_y=True)
                fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=sh_tril, name="삼닉 거래대금", line=dict(color='rgba(255, 255, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate="삼닉 거래대금: %{y:.2f}조<extra></extra>"), row=2, col=1, secondary_y=True)
                fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=ex_tril, name="코스피-삼닉", line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate="코스피-삼닉 거래대금: %{y:.2f}조<extra></extra>"), row=2, col=1, secondary_y=True)

                # Row 3: 삼닉/그외 비율
                add_kospi_trace(fig_mon_all, row=3)
                raw_ratio = df_mon_plot['SEC_HYNIX_Val'] / (df_mon_plot['KOSPI_ex_SEC_HYNIX_Val'] + 1e-10)
                fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=raw_ratio, name="삼닉/그외 비율", line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate="삼닉/그외 비율: %{y:.4f}<extra></extra>"), row=3, col=1, secondary_y=True)

                # Row 4: 투자자별 누적 순매수 + 일일 외국인 순매수 막대 병합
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
                ret_cum_t = df_mon_plot['Retail_Cum'] / 10000.0
                for_cum_t = df_mon_plot['Foreign_Cum'] / 10000.0
                ins_cum_t = df_mon_plot['Institution_Cum'] / 10000.0
                fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=for_cum_t, name="외국인 누적", line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate='외국인 누적: %{y:.2f}조<extra></extra>'), row=4, col=1, secondary_y=True)
                fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=ret_cum_t, name="개인 누적", line=dict(color='rgba(255, 255, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate='개인 누적: %{y:.2f}조<extra></extra>'), row=4, col=1, secondary_y=True)
                fig_mon_all.add_trace(go.Scatter(x=hd_mon, y=ins_cum_t, name="기관 누적", line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), connectgaps=True, hovertemplate='기관 누적: %{y:.2f}조<extra></extra>'), row=4, col=1, secondary_y=True)

                # 보조 Y축 28~98% 범위 일괄 산출 (전체 기간 2020~현재 기준 -> 과거 구간 이동 시 잘림 0%!)
                y1_sec_band = qe.compute_pinned_band_axis(0.0, 100.0, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=True)
                liq_lo, liq_hi = _slice_bounds([liq_raw], 0, floor_val=0.0, pad_pct=0.0)
                y9_band = qe.compute_pinned_band_axis(liq_lo, max(liq_hi, 2.5), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False, suffix="%")

                tv_lo, tv_hi = _slice_bounds([tv_tril, sh_tril, ex_tril], 0, floor_val=0.0, pad_pct=0.0)
                y2_mon_band = qe.compute_pinned_band_axis(tv_lo, max(tv_hi, 5.0), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)

                rat_lo, rat_hi = _slice_bounds([raw_ratio.replace([np.inf, -np.inf], np.nan).clip(lower=0, upper=10)], 0, floor_val=0.0, pad_pct=0.0)
                y3_mon_band = qe.compute_pinned_band_axis(rat_lo, max(rat_hi, 0.5), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)

                cum_lo, cum_hi = _slice_bounds([ret_cum_t, for_cum_t, ins_cum_t], 0, pad_pct=0.0)
                y4_mon_band = qe.compute_pinned_band_axis(cum_lo, cum_hi, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)

                fl_lo, fl_hi = _slice_bounds([raw_flow], 0, pad_pct=0.0)
                fl_abs = max(abs(fl_lo), abs(fl_hi), 0.1)
                y10_band = qe.compute_pinned_band_axis(-fl_abs, fl_abs, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)

                _y9_mon_cfg = dict(
                    overlaying='y',
                    anchor='x',
                    side='right',
                    showticklabels=False,
                    showline=False,
                    mirror=False,
                    showgrid=False,
                    zeroline=False,
                    **y9_band,
                )
                _y10_mon_cfg = dict(
                    overlaying='y7',
                    anchor='x4',
                    side='right',
                    showticklabels=False,
                    showline=False,
                    mirror=False,
                    showgrid=False,
                    zeroline=False,
                    **y10_band,
                )

                layout_mon = COMMON_LAYOUT.copy()
                layout_mon.pop("shapes", None)
                fig_mon_all.update_layout(
                    **layout_mon,
                    height=2560,
                    margin=dict(l=0, r=65, t=45, b=42),
                    showlegend=False,
                    barmode='overlay',
                    bargap=0,
                    yaxis9=_y9_mon_cfg,
                    yaxis10=_y10_mon_cfg,
                )

                # 주축 KOSPI 범위: 선택 기간 최고~최저 꽉 채우기 (2% 여유)
                k_vis_series = df_mon_plot['KOSPI'].iloc[start_i_mon:]
                kospi_tight_mon = qe.compute_tight_price_range(k_vis_series, pad_frac=0.02) or [kmin * 0.98, kmax * 1.02]
                for r_idx in range(1, 5):
                    fig_mon_all.update_yaxes(range=kospi_tight_mon, **crosshair_yaxis(), secondary_y=False, row=r_idx, col=1)

                # 보조 Y축 28~98% 고정 적용
                fig_mon_all.update_yaxes(**crosshair_yaxis(**y1_sec_band), secondary_y=True, row=1, col=1)
                fig_mon_all.update_yaxes(**crosshair_yaxis(**y2_mon_band), secondary_y=True, row=2, col=1)
                fig_mon_all.update_yaxes(**crosshair_yaxis(**y3_mon_band), secondary_y=True, row=3, col=1)
                fig_mon_all.update_yaxes(**crosshair_yaxis(**y4_mon_band), secondary_y=True, row=4, col=1)

                for r_idx in range(1, 5):
                    fig_mon_all.update_xaxes(type='category', **crosshair_xaxis(), row=r_idx, col=1)

                if initial_x_range_mon:
                    fig_mon_all.update_xaxes(range=initial_x_range_mon, row=4, col=1)

                fig_mon_all.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
                fig_mon_all.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
                # 오른쪽 돌출 보조축(yaxis9, yaxis10) 선·눈금 제거
                fig_mon_all.update_layout(yaxis9=_y9_mon_cfg, yaxis10=_y10_mon_cfg)
                fig_mon_all.update_annotations(font_size=10, yshift=8, yanchor='bottom')

                # Row 1 감지막대 (로그 패닉셀 저점, 28~63%, layer='below', fill 0.30 & border 0.15 연동)
                qe.add_detection_bars_to_chart(
                    fig_mon_all, hd_mon,
                    [(panic_sell_cond.values, "rgba(213, 0, 0, 1.0)", "#D50000", "투매/패닉셀 저점 포착")],
                    lambda c, m: "🔴 투매/패닉셀 저점 포착 (KOSPI 로그 -1.5% & 반대매매 2%↑)",
                    row=1, base_frac=0.28, top_frac=0.63,
                    border_color=qe.BOT_ACCENT_RGBA, carrier_name="패닉셀저점",
                )
                # Rows 1~4 거래량 막대 (0~28%, zorder=-10, rgba(0, 0, 0, 0.10))
                qe.add_volume_bars_to_chart(fig_mon_all, df_mon_plot, hd_mon, asset_col="KOSPI", start_idx=start_i_mon, max_frac=0.28)
                st.plotly_chart(fig_mon_all, use_container_width=True, config=COMMON_CONFIG)
            else:
                st.info("코스피 매매동향 데이터가 충분하지 않습니다.")
        else:
            st.info("매매동향 데이터를 불러오는 중입니다. 잠시 후 새로고침해 주세요.")



    # ── 소분류 3: 등락현황 ──
    with sub_tabs[3]:
        st.markdown("### 국내외 증시 등락 현황")
        with st.spinner("국내외 등락현황 데이터를 가져오는 중..."):
            kp_b, kd_b, ndx_b = fetch_historical_breadth()
            kp_p, kd_p, qqq_p = fetch_index_prices()
            kp_v, kd_v, qqq_v = fetch_index_volumes()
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


        st.markdown("### 📈 대표 종목 기준 등락현황 시계열 추이 (2020년 ~ 현재)")

        # ★ 각 시장별 실제 개장일만 표시 (타국 휴장일 혼입에 따른 거래량 0 공백 원천 제거!)
        target_date_3 = pd.Timestamp(datetime.date.today() - datetime.timedelta(days=active_period_days)) if active_period_days else None

        fig_breadth = make_subplots(
            rows=3, cols=1,
            shared_xaxes=False,
            vertical_spacing=(round(42.0 / max(640, 3 * 640), 4) if 3 > 1 else 0.0),
            subplot_titles=(
                "코스피 대표 종목 등락현황 추이 (상하비율 28~98%)",
                "코스닥 대표 종목 등락현황 추이 (상하비율 28~98%)",
                "나스닥 100 대표 종목 등락현황 추이 (상하비율 28~98%)"
            ),
            specs=[[{"secondary_y": True}], [{"secondary_y": True}], [{"secondary_y": True}]]
        )

        breadth_sec_band = qe.compute_pinned_band_axis(-100.0, 100.0, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=True)
        row_price_ranges_b = {}
        row_vol_aligned_b = {}
        row_hd_b = {}
        row_xrange_b = {}
        row_start_i_b = {}

        def add_breadth_traces(row_idx, df_b, ps, vs, pname, is_us):
            if df_b.empty: return
            dfp = df_b.copy()
            dfp.index = pd.to_datetime(dfp.index)

            if ps is not None and len(ps) > 0:
                ps_clean = ps[ps.index.weekday < 5].dropna()
                if vs is not None and len(vs) > 0:
                    v_chk = pd.to_numeric(vs.reindex(ps_clean.index), errors='coerce')
                    if (v_chk > 0).sum() > 200:
                        ps_clean = ps_clean[v_chk > 0]
                dfp = dfp.reindex(ps_clean.index, method='ffill')
                ps_aligned = ps_clean
            else:
                dfp = dfp[dfp.index.weekday < 5]
                ps_aligned = pd.Series(dtype=float)

            hd = [fmt_date_kor(d) for d in dfp.index]
            row_hd_b[row_idx] = hd
            if target_date_3 is not None and len(dfp.index) > 0:
                det_r = [i for i, d in enumerate(dfp.index) if d >= target_date_3]
                s_i = det_r[0] if det_r else 0
                row_start_i_b[row_idx] = s_i
                row_xrange_b[row_idx] = [s_i, len(hd) - 1]
            else:
                row_start_i_b[row_idx] = 0
                row_xrange_b[row_idx] = None

            if ps is not None and len(ps_aligned) > 0:
                fig_breadth.add_trace(go.Scatter(
                    x=hd, y=ps_aligned.values, name=pname,
                    mode='lines+markers',
                    line=dict(color='rgba(0, 0, 0, 0.5)', width=2),
                    marker=dict(symbol='circle', color='white', size=1.5, line=dict(color='black', width=0.25)),
                    hovertemplate=f'{pname}: %{{y:,.2f}}<extra></extra>',
                    showlegend=False
                ), row=row_idx, col=1, secondary_y=False)

                ps_vis = ps_aligned[ps_aligned.index >= target_date_3] if target_date_3 is not None else ps_aligned
                if ps_vis.empty:
                    ps_vis = ps_aligned
                row_price_ranges_b[row_idx] = qe.compute_tight_price_range(ps_vis, pad_frac=0.02)

            if vs is not None and len(vs) > 0 and len(dfp.index) > 0:
                v_al = pd.to_numeric(vs.reindex(dfp.index), errors='coerce').fillna(0.0).values
                row_vol_aligned_b[row_idx] = (hd, v_al, f"{pname} 거래량")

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
                line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7),
                hovertemplate='상하비율: %{y:.2f}<extra></extra>',
                showlegend=False
            ), row=row_idx, col=1, secondary_y=True)

            fig_breadth.add_hline(y=0.0, line_dash='dash', line_color='gray', line_width=0.7, row=row_idx, col=1, secondary_y=True)

        add_breadth_traces(1, kp_b, kp_p, kp_v, "코스피", is_us=False)
        add_breadth_traces(2, kd_b, kd_p, kd_v, "코스닥", is_us=False)
        add_breadth_traces(3, ndx_b, qqq_p, qqq_v, "QQQ", is_us=True)

        layout_br = COMMON_LAYOUT.copy()
        layout_br.pop("shapes", None)
        fig_breadth.update_layout(
            **layout_br,
            height=1920,
            margin=dict(l=0, r=65, t=45, b=42),
            showlegend=False,
            barmode='overlay',
            bargap=0,
        )

        for i in range(1, 4):
            pr_r = row_price_ranges_b.get(i)
            fig_breadth.update_yaxes(**(crosshair_yaxis(range=pr_r) if pr_r else crosshair_yaxis()), secondary_y=False, row=i, col=1)
            fig_breadth.update_yaxes(**crosshair_yaxis(**breadth_sec_band), secondary_y=True, row=i, col=1)
            hd_i = row_hd_b.get(i, [])
            xr_i = row_xrange_b.get(i)
            x_kw = dict(type='category', categoryorder='array', categoryarray=hd_i, showticklabels=(i == 3))
            if xr_i:
                x_kw['range'] = xr_i
            fig_breadth.update_xaxes(**crosshair_xaxis(**x_kw), row=i, col=1)

        fig_breadth.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_breadth.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_breadth.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        # 각 시장별 실제 개장일 거래량 막대 (0~28%, zorder=-10, rgba(0, 0, 0, 0.10) — 휴장일 0 거래량 공백 0건!)
        for r_i in range(1, 4):
            if r_i in row_vol_aligned_b:
                hd_vi, v_arr_i, v_nm_i = row_vol_aligned_b[r_i]
                qe.add_custom_volume_series_to_chart(fig_breadth, hd_vi, v_arr_i, row=r_i, start_idx=row_start_i_b.get(r_i, 0), max_frac=0.28, name=v_nm_i)
        st.plotly_chart(fig_breadth, use_container_width=True, config=COMMON_CONFIG, key="tab5_breadth_subplots_v400")

    # ── 소분류 0: 채권환율 (제일 왼쪽 배치 · 4행 통합: 원달러환율 · 채권ETF · 국채금리 · 변동성·SKEW) ──
    with sub_tabs[0]: # 채권/환율 탭
        if not df.empty and 'IEF' in df.columns and 'TNX' in df.columns:
            # 미국 중앙 은행 공식 목표 기준금리 (NY Fed EFFR Target Upper, 통합 증분 캐시 로드)
            def get_fed_funds_rate_series_bond():
                pack = get_monitoring_pack()
                f_df = pack.get("fed", pd.DataFrame()) if isinstance(pack, dict) else pd.DataFrame()
                return f_df.copy() if isinstance(f_df, pd.DataFrame) else pd.DataFrame()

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

            st.markdown("### 원달러환율 · 미국 채권·금리 및 변동성·스큐 종합 차트")

            fig = make_subplots(
                rows=4, cols=1, 
                shared_xaxes=False, 
                vertical_spacing=(round(42.0 / max(640, 4 * 640), 4)),
                subplot_titles=[
                    "한국 KOSPI vs 원달러환율 (KRW=X, 28~98%) & 로그 슬로프합 저점(28~63%)·고점(63~98%)",
                    "미국 QQQ vs 채권가격 ETF (10년물 IEF · 단기채 SHY · 장기채 TLT) & 미국 중앙 은행 기준금리", 
                    "미국 QQQ vs 국채금리 (2년물 · 10년물 · 30년물) 및 장단기금리차 (10Y-2Y)",
                    "미국 QQQ vs 변동성 (VIXEQ, VIX, VIXEQ-VIX) 및 스큐 (SKEW)"
                ],
                specs=[[{"secondary_y": True}]] * 4
            )

            kor_days = ['월', '화', '수', '목', '금', '토', '일']
            hd_us = [f"{d.strftime('%Y-%m-%d')}({kor_days[d.weekday()]})" for d in df.index]

            # 선택 기간 슬라이스 인덱스 계산 (주축 가격 꽉 채우기용)
            start_i_bond = 0
            if active_period_days:
                target_date = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                detected = [i for i, d in enumerate(df.index) if d >= target_date]
                if detected:
                    start_i_bond = detected[0]
            df_slice_b = df.iloc[start_i_bond:]

            # ── Row 1 (제일 위): 한국 KOSPI (실제 KRX 개장일 전용, 주축 y) vs 원달러환율(KRW=X, 보조지표 y2 28~98%) & 로그 슬로프합 저점·고점 ──
            krw_top_stage_conds = []
            krw_bot_stage_conds = []
            kp_tight_b = None
            hd_kr_row1 = hd_us
            start_i_krw = start_i_bond
            df_kr_chart = pd.DataFrame()
            r1_krw_band = qe.compute_pinned_band_axis(1050.0, 1550.0, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=True)
            has_krw_row1 = (not df_kr.empty and 'KRW=X' in df_kr.columns)
            if has_krw_row1:
                df_kr_chart = df_kr.loc[df_kr.index >= pd.Timestamp('2020-01-01')].copy()
                if 'KOSPI' in df_kr_chart.columns:
                    df_kr_chart = df_kr_chart.dropna(subset=['KOSPI'])
                df_kr_chart = df_kr_chart[df_kr_chart.index.weekday < 5]
                if 'KOSPI_Volume' in df_kr_chart.columns:
                    _kv_r1 = pd.to_numeric(df_kr_chart['KOSPI_Volume'], errors='coerce')
                    if (_kv_r1 > 0).sum() > 200:
                        df_kr_chart = df_kr_chart[_kv_r1 > 0]
                df_kr_chart['KRW=X'] = pd.to_numeric(df_kr_chart['KRW=X'], errors='coerce').ffill().bfill()
                hd_kr_row1 = [f"{d.strftime('%Y-%m-%d')}({kor_days[d.weekday()]})" for d in df_kr_chart.index]
                start_i_krw = 0
                if active_period_days and not df_kr_chart.empty:
                    target_dt_krw = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                    det_krw = [i for i, d in enumerate(df_kr_chart.index) if d >= target_dt_krw]
                    if det_krw:
                        start_i_krw = det_krw[0]
                df_kr_slice_b = df_kr_chart.iloc[start_i_krw:]

                # 원달러환율 기존 로그 슬로프합 저점·고점 감지 조건 (10~70일 7단계)
                daily_log_sl_krw = np.log(df_kr_chart['KRW=X'].clip(lower=1e-6)).diff().fillna(0.0).values * 100.0

                c10_top = slope_sum_lagged(daily_log_sl_krw, 10) >= 1.86
                c20_top = slope_sum_lagged(daily_log_sl_krw, 20) >= 2.55
                c30_top = slope_sum_lagged(daily_log_sl_krw, 30) >= 3.08
                c40_top = slope_sum_lagged(daily_log_sl_krw, 40) >= 3.45
                c50_top = slope_sum_lagged(daily_log_sl_krw, 50) >= 3.92
                c60_top = slope_sum_lagged(daily_log_sl_krw, 60) >= 4.35
                c70_top = slope_sum_lagged(daily_log_sl_krw, 70) >= 4.67

                top_slope_cnt = (c10_top.astype(int) + c20_top.astype(int) + c30_top.astype(int) +
                                 c40_top.astype(int) + c50_top.astype(int) + c60_top.astype(int) + c70_top.astype(int))

                krw_top_stage_conds = [
                    (top_slope_cnt == lvl, qe.STAGE_RGBA[lvl], qe.STAGE_HEX[lvl], f"환율 고점 감지 {lvl}단계({qe.STAGE_NAMES[lvl]})")
                    for lvl in range(1, 8)
                ]

                c10_bot = slope_sum_lagged(daily_log_sl_krw, 10) <= -2.02
                c20_bot = slope_sum_lagged(daily_log_sl_krw, 20) <= -2.92
                c30_bot = slope_sum_lagged(daily_log_sl_krw, 30) <= -3.61
                c40_bot = slope_sum_lagged(daily_log_sl_krw, 40) <= -3.98
                c50_bot = slope_sum_lagged(daily_log_sl_krw, 50) <= -4.24
                c60_bot = slope_sum_lagged(daily_log_sl_krw, 60) <= -4.51
                c70_bot = slope_sum_lagged(daily_log_sl_krw, 70) <= -4.51

                bot_slope_cnt = (c10_bot.astype(int) + c20_bot.astype(int) + c30_bot.astype(int) +
                                 c40_bot.astype(int) + c50_bot.astype(int) + c60_bot.astype(int) + c70_bot.astype(int))

                krw_bot_stage_conds = [
                    (bot_slope_cnt == lvl, qe.STAGE_RGBA[lvl], qe.STAGE_HEX[lvl], f"환율 저점 감지 {lvl}단계({qe.STAGE_NAMES[lvl]})")
                    for lvl in range(1, 8)
                ]

                # KOSPI 주축 (규칙 2번, 선택 기간 꽉 채우기)
                if 'KOSPI' in df_kr_chart.columns and not df_kr_chart.empty:
                    kp_tight_b = qe.compute_tight_price_range(df_kr_slice_b['KOSPI'], pad_frac=0.02)
                    fig.add_trace(go.Scatter(
                        x=hd_kr_row1, y=df_kr_chart['KOSPI'], name="KOSPI",
                        line=dict(color='rgba(0, 0, 0, 0.5)', width=2),
                        mode='lines+markers', marker=dict(size=1.5, color='white', line=dict(width=0.25, color='black')),
                        hovertemplate="KOSPI: %{y:,.2f}<extra></extra>",
                        showlegend=False
                    ), row=1, col=1, secondary_y=False)

                # 원달러환율 보조지표 (전체 기간 28~98% 고정 -> 전 구간 무잘림!)
                krw_all_s = df_kr_chart['KRW=X'].dropna()
                if not krw_all_s.empty:
                    r1_krw_band = qe.compute_pinned_band_axis(float(krw_all_s.min()), float(krw_all_s.max()), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=True)
                fig.add_trace(go.Scatter(
                    x=hd_kr_row1, y=df_kr_chart['KRW=X'], name="원달러환율",
                    line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7),
                    hovertemplate="원달러환율: %{y:,.2f}원<extra></extra>",
                    showlegend=False
                ), row=1, col=1, secondary_y=True)

            # ── Row 2: QQQ (주축 y3) vs IEF, SHY, TLT (보조 Y축 y4) & 기준금리 (추가 보조축 y10) ──
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['QQQ'], name="QQQ",
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                mode='lines+markers', marker=dict(size=2.25, color='white', line=dict(width=0.375, color='black')),
                hovertemplate="QQQ: %{y:,.2f}<extra></extra>"
            ), row=2, col=1, secondary_y=False)
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['IEF'], name="10년물 채권가격(IEF)",
                line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                hovertemplate="10년물 IEF: %{y:,.2f}<extra></extra>"
            ), row=2, col=1, secondary_y=True)
            if 'SHY' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['SHY'], name="단기채(SHY)",
                    line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7),
                    hovertemplate="단기채 SHY: %{y:,.2f}<extra></extra>"
                ), row=2, col=1, secondary_y=True)
            if 'TLT' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['TLT'], name="장기채(TLT)",
                    line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7),
                    hovertemplate="장기채 TLT: %{y:,.2f}<extra></extra>"
                ), row=2, col=1, secondary_y=True)

            # Row 2 추가 보조축(y10) - 미국 중앙 은행 기준금리 막대그래프 (x2 / overlaying='y3')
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
                    xaxis='x2',
                    yaxis='y10',
                    showlegend=False
                )
            )

            # ── Row 3: QQQ (주축 y5) vs 2년물/10년물/30년물 국채금리 (보조축 y6) & 장단기금리차 (추가 보조축 y9) ──
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['QQQ'], name="QQQ",
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                mode='lines+markers', marker=dict(size=2.25, color='white', line=dict(width=0.375, color='black')),
                showlegend=False,
                hovertemplate="QQQ: %{y:,.2f}<extra></extra>"
            ), row=3, col=1, secondary_y=False)

            fig.add_trace(go.Scatter(
                x=hd_us, y=df['TNX'], name="10년물 국채금리",
                line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                customdata=df['TNX'].round(3),
                hovertemplate="10년물 금리: %{customdata:.3f}%<extra></extra>"
            ), row=3, col=1, secondary_y=True)
            if 'US2Y' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['US2Y'], name="2년물 국채금리",
                    line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7),
                    customdata=df['US2Y'].round(3),
                    hovertemplate="2년물 금리: %{customdata:.3f}%<extra></extra>"
                ), row=3, col=1, secondary_y=True)
            if 'US30Y' in df.columns:
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['US30Y'], name="30년물 국채금리",
                    line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7),
                    customdata=df['US30Y'].round(3),
                    hovertemplate="30년물 금리: %{customdata:.3f}%<extra></extra>"
                ), row=3, col=1, secondary_y=True)
            if 'US2Y' in df.columns:
                yield_spread = (df['TNX'] - df['US2Y']).round(3)
                fig.add_trace(go.Scatter(
                    x=hd_us, y=yield_spread, name="장단기금리차(10Y-2Y)",
                    line=dict(color='rgba(0, 0, 128, 0.7)', width=0.7),
                    customdata=yield_spread,
                    hovertemplate="장단기금리차(10Y-2Y): %{customdata:+.3f}%p<extra></extra>",
                    xaxis='x3', yaxis='y9'
                ))
                # 0선 기준선 (침체 역전 기준, Row 3 x3/y9)
                fig.add_shape(
                    type="line", xref="x3 domain", yref="y9",
                    x0=0, x1=1, y0=0, y1=0,
                    line=dict(color="gray", width=0.7, dash="dash"), row=3, col=1
                )

            # ── Row 4 (대체자산에서 이동): QQQ (주축 y7) vs 변동성(VIXEQ, VIX, VIXEQ-VIX, 보조축 y8) & SKEW (추가 보조축 y11) ──
            fig.add_trace(go.Scatter(
                x=hd_us, y=df['QQQ'], name="QQQ",
                mode='lines+markers',
                line=dict(color='rgba(0, 0, 0, 0.5)', width=2),
                marker=dict(size=1.5, color='white', line=dict(width=0.25, color='black')),
                hovertemplate="QQQ: %{y:,.2f}<extra></extra>",
                showlegend=False
            ), row=4, col=1, secondary_y=False)

            r4_vol_series = []
            if 'VIXEQ' in df.columns:
                r4_vol_series.append(df['VIXEQ'])
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['VIXEQ'], name="VIXEQ",
                    mode='lines', line=dict(color='rgba(255, 0, 0, 0.7)', width=0.7),
                    hovertemplate="VIXEQ: %{y:.2f}<extra></extra>", showlegend=False
                ), row=4, col=1, secondary_y=True)
            if 'VIX' in df.columns:
                r4_vol_series.append(df['VIX'])
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['VIX'], name="VIX",
                    mode='lines', line=dict(color='rgba(255, 255, 0, 0.7)', width=0.7),
                    hovertemplate="VIX: %{y:.2f}<extra></extra>", showlegend=False
                ), row=4, col=1, secondary_y=True)
            if 'VIXEQ' in df.columns and 'VIX' in df.columns:
                vix_diff_r4 = df['VIXEQ'] - df['VIX']
                r4_vol_series.append(vix_diff_r4)
                fig.add_trace(go.Scatter(
                    x=hd_us, y=vix_diff_r4, name="(VIXEQ-VIX)",
                    mode='lines', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7),
                    hovertemplate="(VIXEQ-VIX): %{y:.2f}<extra></extra>", showlegend=False
                ), row=4, col=1, secondary_y=True)

            r4_vol_lo, r4_vol_hi = _slice_bounds(r4_vol_series, 0, pad_pct=0.0) if r4_vol_series else (0.0, 80.0)
            r4_vol_band = qe.compute_pinned_band_axis(r4_vol_lo, r4_vol_hi, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)

            skew_band_r4 = qe.compute_pinned_band_axis(110.0, 185.0, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)
            if 'SKEW' in df.columns:
                sk_lo_r4, sk_hi_r4 = _slice_bounds([df['SKEW']], 0, pad_pct=0.0)
                skew_band_r4 = qe.compute_pinned_band_axis(sk_lo_r4, sk_hi_r4, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)
                fig.add_trace(go.Scatter(
                    x=hd_us, y=df['SKEW'], name="SKEW",
                    mode='lines', line=dict(color='rgba(0, 0, 128, 0.7)', width=0.7),
                    hovertemplate="SKEW: %{y:.2f}<extra></extra>",
                    xaxis='x4', yaxis='y11', showlegend=False
                ))

            # 보조축 28~98% 밴드 산출 (전체 기간 2020~현재 기준 -> 과거 구간 이동 시 잘림 0%!)
            bond_vals = [df[b_col].dropna() for b_col in ['IEF', 'SHY', 'TLT'] if b_col in df]
            if bond_vals:
                comb_b = pd.concat(bond_vals)
                r2_bond_band = qe.compute_pinned_band_axis(float(comb_b.min()), float(comb_b.max()), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)
            else:
                r2_bond_band = qe.compute_pinned_band_axis(70.0, 175.0, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)

            fed_all = fed_daily_bond['FED_RATE'].dropna() if 'FED_RATE' in fed_daily_bond.columns else pd.Series([0.0, 5.5])
            y10_fed_band = qe.compute_pinned_band_axis(0.0, max(float(fed_all.max()) if not fed_all.empty else 5.5, 1.0), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False, suffix="%")

            yield_vals = [df[y_col].dropna() for y_col in ['TNX', 'US2Y', 'US30Y'] if y_col in df]
            if yield_vals:
                comb_y = pd.concat(yield_vals)
                r3_yield_band = qe.compute_pinned_band_axis(float(comb_y.min()), float(comb_y.max()), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False, suffix="%")
            else:
                r3_yield_band = qe.compute_pinned_band_axis(0.0, 5.8, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False, suffix="%")

            if 'US2Y' in df.columns and 'TNX' in df.columns:
                spr_all = (df['TNX'] - df['US2Y']).dropna()
                y9_spr_band = qe.compute_pinned_band_axis(min(float(spr_all.min()), -0.1), max(float(spr_all.max()), 0.1), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False) if not spr_all.empty else qe.compute_pinned_band_axis(-1.2, 1.8, frac_lo=0.28, frac_hi=0.98, n_ticks=5)
            else:
                y9_spr_band = qe.compute_pinned_band_axis(-1.2, 1.8, frac_lo=0.28, frac_hi=0.98, n_ticks=5)

            _y9_bond_cfg = dict(
                overlaying='y5',
                anchor='x3',
                side='right',
                showticklabels=False,
                showline=False,
                mirror=False,
                showgrid=False,
                zeroline=False,
                **y9_spr_band,
            )
            _y10_bond_cfg = dict(
                overlaying='y3',
                anchor='x2',
                side='right',
                showticklabels=False,
                showline=False,
                mirror=False,
                showgrid=False,
                zeroline=False,
                **y10_fed_band,
            )
            _y11_bond_cfg = dict(
                overlaying='y7',
                anchor='x4',
                side='right',
                showticklabels=False,
                showline=False,
                mirror=False,
                showgrid=False,
                zeroline=False,
                **skew_band_r4,
            )

            layout_bond = COMMON_LAYOUT.copy()
            layout_bond.pop("shapes", None)
            fig.update_layout(
                **layout_bond,
                height=2560,
                showlegend=False,
                barmode='overlay',
                bargap=0,
                margin=dict(l=0, r=65, t=45, b=42),
                yaxis9=_y9_bond_cfg,
                yaxis10=_y10_bond_cfg,
                yaxis11=_y11_bond_cfg,
            )

            # Row 1: 한국 KRX 개장일(hd_kr_row1) 전용 / Row 2, 3, 4: 미국 개장일(hd_us) 연동 (상단 1~3행 X축 눈금 숨김으로 하단 제목 겹침 0건!)
            x_kw_k = dict(type='category', categoryorder='array', categoryarray=hd_kr_row1, showticklabels=False)
            if active_period_days and len(hd_kr_row1) > 0:
                x_kw_k['range'] = [start_i_krw, len(hd_kr_row1) - 1]
            fig.update_xaxes(**crosshair_xaxis(**x_kw_k), row=1, col=1)
            for r in (2, 3, 4):
                x_kw_u = dict(type='category', categoryorder='array', categoryarray=hd_us, showticklabels=(r == 4))
                if r in (2, 3):
                    x_kw_u['matches'] = 'x4'
                elif active_period_days and start_i_bond > 0:
                    x_kw_u['range'] = [start_i_bond, len(hd_us) - 1]
                fig.update_xaxes(**crosshair_xaxis(**x_kw_u), row=r, col=1)

            # 주축 가격 Y축: 선택 기간 최고~최저 꽉 채우기 (2% 여유) + 전 행 보조축: 전체 기간 28~98% 고정
            qqq_tight_b = qe.compute_tight_price_range(df_slice_b['QQQ'], pad_frac=0.02) if 'QQQ' in df_slice_b.columns else None
            fig.update_yaxes(**(crosshair_yaxis(range=kp_tight_b) if kp_tight_b else crosshair_yaxis()), row=1, col=1, secondary_y=False)
            fig.update_yaxes(**crosshair_yaxis(**r1_krw_band), row=1, col=1, secondary_y=True)
            fig.update_yaxes(**(crosshair_yaxis(range=qqq_tight_b) if qqq_tight_b else crosshair_yaxis()), row=2, col=1, secondary_y=False)
            fig.update_yaxes(**crosshair_yaxis(**r2_bond_band), row=2, col=1, secondary_y=True)
            fig.update_yaxes(**(crosshair_yaxis(range=qqq_tight_b) if qqq_tight_b else crosshair_yaxis()), row=3, col=1, secondary_y=False)
            fig.update_yaxes(**crosshair_yaxis(**r3_yield_band), row=3, col=1, secondary_y=True)
            fig.update_yaxes(**(crosshair_yaxis(range=qqq_tight_b) if qqq_tight_b else crosshair_yaxis()), row=4, col=1, secondary_y=False)
            fig.update_yaxes(**crosshair_yaxis(**r4_vol_band), row=4, col=1, secondary_y=True)

            fig.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            # 오른쪽 돌출 추가 보조축(yaxis9, yaxis10, yaxis11) 선·눈금 제거
            fig.update_layout(yaxis9=_y9_bond_cfg, yaxis10=_y10_bond_cfg, yaxis11=_y11_bond_cfg)
            fig.update_annotations(font_size=10, yshift=8, yanchor='bottom')

            # Row 1 로그 환율 슬로프합 저점(28~63%, 7색·파란테두리)·고점(63~98%, 7색·빨간테두리) 감지막대 (fill 0.30 · 테두리 0.15 연동, 감지표·검증결과표 미표시)
            if krw_bot_stage_conds:
                qe.add_detection_bars_to_chart(
                    fig, hd_kr_row1, krw_bot_stage_conds, get_color_hover, row=1,
                    base_frac=0.28, top_frac=0.63, preserve_alpha=False,
                    border_color=qe.BOT_ACCENT_RGBA, signal_prefix="[환율 저점] ", carrier_name="환율저점감지",
                )
            if krw_top_stage_conds:
                qe.add_detection_bars_to_chart(
                    fig, hd_kr_row1, krw_top_stage_conds, get_color_hover, row=1,
                    base_frac=0.63, top_frac=0.98, preserve_alpha=False,
                    border_color=qe.TOP_ACCENT_RGBA, signal_prefix="[환율 고점] ", carrier_name="환율고점감지",
                )

            # Row 1: KOSPI 실제 개장일 거래량 (0~28%, 공백 0건!) / Row 2, 3, 4: QQQ 거래량 (0~28%)
            if has_krw_row1 and not df_kr_chart.empty and 'KOSPI_Volume' in df_kr_chart.columns:
                qe.add_custom_volume_series_to_chart(fig, hd_kr_row1, df_kr_chart['KOSPI_Volume'].values, row=1, start_idx=start_i_krw, max_frac=0.28, name="KOSPI 거래량")
            if 'QQQ_Volume' in df.columns:
                qe.add_custom_volume_series_to_chart(fig, hd_us, df['QQQ_Volume'].values, row=2, start_idx=start_i_bond, max_frac=0.28, name="QQQ 거래량")
                qe.add_custom_volume_series_to_chart(fig, hd_us, df['QQQ_Volume'].values, row=3, start_idx=start_i_bond, max_frac=0.28, name="QQQ 거래량")
                qe.add_custom_volume_series_to_chart(fig, hd_us, df['QQQ_Volume'].values, row=4, start_idx=start_i_bond, max_frac=0.28, name="QQQ 거래량")

            st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG)

            # ──────────────────────────────────────────────────────────
            # ── 3. 차트 하단 변동성·스큐 설명 (원달러환율 감지표·검증결과표 미표시) ──
            # ──────────────────────────────────────────────────────────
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

        else:
            st.info("데이터가 부족합니다.")

    # ── 소분류 4: 메모리 ──
    with sub_tabs[4]:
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
        
                has_kr_mem = (not df_kr.empty) and isinstance(df_kr.index, pd.DatetimeIndex) and ('KOSPI' in df_kr.columns)
                dxi_series = dram_data.get('index', {}).get('series', {})
                if dxi_series and 'd' in dxi_series and 'v' in dxi_series:
                    dxi_dates = []
                    kospi_vals = []
                    dxi_vals = []
                    for dt_str, val in zip(dxi_series['d'], dxi_series['v']):
                        try:
                            dt = pd.to_datetime(dt_str)
                            if has_kr_mem and dt in df_kr.index:
                                dxi_dates.append(dt)
                                k_val = df_kr.loc[dt, 'KOSPI']
                                kospi_vals.append(k_val.mean() if isinstance(k_val, pd.Series) else k_val)
                                dxi_vals.append(val)
                            elif not has_kr_mem:
                                dxi_dates.append(dt)
                                kospi_vals.append(np.nan)
                                dxi_vals.append(val)
                        except Exception:
                            pass
                    
                    # DXI data extracted for fig_mem (moved below)
        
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
                if has_kr_mem:
                    df1_kr = df_kr[(df_kr.index >= five_years_ago_kr) & (df_kr.index.weekday < 5)].copy()
                    if 'KOSPI_Volume' in df1_kr.columns:
                        _kvm_chk = pd.to_numeric(df1_kr['KOSPI_Volume'], errors='coerce')
                        if (_kvm_chk > 0).sum() > 200:
                            df1_kr = df1_kr[_kvm_chk > 0]
                else:
                    df1_kr = pd.DataFrame(columns=['KOSPI'], index=pd.DatetimeIndex([]))
        
                year_prefix = as_of[:4] if as_of else "2026"
                kospi_prices_for_etf = []
                for d_str in etf_series.get('d', []):
                    target_dt = pd.to_datetime(f"{year_prefix}-{d_str}")
                    if has_kr_mem and target_dt in df1_kr.index:
                        kospi_prices_for_etf.append(df1_kr.loc[target_dt, 'KOSPI'])
                    elif has_kr_mem:
                        avail_dates = df1_kr.index[df1_kr.index <= target_dt]
                        if not avail_dates.empty:
                            kospi_prices_for_etf.append(df1_kr.loc[avail_dates[-1], 'KOSPI'])
                        else:
                            kospi_prices_for_etf.append(None)
                    else:
                        kospi_prices_for_etf.append(None)
        
                if active_period_days:
                    start_date = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                else:
                    start_date = pd.to_datetime('2025-01-01')
            
                df_filtered = df1_kr[df1_kr.index >= start_date] if has_kr_mem else df1_kr
                if not df_filtered.empty and 'KOSPI' in df_filtered.columns:
                    kospi_y_range = qe.compute_tight_price_range(df_filtered['KOSPI'], pad_frac=0.02)
                else:
                    kospi_y_range = None
    
                # 1) 개요 (Overview)
                st.markdown("##### 메모리 차트")
        
                # ★ 실제 KOSPI 개장일만 X축으로 사용 (주말 1일·휴장일 혼입에 따른 거래량 0 공백 원천 제거!)
                start_date_2020 = pd.to_datetime('2020-01-01')
                monthly_dates = [pd.to_datetime(m + "-01") for m in dr_m.get('m', []) if pd.to_datetime(m + "-01") >= start_date_2020]
                customs_dates = [pd.to_datetime(m + "-01") for m in dr_c.get('m', []) if pd.to_datetime(m + "-01") >= start_date_2020]
                dr_m_vals = [v for m, v in zip(dr_m.get('m', []), dr_m.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]
                na_m_vals = [v for m, v in zip(na_m.get('m', []), na_m.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]
                dr_c_vals = [v for m, v in zip(dr_c.get('m', []), dr_c.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]
                na_c_vals = [v for m, v in zip(na_c.get('m', []), na_c.get('v', [])) if pd.to_datetime(m + "-01") >= start_date_2020]

                parsed_spot_dict = {}
                fallback_dates = set(monthly_dates) | set(customs_dates)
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
                                fallback_dates.add(d_obj)
                        parsed_spot_dict[tid] = (parsed, parsed_v)

                if has_kr_mem and not df1_kr.empty:
                    sorted_dates = sorted(list(df1_kr.index))
                else:
                    sorted_dates = sorted(list(fallback_dates))
                hd_mem = [fmt_date_kor(d) for d in sorted_dates]
                _sd_idx = pd.DatetimeIndex(sorted_dates)

                def _snap_dates_to_open_hd(d_list, v_list):
                    """Map each real observation date to the nearest actual KOSPI open trading day (0 phantom 0-volume gaps)."""
                    if not d_list or len(_sd_idx) == 0:
                        return [], []
                    snapped = {}
                    for d_raw, val_raw in zip(d_list, v_list):
                        ts_r = pd.Timestamp(d_raw)
                        pos = int(_sd_idx.searchsorted(ts_r))
                        if pos >= len(_sd_idx):
                            pos = len(_sd_idx) - 1
                        snapped[pos] = val_raw
                    ks = sorted(snapped.keys())
                    return [hd_mem[k] for k in ks], [snapped[k] for k in ks]

                # Determine initial range indices based on active_period_days or 2025-01-01
                if active_period_days:
                    target_start = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                else:
                    target_start = pd.to_datetime('2025-01-01')

                detected_indices = [i for i, d in enumerate(sorted_dates) if d >= target_start]
                initial_x_range_idx = [detected_indices[0], len(sorted_dates) - 1] if detected_indices else [0, max(0, len(sorted_dates) - 1)]

                titles = ["DXI 지수 vs KOSPI", "Overview: KOSPI vs DRAM/NAND Monthly Price (2020~)"] + [grp[1] for grp in spot_groups]
                total_rows = 2 + len(spot_groups)
                fig_mem = make_subplots(
                    rows=total_rows, cols=1,
                    shared_xaxes=True, vertical_spacing=(round(42.0 / max(640, total_rows * 640), 4) if total_rows > 1 else 0.0),
                    subplot_titles=titles,
                    specs=[[{"secondary_y": True}]] * total_rows
                )

                # 0) DXI Row
                if 'dxi_dates' in locals() and dxi_dates:
                    hd_dxi_kp, kv_dxi = _snap_dates_to_open_hd(dxi_dates, kospi_vals)
                    hd_dxi_v, dv_dxi = _snap_dates_to_open_hd(dxi_dates, dxi_vals)
                    fig_mem.add_trace(go.Scatter(
                        x=hd_dxi_kp, y=kv_dxi, name='KOSPI',
                        mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                        hovertemplate='KOSPI: %{y:.2f}<extra></extra>', showlegend=False
                    ), row=1, col=1, secondary_y=False)
                    fig_mem.add_trace(go.Scatter(
                        x=hd_dxi_v, y=dv_dxi, name='DXI 지수', mode='lines', line=dict(color='rgba(213, 0, 0, 0.95)', width=1),
                        hovertemplate='DXI 지수: %{y:.2f}<extra></extra>', showlegend=False
                    ), row=1, col=1, secondary_y=True)

                # 1) Overview Row
                kospi_hd = [fmt_date_kor(d) for d in df1_kr.index if d >= start_date_2020] if has_kr_mem else []
                df1_kr_overview = df1_kr[df1_kr.index >= start_date_2020] if has_kr_mem else df1_kr
                if has_kr_mem and not df1_kr_overview.empty:
                    fig_mem.add_trace(go.Scatter(
                        x=kospi_hd, y=df1_kr_overview['KOSPI'], name='KOSPI 지수',
                        mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                        hovertemplate='KOSPI: %{y:.2f}<extra></extra>'
                    ), row=2, col=1, secondary_y=False)

                m_hd_dr, dr_m_snap = _snap_dates_to_open_hd(monthly_dates, dr_m_vals)
                m_hd_na, na_m_snap = _snap_dates_to_open_hd(monthly_dates, na_m_vals)
                fig_mem.add_trace(go.Scatter(
                    x=m_hd_dr, y=dr_m_snap, name='DRAM 현물 ($)', mode='lines', line=dict(color='rgba(213, 0, 0, 0.95)', width=1),
                    hovertemplate='DRAM 현물: $%{y:.2f}<extra></extra>'
                ), row=2, col=1, secondary_y=True)
                fig_mem.add_trace(go.Scatter(
                    x=m_hd_na, y=na_m_snap, name='NAND 웨이퍼 ($)', mode='lines', line=dict(color='rgba(235, 170, 0, 0.95)', width=1),
                    hovertemplate='NAND 웨이퍼: $%{y:.2f}<extra></extra>'
                ), row=2, col=1, secondary_y=True)

                c_hd_dr, dr_c_snap = _snap_dates_to_open_hd(customs_dates, dr_c_vals)
                c_hd_na, na_c_snap = _snap_dates_to_open_hd(customs_dates, na_c_vals)
                fig_mem.add_trace(go.Scatter(
                    x=c_hd_dr, y=dr_c_snap, name='수출 DRAM (k$/kg)', mode='lines', line=dict(color='rgba(0, 128, 0, 0.8)', width=1),
                    hovertemplate='수출 DRAM: %{y:.2f}k/kg<extra></extra>'
                ), row=2, col=1, secondary_y=True)
                fig_mem.add_trace(go.Scatter(
                    x=c_hd_na, y=na_c_snap, name='수출 NAND (k$/kg)', mode='lines', line=dict(color='rgba(0, 0, 128, 0.8)', width=1),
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
                                    p_hd, p_snap = _snap_dates_to_open_hd(p_dates, p_vals)
                                    col_use = nand_overview_colors[nand_overview_idx % len(nand_overview_colors)]
                                    nand_overview_idx += 1
                                    fig_mem.add_trace(go.Scatter(
                                        x=p_hd, y=p_snap, name=f'NAND/Card ({item_lbl})', mode='lines',
                                        line=dict(color=col_use, width=0.7),
                                        hovertemplate=f'{item_lbl}: $%{{y:.3f}}<extra></extra>', showlegend=False
                                    ), row=2, col=1, secondary_y=True)

                # 2) 6 Spot Group Rows
                colors = ['#ff5b5b', '#3b82f6', '#d99a2b', '#10b981', '#8b5cf6', '#f43f5e', '#f59e0b', '#06b6d4', '#6366f1']
                for idx, grp in enumerate(spot_groups):
                    row_idx = idx + 3

                    # KOSPI on left
                    if has_kr_mem and not df1_kr.empty:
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
                        s_hd, s_snap = _snap_dates_to_open_hd(parsed_dates, spot_v)
                        c = colors[c_idx % len(colors)]

                        mem_palette = ['rgba(213, 0, 0, 0.95)', 'rgba(235, 170, 0, 0.95)', 'rgba(0, 128, 0, 0.8)', 'rgba(0, 0, 128, 0.8)', 'rgba(128, 0, 128, 0.8)', 'rgba(165, 42, 42, 0.8)', 'rgba(135, 206, 235, 0.8)']
                        fig_mem.add_trace(go.Scatter(
                            x=s_hd, y=s_snap, name=item_name, mode='lines', line=dict(color=mem_palette[c_idx % len(mem_palette)], width=1),
                            hovertemplate=f'{item_name}: %{{y:.3f}}<extra></extra>', showlegend=False
                        ), row=row_idx, col=1, secondary_y=True)

                mem_sec_vals_by_row = {r_i: [] for r_i in range(1, total_rows + 1)}
                # 전체 보유 기간(2020~현재) 기준으로 28~98% 밴드 고정 (과거 구간 스크롤 시 잘림 0%!)
                if 'dxi_dates' in locals() and dxi_dates:
                    mem_sec_vals_by_row[1].extend([float(v) for v in dxi_vals if pd.notna(v)])
                for v_list in (dr_m_vals, na_m_vals, dr_c_vals, na_c_vals):
                    mem_sec_vals_by_row[2].extend([float(v) for v in v_list if pd.notna(v)])
                for grp in spot_groups:
                    grp_title_chk = str(grp[1]) if len(grp) > 1 else ""
                    if any(k in grp_title_chk.upper() for k in ['NAND', 'FLASH', 'MEMORY CARD', 'SSD', 'EMMC']):
                        for r_item in grp[2][:3]:
                            tid_v2 = r_item[3]
                            if tid_v2 in parsed_spot_dict:
                                mem_sec_vals_by_row[2].extend([float(v) for v in parsed_spot_dict[tid_v2][1] if pd.notna(v)])
                for idx, grp in enumerate(spot_groups):
                    r_i = idx + 3
                    for row_g in grp[2]:
                        tid_g = row_g[3]
                        if tid_g in parsed_spot_dict:
                            mem_sec_vals_by_row[r_i].extend([float(v) for v in parsed_spot_dict[tid_g][1] if pd.notna(v)])

                fig_mem.update_layout(
                    **COMMON_LAYOUT,
                    height=max(640, total_rows * 640),
                    margin=dict(l=0, r=65, t=42, b=42),
                    showlegend=False,
                    barmode='overlay',
                    bargap=0,
                )

                for i in range(1, total_rows + 1):
                    fig_mem.update_xaxes(type='category', categoryorder='array', categoryarray=hd_mem, **crosshair_xaxis(), row=i, col=1)
                    if kospi_y_range:
                        fig_mem.update_yaxes(title_text="", range=kospi_y_range, **crosshair_yaxis(), secondary_y=False, row=i, col=1)
                    else:
                        fig_mem.update_yaxes(title_text="", **crosshair_yaxis(), secondary_y=False, row=i, col=1)
                    s_vals_i = mem_sec_vals_by_row.get(i, [])
                    if s_vals_i:
                        sec_band_i = qe.compute_pinned_band_axis(min(s_vals_i), max(s_vals_i), frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False)
                        fig_mem.update_yaxes(title_text="", **crosshair_yaxis(**sec_band_i), secondary_y=True, row=i, col=1)
                    else:
                        fig_mem.update_yaxes(title_text="", **crosshair_yaxis(), secondary_y=True, row=i, col=1)

                fig_mem.update_xaxes(range=initial_x_range_idx, row=total_rows, col=1)
                fig_mem.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
                fig_mem.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
                fig_mem.update_annotations(font_size=10, yshift=8, yanchor='bottom')

                # 모든 메모리 행에 KOSPI 실제 개장일 거래량 막대 추가 (0~28%, 공백 0건!)
                if has_kr_mem and 'KOSPI_Volume' in df1_kr.columns and sorted_dates:
                    kv_mem = df1_kr['KOSPI_Volume'].reindex(pd.DatetimeIndex(sorted_dates)).fillna(0.0).values
                    start_i_mem = initial_x_range_idx[0] if initial_x_range_idx else 0
                    for r_m in range(1, total_rows + 1):
                        qe.add_custom_volume_series_to_chart(fig_mem, hd_mem, kv_mem, row=r_m, start_idx=start_i_mem, max_frac=0.28, name="KOSPI 거래량")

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
    




def _render_asset_6subtabs(asset_col, prefix):
    """Render 6 unified Bottom+Top sub-tabs for QQQ or SOXX lazily (only active sub-tab renders)."""
    sub_tabs = _make_lazy_tabs(
        st, ['7대지표', '공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'],
        key=f"us_sub_tabs_{prefix}_v6",
    )
    df_src, bot_suite, top_suite = _get_asset_suite(asset_col)
    if df_src.empty or bot_suite is None or top_suite is None:
        return
    with sub_tabs[0]:
        if _is_tab_open(sub_tabs[0]):
            _render_dual_7cat_score_tab(df_src, asset_col, bot_suite, top_suite, f"dual_7cat_{prefix}_v600")
    with sub_tabs[1]:
        if _is_tab_open(sub_tabs[1]):
            _render_dual_panic_tab(df_src, asset_col, bot_suite, top_suite, f"dual_panic_{prefix}_v600", show_crash_events=True)
    with sub_tabs[2]:
        if _is_tab_open(sub_tabs[2]):
            _render_dual_slope_or_angle_tab(df_src, asset_col, bot_suite, top_suite, "2_slope", f"dual_slope_{prefix}_v600")
    with sub_tabs[3]:
        if _is_tab_open(sub_tabs[3]):
            _render_dual_slope_or_angle_tab(df_src, asset_col, bot_suite, top_suite, "3_angle", f"dual_angle_{prefix}_v600")
    with sub_tabs[4]:
        if _is_tab_open(sub_tabs[4]):
            _render_dual_multi_tab(df_src, asset_col, bot_suite, top_suite, f"dual_multi_{prefix}_v600")
    with sub_tabs[5]:
        if _is_tab_open(sub_tabs[5]):
            _render_dual_combo_tab(df_src, asset_col, bot_suite, top_suite, f"dual_combo_{prefix}_v600")


def _render_dual_org_test_tab(df_asset, asset_col, bot_suite, top_suite, key_prefix):
    """
    지표합산 하위 통합 탭 (QQQ 합산 / SOXX 합산):
    - 36개 정예 실데이터 로그스케일 세부지표 저점·고점 합산 점수 (각 252점 만점) 단일 통합 차트
    - 상단 통합 신호표 + 중단 단일 통합 차트(저점 28~63% 파란 · 고점 63~98% 빨간 · 점수선·거래량 0~28%)
    - 하단 저점·고점 통합 검증결과표 + 저점·고점 통합 36개 세부지표 임계값표
    """
    sb_sub, sb_36 = bot_suite[0], bot_suite[1]
    st_sub, st_36 = top_suite[0], top_suite[1]
    num_rows = len(sb_sub)
    max_total_pts = num_rows * 7
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_asset, asset_col)

    # 1) 상단 저점·고점 통합 색깔 감지신호표 (최근 100개)
    _render_dual_signal_table(
        df_asset,
        sb_36["score_arr"], sb_36["stage_arr"],
        st_36["score_arr"], st_36["stage_arr"],
        f"📊 {asset_col} {num_rows}개 정예 세부지표 점수합산({max_total_pts}점 만점) 저점·고점 통합 신호 (최근 100개)",
        row_label="점수", fmt_fn=lambda v: f"{int(round(v))}점",
    )

    # 2) 36개 정예 세부지표 저점·고점 통합 단일 차트
    fig_sc = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {num_rows}개 세부지표 점수합산 저점(28~63%)·고점(63~98%) 통합 ({max_total_pts}점 만점)",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig_sc, df_asset, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig_sc.add_trace(
        go.Scatter(
            x=hd_all, y=df_asset[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_asset, active_regime_mode),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}} | %{{customdata}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )
    fig_sc.add_trace(
        go.Scatter(
            x=hd_all, y=sb_36["score_series"], name=f"{num_rows}개 저점 점수합",
            line=dict(color=qe.SCORE_BOT_RGBA, width=1.05),
            showlegend=False, hovertemplate=f"{num_rows}개 저점 점수합: %{{y:.0f}}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )
    fig_sc.add_trace(
        go.Scatter(
            x=hd_all, y=st_36["score_series"], name=f"{num_rows}개 고점 점수합",
            line=dict(color=qe.SCORE_TOP_RGBA, width=1.05),
            showlegend=False, hovertemplate=f"{num_rows}개 고점 점수합: %{{y:.0f}}점<extra></extra>",
        ),
        row=1, col=1, secondary_y=True,
    )

    lo_sc, hi_sc = _slice_bounds([sb_36["score_series"], st_36["score_series"]], 0, floor_val=0.0, pad_pct=0.0)
    y2_sc = qe.compute_pinned_band_axis(lo_sc, max(1.0, hi_sc), frac_lo=0.0, frac_hi=0.28, n_ticks=4, is_int=True)
    _finalize_standard_chart(
        fig_sc, df_asset, hd_all, asset_col, start_i, x_range, y_range,
        y2_band=y2_sc,
        bot_stage_conds=sb_36["stage_conds"],
        top_stage_conds=st_36["stage_conds"],
        y2_ticks=True, height=640, t_margin=34,
        top_score_series=st_36["score_series"],
    )
    st.plotly_chart(fig_sc, use_container_width=True, config=COMMON_CONFIG, key=f"{key_prefix}_dual_score{num_rows}_v600")
    _render_chart_regime_mode_bar(f"{key_prefix}_dual_score{num_rows}_v600", asset_col)

    # 3) 하단 저점·고점 통합 검증결과표
    _render_dual_stats_table(
        sb_36["stats_list"], st_36["stats_list"],
        f"{num_rows}개 정예 세부지표 가중 점수합산 저점·고점 검증결과 [{active_regime_mode}] ({_gt_basis_label(asset_col)})",
    )

    # 4) 탭 최하단: 저점·고점 36개 세부지표 이름·조건식·가중치·단계별 임계값 통합표 (국면별 구분 표시)
    rows_36_bot = [
        _build_cat_summary_row("합산", f"{asset_col} 저점 {num_rows}개 정예 세부지표 가중총합 [{active_regime_mode}] (만점 {max_total_pts}점)", f"{num_rows}개 국면전용 세부지표 가중 단계점수(0.5~2.0배, 합 36.0) · B안 피크집중", sb_36["thresholds"], is_int=True)
    ] + [
        _build_sub_spec_row(s, "bottom")
        for s in sb_sub
    ]
    rows_36_top = [
        _build_cat_summary_row("합산", f"{asset_col} 고점 {num_rows}개 정예 세부지표 가중총합 [{active_regime_mode}] (만점 {max_total_pts}점)", f"{num_rows}개 국면전용 세부지표 가중 단계점수(0.5~2.0배, 합 36.0) · B안 피크집중", st_36["thresholds"], is_int=True)
    ] + [
        _build_sub_spec_row(s, "top")
        for s in st_sub
    ]
    _render_dual_indicator_spec_expander(
        f"{asset_col} 저점·고점 {num_rows}개 정예 세부지표 이름·조건식·가중치·단계별 임계값 전체 보기",
        rows_36_bot,
        rows_36_top,
        _get_ma_filter_desc(asset_col, "bottom"),
        _get_ma_filter_desc(asset_col, "top"),
    )


def _render_user_gt_zones_tab(df_asset, asset_col, bot_suite, top_suite, key_prefix):
    """
    지표합산 하위 기준 기간 시각화 탭 (QQQ저점고점 / SOXX저점고점):
    - 엑셀 스크린샷 기준 정밀 보정된 저점·고점 기준 기간(2020.01~2026.12) + 이후 자동 스윙반전 기준 기간을
      저점 28~63% 하늘색 막대그래프(투명도 70%), 고점 63~98% 분홍색 막대그래프(투명도 70%)로 시각화
    - 하단 접힘 표에서 각 기준 기간별 시작·종료일, 거래일수, 최저/최고가, 신규 36지표 최고 감지단계 대조 제공
    """
    gt_bot, gt_top = qe.compute_swing_ground_truth(df_asset, asset_col)
    b_arr = gt_bot.values.astype(bool)
    t_arr = gt_top.values.astype(bool)
    hd_all, start_i, x_range, y_range, _ = _get_period_slice_and_y(df_asset, asset_col)

    def _extract_spans(mask_bool):
        spans = []
        i = 0
        n = len(mask_bool)
        while i < n:
            if mask_bool[i]:
                j = i
                while j + 1 < n and mask_bool[j + 1]:
                    j += 1
                spans.append((i, j))
                i = j + 1
            else:
                i += 1
        return spans

    bot_spans = _extract_spans(b_arr)
    top_spans = _extract_spans(t_arr)

    _gt_tag = "10일전 기준 (41일 로컬±3% · 252일 DD≥5%/RU≥10%)" if getattr(qe, "ACTIVE_GT_MODE", "legacy_10d") == "legacy_10d" else "설정 기준"
    st.markdown(
        f"<div style='font-size:0.68rem;color:#1F4E79;font-weight:700;line-height:1.35;padding:2px 0 4px 0;margin:0 0 2px 0;'>"
        f"🎯 {asset_col} {_gt_tag} — "
        f"<span style='background:{qe.USER_GT_BOT_RGBA};padding:1px 5px;border-radius:3px;color:#111;'>🩵 저점 28~63% ({len(bot_spans)}개 구간 · {int(b_arr.sum())}일)</span> &nbsp; "
        f"<span style='background:{qe.USER_GT_TOP_RGBA};padding:1px 5px;border-radius:3px;color:#111;'>🩷 고점 63~98% ({len(top_spans)}개 구간 · {int(t_arr.sum())}일)</span>"
        f"</div>",
        unsafe_allow_html=True,
    )

    fig_gt = make_subplots(
        rows=1, cols=1,
        subplot_titles=(f"{asset_col} {_gt_tag} 저점(하늘색 28~63%) · 고점(분홍색 63~98%) 기간 [투명도 70%]",),
        specs=[[{"secondary_y": True}]],
    )
    add_ma_lines_to_chart(fig_gt, df_asset, asset_col, hd_all, row=1, col=1, secondary_y=False)
    fig_gt.add_trace(
        go.Scatter(
            x=hd_all, y=df_asset[asset_col], name=asset_col, mode="lines+markers",
            line=dict(color="rgba(0, 0, 0, 0.5)", width=2),
            marker=dict(symbol="circle", color="white", size=1.5, line=dict(color="black", width=0.25)),
            customdata=_build_regime_hover_labels(df_asset, active_regime_mode),
            showlegend=False, hovertemplate=f"{asset_col}: %{{y:.2f}} | %{{customdata}}<extra></extra>",
        ),
        row=1, col=1, secondary_y=False,
    )

    bot_gt_conds = [(b_arr, qe.USER_GT_BOT_RGBA, "#00B0FF", "저점 기준 기간")]
    top_gt_conds = [(t_arr, qe.USER_GT_TOP_RGBA, "#FF69B4", "고점 기준 기간")]
    _finalize_standard_chart(
        fig_gt, df_asset, hd_all, asset_col, start_i, x_range, y_range,
        bot_stage_conds=bot_gt_conds,
        top_stage_conds=top_gt_conds,
        y2_ticks=False, height=640, t_margin=34,
    )
    st.plotly_chart(fig_gt, use_container_width=True, config=COMMON_CONFIG, key=f"{key_prefix}_user_gt_zones_v600")
    _render_chart_regime_mode_bar(f"{key_prefix}_user_gt_zones_v600", asset_col)

    # Collapsed reference table comparing every classified span against new V3 36-indicator detection stage
    sb_36 = bot_suite[1]
    st_36 = top_suite[1]
    b_stage = np.asarray(sb_36["stage_arr"], dtype=int)
    b_score = np.asarray(sb_36["score_arr"], dtype=float)
    t_stage = np.asarray(st_36["stage_arr"], dtype=int)
    t_score = np.asarray(st_36["score_arr"], dtype=float)
    px_arr = pd.to_numeric(df_asset[asset_col], errors="coerce").values
    dt_idx = df_asset.index
    n_tot = len(df_asset)

    TH_H = "border:1px solid #555;padding:4px 6px;text-align:center;vertical-align:middle;background:#1F4E79;color:white;white-space:nowrap;font-size:0.72rem;"
    TD_B = "padding:4px 6px;text-align:center;vertical-align:middle;font-size:0.72rem;white-space:nowrap;"

    def _build_zone_rows(spans, is_bot):
        out = []
        n_sp = len(spans)
        st_arr = b_stage if is_bot else t_stage
        sc_arr = b_score if is_bot else t_score
        grp_bg = qe.BOT_ACCENT_RGBA if is_bot else qe.TOP_ACCENT_RGBA
        grp_lbl = "저점" if is_bot else "고점"
        row_cls = "bot-row" if is_bot else "top-row"
        pfx = "B" if is_bot else "T"
        for k, (i0, i1) in enumerate(spans):
            grp_td = (
                f"<td rowspan='{n_sp}' style='background:{grp_bg};color:#111111;font-weight:bold;{TD_B}'>{grp_lbl}</td>"
                if k == 0 else ""
            )
            s_dt = dt_idx[i0].strftime("%Y-%m-%d")
            e_dt = dt_idx[i1].strftime("%Y-%m-%d")
            days_cnt = i1 - i0 + 1
            seg_px = px_arr[i0 : i1 + 1]
            ext_rel = int(np.argmin(seg_px)) if is_bot else int(np.argmax(seg_px))
            ext_val = float(seg_px[ext_rel])
            ext_dt = dt_idx[i0 + ext_rel].strftime("%Y-%m-%d")
            w0, w1 = max(0, i0 - 2), min(n_tot, i1 + 3)
            mx_st = int(np.max(st_arr[w0:w1])) if w1 > w0 else 0
            mx_sc = float(np.max(sc_arr[w0:w1])) if w1 > w0 else 0.0
            if mx_st >= 1:
                st_bg = qe.STAGE_FILL_RGBA.get(mx_st, "rgba(213, 0, 0, 0.30)")
                st_nm = qe.STAGE_NAMES.get(mx_st, f"{mx_st}단계")
                st_cell = f"<td style='background:{st_bg};color:#111111;font-weight:bold;{TD_B}'>{mx_st}단계({st_nm}) · {int(round(mx_sc))}점</td>"
            else:
                st_cell = f"<td style='color:#777;{TD_B}'>미감지 ({int(round(mx_sc))}점)</td>"
            out.append(
                f"<tr class='{row_cls}'>{grp_td}"
                f"<td style='{TD_B}'>{pfx}{k + 1:02d}</td>"
                f"<td style='{TD_B}'>{s_dt} ~ {e_dt}</td>"
                f"<td style='{TD_B}'>{days_cnt}일</td>"
                f"<td style='{TD_B}'>{ext_val:,.2f} ({ext_dt})</td>"
                f"{st_cell}</tr>"
            )
        return out

    rows_all = _build_zone_rows(bot_spans, True)
    rows_all.append("<tr class='dual-sep-row'><td colspan='6'></td></tr>")
    rows_all.extend(_build_zone_rows(top_spans, False))

    with st.expander(f"📋 {asset_col} 설정된 저점·고점 기준 기간 전체 목록 및 신규 36지표 최고 감지단계 대조 ({len(bot_spans)}개 저점 · {len(top_spans)}개 고점)", expanded=False):
        tbl_html = (
            f"<div style='overflow-x:auto;padding-top:4px;'>"
            f"<table class='dual-tbl' style='width:100%;text-align:center;vertical-align:middle;'>"
            f"<thead><tr>"
            f"<th style='{TH_H}'>구분</th>"
            f"<th style='{TH_H}'>순번</th>"
            f"<th style='{TH_H}'>설정 기준 기간</th>"
            f"<th style='{TH_H}'>거래일수</th>"
            f"<th style='{TH_H}'>구간 최저/최고가 (일자)</th>"
            f"<th style='{TH_H}'>신규 36지표 최고 감지단계 (±2일)</th>"
            f"</tr></thead><tbody>{''.join(rows_all)}</tbody></table></div>"
        )
        st.markdown(tbl_html, unsafe_allow_html=True)


def render_indicator_test_and_desc_us():
    """지표합산 하위 4개 통합 탭 (QQQ 합산 · SOXX 합산 · QQQ저점고점 · SOXX저점고점) 지연 렌더링."""
    org_sub_tabs = _make_lazy_tabs(
        st, ["QQQ 합산", "SOXX 합산", "QQQ저점고점", "SOXX저점고점"],
        key="us_org_sub_tabs_v6",
    )
    with org_sub_tabs[0]:
        if _is_tab_open(org_sub_tabs[0]):
            _df_q, _sb_q, _st_q = _get_asset_suite("QQQ")
            _render_dual_org_test_tab(_df_q, "QQQ", _sb_q, _st_q, "tab_org_qqq_dual")
    with org_sub_tabs[1]:
        if _is_tab_open(org_sub_tabs[1]):
            _df_s, _sb_s, _st_s = _get_asset_suite("SOXX")
            _render_dual_org_test_tab(_df_s, "SOXX", _sb_s, _st_s, "tab_org_soxx_dual")
    with org_sub_tabs[2]:
        if _is_tab_open(org_sub_tabs[2]):
            _df_q, _sb_q, _st_q = _get_asset_suite("QQQ")
            _render_user_gt_zones_tab(_df_q, "QQQ", _sb_q, _st_q, "tab_gt_qqq")
    with org_sub_tabs[3]:
        if _is_tab_open(org_sub_tabs[3]):
            _df_s, _sb_s, _st_s = _get_asset_suite("SOXX")
            _render_user_gt_zones_tab(_df_s, "SOXX", _sb_s, _st_s, "tab_gt_soxx")


target_asset = "SOXX" if selected_country == "SOXX" else "QQQ"

if selected_country == "모니터링":
    with main_ui:
        render_monitoring()
    st.stop()


def _render_us_regime_footer():
    """
    Site-Bottom Collapsed Lazy Regime Classification Criteria Table (Rule 8 centered).
    (펼칠 때만 3대 자산 분포 및 7일 예측 비교표를 계산해 초기 로딩·모드 전환 시 부하 0ms)
    """
    exp_footer = _make_lazy_expander(
        "📋 시장 국면(상승 · 하락 · 횡보 · 공통) 자동 분류 조건 및 산출 기준 보기",
        key="us_regime_footer_exp_v6",
        expanded=False,
    )
    if not _is_tab_open(exp_footer):
        return

    _cut20 = pd.to_datetime('2020-01-01')
    _df_q_f = _get_raw_asset_df("QQQ")
    _df_s_f = _get_raw_asset_df("SOXX")
    _df_d_f = _get_raw_asset_df("PORT_DEF_50_25_25")
    _df_q20 = _df_q_f.loc[_df_q_f.index >= _cut20] if isinstance(_df_q_f, pd.DataFrame) and not _df_q_f.empty else pd.DataFrame()
    _df_s20 = _df_s_f.loc[_df_s_f.index >= _cut20] if isinstance(_df_s_f, pd.DataFrame) and not _df_s_f.empty else pd.DataFrame()
    _df_d20 = _df_d_f.loc[_df_d_f.index >= _cut20] if isinstance(_df_d_f, pd.DataFrame) and not _df_d_f.empty else pd.DataFrame()

    def _dist_txt(df_x, reg_name):
        if not isinstance(df_x, pd.DataFrame) or df_x.empty or "V4_REGIME" not in df_x.columns:
            return "-"
        s_r = df_x["V4_REGIME"].astype(str)
        cnt = int((s_r == reg_name).sum())
        pct = cnt / max(1, len(s_r)) * 100.0
        return f"{cnt}일 ({pct:.1f}%)"

    TH_R = "border:1px solid #555;padding:4px 6px;text-align:center;vertical-align:middle;background:#1F4E79;color:white;white-space:nowrap;font-size:0.70rem;"
    TD_R = "border:1px solid #555;padding:4px 6px;text-align:center;vertical-align:middle;font-size:0.70rem;"

    regime_defs = [
        (
            "상승",
            "background:rgba(255,0,0,0.15);border:1px solid rgba(255,0,0,0.15);color:#111;font-weight:700;",
            "빨강 (투명도 85% · 0~28%)",
            "Trend ≥ 1.00 OR (Trend ≥ 0.65 AND ER40 ≥ 0.16)",
            "저점: 3~20일 단기눌림목·VIX9D스파이크·RSI(3·5·7) / 고점: 120·200일 블로우오프·52주신고가·OBV/DIX분배",
        ),
        (
            "하락",
            "background:rgba(0,102,255,0.15);border:1px solid rgba(0,102,255,0.15);color:#111;font-weight:700;",
            "파랑 (투명도 85% · 0~28%)",
            "Trend ≤ -0.45",
            "저점: 20~120일 심층투매·VIX백워데이션·신용경색·강세다이버전스 / 고점: 5~10일 데드캣반등 천장·곡률충돌·OBV부재",
        ),
        (
            "횡보",
            "background:rgba(0,176,80,0.15);border:1px solid rgba(0,176,80,0.15);color:#111;font-weight:700;",
            "초록 (투명도 85% · 0~28%)",
            "-0.32 ≤ Trend ≤ 0.50 OR (0.50 < Trend < 1.00 AND ER40 < 0.16)",
            "저점·고점 공통: 15~30일 볼린저Z·피셔(10·14·20)·스토캐스틱·CCI(14·20) × 비추세(LowER) 박스권 평균회귀",
        ),
        (
            "공통",
            "background:#F1F5F9;border:1px solid #94A3B8;color:#334155;font-weight:700;",
            "막대그래프 없음",
            "초기 워밍업(60거래일 미만) OR 국면 전환 완충구간 (-0.45 < Trend < -0.32 / 0.50 < Trend < 0.65 & ER40 ≥ 0.16)",
            "전 국면 균형 기본 36지표(V3) 적용 · 국면 전환 과도기 오탐지 방지",
        ),
    ]

    r_rows = []
    for r_nm, badge_st, bar_desc, cond_txt, logic_txt in regime_defs:
        r_rows.append(
            f"<tr>"
            f"<td style='{TD_R}white-space:nowrap;'><span style='{badge_st}padding:2px 7px;border-radius:4px;display:inline-block;'>{r_nm}</span></td>"
            f"<td style='{TD_R}white-space:nowrap;'>{bar_desc}</td>"
            f"<td style='{TD_R}'>{cond_txt}</td>"
            f"<td style='{TD_R}'>{logic_txt}</td>"
            f"<td style='{TD_R}white-space:nowrap;'>{_dist_txt(_df_q20, r_nm)}</td>"
            f"<td style='{TD_R}white-space:nowrap;'>{_dist_txt(_df_s20, r_nm)}</td>"
            f"<td style='{TD_R}white-space:nowrap;'>{_dist_txt(_df_d20, r_nm)}</td>"
            f"</tr>"
        )

    fc_rows = []
    for a_key, a_lbl in [("QQQ", "QQQ"), ("SOXX", "SOXX"), ("PORT_DEF_50_25_25", "대체자산")]:
        fc_a = _get_regime_forecast(a_key)
        if isinstance(fc_a, dict) and fc_a.get("valid"):
            pu, pdn, psw = fc_a["probs_pct"]
            chg_prec_a = float(fc_a.get("change_prec_pct", 0.0))
            fc_rows.append(
                f"<tr>"
                f"<td style='{TD_R}font-weight:700;white-space:nowrap;'>{a_lbl}</td>"
                f"<td style='{TD_R}white-space:nowrap;'>{fc_a['cur_regime']}</td>"
                f"<td style='{TD_R}white-space:nowrap;'>상승 {pu}% · 하락 {pdn}% · 횡보 {psw}% (<strong>{fc_a['top_pred']}</strong>)</td>"
                f"<td style='{TD_R}font-weight:700;color:#1E3A8A;white-space:nowrap;'>{fc_a['accuracy_pct']:.1f}% ({fc_a['hit_count']:,}/{fc_a['total_count']:,})</td>"
                f"<td style='{TD_R}white-space:nowrap;'>{fc_a['persist_acc_pct']:.1f}% (<strong>{fc_a['edge_vs_persist_pp']:+.1f}%p</strong>)</td>"
                f"<td style='{TD_R}white-space:nowrap;'>{fc_a['recent_1y_acc_pct']:.1f}%</td>"
                f"<td style='{TD_R}font-weight:700;color:#92400E;white-space:nowrap;'>{fc_a['change_acc_pct']:.1f}% (정밀 {chg_prec_a:.1f}%)</td>"
                f"</tr>"
            )
    fc_tbl_html = ""
    if fc_rows:
        fc_tbl_html = (
            f"<div style='margin-top:8px;overflow-x:auto;'>"
            f"<div style='font-size:0.71rem;font-weight:700;color:#1F4E79;text-align:center;margin:0 0 4px 0;'>"
            f"🔮 7영업일(약 1.5주) 후 국면 진행방향 예측 및 블라인드 일치실적 (전 국면 36지표 원천감도 + 전환가중 2.8× · 미래참조 0% · 진행중 7일 제외 자동 누적)"
            f"</div>"
            f"<table class='info-tbl' style='width:100%;border-collapse:collapse;border:1px solid #555;text-align:center;vertical-align:middle;'>"
            f"<thead><tr>"
            f"<th style='{TH_R}'>자산</th>"
            f"<th style='{TH_R}'>현재 확정국면</th>"
            f"<th style='{TH_R}'>7영업일 후 예상 확률</th>"
            f"<th style='{TH_R}'>누적 일치율 (2020~현재)</th>"
            f"<th style='{TH_R}'>단순유지 기준 (우위)</th>"
            f"<th style='{TH_R}'>최근 1년 일치율</th>"
            f"<th style='{TH_R}'>국면전환 적중률 (정밀도)</th>"
            f"</tr></thead><tbody>{''.join(fc_rows)}</tbody></table></div>"
        )

    with exp_footer:
        st.markdown(
            f"<div style='padding:4px 2px 2px 2px;'>"
            f"<div style='font-size:0.72rem;line-height:1.45;padding:5px 8px;margin:0 0 6px 0;text-align:center;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:4px;'>"
            f"<strong>100% 인과적 자산별 독립 국면 공식 [A+B안 · IS 2020~2026] (QQQ·SOXX·대체자산 개별 가격 계산 · 차트 국면 원본 유지 / 혼합 감지 시 ≤4영업일 반짝임 무시[5영업일 확정] · 부합 1.00×·비부합 0.70× · 검증 전환일 ×1.15[→하락 저점 / 상승→ 고점]):</strong><br>"
            f"<code>Trend = EMA5(0.45·tRet60 + 0.25·tRet30 + 0.30·EMA_Spread(20/60/120))</code> &nbsp;|&nbsp; "
            f"<code>tRet_k = (lnP - lnP_t-k) / (RV60·√k)</code> &nbsp;|&nbsp; "
            f"<code>EMA_Spread = ((EMA20-EMA60) + 0.5·(EMA60-EMA120)) / (RV60·√20)</code> &nbsp;|&nbsp; "
            f"<code>ER40 = |lnP - lnP_t-40| / Σ|ΔlnP|_40</code><br>"
            f"<strong>고점 점수합 면적 외곽 테두리(저점 제외 · 추천 1안):</strong> 고점 점수합 35점 이상 시작 → 5점 기준선 이상 꺾은선 적분 면적(80점 초과 후 80점 이하 확정 · 단 1회 5점까지 하락 허용) <code>∫(점수-5)dx ≥ 150</code>이면 해당 구간 국면 막대(0~28%) 전체 외곽에 검은색 테두리 표시"
            f"</div>"
            f"<div style='overflow-x:auto;'>"
            f"<table class='info-tbl' style='width:100%;border-collapse:collapse;border:1px solid #555;text-align:center;vertical-align:middle;'>"
            f"<thead><tr>"
            f"<th style='{TH_R}'>국면</th>"
            f"<th style='{TH_R}'>거래량 뒤 배경막대 (0~28%)</th>"
            f"<th style='{TH_R}'>자동 분류 조건식</th>"
            f"<th style='{TH_R}'>국면 전용 신규 36지표 핵심 설계</th>"
            f"<th style='{TH_R}'>QQQ (2020~현재)</th>"
            f"<th style='{TH_R}'>SOXX (2020~현재)</th>"
            f"<th style='{TH_R}'>대체자산 (2020~현재)</th>"
            f"</tr></thead><tbody>{''.join(r_rows)}</tbody></table></div>{fc_tbl_html}</div>",
            unsafe_allow_html=True,
        )


if selected_country == "미국":
    main_tabs = _make_lazy_tabs(
        main_ui, ["지표합산", "QQQ", "SOXX", "감마풋콜", "대체자산"],
        key="us_main_tabs_v6",
    )

    # ── [미국 0] 지표합산 (QQQ 합산 · SOXX 합산) ──
    with main_tabs[0]:
        if _is_tab_open(main_tabs[0]):
            render_indicator_test_and_desc_us()

    # ── [미국 1] QQQ (저점·고점 통합 6개 하위탭) ──
    with main_tabs[1]:
        if _is_tab_open(main_tabs[1]):
            _render_asset_6subtabs("QQQ", "qqq")

    # ── [미국 2] SOXX (저점·고점 통합 6개 하위탭) ──
    with main_tabs[2]:
        if _is_tab_open(main_tabs[2]):
            _render_asset_6subtabs("SOXX", "soxx")

    # ── [미국 3] 감마풋콜 (단독 통합 · 혼합 통합) ──
    with main_tabs[3]:
        if _is_tab_open(main_tabs[3]):
            render_gamma_us()

    # ── [미국 4] 대체자산 (XLP+XLE+XLV 50:25:25 36개 정예 합산 vs QQQ 연동) ──
    with main_tabs[4]:
        if _is_tab_open(main_tabs[4]):
            render_alt_asset_us()

    # ── [사이트 최하단] 국면 분류 조건 및 7일 예측 실적 숨김표 (지연 로딩) ──
    with main_ui:
        _render_us_regime_footer()

    st.stop()


