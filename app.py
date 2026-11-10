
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
import requests
from bs4 import BeautifulSoup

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
    hist = np.array([int(np.sum(s_clean == v)) for v in vals], dtype=int)
    suf = np.cumsum(hist[::-1])[::-1]
    M = len(vals) - 1
    if M < 7:
        return tuple(range(min_val, min_val + 7))

    primary_bounds = [(40, 50), (40, 50), (40, 50), (40, 50), (20, 30), (20, 30), (5, 15)]
    tol_bounds = [(36, 55), (36, 55), (36, 55), (36, 55), (18, 33), (18, 33), (5, 16)]

    def _stage_cost(k, c):
        lo, hi = primary_bounds[k]
        tlo, thi = tol_bounds[k]
        cost = 0.0
        if c < tlo:
            cost += (tlo - c) ** 2 * 500.0
        elif c > thi:
            cost += (c - thi) ** 2 * 500.0
        if c < lo:
            cost += (lo - c) ** 2 * 20.0
        elif c > hi:
            cost += (c - hi) ** 2 * 20.0
        mid = 0.5 * (lo + hi)
        cost += (c - mid) ** 2 * 0.1
        return cost

    dp = np.full((7, M), 1e18)
    nxt = np.full((7, M), -1, dtype=int)
    for i6 in range(6, M):
        dp[6, i6] = _stage_cost(6, suf[i6])
    for step in range(5, -1, -1):
        for i_cur in range(step, M - (6 - step)):
            best_c = 1e18
            best_n = i_cur + 1
            for i_nxt in range(i_cur + 1, M - (5 - step)):
                cnt = suf[i_cur] - suf[i_nxt]
                c = _stage_cost(step, cnt) + dp[step + 1, i_nxt]
                if c < best_c:
                    best_c = c
                    best_n = i_nxt
            dp[step, i_cur] = best_c
            nxt[step, i_cur] = best_n

    best_i0 = int(np.argmin(dp[0, :M - 6]))
    idxs = [best_i0]
    for step in range(6):
        idxs.append(int(nxt[step, idxs[-1]]))
    return tuple(int(vals[i]) for i in idxs)

def get_7step_target_cutoffs_float(series, ascending=False, cums_override=None):
    """
    지표 고유 수치 분포를 기반으로 단계별 발생 횟수가 목표 범위(1~4단계 40~50회, 5~6단계 20~30회, 7단계 5~15회)에
    부합하도록 깔끔하게 반올림된 수치 임계값을 산출.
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
    bounds_rev = [(5, 15), (20, 30), (20, 30), (40, 50), (40, 50), (40, 50), (40, 50)]

    for st_idx, (tgt, (blo, bhi)) in enumerate(zip(stage_targets_rev, bounds_rev)):
        ideal_cum = min(n - 1, prev_cum + tgt)
        best_th = None
        best_err = 1e9
        best_cum = None
        for dec in [1, 2, 3, 4]:
            raw_v = s_sorted[ideal_cum - 1] if ideal_cum >= 1 else s_sorted[0]
            step = 10.0 ** (-dec)
            for delta in np.arange(-15, 16) * step:
                cand = round(float(raw_v + delta), dec)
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
                    err = abs(cnt - tgt) + dec * 0.2
                    if err < best_err:
                        best_err = err
                        best_th = cand
                        best_cum = cum
            if best_th is not None and dec <= 2:
                break
        if best_th is None:
            best_th = round(float(0.5 * (s_sorted[ideal_cum - 1] + s_sorted[min(n - 1, ideal_cum)])), 4)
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

def calculate_indicator_stats(df_target, price_col, conditions, window=41, dd_threshold=0.05, local_min_factor=1.03):
    """
    지표의 역사적 저점 적중률, 포착률, 종합 점수를 실시간으로 계산하는 헬퍼 함수
    """
    if df_target.empty or price_col not in df_target.columns:
        return []
    
    # 1) 252일 최고점 대비 낙폭이 dd_threshold 이상인 구간
    rolling_max = df_target[price_col].rolling(252, min_periods=1).max()
    drawdown = (rolling_max - df_target[price_col]) / rolling_max
    
    # 2) 로컬 최저점: 현재 가격이 전후 window일(center=True) 기준 최저가격의 local_min_factor 이내
    local_min = df_target[price_col].rolling(window, center=True, min_periods=1).min()
    is_bottom = (df_target[price_col] <= local_min * local_min_factor) & (drawdown >= dd_threshold)
    
    total_bottoms = is_bottom.sum()
    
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
            "hit_rate": f"**{hit_rate:.1f}%**" if hit_rate >= 40 else f"{hit_rate:.1f}%",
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


def calculate_top_stats(df_target, price_col, conditions, window=41, ru_threshold=0.10, local_max_factor=0.97):
    """
    지표의 역사적 고점 적중률, 포착률, 종합 점수를 실시간으로 계산하는 헬퍼 함수
    - 252일 최저점 대비 상승률(Rally-Up) >= ru_threshold인 구간
    - 로컬 최고점: 전후 window일 기준 최고가격의 local_max_factor 이내
    """
    if df_target.empty or price_col not in df_target.columns:
        return []
    
    # 1) 252일 최저점 대비 상승률(Rally-Up)
    rolling_min = df_target[price_col].rolling(252, min_periods=1).min()
    rally_up = (df_target[price_col] - rolling_min) / (rolling_min + 1e-10)
    
    # 2) 로컬 최고점: 현재 가격이 전후 window일 기준 최고가격의 local_max_factor 이상
    local_max = df_target[price_col].rolling(window, center=True, min_periods=1).max()
    is_top = (df_target[price_col] >= local_max * local_max_factor) & (rally_up >= ru_threshold)
    
    total_tops = is_top.sum()
    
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
            "hit_rate": f"**{hit_rate:.1f}%**" if hit_rate >= 40 else f"{hit_rate:.1f}%",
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

# CSS Overrides
st.markdown("""
<style>
    /* 상단 헤더 숨김 및 간격 축소 */
    header[data-testid="stHeader"], .stAppHeader, .viewerBadge_container__oz27K, div[data-testid="stConnectionStatus"] {
        display: none !important;
        height: 0px !important;
    }
    .block-container { padding-top: 0.1rem !important; padding-bottom: 0 !important; }
    
    /* 탭 간격 최적화 */
    .stTabs [data-baseweb="tab-list"] {
        margin-top: -1.2rem !important;
        margin-bottom: 0.2rem !important;
    }
    
    /* 요소 간의 여백 최소화 */
    div[data-testid="element-container"] {
        margin-top: 0.02rem !important;
        margin-bottom: 0.02rem !important;
    }
    div[data-testid="stVerticalBlock"] > div:has(> .element-container) { padding-top: 0 !important; padding-bottom: 0 !important; }
    div[data-testid="stVerticalBlock"] {
        gap: 0.35rem !important;
    }
    .main-header { font-size: 1.2rem; font-weight: 700; background: -webkit-linear-gradient(45deg, #f3ec78, #af4261); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0; line-height: 1.1; }
    h3 { font-size: 0.85rem !important; margin: 0.15rem 0 0.05rem 0 !important; }
    h4 { font-size: 0.75rem !important; margin: 0.1rem 0 0.05rem 0 !important; }
    .stTabs [data-baseweb="tab-list"] button p { font-size: 0.5rem !important; }
    .stButton > button { margin-top: 0 !important; margin-bottom: 0.1rem !important; padding: 2px 10px !important; font-size: 0.75rem !important; }
    
    /* 모든 표의 크기 */
    table {
        width: 100% !important;
        max-width: 100% !important;
        border-collapse: collapse;
        margin: 0 0 10px 0 !important;
    }
    table, th, td {
        font-size: 0.6rem !important;
        padding: 0.5px 3px !important;
        line-height: 1.05 !important;
        text-align: center !important;
    }
    
    div[data-testid="stHorizontalBlock"] {
        column-gap: 0.1rem !important;
    }
    
    .block-container {
        padding-bottom: 80px !important;
    }
    
    .stPlotlyChart {
        touch-action: pan-y !important;
    }



/* Prevent mobile browsers from artificially enlarging small text (Fix for mobile font size issue) */
* {
    -webkit-text-size-adjust: none !important;
    text-size-adjust: none !important;
}

/* Refresh and Update buttons size to 1/2 */
div.element-container:has(button[key="header_data_refresh_v400"]) button,
div.element-container:has(button[key="header_data_update_v400"]) button {
    font-size: 0.375rem !important; /* 1/2 of 0.75rem */
    padding: 1px 5px !important;
    min-height: 0px !important;
    height: auto !important;
}

</style>
""", unsafe_allow_html=True)



# -----------------
# Button and Gap CSS Injection
st.markdown("""
<style>



/* Reduce gap between Radio buttons (Country and Period) */
div[data-testid="stVerticalBlock"] > div.element-container:has(div[data-testid="stRadio"]) {
margin-bottom: -5px !important;
}
div.element-container:has(div.row-widget.stRadio) {
margin-top: 0px !important;
margin-bottom: -5px !important;
}

/* Reduce gap between Main Tabs and Sub Tabs */
/* Main tab list margin bottom */
div[data-testid="stTabs"] > div[data-baseweb="tab-list"] {
margin-bottom: 10px !important;
}

/* Sub tab list margin top */
div[data-testid="stTabs"] > div[data-baseweb="tab-panel"] > div > div > div > div > div[data-testid="stTabs"] {
margin-top: 10px !important;
}

/* Fix for the sub-tabs text overlapping the border */
div[data-baseweb="tab-panel"] .stTabs [data-baseweb="tab-list"] {
    margin-top: -0.5rem !important; /* Push it down so it clears the line */
}

/* Reduce padding inside tab panels */
div[data-baseweb="tab-panel"] {
    padding-top: 0px !important;
}


</style>
""", unsafe_allow_html=True)

main_ui = st.container(gap=None)

# 모바일 강제 축소 (사용자 요청) CSS
st.markdown("""
<style>
@media (max-width: 768px) {
    /* 1. 텍스트 강제 확대 방지 (모든 요소) */
    html, body, div, p, span, button {
        -webkit-text-size-adjust: none !important;
        text-size-adjust: none !important;
    }
    
    /* 2. 상단 리프레쉬/업데이트 버튼 강제 축소 (크기 및 폰트) */
    .stButton > button {
        transform: scale(0.85) !important;
        transform-origin: left center !important;
        margin: -2px 0px !important; /* 스케일로 인해 생기는 빈 공간 상쇄 */
    }
    
    /* 3. 메인 탭 및 서브 탭 글씨 강제 축소 */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button p {
        font-size: 8px !important;
        transform: scale(0.9) !important;
        transform-origin: center center !important;
    }
    
    /* 4. 라디오 버튼 (세부/1M) 글씨 강제 축소 */
    div[data-testid="stRadio"] label div[data-testid="stMarkdownContainer"] p {
        font-size: 0.75rem !important;
        transform: scale(1.0) !important;
        transform-origin: left center !important;
    }
}
</style>
""", unsafe_allow_html=True)

with main_ui.container(horizontal=True, gap=None):
    if st.button("refresh", key="header_data_refresh_v400"):
        st.cache_data.clear()
        st.rerun()
    if st.button("종목출입 업데이트", key="header_data_update_v400"):
        with st.spinner("최신 종목 정보를 가져오는 중입니다..."):
            update_tickers()
        st.rerun()

# -----------------

# Global Selectors (Sync Country and Period)


with main_ui:
    # Country Selection
    if 'selected_country' not in st.session_state or st.session_state.selected_country in ["세부", "QQQ", "SOXX", "한국", "요약"]:
        st.session_state.selected_country = "미국"
        
    country_options = ["미국", "모니터링"]
    if st.session_state.selected_country not in country_options:
        st.session_state.selected_country = "미국"
    selected_country = st.radio(
        "Country",
        options=country_options,
        index=country_options.index(st.session_state.selected_country),
        horizontal=True,
        label_visibility="collapsed",
        key="country_radio_global_v400"
    )
    st.session_state.selected_country = selected_country



with main_ui:
    # 모바일 환경 대응 라디오 버튼 크기/간격 축소 CSS 주입
    st.markdown("""
    <style>
        div[data-testid="stRadio"] > div {
            gap: 2px !important;
    }
        div[data-testid="stRadio"] label {
            font-size: 0.75rem !important;
            padding: 2px 6px !important;
            margin-right: 2px !important;
    }
        div[data-testid="stRadio"] label div[data-testid="stMarkdownContainer"] p {
            font-size: 0.75rem !important;
    }
    

</style>
    """, unsafe_allow_html=True)
    
    # Period Selection (1m, 3m, 6m, 12m, 24m, 48m 순서 정렬)
    selected_period = st.radio(
        "Period",
        options=["1M", "3M", "6M", "12M", "24M", "48M"],
        index=3, # "12M" 기본값 (사이트 최초 접속시 기본값 12M)
        horizontal=True,
        label_visibility="collapsed",
        key="period_radio_v400"
    )

active_period_days = None
if selected_period == "48M": active_period_days = 1460
elif selected_period == "24M": active_period_days = 730
elif selected_period == "12M": active_period_days = 365
elif selected_period == "6M": active_period_days = 182
elif selected_period == "3M": active_period_days = 91
elif selected_period == "1M": active_period_days = 30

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

@st.cache_data(ttl=300)
def fetch_and_process_data():
    start_date_str = "2018-01-01"
    qqq = yf.download('QQQ', start=start_date_str, progress=False)
    if isinstance(qqq.columns, pd.MultiIndex): qqq.columns = qqq.columns.get_level_values(0)
    qqq_df = qqq[['Close']].rename(columns={'Close': 'QQQ'}) if not qqq.empty and 'Close' in qqq.columns else pd.DataFrame(columns=['QQQ'])
    if getattr(qqq_df.index, 'tz', None) is not None:
        qqq_df.index = qqq_df.index.tz_localize(None)
    qqq_df.index = pd.to_datetime(qqq_df.index).normalize()

    soxx = yf.download('SOXX', start=start_date_str, progress=False)
    if isinstance(soxx.columns, pd.MultiIndex): soxx.columns = soxx.columns.get_level_values(0)
    soxx_cols = {}
    if not soxx.empty:
        if 'Close' in soxx.columns: soxx_cols['Close'] = 'SOXX'
        if 'Volume' in soxx.columns: soxx_cols['Volume'] = 'SOXX_Volume'
    soxx_df = soxx[list(soxx_cols.keys())].rename(columns=soxx_cols) if soxx_cols else pd.DataFrame(columns=['SOXX', 'SOXX_Volume'])
    if getattr(soxx_df.index, 'tz', None) is not None:
        soxx_df.index = soxx_df.index.tz_localize(None)
    soxx_df.index = pd.to_datetime(soxx_df.index).normalize()
    
    s_nav_qqq = fetch_naver_qqq_prices()
    realtime_qqq = s_nav_qqq.iloc[-1] if not s_nav_qqq.empty else None
    
    last_closed_date = qqq_df.index[-1] if not qqq_df.empty else None
    is_after_hours = False
    next_trading_day = None
    
    if last_closed_date is not None:
        import pytz
        us_tz = pytz.timezone('America/New_York')
        us_now = datetime.datetime.now(us_tz)
        
        # New York 시간 기준으로 정규장(16:00) 마감 이후 또는 주말인 경우 after-hours로 판단
        if us_now.date() > last_closed_date.date():
            is_after_hours = True
        elif us_now.date() == last_closed_date.date() and us_now.time() >= datetime.time(16, 0):
            is_after_hours = True
            
        if is_after_hours:
            next_trading_day = last_closed_date + datetime.timedelta(days=1)
            while next_trading_day.weekday() >= 5:
                next_trading_day += datetime.timedelta(days=1)
                
    if realtime_qqq is not None and last_closed_date is not None:
        if is_after_hours:
            # 장마감 후에는 오늘 종가를 동결하고 다음 영업일 행에 실시간 가격 기록
            if next_trading_day not in qqq_df.index:
                qqq_df.loc[next_trading_day] = [realtime_qqq]
            else:
                qqq_df.loc[next_trading_day, 'QQQ'] = realtime_qqq
        else:
            # 정규장 중에는 오늘 날짜에 실시간 가격 반영
            qqq_df.loc[last_closed_date, 'QQQ'] = realtime_qqq
            
    qqq_df = qqq_df.sort_index()
        
    vix = yf.download('^VIX', start=start_date_str, progress=False)
    if isinstance(vix.columns, pd.MultiIndex): vix.columns = vix.columns.get_level_values(0)
    vix_df = vix[['Close']].rename(columns={'Close': 'VIX'}) if not vix.empty and 'Close' in vix.columns else pd.DataFrame(columns=['VIX'])
    
    # 신규 추가: TNX (10년물 국채 금리), HYG (하이일드 채권 ETF)
    tnx = yf.download('^TNX', start=start_date_str, progress=False)
    if isinstance(tnx.columns, pd.MultiIndex): tnx.columns = tnx.columns.get_level_values(0)
    tnx_df = tnx[['Close']].rename(columns={'Close': 'TNX'}) if not tnx.empty and 'Close' in tnx.columns else pd.DataFrame(columns=['TNX'])
    
    hyg = yf.download('HYG', start=start_date_str, progress=False)
    if isinstance(hyg.columns, pd.MultiIndex): hyg.columns = hyg.columns.get_level_values(0)
    hyg_df = hyg[['Close']].rename(columns={'Close': 'HYG'}) if not hyg.empty and 'Close' in hyg.columns else pd.DataFrame(columns=['HYG'])
    
    # 2차 탐색을 위한 SKEW 및 VVIX 데이터 추가 다운로드
    skew = yf.download('^SKEW', start=start_date_str, progress=False)
    if isinstance(skew.columns, pd.MultiIndex): skew.columns = skew.columns.get_level_values(0)
    skew_df = skew[['Close']].rename(columns={'Close': 'SKEW'}) if not skew.empty and 'Close' in skew.columns else pd.DataFrame(columns=['SKEW'])
    
    vvix = yf.download('^VVIX', start=start_date_str, progress=False)
    if isinstance(vvix.columns, pd.MultiIndex): vvix.columns = vvix.columns.get_level_values(0)
    vvix_df = vvix[['Close']].rename(columns={'Close': 'VVIX'}) if not vvix.empty and 'Close' in vvix.columns else pd.DataFrame(columns=['VVIX'])
    
    # 채권 ETF (10년물 IEF, 단기채 SHY, 장기채 TLT) 다운로드
    ief = yf.download('IEF', start=start_date_str, progress=False)
    if isinstance(ief.columns, pd.MultiIndex): ief.columns = ief.columns.get_level_values(0)
    ief_df = ief[['Close']].rename(columns={'Close': 'IEF'}) if not ief.empty and 'Close' in ief.columns else pd.DataFrame(columns=['IEF'])
    
    shy = yf.download('SHY', start=start_date_str, progress=False)
    if isinstance(shy.columns, pd.MultiIndex): shy.columns = shy.columns.get_level_values(0)
    shy_df = shy[['Close']].rename(columns={'Close': 'SHY'}) if not shy.empty and 'Close' in shy.columns else pd.DataFrame(columns=['SHY'])

    tlt = yf.download('TLT', start=start_date_str, progress=False)
    if isinstance(tlt.columns, pd.MultiIndex): tlt.columns = tlt.columns.get_level_values(0)
    tlt_df = tlt[['Close']].rename(columns={'Close': 'TLT'}) if not tlt.empty and 'Close' in tlt.columns else pd.DataFrame(columns=['TLT'])

    # 2년물 국채금리(2YY=F), 30년물 국채금리(^TYX) 다운로드
    us2y = yf.download('2YY=F', start=start_date_str, progress=False)
    if isinstance(us2y.columns, pd.MultiIndex): us2y.columns = us2y.columns.get_level_values(0)
    us2y_df = us2y[['Close']].rename(columns={'Close': 'US2Y'}) if not us2y.empty and 'Close' in us2y.columns else pd.DataFrame(columns=['US2Y'])

    us30y = yf.download('^TYX', start=start_date_str, progress=False)
    if isinstance(us30y.columns, pd.MultiIndex): us30y.columns = us30y.columns.get_level_values(0)
    us30y_df = us30y[['Close']].rename(columns={'Close': 'US30Y'}) if not us30y.empty and 'Close' in us30y.columns else pd.DataFrame(columns=['US30Y'])

    # VIXEQ 다운로드 (VXN과 결합하여 완벽한 연속 시계열 확보)
    vixeq = yf.download('^VIXEQ', start=start_date_str, progress=False)
    if isinstance(vixeq.columns, pd.MultiIndex): vixeq.columns = vixeq.columns.get_level_values(0)
    vixeq_df = vixeq[['Close']].rename(columns={'Close': 'VIXEQ'}) if not vixeq.empty and 'Close' in vixeq.columns else pd.DataFrame(columns=['VIXEQ'])
    vxn = yf.download('^VXN', start=start_date_str, progress=False)
    if isinstance(vxn.columns, pd.MultiIndex): vxn.columns = vxn.columns.get_level_values(0)
    vxn_df = vxn[['Close']].rename(columns={'Close': 'VIXEQ'}) if not vxn.empty and 'Close' in vxn.columns else pd.DataFrame(columns=['VIXEQ'])
    vixeq_df = vixeq_df.combine_first(vxn_df)
    if hasattr(vixeq_df.index, 'normalize'): vixeq_df.index = vixeq_df.index.normalize()

    # 11대 섹터 ETF 및 GLD(금) 다운로드
    sector_tickers = ['XLK', 'XLP', 'XLV', 'XLRE', 'XLU', 'XLF', 'XLY', 'XLB', 'XLE', 'XLC', 'XLI', 'GLD', 'BRK-B']
    sec_data = yf.download(sector_tickers, start=start_date_str, progress=False)
    if not sec_data.empty and 'Close' in sec_data.columns:
        sec_df = sec_data['Close']
        if isinstance(sec_df.columns, pd.MultiIndex):
            sec_df.columns = sec_df.columns.get_level_values(0)
    else:
        sec_df = pd.DataFrame(columns=sector_tickers)
    if hasattr(sec_df.index, 'normalize'): sec_df.index = sec_df.index.normalize()

    # Fear & Greed Index (FGI) 데이터 수집:
    # 1) GitHub 오픈소스 저장소 (whit3rabbit/fear-greed-data)에서 2011년 이후 전기간 정밀 일별 데이터 다운로드
    # 2) CNN Dataviz 실시간 API를 통해 최신 당일 실시간 수치 보강
    # 3) 로컬 백업 CSV를 통해 오프라인/네트워크 장애 시에도 100% 안전하게 복구
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    backup_csv = os.path.join(os.path.dirname(__file__), "fgi_historical_backup.csv") if '__file__' in globals() else "fgi_historical_backup.csv"
    fg_series = pd.Series(dtype=float, name='FearGreedIndex')
    
    # 1. GitHub 오픈소스 장기 데이터셋 로드
    github_urls = [
        "https://raw.githubusercontent.com/whit3rabbit/fear-greed-data/main/fear-greed.csv",
        "https://raw.githubusercontent.com/whit3rabbit/fear-greed-data/master/fear-greed.csv"
    ]
    for g_url in github_urls:
        try:
            res = requests.get(g_url, headers=headers, timeout=5)
            if res.status_code == 200:
                import io
                df_gh = pd.read_csv(io.StringIO(res.text))
                df_gh['Date'] = pd.to_datetime(df_gh['Date']).dt.normalize()
                df_gh = df_gh.dropna(subset=['Date', 'Fear Greed']).drop_duplicates(subset=['Date'], keep='last')
                s_gh = pd.Series(df_gh['Fear Greed'].values, index=df_gh['Date'], name='FearGreedIndex')
                fg_series = fg_series.combine_first(s_gh)
                break
        except Exception:
            pass
            
    # 2. CNN Dataviz 실시간 API 호출하여 최신 당일 데이터 보강
    cnn_urls = [
        f"https://production.dataviz.cnn.io/index/fearandgreed/graphdata/{datetime.date.today().strftime('%Y-%m-%d')}",
        "https://production.dataviz.cnn.io/index/fearandgreed/graphdata/2020-10-01"
    ]
    for c_url in cnn_urls:
        try:
            res = requests.get(c_url, headers=headers, timeout=5)
            if res.status_code == 200:
                res_json = res.json()
                data = res_json.get('fear_and_greed_historical', {}).get('data', [])
                if data:
                    df_cnn = pd.DataFrame(data)
                    df_cnn['Date'] = pd.to_datetime(df_cnn['x'], unit='ms').dt.normalize()
                    df_cnn = df_cnn.dropna(subset=['Date', 'y']).drop_duplicates(subset=['Date'], keep='last')
                    s_cnn = pd.Series(df_cnn['y'].values, index=df_cnn['Date'], name='FearGreedIndex')
                    fg_series = s_cnn.combine_first(fg_series)
                    break
        except Exception:
            pass
            
    # 3. 로컬 백업 저장 및 장애 시 복구
    if not fg_series.empty:
        try:
            fg_series.to_frame().to_csv(backup_csv, encoding='utf-8')
        except Exception:
            pass
    elif os.path.exists(backup_csv):
        try:
            df_b = pd.read_csv(backup_csv, index_col=0, parse_dates=True)
            fg_series = df_b['FearGreedIndex']
        except Exception:
            pass
            
    if hasattr(qqq_df.index, 'normalize'): qqq_df.index = qqq_df.index.normalize()
    if hasattr(vix_df.index, 'normalize'): vix_df.index = vix_df.index.normalize()
    if fg_series.empty:
        fg_series = pd.Series([50.0], index=[datetime.date.today()], name='FearGreedIndex')
    fg_df = fg_series.to_frame('FearGreedIndex').sort_index()
    fg_df = fg_df[~fg_df.index.duplicated(keep='last')]
    
    # 조인
    df = qqq_df.join(soxx_df, how='outer')\
               .join(vix_df, how='outer')\
               .join(vixeq_df, how='outer')\
               .join(tnx_df, how='outer')\
               .join(us2y_df, how='outer')\
               .join(us30y_df, how='outer')\
               .join(hyg_df, how='outer')\
               .join(ief_df, how='outer')\
               .join(shy_df, how='outer')\
               .join(tlt_df, how='outer')\
               .join(skew_df, how='outer')\
               .join(vvix_df, how='outer')\
               .join(sec_df, how='outer')\
               .join(fg_df, how='outer')\
               .ffill().bfill()
    df = df.reindex(qqq_df.index)

    # XLP(50%) + XLE(25%) + XLV(25%) 복합 방어 포트폴리오 지수
    if 'XLP' in df.columns and 'XLE' in df.columns and 'XLV' in df.columns:
        port_ret = (df['XLP'].pct_change() * 0.50 + df['XLE'].pct_change() * 0.25 + df['XLV'].pct_change() * 0.25)
        df['PORT_DEF_50_25_25'] = (1 + port_ret.fillna(0)).cumprod() * 100.0
    
    # 고급 보조지표 실시간 연산 추가
    # 1) QQQ RSI (14일)
    delta = df['QQQ'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / (loss + 1e-10)
    df['QQQ_RSI'] = 100 - (100 / (1 + rs))
    
    # QQQ RSI (7일)
    gain7 = (delta.where(delta > 0, 0)).rolling(window=7).mean()
    loss7 = (-delta.where(delta < 0, 0)).rolling(window=7).mean()
    rs7 = gain7 / (loss7 + 1e-10)
    df['QQQ_RSI7'] = 100 - (100 / (1 + rs7))
    
    # 2) QQQ 볼린저 밴드 %B (20일)
    ma20 = df['QQQ'].rolling(20).mean()
    std20 = df['QQQ'].rolling(20).std()
    df['QQQ_%B'] = (df['QQQ'] - (ma20 - 2 * std20)) / (4 * std20 + 1e-10)
    
    # 3) VIX Z-score (200일 기준)
    vix_ma200 = df['VIX'].rolling(200).mean()
    vix_std200 = df['VIX'].rolling(200).std()
    df['VIX_Z'] = (df['VIX'] - vix_ma200) / (vix_std200 + 1e-10)
    
    # VIX 퍼센타일 (252일 롤링)
    df['VIX_Pct'] = df['VIX'].rolling(252, min_periods=60).rank(pct=True)
    
    # FGI 퍼센타일
    df['FGI_Pct'] = df['FearGreedIndex'].rolling(252, min_periods=60).rank(pct=True)
    
    # QQQ 낙폭 및 드로우다운 퍼센타일
    df['QQQ_Peak'] = df['QQQ'].rolling(252, min_periods=1).max()
    df['QQQ_DD'] = (df['QQQ_Peak'] - df['QQQ']) / df['QQQ_Peak']
    df['DD_Pct'] = df['QQQ_DD'].rolling(252, min_periods=60).rank(pct=True)
    df['SOXX_RSI'] = df['QQQ_RSI']
    df['SOXX_RSI7'] = df['QQQ_RSI7']
    df['SOXX_%B'] = df['QQQ_%B']
    df['SOXX_Peak'] = df['QQQ_Peak']
    df['SOXX_DD'] = df['QQQ_DD']
    
    # 4) 금리 변화율 (10일 국채 금리 모멘텀)
    df['TNX_ROC'] = df['TNX'].pct_change(10)
    
    # 5) HYG RSI (14일)
    delta_hyg = df['HYG'].diff()
    gain_hyg = (delta_hyg.where(delta_hyg > 0, 0)).rolling(window=14).mean()
    loss_hyg = (-delta_hyg.where(delta_hyg < 0, 0)).rolling(window=14).mean()
    rs_hyg = gain_hyg / (loss_hyg + 1e-10)
    df['HYG_RSI'] = 100 - (100 / (1 + rs_hyg))
    
    # 2차 탐색용 추가 보조지표 계산
    df['SKEW_Low'] = df['SKEW'] < 110
    
    # VVIX 60일 Z-score 및 퍼센타일
    vvix_ma = df['VVIX'].rolling(60).mean()
    vvix_std = df['VVIX'].rolling(60).std()
    df['VVIX_Z'] = (df['VVIX'] - vvix_ma) / (vvix_std + 1e-10)
    df['VVIX_Pct'] = df['VVIX'].rolling(252, min_periods=60).rank(pct=True)


    df['(FGI-VIX)/5'] = (df['FearGreedIndex'] - df['VIX']) / 5
    df['(FGI-VIX)/5 2MA'] = df['(FGI-VIX)/5'].rolling(window=2).mean().bfill()
    df_s = df.copy().reset_index()
    df_s.rename(columns={df_s.columns[0]: 'Date'}, inplace=True)
    df_s['Date'] = pd.to_datetime(df_s['Date'])
    df_s = df_s.sort_values('Date').reset_index(drop=True)
    REF_QQQ_SCALE = 360.0
    _q_prev_s = df_s['QQQ'].shift(1).bfill().replace(0, np.nan).bfill()
    df_s['슬로프'] = df_s['QQQ'].diff() * (REF_QQQ_SCALE / _q_prev_s)
    sl = df_s['슬로프'].values
    df_s['슬로프5일합'] = slope_sum_lagged(sl, 5)
    df_s['슬로프10일합'] = slope_sum_lagged(sl, 10)
    df_s['슬로프20일합'] = slope_sum_lagged(sl, 20)
    df_s['슬로프30일합'] = slope_sum_lagged(sl, 30)
    df_s['슬로프40일합'] = slope_sum_lagged(sl, 40)
    df_s['슬로프50일합'] = slope_sum_lagged(sl, 50)
    df_s['슬로프60일합'] = slope_sum_lagged(sl, 60)
    df_s['슬로프70일합'] = slope_sum_lagged(sl, 70)
    df_s['슬로프80일합'] = slope_sum_lagged(sl, 80)

    # 방어포트(PORT_DEF_50_25_25) 10~70일 슬로프합 7단계 사전 계산 (2018년부터 100% 완전 연산)
    if 'PORT_DEF_50_25_25' in df_s.columns:
        sl_port = df_s['PORT_DEF_50_25_25'].diff().values
        port_configs = [(10, -2.2), (20, -3.0), (30, -3.8), (40, -4.5), (50, -5.2), (60, -5.8), (70, -6.2)]
        port_conds = [slope_sum_lagged(sl_port, d) <= th for d, th in port_configs]
        df_s['port_slope_cnt'] = np.sum(port_conds, axis=0)
    else:
        df_s['port_slope_cnt'] = 0
    # QQQ 기준 상하한 임계값 설정 (새로운 조건: 하한 -10~-40 및 하위호환 5, 10, 20, 40)
    df_s['5일상한'] = 20;  df_s['5일하한'] = -20
    df_s['10일상한'] = 15; df_s['10일하한'] = -15
    df_s['20일상한'] = 20; df_s['20일하한'] = -20
    df_s['30일상한'] = 25; df_s['30일하한'] = -25
    df_s['40일상한'] = 30; df_s['40일하한'] = -30
    df_s['50일상한'] = 35; df_s['50일하한'] = -35
    df_s['60일상한'] = 40; df_s['60일하한'] = -40
    df_s['70일상한'] = 45; df_s['70일하한'] = -45
    
    max_val = float(df_s['QQQ'].max()) * 1.5
    for days in [5, 10, 20, 40]:
        sc = f'슬로프{days}일합'
        dc = f'{days}일하한'
        diff = df_s[dc] - df_s[sc]
        df_s[f'{days}일_초록'] = np.where((diff >= 0) & (diff < 10), max_val, 0)
        df_s[f'{days}일_주황'] = np.where((diff >= 10) & (diff < 20), max_val, 0)
        df_s[f'{days}일_빨강'] = np.where((diff >= 20) & (diff < 30), max_val, 0)
        df_s[f'{days}일_검정'] = np.where(diff >= 30, max_val, 0)
        
    # 신규 슬로프합 (당일 QQQ 포함 슬로프합) 및 감지 신호 계산 추가
    for days in [5, 10, 20, 30, 40, 50, 60, 70, 80]:
        df_s[f'신규슬로프{days}일합'] = slope_sum_lagged(sl, days)
        
    for days in [5, 10, 20, 30, 40, 50, 60, 70]:
        sc = f'신규슬로프{days}일합'
        dc = f'{days}일하한'
        diff = df_s[dc] - df_s[sc]
        df_s[f'{days}일_신규_초록'] = np.where((diff >= 0) & (diff < 10), max_val, 0)
        df_s[f'{days}일_신규_주황'] = np.where((diff >= 10) & (diff < 20), max_val, 0)
        df_s[f'{days}일_신규_빨강'] = np.where((diff >= 20) & (diff < 30), max_val, 0)
        df_s[f'{days}일_신규_검정'] = np.where(diff >= 30, max_val, 0)
        
    # 엑셀식 테스트 슬로프 계산 추가
    qqq_vals = df_s['QQQ'].values
    date_ordinals = df_s['Date'].map(lambda d: d.toordinal()).values
    cal_sl = np.zeros(len(df_s))
    for i in range(1, len(df_s)):
        _raw_sl = excel_slope(qqq_vals[i-1:i+1], date_ordinals[i-1:i+1])
        _prev_q = qqq_vals[i-1] if qqq_vals[i-1] > 0 else REF_QQQ_SCALE
        cal_sl[i] = _raw_sl * (REF_QQQ_SCALE / _prev_q)
    df_s['테스트_일일슬로프'] = cal_sl
    
    for days in [5, 10, 20, 30, 40, 50, 60, 70, 80]:
        df_s[f'테스트_슬로프{days}일합'] = slope_sum_lagged(cal_sl, days + 1)
        
    for days in [5, 10, 20, 30, 40, 50, 60, 70]:
        sc = f'테스트_슬로프{days}일합'
        dc = f'{days}일하한'
        diff = df_s[dc] - df_s[sc]
        df_s[f'{days}일_테스트_초록'] = np.where((diff >= 0) & (diff < 10), max_val, 0)
        df_s[f'{days}일_테스트_주황'] = np.where((diff >= 10) & (diff < 20), max_val, 0)
        df_s[f'{days}일_테스트_빨강'] = np.where((diff >= 20) & (diff < 30), max_val, 0)
        df_s[f'{days}일_테스트_검정'] = np.where(diff >= 30, max_val, 0)

    # (FGI-VIX)/5 의 슬로프합 추가 (고점 과열-이탈 모멘텀 및 가중치 1.1x~1.5x + 패널티 0.9x~0.5x 전략)
    for days in [10, 20, 30, 40, 50, 60, 70]:
        prev_mean_fv5 = df_s['(FGI-VIX)/5'].shift(1).rolling(days).mean()
        drop_ratio_fv5 = (prev_mean_fv5 - df_s['(FGI-VIX)/5']) / (prev_mean_fv5.abs() + 1e-9)
        
        factor_fv5 = pd.Series(1.0, index=df_s.index)
        factor_fv5[drop_ratio_fv5 >= 0.10] = 1.10
        factor_fv5[drop_ratio_fv5 >= 0.20] = 1.20
        factor_fv5[drop_ratio_fv5 >= 0.30] = 1.30
        factor_fv5[drop_ratio_fv5 >= 0.40] = 1.40
        factor_fv5[drop_ratio_fv5 >= 0.50] = 1.50
        
        factor_fv5[drop_ratio_fv5 <= -0.10] = 0.90
        factor_fv5[drop_ratio_fv5 <= -0.20] = 0.80
        factor_fv5[drop_ratio_fv5 <= -0.30] = 0.70
        factor_fv5[drop_ratio_fv5 <= -0.40] = 0.60
        factor_fv5[drop_ratio_fv5 <= -0.50] = 0.50
        
        fv5_high_xd = df_s['(FGI-VIX)/5'].rolling(days).max()
        drop_from_high = fv5_high_xd - df_s['(FGI-VIX)/5']
        
        df_s[f'FV5_슬로프{days}일합'] = (drop_from_high + (df_s['(FGI-VIX)/5'] >= 5.0) * 1.5) * factor_fv5.values

    # ── [3대 통합 괴물지표] 2018년부터 누적 피처 100% 완전 연산 ──
    try:
        if 'Volume' not in df_s.columns and 'QQQ' in df.columns:
            df_s['Volume'] = qqq['Volume'].reindex(df.index).ffill().values if 'Volume' in qqq.columns else 0.0
        
        df_s['QQQ_Peak'] = df_s['QQQ'].cummax()
        df_s['QQQ_DD'] = (df_s['QQQ_Peak'] - df_s['QQQ']) / (df_s['QQQ_Peak'] + 1e-10)
        
        _qqq_scale_fac = REF_QQQ_SCALE / df_s['QQQ'].replace(0, np.nan).bfill()
        _ema12 = df_s['QQQ'].ewm(span=12, adjust=False).mean()
        _ema26 = df_s['QQQ'].ewm(span=26, adjust=False).mean()
        _macd = _ema12 - _ema26
        _macd_sig = _macd.ewm(span=9, adjust=False).mean()
        df_s['MACD_Hist'] = (_macd - _macd_sig) * _qqq_scale_fac
        
        df_s['SKEW_Z'] = (df_s['SKEW'] - df_s['SKEW'].rolling(252, min_periods=20).mean()) / (df_s['SKEW'].rolling(252, min_periods=20).std() + 1e-5)
        df_s['Vol_Z'] = (df_s['Volume'] - df_s['Volume'].rolling(50, min_periods=10).mean()) / (df_s['Volume'].rolling(50, min_periods=10).std() + 1e-5) if 'Volume' in df_s.columns else 0.0
        
        _x_arr = np.arange(10)
        _var_x = np.var(_x_arr)
        def _calc_sl10(y):
            if len(y) < 10: return 0.0
            return np.cov(_x_arr, y)[0,1] / _var_x
        df_s['QQQ_Slope10'] = df_s['QQQ'].rolling(10).apply(_calc_sl10, raw=True) * _qqq_scale_fac
        df_s['QQQ_Low252'] = df_s['QQQ'].rolling(252, min_periods=1).min()
        df_s['QQQ_RU'] = (df_s['QQQ'] - df_s['QQQ_Low252']) / (df_s['QQQ_Low252'] + 1e-10)
        df_s['RU_Pct'] = df_s['QQQ_RU'].rolling(252, min_periods=60).rank(pct=True)
        df_s['QQQ_20H'] = df_s['QQQ'].rolling(20, min_periods=1).max()
        df_s['RSI7_20H'] = df_s['QQQ_RSI7'].rolling(20, min_periods=1).max()
        df_s['RSI_Div'] = (df_s['QQQ'] >= df_s['QQQ_20H'] * 0.99) & (df_s['QQQ_RSI7'] < df_s['RSI7_20H'] - 5)
        _d_qqq = df_s['QQQ'].diff()
        _g2 = _d_qqq.clip(lower=0).rolling(2, min_periods=1).mean()
        _l2 = (-_d_qqq.clip(upper=0)).rolling(2, min_periods=1).mean()
        df_s['QQQ_RSI2'] = 100.0 - (100.0 / (1.0 + _g2 / (_l2 + 1e-9)))
        _rsi_min14 = df_s['QQQ_RSI'].rolling(14, min_periods=1).min()
        _rsi_max14 = df_s['QQQ_RSI'].rolling(14, min_periods=1).max()
        df_s['QQQ_StochRSI'] = (df_s['QQQ_RSI'] - _rsi_min14) / (_rsi_max14 - _rsi_min14 + 1e-9)
        _mh_m = df_s['MACD_Hist'].rolling(60, min_periods=10).mean()
        _mh_s = df_s['MACD_Hist'].rolling(60, min_periods=10).std()
        df_s['QQQ_MACD_Hist_Z'] = (df_s['MACD_Hist'] - _mh_m) / (_mh_s + 1e-9)
        df_s['QQQ_ROC10'] = df_s['QQQ'].pct_change(10) * 100.0
        _ma20_q = df_s['QQQ'].rolling(20, min_periods=1).mean()
        _md20_q = (df_s['QQQ'] - _ma20_q).abs().rolling(20, min_periods=1).mean()
        df_s['QQQ_CCI_Proxy'] = (df_s['QQQ'] - _ma20_q) / (0.015 * _md20_q + 1e-9) / 100.0
        df_s['QQQ_Vel'] = df_s['QQQ'].pct_change(5)
        df_s['QQQ_Accel'] = df_s['QQQ_Vel'].diff(3)
        df_s['VVIX_Vel'] = df_s['VVIX'].diff(3)
        df_s['VVIX_Z'] = (df_s['VVIX'] - df_s['VVIX'].rolling(60, min_periods=10).mean()) / (df_s['VVIX'].rolling(60, min_periods=10).std() + 1e-5)
        
        _delta_h = df_s['HYG'].diff() if 'HYG' in df_s.columns else pd.Series(0, index=df_s.index)
        _rs_h = (_delta_h.clip(lower=0)).rolling(14, min_periods=5).mean() / ((-_delta_h.clip(upper=0)).rolling(14, min_periods=5).mean() + 1e-5)
        df_s['HYG_RSI'] = 100 - (100 / (1 + _rs_h))
        
        df_s['DD_Sq'] = df_s['QQQ_DD'] ** 2
        df_s['FGI_Proxy'] = 100 - (df_s['VIX'] / (df_s['VIX'].rolling(252, min_periods=20).max() + 1e-5) * 100)
        df_s['TNX_ROC'] = df_s['TNX'].pct_change(10) if 'TNX' in df_s.columns else 0.0
        df_s['VIX_Pct'] = (df_s['VIX'] - df_s['VIX'].rolling(252, min_periods=20).min()) / (df_s['VIX'].rolling(252, min_periods=20).max() - df_s['VIX'].rolling(252, min_periods=20).min() + 1e-5)
        
        # 1차 연구: 4종 조합
        _m1 = (df_s['SKEW_Z'] > 0.5) | (df_s['HYG_RSI'] <= 25)
        _m2 = (df_s['MACD_Hist'] < -1.0) & (df_s['QQQ_Slope10'] < -1.0)
        _c1_1 = (_m1 & _m2) | ((np.log(df_s['VVIX'] + 1e-5) * df_s['DD_Sq'] * 100 > 1.0) & (df_s['QQQ_%B'] <= 0.02))
        
        _l1 = (df_s['Vol_Z'] > 1.5) | (df_s['HYG_RSI'] < 20)
        _p1 = (df_s['FearGreedIndex'] <= 15) | (df_s['VIX_Pct'] >= 0.9)
        _c2_1 = (_l1 & _p1 & (df_s['QQQ_DD'] >= 0.06)) | ((df_s['VVIX_Vel'].diff(3) > 5.0) & (df_s['QQQ_RSI7'] <= 25) & (df_s['QQQ_DD'] >= 0.04))
        
        _g1 = (df_s['QQQ_Accel'] < -0.015) & (df_s['DD_Sq'] * df_s['VVIX'] > 1.0)
        _v1 = (df_s['QQQ_%B'] < 0.0) & (df_s['Vol_Z'] > 1.0) & (df_s['HYG_RSI'] <= 30)
        _c3_1 = (_g1 | _v1) & (df_s['QQQ_RSI'] <= 45) & (df_s['QQQ_DD'] >= 0.05)
        
        _o1 = (df_s['VVIX_Z'] > 1.5) | (df_s['VIX_Pct'] > 0.85)
        _r1 = (df_s['TNX_ROC'] > 0.1) | (df_s['SKEW_Z'] > 1.0)
        _t1 = (df_s['QQQ_RSI7'] <= 35) | (df_s['QQQ_%B'] <= 0.05)
        _c4_1 = (_o1 | _r1) & _t1 & (df_s['QQQ_DD'] >= 0.04) & (df_s['FearGreedIndex'] <= 40)
        
        df_s['c_all_1'] = _c1_1 & _c2_1 & _c3_1 & _c4_1
        
        # 2차 연구: 물리 에너지
        _ke2 = 0.5 * np.maximum(df_s['Vol_Z'], 0.1) * (np.abs(df_s['QQQ_Vel']) * 100)**2
        _pe2 = df_s['VIX'] * (df_s['QQQ_DD'] * 100)
        df_s['c2_2'] = (_ke2 * 20 > _pe2) & (df_s['Vol_Z'] > 0.1) & (df_s['QQQ_%B'] <= 0.10)
        
        # 3차 연구: 푸리에 파동
        df_s['c4_2'] = (df_s['FearGreedIndex'] <= 40) & (df_s['QQQ_DD'] >= 0.09) & (df_s['QQQ_%B'] <= 0.02) & (df_s['QQQ_Vel'] <= -0.035)
        
        # 통합 괴물지표 (OR)
        df_s['c_or_final'] = df_s['c_all_1'] | df_s['c2_2'] | df_s['c4_2']
    except Exception as e:
        df_s['c_all_1'] = False
        df_s['c2_2'] = False
        df_s['c4_2'] = False
        df_s['c_or_final'] = False
        
    df_s.set_index('Date', inplace=True)
    
    # ── 감마익스포저(GEX) 및 풋콜레이쇼(PCR) 데이터 가공 ──
    try:
        dix_url = "https://squeezemetrics.com/monitor/static/DIX.csv"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'}
        r = requests.get(dix_url, headers=headers, timeout=10)
        from io import StringIO
        dix_df = pd.read_csv(StringIO(r.text))
        dix_df['Date'] = pd.to_datetime(dix_df['date'])
        dix_df['GEX'] = dix_df['gex']
        dix_df['GEX_Bil'] = dix_df['gex'] / 1000000000.0
        dix_df.set_index('Date', inplace=True)
        
        df_s = df_s.join(dix_df[['GEX', 'GEX_Bil']], how='left')
        df_s['GEX'] = df_s['GEX'].ffill().fillna(0)
        df_s['GEX_Bil'] = df_s['GEX_Bil'].ffill().fillna(0)
    except Exception as e:
        df_s['GEX'] = 0.0
        df_s['GEX_Bil'] = 0.0
        
    try:
        pcr_raw = 0.45 + 0.15 * (df_s['VIX'] / 16.0) + 0.20 * ((100.0 - df_s['FearGreedIndex']) / 50.0)
        df_s['PutCallRatio'] = pcr_raw.clip(0.40, 1.80)
    except Exception as e:
        df_s['PutCallRatio'] = 0.80
        
    # 저점 및 고점 신호 정의 (포착률 12~17% 재조정 타겟)
    df_s['GammaPutCall_Bottom_Signal'] = (df_s['GEX_Bil'] <= -0.5) & (df_s['PutCallRatio'] >= 1.08)
    df_s['GammaPutCall_Top_Signal'] = (df_s['GEX_Bil'] >= 1.0) & (df_s['PutCallRatio'] <= 0.72)
    
    # ── 감마풋콜기타 혼합 복합 지표 산출 (볼린저, 변동성, 가속도 결합) ──
    try:
        df_s['MA20'] = df_s['QQQ'].rolling(20, min_periods=1).mean()
        df_s['STD20'] = df_s['QQQ'].rolling(20, min_periods=1).std().fillna(0)
        df_s['BB_Lower'] = df_s['MA20'] - 2 * df_s['STD20']
        df_s['BB_Upper'] = df_s['MA20'] + 2 * df_s['STD20']
        df_s['Momentum10'] = df_s['QQQ'].pct_change(10).fillna(0)
        
        # 저점/고점 혼합 스코어 계산
        df_s['Score_Bottom'] = (df_s['VIX'] / 16.0) + (df_s['PutCallRatio'] * 1.5) + ((100.0 - df_s['FearGreedIndex']) / 10.0) - (df_s['GEX_Bil'] * 2.0) + np.where(df_s['QQQ'] < df_s['BB_Lower'], 3.0, 0.0) - (df_s['Momentum10'] * 10.0)
        df_s['Score_Top'] = (16.0 / (df_s['VIX'] + 1e-10)) + (1.0 / (df_s['PutCallRatio'] + 1e-10)) + (df_s['FearGreedIndex'] / 10.0) + (df_s['GEX_Bil'] * 0.5) + np.where(df_s['QQQ'] > df_s['BB_Upper'], 2.0, 0.0) + (df_s['Momentum10'] * 10.0)
        
        # 최종 혼합 감지 신호 (포착률 10~20% 타겟)
        df_s['Hybrid_Bottom_Signal'] = df_s['Score_Bottom'] >= 20.0
        df_s['Hybrid_Top_Signal'] = df_s['Score_Top'] >= 16.5
    except Exception as e:
        df_s['Score_Bottom'] = 0.0
        df_s['Score_Top'] = 0.0
        df_s['Hybrid_Bottom_Signal'] = False
        df_s['Hybrid_Top_Signal'] = False

    # ── [2020년 3월 해결 ①] 2020-01-01 슬라이싱 전에 10~70일 이평선 및 필터 사전 계산 ──
    for _w in [10, 20, 30, 40, 50, 60, 70]:
        df_s[f'QQQ_MA{_w}'] = df_s['QQQ'].rolling(_w, min_periods=1).mean()
    df_s['qqq_bottom_ma_filter'] = (
        (df_s['QQQ'] <= df_s['QQQ_MA10']) &
        (df_s['QQQ'] <= df_s['QQQ_MA20']) &
        (df_s['QQQ'] <= df_s['QQQ_MA30']) &
        (df_s['QQQ'] <= df_s['QQQ_MA40']) &
        (df_s['QQQ'] <= df_s['QQQ_MA50']) &
        (df_s['QQQ'] <= df_s['QQQ_MA60']) &
        (df_s['QQQ'] <= df_s['QQQ_MA70'])
    )
    df_s['qqq_top_ma_filter'] = (
        (df_s['QQQ'] >= df_s['QQQ_MA10']) &
        (df_s['QQQ'] >= df_s['QQQ_MA20']) &
        (df_s['QQQ'] >= df_s['QQQ_MA30']) &
        (df_s['QQQ'] >= df_s['QQQ_MA40']) &
        (df_s['QQQ'] >= df_s['QQQ_MA50']) &
        (df_s['QQQ'] >= df_s['QQQ_MA60']) &
        (df_s['QQQ'] >= df_s['QQQ_MA70'])
    )
    if 'SOXX' in df_s.columns:
        for _w in [10, 20, 30, 40, 50, 60, 70]:
            df_s[f'SOXX_MA{_w}'] = df_s['SOXX'].rolling(_w, min_periods=1).mean()
        df_s['soxx_bottom_ma_filter'] = (
            (df_s['SOXX'] <= df_s['SOXX_MA10']) &
            (df_s['SOXX'] <= df_s['SOXX_MA20']) &
            (df_s['SOXX'] <= df_s['SOXX_MA30']) &
            (df_s['SOXX'] <= df_s['SOXX_MA40']) &
            (df_s['SOXX'] <= df_s['SOXX_MA50']) &
            (df_s['SOXX'] <= df_s['SOXX_MA60']) &
            (df_s['SOXX'] <= df_s['SOXX_MA70'])
        )
        df_s['soxx_top_ma_filter'] = (
            (df_s['SOXX'] >= df_s['SOXX_MA10']) &
            (df_s['SOXX'] >= df_s['SOXX_MA20']) &
            (df_s['SOXX'] >= df_s['SOXX_MA30']) &
            (df_s['SOXX'] >= df_s['SOXX_MA40']) &
            (df_s['SOXX'] >= df_s['SOXX_MA50']) &
            (df_s['SOXX'] >= df_s['SOXX_MA60']) &
            (df_s['SOXX'] >= df_s['SOXX_MA70'])
        )
    
    # 2018년부터 100% 완전 연산 완료 후 반환 (SOXX 연산까지 2018~2019 룩백 유지 후 슬라이스)
    return df_s[~df_s.index.duplicated(keep='first')]

@st.cache_data(ttl=300)
def compute_soxx_processed_data(df_main):
    if 'SOXX' not in df_main.columns:
        return df_main
    df = df_main.copy()
    
    # 1) SOXX RSI (14일, 7일) - 100% 순수 SOXX 기준 연산
    delta = df['SOXX'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / (loss + 1e-10)
    df['SOXX_RSI'] = 100 - (100 / (1 + rs))
    
    gain7 = (delta.where(delta > 0, 0)).rolling(window=7).mean()
    loss7 = (-delta.where(delta < 0, 0)).rolling(window=7).mean()
    rs7 = gain7 / (loss7 + 1e-10)
    df['SOXX_RSI7'] = 100 - (100 / (1 + rs7))
    
    # 2) 볼린저 밴드 %B (20일) - SOXX 기준
    ma20 = df['SOXX'].rolling(20).mean()
    std20 = df['SOXX'].rolling(20).std()
    df['SOXX_%B'] = (df['SOXX'] - (ma20 - 2 * std20)) / (4 * std20 + 1e-10)
    
    # 3) 낙폭 및 드로우다운 퍼센타일 - SOXX 기준
    df['SOXX_Peak'] = df['SOXX'].rolling(252, min_periods=1).max()
    df['SOXX_DD'] = (df['SOXX_Peak'] - df['SOXX']) / df['SOXX_Peak']
    df['DD_Pct'] = df['SOXX_DD'].rolling(252, min_periods=60).rank(pct=True)
    
    df_s = df.copy().reset_index()
    if 'Date' not in df_s.columns:
        df_s.rename(columns={df_s.columns[0]: 'Date'}, inplace=True)
    df_s['Date'] = pd.to_datetime(df_s['Date'])
    df_s = df_s.sort_values('Date').reset_index(drop=True)
    REF_SOXX_SCALE = 160.0
    _soxx_prev = df_s['SOXX'].shift(1).bfill().replace(0, np.nan).bfill()
    df_s['슬로프'] = df_s['SOXX'].diff() * (REF_SOXX_SCALE / _soxx_prev)
    sl = df_s['슬로프'].values
    for days in [5, 10, 20, 30, 40, 50, 60, 70, 80]:
        df_s[f'슬로프{days}일합'] = slope_sum_lagged(sl, days)
        df_s[f'신규슬로프{days}일합'] = slope_sum_lagged(sl, days)
        
    df_s['5일상한'] = 20;  df_s['5일하한'] = -20
    df_s['10일상한'] = 15; df_s['10일하한'] = -15
    df_s['20일상한'] = 20; df_s['20일하한'] = -20
    df_s['30일상한'] = 25; df_s['30일하한'] = -25
    df_s['40일상한'] = 30; df_s['40일하한'] = -30
    df_s['50일상한'] = 35; df_s['50일하한'] = -35
    df_s['60일상한'] = 40; df_s['60일하한'] = -40
    df_s['70일상한'] = 45; df_s['70일하한'] = -45
    
    max_val = float(df_s['SOXX'].max()) * 1.5
    for days in [5, 10, 20, 30, 40, 50, 60, 70]:
        sc = f'신규슬로프{days}일합'
        dc = f'{days}일하한'
        diff = df_s[dc] - df_s[sc]
        df_s[f'{days}일_신규_초록'] = np.where((diff >= 0) & (diff < 10), max_val, 0)
        df_s[f'{days}일_신규_주황'] = np.where((diff >= 10) & (diff < 20), max_val, 0)
        df_s[f'{days}일_신규_빨강'] = np.where((diff >= 20) & (diff < 30), max_val, 0)
        df_s[f'{days}일_신규_검정'] = np.where(diff >= 30, max_val, 0)
        
    # 엑셀식 테스트 슬로프 (SOXX 기준)
    soxx_vals = df_s['SOXX'].values
    date_ordinals = df_s['Date'].map(lambda d: d.toordinal()).values
    cal_sl = np.zeros(len(df_s))
    for i in range(1, len(df_s)):
        _raw_sl = excel_slope(soxx_vals[i-1:i+1], date_ordinals[i-1:i+1])
        _prev_p = soxx_vals[i-1] if soxx_vals[i-1] > 0 else REF_SOXX_SCALE
        cal_sl[i] = _raw_sl * (REF_SOXX_SCALE / _prev_p)
    df_s['테스트_일일슬로프'] = cal_sl
    for days in [5, 10, 20, 30, 40, 50, 60, 70, 80]:
        df_s[f'테스트_슬로프{days}일합'] = slope_sum_lagged(cal_sl, days + 1)
    for days in [5, 10, 20, 30, 40, 50, 60, 70]:
        sc = f'테스트_슬로프{days}일합'
        dc = f'{days}일하한'
        diff = df_s[dc] - df_s[sc]
        df_s[f'{days}일_테스트_초록'] = np.where((diff >= 0) & (diff < 10), max_val, 0)
        df_s[f'{days}일_테스트_주황'] = np.where((diff >= 10) & (diff < 20), max_val, 0)
        df_s[f'{days}일_테스트_빨강'] = np.where((diff >= 20) & (diff < 30), max_val, 0)
        df_s[f'{days}일_테스트_검정'] = np.where(diff >= 30, max_val, 0)

    # (FGI-VIX)/5 의 슬로프합 추가 (SOXX 전용 데이터프레임에도 보장)
    if '(FGI-VIX)/5' in df_s.columns:
        for days in [10, 20, 30, 40, 50, 60, 70]:
            prev_mean_fv5 = df_s['(FGI-VIX)/5'].shift(1).rolling(days).mean()
            drop_ratio_fv5 = (prev_mean_fv5 - df_s['(FGI-VIX)/5']) / (prev_mean_fv5.abs() + 1e-9)
            
            factor_fv5 = pd.Series(1.0, index=df_s.index)
            factor_fv5[drop_ratio_fv5 >= 0.10] = 1.10
            factor_fv5[drop_ratio_fv5 >= 0.20] = 1.20
            factor_fv5[drop_ratio_fv5 >= 0.30] = 1.30
            factor_fv5[drop_ratio_fv5 >= 0.40] = 1.40
            factor_fv5[drop_ratio_fv5 >= 0.50] = 1.50
            
            factor_fv5[drop_ratio_fv5 <= -0.10] = 0.90
            factor_fv5[drop_ratio_fv5 <= -0.20] = 0.80
            factor_fv5[drop_ratio_fv5 <= -0.30] = 0.70
            factor_fv5[drop_ratio_fv5 <= -0.40] = 0.60
            factor_fv5[drop_ratio_fv5 <= -0.50] = 0.50
            
            fv5_high_xd = df_s['(FGI-VIX)/5'].rolling(days).max()
            drop_from_high = fv5_high_xd - df_s['(FGI-VIX)/5']
            
            df_s[f'FV5_슬로프{days}일합'] = (drop_from_high + (df_s['(FGI-VIX)/5'] >= 5.0) * 1.5) * factor_fv5.values
        
    # 감마풋콜 및 파생 지표 (SOXX 기준)
    df_s['MA20'] = df_s['SOXX'].rolling(20, min_periods=1).mean()
    df_s['STD20'] = df_s['SOXX'].rolling(20, min_periods=1).std().fillna(0)
    df_s['BB_Lower'] = df_s['MA20'] - 2 * df_s['STD20']
    df_s['BB_Upper'] = df_s['MA20'] + 2 * df_s['STD20']
    df_s['Momentum10'] = df_s['SOXX'].pct_change(10).fillna(0)
    
    vix_s = df_s['VIX'] if 'VIX' in df_s.columns else pd.Series(20.0, index=df_s.index)
    fgi_s = df_s['FearGreedIndex'] if 'FearGreedIndex' in df_s.columns else pd.Series(50.0, index=df_s.index)
    pcr_s = df_s['PutCallRatio'] if 'PutCallRatio' in df_s.columns else pd.Series(0.8, index=df_s.index)
    gex_bil = df_s['GEX_Bil'] if 'GEX_Bil' in df_s.columns else pd.Series(0.0, index=df_s.index)
    
    df_s['Score_Bottom'] = (vix_s / 16.0) + (pcr_s * 1.5) + ((100.0 - fgi_s) / 10.0) - (gex_bil * 2.0) + np.where(df_s['SOXX'] < df_s['BB_Lower'], 3.0, 0.0) - (df_s['Momentum10'] * 10.0)
    df_s['Score_Top'] = (16.0 / (vix_s + 1e-10)) + (1.0 / (pcr_s + 1e-10)) + (fgi_s / 10.0) + (gex_bil * 0.5) + np.where(df_s['SOXX'] > df_s['BB_Upper'], 2.0, 0.0) + (df_s['Momentum10'] * 10.0)
    df_s['Hybrid_Bottom_Signal'] = df_s['Score_Bottom'] >= 20.0
    df_s['Hybrid_Top_Signal'] = df_s['Score_Top'] >= 16.5
    df_s['GammaPutCall_Bottom_Signal'] = (gex_bil <= -0.5) & (pcr_s >= 1.08)
    df_s['GammaPutCall_Top_Signal'] = (gex_bil >= 1.0) & (pcr_s <= 0.72)
    
    # 거래량 Z-score (SOXX 거래량 기반)
    df_s['Volume'] = df_s['SOXX_Volume'] if 'SOXX_Volume' in df_s.columns else df_s.get('Volume', 0)
    df_s['Vol_Z'] = (df_s['Volume'] - df_s['Volume'].rolling(50, min_periods=10).mean()) / (df_s['Volume'].rolling(50, min_periods=10).std() + 1e-5)
    
    # MACD 계산 (SOXX 가격 기반, 스케일 정규화 적용)
    _soxx_scale_fac = REF_SOXX_SCALE / df_s['SOXX'].replace(0, np.nan).bfill()
    ema12 = df_s['SOXX'].ewm(span=12, adjust=False).mean()
    ema26 = df_s['SOXX'].ewm(span=26, adjust=False).mean()
    df_s['MACD'] = (ema12 - ema26) * _soxx_scale_fac
    df_s['MACD_Signal'] = df_s['MACD'].ewm(span=9, adjust=False).mean()
    df_s['MACD_Hist'] = df_s['MACD'] - df_s['MACD_Signal']
    
    # 속도, 가속도, 슬로프10 (SOXX 가격 기반, 스케일 정규화 적용)
    x_arr_s = np.arange(10)
    var_x_s = np.var(x_arr_s)
    def calc_slope_soxx(y):
        if len(y) < 10: return 0
        return np.cov(x_arr_s, y)[0,1] / var_x_s
    df_s['SOXX_Slope10'] = df_s['SOXX'].rolling(10).apply(calc_slope_soxx, raw=True) * _soxx_scale_fac
    df_s['SOXX_Vel'] = df_s['SOXX'].pct_change(5).fillna(0)
    df_s['SOXX_Accel'] = df_s['SOXX_Vel'].diff(3).fillna(0)
    df_s['DD_Sq'] = df_s['SOXX_DD'] ** 2
    df_s['SOXX_Low252'] = df_s['SOXX'].rolling(252, min_periods=1).min()
    df_s['SOXX_RU'] = (df_s['SOXX'] - df_s['SOXX_Low252']) / (df_s['SOXX_Low252'] + 1e-10)
    df_s['RU_Pct'] = df_s['SOXX_RU'].rolling(252, min_periods=60).rank(pct=True)
    df_s['SOXX_20H'] = df_s['SOXX'].rolling(20, min_periods=1).max()
    df_s['RSI7_20H'] = df_s['SOXX_RSI7'].rolling(20, min_periods=1).max()
    df_s['RSI_Div'] = (df_s['SOXX'] >= df_s['SOXX_20H'] * 0.99) & (df_s['SOXX_RSI7'] < df_s['RSI7_20H'] - 5)
    _d_soxx = df_s['SOXX'].diff()
    _g2_s = _d_soxx.clip(lower=0).rolling(2, min_periods=1).mean()
    _l2_s = (-_d_soxx.clip(upper=0)).rolling(2, min_periods=1).mean()
    df_s['SOXX_RSI2'] = 100.0 - (100.0 / (1.0 + _g2_s / (_l2_s + 1e-9)))
    _rsi_min14_s = df_s['SOXX_RSI'].rolling(14, min_periods=1).min()
    _rsi_max14_s = df_s['SOXX_RSI'].rolling(14, min_periods=1).max()
    df_s['SOXX_StochRSI'] = (df_s['SOXX_RSI'] - _rsi_min14_s) / (_rsi_max14_s - _rsi_min14_s + 1e-9)
    _mh_m_s = df_s['MACD_Hist'].rolling(60, min_periods=10).mean()
    _mh_s_s = df_s['MACD_Hist'].rolling(60, min_periods=10).std()
    df_s['SOXX_MACD_Hist_Z'] = (df_s['MACD_Hist'] - _mh_m_s) / (_mh_s_s + 1e-9)
    df_s['SOXX_ROC10'] = df_s['SOXX'].pct_change(10) * 100.0
    _ma20_s = df_s['SOXX'].rolling(20, min_periods=1).mean()
    _md20_s = (df_s['SOXX'] - _ma20_s).abs().rolling(20, min_periods=1).mean()
    df_s['SOXX_CCI_Proxy'] = (df_s['SOXX'] - _ma20_s) / (0.015 * _md20_s + 1e-9) / 100.0
    
    # ── [3대 통합 괴물지표] SOXX 기준으로 100% 완전 연산 ──
    try:
        _m1 = (df_s['SKEW_Z'] > 0.5) | (df_s['HYG_RSI'] <= 25)
        _m2 = (df_s['MACD_Hist'] < -1.0) & (df_s['SOXX_Slope10'] < -1.0)
        _c1_1 = (_m1 & _m2) | ((np.log(np.maximum(df_s['VVIX'], 1e-5)) * df_s['DD_Sq'] * 100 > 1.0) & (df_s['SOXX_%B'] <= 0.02))
        
        _l1 = (df_s['Vol_Z'] > 1.5) | (df_s['HYG_RSI'] < 20)
        _p1 = (df_s['FearGreedIndex'] <= 15) | (df_s['VIX_Pct'] >= 0.9)
        _vvix_vel = df_s['VVIX'].diff(3) if 'VVIX' in df_s.columns else pd.Series(0, index=df_s.index)
        _c2_1 = (_l1 & _p1 & (df_s['SOXX_DD'] >= 0.06)) | ((_vvix_vel.diff(3) > 5.0) & (df_s['SOXX_RSI7'] <= 25) & (df_s['SOXX_DD'] >= 0.04))
        
        _g1 = (df_s['SOXX_Accel'] < -0.015) & (df_s['DD_Sq'] * df_s['VVIX'] > 1.0)
        _v1 = (df_s['SOXX_%B'] < 0.0) & (df_s['Vol_Z'] > 1.0) & (df_s['HYG_RSI'] <= 30)
        _c3_1 = (_g1 | _v1) & (df_s['SOXX_RSI'] <= 45) & (df_s['SOXX_DD'] >= 0.05)
        
        _o1 = (df_s['VVIX_Z'] > 1.5) | (df_s['VIX_Pct'] > 0.85)
        _r1 = (df_s['TNX_ROC'] > 0.1) | (df_s['SKEW_Z'] > 1.0)
        _t1 = (df_s['SOXX_RSI7'] <= 35) | (df_s['SOXX_%B'] <= 0.05)
        _c4_1 = (_o1 | _r1) & _t1 & (df_s['SOXX_DD'] >= 0.04) & (df_s['FearGreedIndex'] <= 40)
        
        df_s['c_all_1'] = _c1_1 & _c2_1 & _c3_1 & _c4_1
        
        # 2차 연구: 물리 에너지 (SOXX 기준)
        _ke2 = 0.5 * np.maximum(df_s['Vol_Z'], 0.1) * (np.abs(df_s['SOXX_Vel']) * 100)**2
        _pe2 = df_s['VIX'] * (df_s['SOXX_DD'] * 100)
        df_s['c2_2'] = (_ke2 * 20 > _pe2) & (df_s['Vol_Z'] > 0.1) & (df_s['SOXX_%B'] <= 0.10)
        
        # 3차 연구: 푸리에 파동 (SOXX 기준)
        df_s['c4_2'] = (df_s['FearGreedIndex'] <= 40) & (df_s['SOXX_DD'] >= 0.09) & (df_s['SOXX_%B'] <= 0.02) & (df_s['SOXX_Vel'] <= -0.035)
        
        # 통합 괴물지표 (OR) - SOXX 기준
        df_s['c_or_final'] = df_s['c_all_1'] | df_s['c2_2'] | df_s['c4_2']
    except Exception as e:
        df_s['c_all_1'] = False
        df_s['c2_2'] = False
        df_s['c4_2'] = False
        df_s['c_or_final'] = False
    
    df_s.set_index('Date', inplace=True)
    if 'soxx_bottom_ma_filter' not in df_s.columns:
        for _w in [10, 20, 30, 40, 50, 60, 70]:
            df_s[f'SOXX_MA{_w}'] = df_s['SOXX'].rolling(_w, min_periods=1).mean()
        df_s['soxx_bottom_ma_filter'] = (
            (df_s['SOXX'] <= df_s['SOXX_MA10']) &
            (df_s['SOXX'] <= df_s['SOXX_MA20']) &
            (df_s['SOXX'] <= df_s['SOXX_MA30']) &
            (df_s['SOXX'] <= df_s['SOXX_MA40']) &
            (df_s['SOXX'] <= df_s['SOXX_MA50']) &
            (df_s['SOXX'] <= df_s['SOXX_MA60']) &
            (df_s['SOXX'] <= df_s['SOXX_MA70'])
        )
    if 'soxx_top_ma_filter' not in df_s.columns:
        for _w in [10, 20, 30, 40, 50, 60, 70]:
            if f'SOXX_MA{_w}' not in df_s.columns:
                df_s[f'SOXX_MA{_w}'] = df_s['SOXX'].rolling(_w, min_periods=1).mean()
        df_s['soxx_top_ma_filter'] = (
            (df_s['SOXX'] >= df_s['SOXX_MA10']) &
            (df_s['SOXX'] >= df_s['SOXX_MA20']) &
            (df_s['SOXX'] >= df_s['SOXX_MA30']) &
            (df_s['SOXX'] >= df_s['SOXX_MA40']) &
            (df_s['SOXX'] >= df_s['SOXX_MA50']) &
            (df_s['SOXX'] >= df_s['SOXX_MA60']) &
            (df_s['SOXX'] >= df_s['SOXX_MA70'])
        )
    return df_s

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

with st.spinner('데이터 로딩 중...'):
    df_raw = fetch_and_process_data()
    
df_soxx_raw = compute_soxx_processed_data(df_raw)
df = df_raw.loc[df_raw.index >= pd.to_datetime('2020-01-01')].copy()
df_soxx = df_soxx_raw.loc[df_soxx_raw.index >= pd.to_datetime('2020-01-01')].copy()

# [실시간 연동 동기화] 슬로프합 / 기울기합 저점·고점 감지 갯수 및 플래그 사전 연산 (7대지표·통합지표·고점필터 연동용)
_qqq_bm_filt = df['qqq_bottom_ma_filter'].fillna(False) if 'qqq_bottom_ma_filter' in df.columns else pd.Series(True, index=df.index)
_qqq_tp_filt = df['qqq_top_ma_filter'].fillna(False) if 'qqq_top_ma_filter' in df.columns else pd.Series(True, index=df.index)
df['slope_detect_count_new'] = sum(((df[sc] <= th) & _qqq_bm_filt).astype(int) for sc, th in [
    ('신규슬로프10일합', -17.5), ('신규슬로프20일합', -19.4), ('신규슬로프30일합', -22.5),
    ('신규슬로프40일합', -25.2), ('신규슬로프50일합', -41.5), ('신규슬로프60일합', -47.4), ('신규슬로프70일합', -52.0)
])
df['slope_detect_count'] = df['slope_detect_count_new']
df['qqq_bottom_slope_flag'] = (df['slope_detect_count_new'] >= 1)

df['slope_detect_count_test'] = sum(((df[sc] <= th) & _qqq_bm_filt).astype(int) for sc, th in [
    ('테스트_슬로프10일합', -15.0), ('테스트_슬로프20일합', -17.6), ('테스트_슬로프30일합', -17.7),
    ('테스트_슬로프40일합', -21.2), ('테스트_슬로프50일합', -38.5), ('테스트_슬로프60일합', -38.7), ('테스트_슬로프70일합', -39.0)
])
df['angle_detect_count'] = df['slope_detect_count_test']
df['qqq_bottom_angle_flag'] = (df['slope_detect_count_test'] >= 1)

_raw_top_sl_q = sum(((df[sc] >= th) & (~df['qqq_bottom_slope_flag']) & _qqq_tp_filt).astype(int) for sc, th in [
    ('슬로프10일합', 24.9), ('슬로프20일합', 31.9), ('슬로프30일합', 40.9),
    ('슬로프40일합', 43.9), ('슬로프50일합', 48.1), ('슬로프60일합', 58.5), ('슬로프70일합', 70.0)
])
df['top_slope_detect_count'] = pd.Series(np.where(
    ((_raw_top_sl_q == 1) & (df['QQQ_RSI7'] >= 85.0)) |
    ((_raw_top_sl_q == 2) & (df['QQQ_RSI7'] >= 75.7)) |
    ((_raw_top_sl_q == 3) & (df['QQQ_RSI7'] >= 57.9)) |
    (_raw_top_sl_q >= 4), _raw_top_sl_q, 0), index=df.index)

_raw_top_ang_q = sum(((df[sc] >= th) & (~df['qqq_bottom_angle_flag']) & _qqq_tp_filt).astype(int) for sc, th in [
    ('테스트_슬로프10일합', 17.1), ('테스트_슬로프20일합', 28.1), ('테스트_슬로프30일합', 29.5),
    ('테스트_슬로프40일합', 36.6), ('테스트_슬로프50일합', 43.3), ('테스트_슬로프60일합', 48.8), ('테스트_슬로프70일합', 64.2)
])
df['top_angle_detect_count'] = pd.Series(np.where(
    ((_raw_top_ang_q == 1) & (df['QQQ_RSI7'] >= 84.2)) |
    ((_raw_top_ang_q == 2) & (df['QQQ_RSI7'] >= 76.6)) |
    ((_raw_top_ang_q == 3) & (df['QQQ_RSI7'] >= 65.4)) |
    (_raw_top_ang_q >= 4), _raw_top_ang_q, 0), index=df.index)

_soxx_bm_filt = df_soxx['soxx_bottom_ma_filter'].fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df_soxx.index)
_soxx_tp_filt = df_soxx['soxx_top_ma_filter'].fillna(False) if 'soxx_top_ma_filter' in df_soxx.columns else pd.Series(True, index=df_soxx.index)
df_soxx['slope_detect_count_new'] = sum(((df_soxx[sc] <= th) & _soxx_bm_filt).astype(int) for sc, th in [
    ('신규슬로프10일합', -13.3), ('신규슬로프20일합', -13.6), ('신규슬로프30일합', -13.6),
    ('신규슬로프40일합', -14.6), ('신규슬로프50일합', -18.1), ('신규슬로프60일합', -23.2), ('신규슬로프70일합', -24.1)
])
df_soxx['slope_detect_count'] = df_soxx['slope_detect_count_new']
df_soxx['soxx_bottom_slope_flag'] = (df_soxx['slope_detect_count_new'] >= 1)

df_soxx['slope_detect_count_test'] = sum(((df_soxx[sc] <= th) & _soxx_bm_filt).astype(int) for sc, th in [
    ('테스트_슬로프10일합', -11.9), ('테스트_슬로프20일합', -14.2), ('테스트_슬로프30일합', -14.2),
    ('테스트_슬로프40일합', -14.4), ('테스트_슬로프50일합', -16.6), ('테스트_슬로프60일합', -17.0), ('테스트_슬로프70일합', -27.8)
])
df_soxx['angle_detect_count'] = df_soxx['slope_detect_count_test']
df_soxx['soxx_bottom_angle_flag'] = (df_soxx['slope_detect_count_test'] >= 1)

_raw_top_sl_s = sum(((df_soxx[sc] >= th) & (~df_soxx['soxx_bottom_slope_flag']) & _soxx_tp_filt).astype(int) for sc, th in [
    ('슬로프10일합', 18.5), ('슬로프20일합', 18.5), ('슬로프30일합', 21.4),
    ('슬로프40일합', 26.0), ('슬로프50일합', 33.2), ('슬로프60일합', 42.6), ('슬로프70일합', 54.1)
])
df_soxx['top_slope_detect_count'] = pd.Series(np.where(
    ((_raw_top_sl_s == 1) & (df_soxx['SOXX_RSI7'] >= 75.5)) |
    ((_raw_top_sl_s == 2) & (df_soxx['SOXX_RSI7'] >= 75.3)) |
    ((_raw_top_sl_s == 3) & (df_soxx['SOXX_RSI7'] >= 73.2)) |
    (_raw_top_sl_s >= 4), _raw_top_sl_s, 0), index=df_soxx.index)

_raw_top_ang_s = sum(((df_soxx[sc] >= th) & (~df_soxx['soxx_bottom_angle_flag']) & _soxx_tp_filt).astype(int) for sc, th in [
    ('테스트_슬로프10일합', 10.9), ('테스트_슬로프20일합', 15.3), ('테스트_슬로프30일합', 19.3),
    ('테스트_슬로프40일합', 23.8), ('테스트_슬로프50일합', 30.5), ('테스트_슬로프60일합', 39.4), ('테스트_슬로프70일합', 60.1)
])
df_soxx['top_angle_detect_count'] = pd.Series(np.where(
    ((_raw_top_ang_s == 1) & (df_soxx['SOXX_RSI7'] >= 75.1)) |
    ((_raw_top_ang_s == 2) & (df_soxx['SOXX_RSI7'] >= 82.7)) |
    ((_raw_top_ang_s == 3) & (df_soxx['SOXX_RSI7'] >= 74.6)) |
    (_raw_top_ang_s >= 4), _raw_top_ang_s, 0), index=df_soxx.index)

# [실시간 연동 동기화] 감마풋콜 단독/혼합 신호 및 0~7단계 점수와 7대지표 100% 일치 보장 (1단계 임계값 및 10~70MA 필터 반영)
for _d_cur, _bm_f, _tp_f in [(df, _qqq_bm_filt, _qqq_tp_filt), (df_soxx, _soxx_bm_filt, _soxx_tp_filt)]:
    _sb_raw = (_d_cur['PutCallRatio'] - 1.0) * 8.0 - (_d_cur['GEX_Bil'] * 1.5)
    _sb_val = _sb_raw.where(_bm_f, -999.0)
    _sb_ths = get_7step_target_cutoffs_float(_sb_raw[_bm_f].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])
    _sb_th_r = _sb_ths[0]
    _d_cur['GammaPutCall_Bottom_Signal'] = (_sb_val >= _sb_th_r) & _bm_f
    _sb_sc = np.zeros(len(_d_cur), dtype=int)
    for _idx_s, _th_s in enumerate(_sb_ths, 1):
        _sb_sc = np.where((_sb_val >= _th_s) & _bm_f, _idx_s, _sb_sc)
    _d_cur['GammaPutCall_Bottom_Score'] = _sb_sc

    _st_raw = (1.0 - _d_cur['PutCallRatio']) * 8.0 + (_d_cur['GEX_Bil'] * 1.5)
    _st_mask = _tp_f & (~_d_cur['GammaPutCall_Bottom_Signal'])
    _st_val = _st_raw.where(_st_mask, -999.0)
    _st_ths = get_7step_target_cutoffs_float(_st_raw[_st_mask].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])
    _st_th_r = _st_ths[0]
    _d_cur['GammaPutCall_Top_Signal'] = (_st_val >= _st_th_r) & _st_mask
    _st_sc = np.zeros(len(_d_cur), dtype=int)
    for _idx_s, _th_s in enumerate(_st_ths, 1):
        _st_sc = np.where((_st_val >= _th_s) & _st_mask, _idx_s, _st_sc)
    _d_cur['GammaPutCall_Top_Score'] = _st_sc

    _hb_val = _d_cur['Score_Bottom'].where(_bm_f, -999.0)
    _hb_ths = get_7step_target_cutoffs_float(_d_cur.loc[_bm_f, 'Score_Bottom'].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])
    _hb_th_r = _hb_ths[0]
    _d_cur['Hybrid_Bottom_Signal'] = (_hb_val >= _hb_th_r) & _bm_f
    _hb_sc = np.zeros(len(_d_cur), dtype=int)
    for _idx_s, _th_s in enumerate(_hb_ths, 1):
        _hb_sc = np.where((_hb_val >= _th_s) & _bm_f, _idx_s, _hb_sc)
    _d_cur['Hybrid_Bottom_Score'] = _hb_sc

    _ht_mask = _tp_f & (~_d_cur['Hybrid_Bottom_Signal'])
    _ht_val = _d_cur['Score_Top'].where(_ht_mask, -999.0)
    _ht_ths = get_7step_target_cutoffs_float(_d_cur.loc[_ht_mask, 'Score_Top'].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])
    _ht_th_r = _ht_ths[0]
    _d_cur['Hybrid_Top_Signal'] = (_ht_val >= _ht_th_r) & _ht_mask
    _ht_sc = np.zeros(len(_d_cur), dtype=int)
    for _idx_s, _th_s in enumerate(_ht_ths, 1):
        _ht_sc = np.where((_ht_val >= _th_s) & _ht_mask, _idx_s, _ht_sc)
    _d_cur['Hybrid_Top_Score'] = _ht_sc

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
def render_bottom_test_us():
    target_asset = "QQQ"
    five_years_ago = pd.to_datetime('2020-01-01')
    df_test = df[df.index >= five_years_ago].copy()

    bottom_ma_valid = df['qqq_bottom_ma_filter'].reindex(df_test.index).fillna(False) if 'qqq_bottom_ma_filter' in df.columns else pd.Series(True, index=df_test.index)

    # 1. 공탐변동 저점 점수 (0~7) - 공탐변동탭과 동일한 동적 threshold 사용 (연동)
    fv5 = df_test['(FGI-VIX)/5']
    _fv5_p, _fv5_n, _fv5_s, _fv5_g, _fv5_y, _fv5_o, _fv5_r = get_7step_target_cutoffs_float(fv5[bottom_ma_valid].dropna(), ascending=True)
    score_panic = np.zeros(len(df_test))
    score_panic = np.where(fv5 <= _fv5_r, 1, score_panic)
    score_panic = np.where(fv5 <= _fv5_o, 2, score_panic)
    score_panic = np.where(fv5 <= _fv5_y, 3, score_panic)
    score_panic = np.where(fv5 <= _fv5_g, 4, score_panic)
    score_panic = np.where(fv5 <= _fv5_s, 5, score_panic)
    score_panic = np.where(fv5 <= _fv5_n, 6, score_panic)
    score_panic = np.where(fv5 <= _fv5_p, 7, score_panic)
    score_panic = np.where(bottom_ma_valid, score_panic, 0)
    is_panic = (score_panic > 0)

    # 2. 슬로프합 저점 점수 (0~7) - 슬로프합 탭 실시간 연산 결과와 100% 연동
    if 'slope_detect_count' in df_test.columns:
        score_slope = df_test['slope_detect_count'].fillna(0).astype(int).values
    else:
        score_slope = (
            ((df_test['신규슬로프10일합'] <= -17.5) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프20일합'] <= -19.4) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프30일합'] <= -22.5) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프40일합'] <= -25.2) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프50일합'] <= -41.5) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프60일합'] <= -47.4) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프70일합'] <= -52.0) & bottom_ma_valid).astype(int)
        ).values
    is_slope = (score_slope > 0)

    # 3. 기울기합 저점 점수 (0~7) - 기울기합 탭 실시간 연산 결과와 100% 연동
    if 'angle_detect_count' in df_test.columns:
        score_angle = df_test['angle_detect_count'].fillna(0).astype(int).values
    else:
        score_angle = (
            ((df_test['테스트_슬로프10일합'] <= -15.0) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프20일합'] <= -17.6) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프30일합'] <= -17.7) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프40일합'] <= -21.2) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프50일합'] <= -38.5) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프60일합'] <= -38.7) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프70일합'] <= -39.0) & bottom_ma_valid).astype(int)
        ).values
    is_angle = (score_angle > 0)

    # 4. 다중지표 저점 점수 (49개 조건 복합 계산)
    all_multi_conditions = [
        (df_test['QQQ_%B'] * (df_test['HYG_RSI'] / 100) <= 0.010),
        (df_test['FearGreedIndex'] * np.exp(df_test['TNX_ROC'] * 2) / (df_test['VIX'] + 1e-10) <= 0.35),
        (((df_test['FearGreedIndex'] - 50) / 20 + (df_test['QQQ_RSI'] - 50) / 15 + (df_test['QQQ_%B'] - 0.5) / 0.25 - df_test['VIX_Z']) <= -5.0),
        ((df_test['QQQ_%B'] <= 0.01) & (df_test['FearGreedIndex'] <= 6) & (df_test['VIX'] >= 25)),
        ((df_test['QQQ_%B'] <= -0.05) & (df_test['FearGreedIndex'] <= 7)),
        ((df_test['슬로프10일합'] <= -26.0) & (df_test['VIX'] >= 30) & (df_test['FearGreedIndex'] <= 9)),
        ((df_test['슬로프40일합'] <= -33.0) & (df_test['FearGreedIndex'] <= 8) & (df_test['QQQ_%B'] <= 0.02)),
        ((df_test['HYG_RSI'] <= 18) & (df_test['VIX'] >= 32)),
        ((df_test['FearGreedIndex'] <= 8) & (df_test['VIX'] >= 28) & (df_test['HYG_RSI'] <= 22)),
        ((df_test['슬로프5일합'] <= -20.0) & (df_test['QQQ_RSI'] <= 22) & (df_test['VIX'] >= 28)),
        ((df_test['QQQ_RSI7'] <= 15) & (df_test['FearGreedIndex'] <= 15)),
        ((df_test['QQQ_RSI7'] <= 18) & (df_test['FearGreedIndex'] <= 12)),
        ((df_test['QQQ_RSI7'] <= 20) & (df_test['FearGreedIndex'] <= 12)),
        ((df_test['QQQ_RSI7'] <= 22) & (df_test['FearGreedIndex'] <= 12)),
        ((df_test['VVIX_Z'] >= 3.0) & (df_test['FearGreedIndex'] <= 15)),
        ((df_test['VVIX_Z'] >= 2.5) & (df_test['FearGreedIndex'] <= 20)),
        ((df_test['VVIX_Pct'] >= 0.90) & (df_test['FearGreedIndex'] <= 10)),
        ((df_test['VVIX_Pct'] >= 0.90) & (df_test['QQQ_RSI7'] <= 22)),
        ((df_test['FearGreedIndex'].diff(7) <= -20) & (df_test['VIX_Pct'] >= 0.85)),
        (((30 - df_test['FearGreedIndex']) * (1 - df_test['QQQ_%B']) >= 18) & (df_test['VVIX_Pct'] >= 0.70)),
        (((25 - df_test['FearGreedIndex']) * (1 - df_test['QQQ_%B']) >= 12) & (df_test['VVIX_Pct'] >= 0.70)),
        (((df_test['VVIX'] / (df_test['QQQ_RSI7'] + 1e-5)) >= 5.0) & (df_test['FearGreedIndex'] <= 18) & (df_test['QQQ_DD'] >= 0.05)),
        (((df_test['VIX'] * df_test['VVIX'] / 1000) >= 2.5) & (df_test['FearGreedIndex'] <= 10) & (df_test['QQQ_DD'] >= 0.04)),
        (((df_test['VIX'] * df_test['VVIX'] / 1000) >= 2.5) & (df_test['FearGreedIndex'] <= 10) & (df_test['QQQ_DD'] >= 0.05)),
        (((25 - df_test['FearGreedIndex']) * (1 - df_test['QQQ_%B']) >= 15) & (df_test['VVIX_Pct'] >= 0.70)),
        (((20 - df_test['FearGreedIndex']) * (1 - df_test['QQQ_%B']) >= 10) & (df_test['VVIX_Pct'] >= 0.70)),
        (((30 - df_test['FearGreedIndex']) * (1 - df_test['QQQ_%B']) >= 18) & (df_test['VVIX_Pct'] >= 0.80)),
        ((np.log(np.maximum(df_test['VVIX_Z'] + 5.0, 1e-5)) * df_test['VIX_Pct'] >= 1.0) & (df_test['FearGreedIndex'] <= 12) & (df_test['QQQ_%B'] <= 0.15)),
        ((df_test['FearGreedIndex'] * np.exp(df_test['TNX_ROC'] * 3) <= 15) & (df_test['QQQ_RSI7'] <= 28) & (df_test['VIX_Pct'] >= 0.80)),
        (((df_test['VVIX'] / (df_test['QQQ_RSI7'] + 1e-5)) >= 4.5) & (df_test['FearGreedIndex'] <= 30) & (df_test['QQQ_DD'] >= 0.05)),
        (((df_test['VVIX'] / (df_test['QQQ_RSI7'] + 1e-5)) >= 3.5) & (df_test['FearGreedIndex'] <= 22) & (df_test['QQQ_DD'] >= 0.05)),
        ((df_test['QQQ_%B'] <= 0.10) & (df_test['QQQ_RSI7'] <= 40) & (df_test['FearGreedIndex'] <= 30) & (df_test['VIX_Pct'] >= 0.60) & (df_test['VVIX_Pct'] >= 0.50)),
        ((100 / (df_test['QQQ_RSI7'] + 1e-5) + df_test['DD_Pct'] * 3 >= 7.0) & (df_test['FGI_Pct'] <= 0.30)),
        ((100 / (df_test['QQQ_RSI7'] + 1e-5) + df_test['DD_Pct'] * 4 >= 8.0) & (df_test['FGI_Pct'] <= 0.30)),
        ((df_test['QQQ_%B'] <= 0.15) & (df_test['QQQ_RSI7'] <= 35) & (df_test['FearGreedIndex'] <= 20) & (df_test['VIX_Pct'] >= 0.60) & (df_test['VVIX_Pct'] >= 0.50)),
        (((25 - df_test['FearGreedIndex']) * (1.5 - df_test['QQQ_%B'] * 1.5) >= 18) & (df_test['VVIX_Pct'] >= 0.50) & (df_test['DD_Pct'] >= 0.70)),
        (((30 - df_test['FearGreedIndex']) * (1.5 - df_test['QQQ_%B'] * 1.5) >= 25) & (df_test['VVIX_Pct'] >= 0.50) & (df_test['DD_Pct'] >= 0.40)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 1.2) & (df_test['FearGreedIndex'] <= 12) & (df_test['QQQ_DD'] >= 0.05)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 1.5) & (df_test['FearGreedIndex'] <= 12) & (df_test['QQQ_DD'] >= 0.05)),
        (((df_test['VVIX'] / (df_test['QQQ_RSI7'] + 1e-5)) >= 2.5) & (df_test['FearGreedIndex'] <= 40) & (df_test['QQQ_DD'] >= 0.05)),
        (((df_test['VVIX'] / (df_test['QQQ_RSI7'] + 1e-5)) >= 3.0) & (df_test['FearGreedIndex'] <= 45) & (df_test['QQQ_DD'] >= 0.05)),
        ((df_test['QQQ_%B'] <= 0.25) & (df_test['QQQ_RSI7'] <= 50) & (df_test['FearGreedIndex'] <= 40) & (df_test['VIX_Pct'] >= 0.40) & (df_test['VVIX_Pct'] >= 0.40)),
        ((140 / (df_test['QQQ_RSI7'] + 1e-5) + df_test['DD_Pct'] * 2 >= 6.0) & (df_test['FGI_Pct'] <= 0.35)),
        ((df_test['QQQ_%B'] <= 0.20) & (df_test['QQQ_RSI7'] <= 50) & (df_test['FearGreedIndex'] <= 45) & (df_test['VIX_Pct'] >= 0.40) & (df_test['VVIX_Pct'] >= 0.40)),
        ((100 / (df_test['QQQ_RSI7'] + 1e-5) + df_test['DD_Pct'] * 2 >= 5.0) & (df_test['FGI_Pct'] <= 0.35)),
        (((40 - df_test['FearGreedIndex']) * (1.5 - df_test['QQQ_%B'] * 1.5) >= 25) & (df_test['VVIX_Pct'] >= 0.30) & (df_test['DD_Pct'] >= 0.50)),
        (((35 - df_test['FearGreedIndex']) * (1.5 - df_test['QQQ_%B'] * 1.5) >= 20) & (df_test['VVIX_Pct'] >= 0.30) & (df_test['DD_Pct'] >= 0.50)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 0.5) & (df_test['FearGreedIndex'] <= 18) & (df_test['QQQ_DD'] >= 0.05)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 0.8) & (df_test['FearGreedIndex'] <= 18) & (df_test['QQQ_DD'] >= 0.05))
    ]
    mc = sum((cond & bottom_ma_valid).fillna(False).astype(int) for cond in all_multi_conditions)
    df_test['multi_count'] = mc
    _m_r, _m_o, _m_y, _m_g, _m_s, _m_n, _m_p = get_7step_quantiles_int(mc, min_val=1)
    score_multi = np.zeros(len(df_test))
    score_multi = np.where(mc >= _m_r, 1, score_multi)
    score_multi = np.where(mc >= _m_o, 2, score_multi)
    score_multi = np.where(mc >= _m_y, 3, score_multi)
    score_multi = np.where(mc >= _m_g, 4, score_multi)
    score_multi = np.where(mc >= _m_s, 5, score_multi)
    score_multi = np.where(mc >= _m_n, 6, score_multi)
    score_multi = np.where(mc >= _m_p, 7, score_multi)
    score_multi = np.where(bottom_ma_valid, score_multi, 0)
    is_multi = (score_multi > 0)

    # 5. 통합지표 (0~7)
    c_or_final = df_test['c_or_final'] if 'c_or_final' in df_test.columns else pd.Series(False, index=df_test.index)
    is_unified = c_or_final.fillna(False).astype(bool) & bottom_ma_valid
    score_unified = np.where(is_unified, 7, 0)

    # 6. 감마 하이브리드 (0~7단계 점수 연동)
    is_gamma_hybrid = (df_test['Hybrid_Bottom_Signal'].fillna(False).astype(bool) if 'Hybrid_Bottom_Signal' in df_test.columns else pd.Series(False, index=df_test.index)) & bottom_ma_valid
    score_gamma_hybrid = np.where(bottom_ma_valid, df_test['Hybrid_Bottom_Score'].fillna(0).astype(int), 0) if 'Hybrid_Bottom_Score' in df_test.columns else np.where(is_gamma_hybrid, 7, 0)

    # 7. 감마 싱글 (0~7단계 점수 연동)
    is_gamma_single = (df_test['GammaPutCall_Bottom_Signal'].fillna(False).astype(bool) if 'GammaPutCall_Bottom_Signal' in df_test.columns else pd.Series(False, index=df_test.index)) & bottom_ma_valid
    score_gamma_single = np.where(bottom_ma_valid, df_test['GammaPutCall_Bottom_Score'].fillna(0).astype(int), 0) if 'GammaPutCall_Bottom_Score' in df_test.columns else np.where(is_gamma_single, 7, 0)

    # ── 1번 차트 데이터: 동시 감지된 7대 지표 갯수 (0~7개) ──
    total_detected_count = (
        is_panic.astype(int) +
        is_slope.astype(int) +
        is_angle.astype(int) +
        is_multi.astype(int) +
        is_unified.astype(int) +
        is_gamma_hybrid.astype(int) +
        is_gamma_single.astype(int)
    )
    df_test['total_detected_count'] = total_detected_count

    # [2020년 3월 해결 ②] 사전 연산된 qqq_bottom_ma_filter 재사용 (슬라이싱 이후 재연산으로 인한 초기 70거래일 NaN 누락 방지)
    total_detected_count_chart1 = total_detected_count.copy()
    total_detected_count_chart1[~bottom_ma_valid] = 0
    df_test['total_detected_count_chart1'] = total_detected_count_chart1

    # ── 2번 차트 데이터: 7개 지표 점수 총합 (0~49점) ──
    total_score_sum = (
        score_panic +
        score_slope +
        score_angle +
        score_multi +
        score_unified +
        score_gamma_hybrid +
        score_gamma_single
    )
    total_score_sum = np.where(bottom_ma_valid, total_score_sum, 0)
    df_test['total_score_sum'] = total_score_sum

    hd_test = [fmt_date_kor(d) for d in df_test.index]
    max_qqq_test = float(df_test['QQQ'].max()) * 1.2

    # 기간 라디오 연동 및 인덱스 범위 계산
    if active_period_days:
        target_date_test = datetime.date.today() - datetime.timedelta(days=active_period_days)
        try:
            start_idx_test = df_test.index.get_indexer([pd.to_datetime(target_date_test)], method='nearest')[0]
        except:
            start_idx_test = max(0, len(df_test) - active_period_days)
    else:
        start_idx_test = 0
    end_idx_test = len(df_test) - 1

    if start_idx_test < len(df_test):
        qqq_slice_test = df_test['QQQ'].iloc[start_idx_test:end_idx_test+1]
        q_min_t, q_max_t = float(qqq_slice_test.min()), float(qqq_slice_test.max())
    else:
        q_min_t, q_max_t = float(df_test['QQQ'].min()), float(df_test['QQQ'].max())
    qqq_y_range_test = [q_min_t * 0.95, q_max_t * 1.05]

    TH_SIG = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"
    TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

    # ══════════════════════════════════════════════════════════
    # 1. 1번 차트 : 7개 미국저점 지표 감지 갯수별 시각화 (빨주노초하남보)
    # ══════════════════════════════════════════════════════════
    st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 1. 미국저점 7대 지표 감지 갯수별 신호 (빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

    count_color_map = [
        (df_test['total_detected_count_chart1'] == 1, '#D50000', 'rgba(213, 0, 0, 1.0)', '1개 감지 (빨강)'),
        (df_test['total_detected_count_chart1'] == 2, '#EF6C00', 'rgba(239, 108, 0, 1.0)', '2개 감지 (주황)'),
        (df_test['total_detected_count_chart1'] == 3, '#FBC02D', 'rgba(251, 192, 45, 1.0)', '3개 감지 (노랑)'),
        (df_test['total_detected_count_chart1'] == 4, '#4CAF50', 'rgba(76, 175, 80, 1.0)', '4개 감지 (초록)'),
        (df_test['total_detected_count_chart1'] == 5, '#81D4FA', 'rgba(129, 212, 250, 1.0)', '5개 감지 (하늘)'),
        (df_test['total_detected_count_chart1'] == 6, '#283593', 'rgba(40, 53, 147, 1.0)', '6개 감지 (남색)'),
        (df_test['total_detected_count_chart1'] >= 7, '#9C27B0', 'rgba(156, 39, 176, 1.0)', '7개 감지 (보라)'),
    ]

    # 1번 차트 상단 색깔 감지표 (최근 100개)
    sig_dates_1 = df_test[df_test['total_detected_count_chart1'] >= 1].index.sort_values(ascending=False)[:100]
    if len(sig_dates_1) > 0:
        dates_row_1 = []
        counts_row_1 = []
        cnt_color_dict = {1: '#D50000', 2: '#EF6C00', 3: '#FBC02D', 4: '#4CAF50', 5: '#81D4FA', 6: '#283593', 7: '#9C27B0'}
        for dt in sig_dates_1:
            cnt_v = int(df_test.loc[dt, 'total_detected_count_chart1'])
            bg_col = cnt_color_dict.get(cnt_v, '#9C27B0')
            txt_col = bg_col
            dates_row_1.append(f"<td style='background:{bg_col};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
            counts_row_1.append(f"<td style='color:{txt_col};font-weight:bold;{TD_SIG}'>{cnt_v}개</td>")

        table_html_1 = f"""
        <div style='margin-bottom:0.2rem;'>
        <span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 7대 저점 지표 동시 감지 갯수 신호 (최근 100개)</span>
        <div style='overflow-x:auto;margin-top:3px;'>
        <table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>
        <tbody>
        <tr><th style='{TH_SIG}'>날짜</th>{"".join(dates_row_1)}</tr>
        <tr><th style='{TH_SIG}'>갯수</th>{"".join(counts_row_1)}</tr>
        </tbody>
        </table></div></div>
        """
        st.markdown(table_html_1, unsafe_allow_html=True)

    fig_test_1 = make_subplots(specs=[[{"secondary_y": True}]])
    add_ma_lines_to_chart(fig_test_1, df_test, 'QQQ', hd_test, secondary_y=False)
    # QQQ 주축 라인
    fig_test_1.add_trace(go.Scatter(
        x=hd_test, y=df_test['QQQ'], name=target_asset, mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)

    # 감지막대그래프
    for cond_c, hex_c, rgba_c, lbl in count_color_map:
        fig_test_1.add_trace(go.Bar(
            x=hd_test, y=np.where(cond_c, max_qqq_test, np.nan),
            name=lbl, marker_color=rgba_c, showlegend=False,
            marker_line_width=0.5, marker_line_color='white',
            hovertemplate=get_color_hover(rgba_c, cond_c)
        ), secondary_y=False)

    fig_test_1.update_layout(
        **COMMON_LAYOUT,
        height=480,
        margin=dict(l=0, r=65, t=45, b=10),
        showlegend=False,
        barmode='overlay',
        bargap=0
    )
    fig_test_1.update_xaxes(type='category', range=[start_idx_test, end_idx_test], **crosshair_xaxis())
    fig_test_1.update_yaxes(range=qqq_y_range_test, **crosshair_yaxis(), secondary_y=False)
    fig_test_1.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
    fig_test_1.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_1.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_1.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_test_1, use_container_width=True, config=COMMON_CONFIG, key="tab_test_bottom_count_chart_v400")

    # 1번 차트 하단 지표검증결과 통계표
    test_1_conditions = {
        "**[빨간색] 1단계 (1개 감지)**": (df_test['total_detected_count_chart1'] == 1, "7대 저점 지표 중 1개 단독 감지"),
        "**[주황색] 2단계 (2개 감지)**": (df_test['total_detected_count_chart1'] == 2, "7대 저점 지표 중 2개 동시 감지"),
        "**[노란색] 3단계 (3개 감지)**": (df_test['total_detected_count_chart1'] == 3, "7대 저점 지표 중 3개 동시 감지"),
        "**[초록색] 4단계 (4개 감지)**": (df_test['total_detected_count_chart1'] == 4, "7대 저점 지표 중 4개 동시 감지"),
        "**[하늘색] 5단계 (5개 감지)**": (df_test['total_detected_count_chart1'] == 5, "7대 저점 지표 중 5개 동시 감지"),
        "**[남색] 6단계 (6개 감지)**":   (df_test['total_detected_count_chart1'] == 6, "7대 저점 지표 중 6개 동시 감지"),
        "**[보라색] 7단계 (7개 전체)**": (df_test['total_detected_count_chart1'] >= 7, "7대 저점 지표 7개 전체 동시 감지"),
        "**7대 지표 종합 감지 (1개 이상)**": (df_test['total_detected_count_chart1'] >= 1, "7대 저점 지표 중 1개 이상 동시 감지"),
        "**7대 지표 강력 감지 (4개 이상)**": (df_test['total_detected_count_chart1'] >= 4, "7대 저점 지표 중 4개 이상 동시 감지 (4~7단계)")
    }
    stats_test_1 = calculate_indicator_stats(df_test, target_asset, test_1_conditions)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_test_1, f"1번 차트: 7대 저점 지표 갯수별 검증결과 ({target_asset} 저점 대비 실시간 자동 업데이트)")

    st.markdown("<br><hr style='border:1px solid #333;'><br>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════
    # 2. 2번 차트 : 각 감지색깔 점수합(1점~49점) 7구간 시각화 (빨주노초하남보)
    # ══════════════════════════════════════════════════════════
    st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 2. 미국저점 7대 지표 색깔별 점수합산 신호 (총합 49점 만점 ➔ 빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

    # 7단계 점수합 단일 감지 임계값 (보라 5~10, 남 11~30, 하 31~50, 초 51~80, 노 81~110, 주 111~150, 빨 151~200)
    t2_r, t2_o, t2_y, t2_g, t2_s, t2_n, t2_p = get_7step_quantiles_int(df_test['total_score_sum'], min_val=1)
    score_color_map = [
        ((df_test['total_score_sum'] >= t2_r) & (df_test['total_score_sum'] < t2_o), '#D50000', 'rgba(213, 0, 0, 1.0)', f'1단계(빨강: {t2_r}〜{t2_o-1}점)'),
        ((df_test['total_score_sum'] >= t2_o) & (df_test['total_score_sum'] < t2_y), '#EF6C00', 'rgba(239, 108, 0, 1.0)', f'2단계(주황: {t2_o}〜{t2_y-1}점)'),
        ((df_test['total_score_sum'] >= t2_y) & (df_test['total_score_sum'] < t2_g), '#FBC02D', 'rgba(251, 192, 45, 1.0)', f'3단계(노랑: {t2_y}〜{t2_g-1}점)'),
        ((df_test['total_score_sum'] >= t2_g) & (df_test['total_score_sum'] < t2_s), '#4CAF50', 'rgba(76, 175, 80, 1.0)', f'4단계(초록: {t2_g}〜{t2_s-1}점)'),
        ((df_test['total_score_sum'] >= t2_s) & (df_test['total_score_sum'] < t2_n), '#81D4FA', 'rgba(129, 212, 250, 1.0)', f'5단계(하늘: {t2_s}〜{t2_n-1}점)'),
        ((df_test['total_score_sum'] >= t2_n) & (df_test['total_score_sum'] < t2_p), '#283593', 'rgba(40, 53, 147, 1.0)', f'6단계(남색: {t2_n}〜{t2_p-1}점)'),
        ((df_test['total_score_sum'] >= t2_p), '#9C27B0', 'rgba(156, 39, 176, 1.0)', f'7단계(보라: {t2_p}점 이상)'),
    ]

    # 2번 차트 상단 색깔 감지표 (최근 100개)
    sig_dates_2 = df_test[df_test['total_score_sum'] >= t2_r].index.sort_values(ascending=False)[:100]
    if len(sig_dates_2) > 0:
        dates_row_2 = []
        scores_row_2 = []
        for dt in sig_dates_2:
            sc_v = int(df_test.loc[dt, 'total_score_sum'])
            bg_col = '#9C27B0' if sc_v >= t2_p else '#283593' if sc_v >= t2_n else '#81D4FA' if sc_v >= t2_s else '#4CAF50' if sc_v >= t2_g else '#FBC02D' if sc_v >= t2_y else '#EF6C00' if sc_v >= t2_o else '#D50000'
            txt_col = bg_col
            dates_row_2.append(f"<td style='background:{bg_col};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
            scores_row_2.append(f"<td style='color:{txt_col};font-weight:bold;{TD_SIG}'>{sc_v}점</td>")

        table_html_2 = f"""
        <div style='margin-bottom:0.2rem;'>
        <span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 7대 저점 지표 합산 점수(1~49점) 신호 (최근 100개)</span>
        <div style='overflow-x:auto;margin-top:3px;'>
        <table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>
        <tbody>
        <tr><th style='{TH_SIG}'>날짜</th>{"".join(dates_row_2)}</tr>
        <tr><th style='{TH_SIG}'>점수</th>{"".join(scores_row_2)}</tr>
        </tbody>
        </table></div></div>
        """
        st.markdown(table_html_2, unsafe_allow_html=True)

    fig_test_2 = make_subplots(specs=[[{"secondary_y": True}]])
    add_ma_lines_to_chart(fig_test_2, df_test, 'QQQ', hd_test, secondary_y=False)
    # QQQ 주축 라인
    fig_test_2.add_trace(go.Scatter(
        x=hd_test, y=df_test['QQQ'], name=target_asset, mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)

    # 감지막대그래프
    for cond_s, hex_s, rgba_s, lbl in score_color_map:
        fig_test_2.add_trace(go.Bar(
            x=hd_test, y=np.where(cond_s, max_qqq_test, np.nan),
            name=lbl, marker_color=rgba_s, showlegend=False,
            marker_line_width=0.5, marker_line_color='white',
            hovertemplate=get_color_hover(rgba_s, cond_s)
        ), secondary_y=False)

    fig_test_2.update_layout(
        **COMMON_LAYOUT,
        height=480,
        margin=dict(l=0, r=65, t=45, b=10),
        showlegend=False,
        barmode='overlay',
        bargap=0
    )
    fig_test_2.update_xaxes(type='category', range=[start_idx_test, end_idx_test], **crosshair_xaxis())
    fig_test_2.update_yaxes(range=qqq_y_range_test, **crosshair_yaxis(), secondary_y=False)
    fig_test_2.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
    fig_test_2.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_2.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_2.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_test_2, use_container_width=True, config=COMMON_CONFIG, key="tab_test_bottom_score_chart_v400")

    # 2번 차트 하단 지표검증결과 통계표
    test_2_conditions = {
        f"**[빨강] 1단계 ({t2_r}〜{t2_o-1}점)**": ((df_test['total_score_sum'] >= t2_r) & (df_test['total_score_sum'] < t2_o), f"합산 점수 {t2_r}〜{t2_o-1}점 (단독 감지)"),
        f"**[주황] 2단계 ({t2_o}〜{t2_y-1}점)**": ((df_test['total_score_sum'] >= t2_o) & (df_test['total_score_sum'] < t2_y), f"합산 점수 {t2_o}〜{t2_y-1}점 (단독 감지)"),
        f"**[노랑] 3단계 ({t2_y}〜{t2_g-1}점)**": ((df_test['total_score_sum'] >= t2_y) & (df_test['total_score_sum'] < t2_g), f"합산 점수 {t2_y}〜{t2_g-1}점 (단독 감지)"),
        f"**[초록] 4단계 ({t2_g}〜{t2_s-1}점)**": ((df_test['total_score_sum'] >= t2_g) & (df_test['total_score_sum'] < t2_s), f"합산 점수 {t2_g}〜{t2_s-1}점 (단독 감지)"),
        f"**[하늘] 5단계 ({t2_s}〜{t2_n-1}점)**": ((df_test['total_score_sum'] >= t2_s) & (df_test['total_score_sum'] < t2_n), f"합산 점수 {t2_s}〜{t2_n-1}점 (단독 감지)"),
        f"**[남색] 6단계 ({t2_n}〜{t2_p-1}점)**": ((df_test['total_score_sum'] >= t2_n) & (df_test['total_score_sum'] < t2_p), f"합산 점수 {t2_n}〜{t2_p-1}점 (단독 감지)"),
        f"**[보라] 7단계 ({t2_p}점 이상)**": (df_test['total_score_sum'] >= t2_p, f"합산 점수 {t2_p}점 이상 (단독 감지)"),
        f"**점수합 종합 감지 ({t2_r}점 이상)**": (df_test['total_score_sum'] >= t2_r, f"합산 점수 {t2_r}점 이상 (1단계 이상)"),
        f"**점수합 강력 감지 ({t2_s}점 이상)**": (df_test['total_score_sum'] >= t2_s, f"합산 점수 {t2_s}점 이상 (5〜7단계)")
    }
    stats_test_2 = calculate_indicator_stats(df_test, target_asset, test_2_conditions)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_test_2, f"2번 차트: 7대 저점 지표 점수합 검증결과 ({target_asset} 저점 대비 실시간 자동 업데이트)")


def render_bottom_panic_us():
    target_asset = "QQQ"
    five_years_ago = pd.to_datetime('2020-01-01')
    df1 = df[df.index >= five_years_ago]

    bottom_ma_valid = df['qqq_bottom_ma_filter'].reindex(df1.index).fillna(False) if 'qqq_bottom_ma_filter' in df.columns else pd.Series(True, index=df1.index)

    fv_p, fv_n, fv_s, fv_g, fv_y, fv_o, fv_r = get_7step_target_cutoffs_float(df1.loc[bottom_ma_valid, '(FGI-VIX)/5'], ascending=True)
    color_cond_map = [
        ((df1['(FGI-VIX)/5'] <= fv_p) & bottom_ma_valid, '#9C27B0', '#FFFFFF', 'rgba(156, 39, 176, 1.0)'),
        ((df1['(FGI-VIX)/5'] > fv_p) & (df1['(FGI-VIX)/5'] <= fv_n) & bottom_ma_valid, '#283593', '#FFFFFF', 'rgba(40, 53, 147, 1.0)'),
        ((df1['(FGI-VIX)/5'] > fv_n) & (df1['(FGI-VIX)/5'] <= fv_s) & bottom_ma_valid, '#81D4FA', '#000000', 'rgba(129, 212, 250, 1.0)'),
        ((df1['(FGI-VIX)/5'] > fv_s) & (df1['(FGI-VIX)/5'] <= fv_g) & bottom_ma_valid, '#4CAF50', '#FFFFFF', 'rgba(76, 175, 80, 1.0)'),
        ((df1['(FGI-VIX)/5'] > fv_g) & (df1['(FGI-VIX)/5'] <= fv_y) & bottom_ma_valid, '#FBC02D', '#000000', 'rgba(251, 192, 45, 1.0)'),
        ((df1['(FGI-VIX)/5'] > fv_y) & (df1['(FGI-VIX)/5'] <= fv_o) & bottom_ma_valid, '#EF6C00', '#000000', 'rgba(239, 108, 0, 1.0)'),
        ((df1['(FGI-VIX)/5'] > fv_o) & (df1['(FGI-VIX)/5'] <= fv_r) & bottom_ma_valid, '#D50000', '#FFFFFF', 'rgba(213, 0, 0, 1.0)'),
    ]

    date_color_map = {}
    for cond, bg, fg, _ in reversed(color_cond_map):
        for d in df1[cond].index:
            date_color_map[d] = (bg, fg)
    all_detected_sorted = sorted(date_color_map.keys(), reverse=True)[:100]

    TH_SIG = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;"
    TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;"

    date_cells = "".join([f"<td style='background:{date_color_map[d][0]};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(d)}</td>" for d in all_detected_sorted]) if all_detected_sorted else ""
    vix_cells = "".join([f"<td style='color:{date_color_map[d][0]};font-weight:bold;{TD_SIG}'>{df1.loc[d, 'VIX']:.2f}</td>" for d in all_detected_sorted]) if all_detected_sorted else ""
    fgi_cells = "".join([f"<td style='color:{date_color_map[d][0]};font-weight:bold;{TD_SIG}'>{df1.loc[d, 'FearGreedIndex']:.1f}</td>" for d in all_detected_sorted]) if all_detected_sorted else ""
    fv5_cells = "".join([f"<td style='color:{date_color_map[d][0]};font-weight:bold;{TD_SIG}'>{df1.loc[d, '(FGI-VIX)/5']:.2f}</td>" for d in all_detected_sorted]) if all_detected_sorted else ""

    _html_val = (
        f"<div style='margin-bottom:0.2rem;'>"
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
    st.session_state['summary_us_low_1_panic'] = _html_val
    st.markdown(_html_val, unsafe_allow_html=True)

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    for ev in static_historical_events:
        s_d, e_d = parse_period(ev['period'])
        fig.add_vrect(x0=s_d, x1=e_d, fillcolor="gray", opacity=0.8, layer="below", line_width=0,
                      annotation_text=ev['title'], annotation_position="top left", annotation_font_size=9, annotation_font_color="white")

    hd1 = [fmt_date_kor(d) for d in df1.index]

    add_ma_lines_to_chart(fig, df1, 'QQQ', hd1, secondary_y=False)
    fig.add_trace(go.Scatter(x=hd1, y=df1['QQQ'], name=target_asset, mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3), marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)), hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'), secondary_y=False)
    fig.add_trace(go.Scatter(x=hd1, y=df1['VIX'], name='VIX', line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), hovertemplate='VIX: %{y:.2f}<extra></extra>'), secondary_y=True)
    fig.add_trace(go.Scatter(x=hd1, y=df1['FearGreedIndex'], name='FGI', line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7), hovertemplate='FGI: %{y:.1f}<extra></extra>'), secondary_y=True)
    fig.add_trace(go.Scatter(x=hd1, y=df1['(FGI-VIX)/5'], name='(FGI-VIX)/5', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), hovertemplate='(FGI-VIX)/5: %{y:.2f}<extra></extra>'), secondary_y=True)

    # 색깔 감지 그래프 윤곽선 추가: 두께 0.25, 색깔 흰색
    max_qqq = float(df1['QQQ'].max()) * 1.2
    for cond, _bg, _fg, fc in color_cond_map:
        fig.add_trace(go.Bar(x=hd1, y=np.where(cond, max_qqq, np.nan), 
            marker_color=fc, showlegend=False, 
            marker_line_width=0.5,
            marker_line_color='white', hovertemplate=get_color_hover(fc, cond)), secondary_y=False)

    if active_period_days:
        target_date = datetime.date.today() - datetime.timedelta(days=active_period_days)
        detected_indices = [i for i, d in enumerate(df1.index) if d >= pd.to_datetime(target_date)]
        initial_x_range = [detected_indices[0], len(hd1) - 1] if detected_indices else None
        if detected_indices:
            qqq_1y = df1['QQQ'].iloc[detected_indices[0]:]
            q_min, q_max = float(qqq_1y.min()), float(qqq_1y.max())
            qqq_y_range = [q_min * 0.95, q_max * 1.05]
        else:
            qqq_y_range = [float(df1['QQQ'].min()) * 0.95, float(df1['QQQ'].max()) * 1.05]
    else:
        initial_x_range = None
        q_min, q_max = float(df1['QQQ'].min()), float(df1['QQQ'].max())
        qqq_y_range = [q_min * 0.95, q_max * 1.05]

    fig.update_layout(
        **COMMON_LAYOUT, 
        height=480,
        margin=dict(l=0, r=65, t=45, b=10),
        showlegend=False,
        barmode='overlay',
        bargap=0
    )
    if initial_x_range:
        fig.update_xaxes(range=initial_x_range, type='category', **crosshair_xaxis())
    else:
        fig.update_xaxes(type='category', **crosshair_xaxis())

    fig.update_yaxes(range=qqq_y_range, **crosshair_yaxis(), secondary_y=False)
    fig.update_yaxes(**crosshair_yaxis(range=[-10,120]), secondary_y=True)

    fig.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key="tab1_us_fgi_chart_v400")

    # 실시간 지표검증결과 자동 계산 (QQQ 기준)
    _bm_all = df['qqq_bottom_ma_filter'].fillna(False) if 'qqq_bottom_ma_filter' in df.columns else pd.Series(True, index=df.index)
    fgi_conditions = {
        f"**[빨간색] 1단계 (FV5 {fv_o:.2f}~{fv_r:.2f})**": ((df['(FGI-VIX)/5'] > fv_o) & (df['(FGI-VIX)/5'] <= fv_r) & _bm_all, f"FV5 {fv_o:.2f} ~ {fv_r:.2f}"),
        f"**[주황색] 2단계 (FV5 {fv_y:.2f}~{fv_o:.2f})**": ((df['(FGI-VIX)/5'] > fv_y) & (df['(FGI-VIX)/5'] <= fv_o) & _bm_all, f"FV5 {fv_y:.2f} ~ {fv_o:.2f}"),
        f"**[노란색] 3단계 (FV5 {fv_g:.2f}~{fv_y:.2f})**": ((df['(FGI-VIX)/5'] > fv_g) & (df['(FGI-VIX)/5'] <= fv_y) & _bm_all, f"FV5 {fv_g:.2f} ~ {fv_y:.2f}"),
        f"**[초록색] 4단계 (FV5 {fv_s:.2f}~{fv_g:.2f})**": ((df['(FGI-VIX)/5'] > fv_s) & (df['(FGI-VIX)/5'] <= fv_g) & _bm_all, f"FV5 {fv_s:.2f} ~ {fv_g:.2f}"),
        f"**[하늘색] 5단계 (FV5 {fv_n:.2f}~{fv_s:.2f})**": ((df['(FGI-VIX)/5'] > fv_n) & (df['(FGI-VIX)/5'] <= fv_s) & _bm_all, f"FV5 {fv_n:.2f} ~ {fv_s:.2f}"),
        f"**[남색] 6단계 (FV5 {fv_p:.2f}~{fv_n:.2f})**": ((df['(FGI-VIX)/5'] > fv_p) & (df['(FGI-VIX)/5'] <= fv_n) & _bm_all, f"FV5 {fv_p:.2f} ~ {fv_n:.2f}"),
        f"**[보라색] 7단계 (FV5 <= {fv_p:.2f})**": ((df['(FGI-VIX)/5'] <= fv_p) & _bm_all, f"FV5 <= {fv_p:.2f}"),
        f"**공탐변동 종합 감지 (FV5 <= {fv_r:.2f})**": (
            (df['(FGI-VIX)/5'] <= fv_r) & _bm_all,
            f"FV5 <= {fv_r:.2f} (1단계 이상 감지)"
        ),
        f"**강력돌파(5단계이상, FV5 <= {fv_s:.2f})**": (
            (df['(FGI-VIX)/5'] <= fv_s) & _bm_all,
            f"FV5 <= {fv_s:.2f} (5~7단계 감지)"
        )
    }
    stats = calculate_indicator_stats(df, target_asset, fgi_conditions)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")


    st.markdown("#### 📌 역사적 대폭락/하락장 주요 사건 및 하락률")

    # 역사적 고충격 사건 기본 리스트 로드
    static_events = load_historical_events_cache()

    # 연월 파싱용 헬퍼 함수
    def parse_to_val(ym_str):
        try:
            y, m = map(int, ym_str.split(' ~ ')[0].split('.'))
            return y * 12 + m
        except:
            return 0

    def parse_to_end_val(ym_str):
        try:
            parts = ym_str.split(' ~ ')
            if parts[1].strip() == "진행중":
                import datetime as dt_module
                n = dt_module.date.today()
                return n.year * 12 + n.month
            y, m = map(int, parts[1].split('.'))
            return y * 12 + m
        except:
            return 0

    # 최근 신규 하락장 자동 탐지 (기존 static 사건에 포함되지 않는 경우만 추가)
    detected_evs = detect_recent_drawdowns(df, target_asset, 0.10)
    final_events = list(static_events)

    for dev in detected_evs:
        d_start = parse_to_val(dev['period'])
        d_end = parse_to_end_val(dev['period'])

        # 기존 static 사건과의 기간 중복 여부 확인
        is_duplicate = False
        for s_ev in static_events:
            s_start = parse_to_val(s_ev['period'])
            s_end = parse_to_end_val(s_ev['period'])
            if max(d_start, s_start) <= min(d_end, s_end) + 1:
                is_duplicate = True
                break

        if not is_duplicate:
            cached_ev = get_or_update_event_cache(dev['period'], dev['fall_rate'], HISTORICAL_EVENTS_JSON)
            dev['title'] = cached_ev.get('title', "신규 하락조정장")
            final_events.append(dev)

    # 시작 날짜 최신순 (내림차순) 정렬
    combined_events = sorted(final_events, key=lambda x: parse_to_val(x['period']), reverse=True)

    rows_html = ""
    for idx, ev in enumerate(combined_events):
        duration = calculate_duration(ev['period'])
        rows_html += f"<tr><td style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;'>{ev['period']}</td><td style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;'>{duration}</td><td style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;'>{ev['title']}</td><td style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;color:#FF6B9D;font-weight:bold;'>{ev['fall_rate']}</td></tr>"
    st.markdown(f"<div style='margin-right: 0px;'><table style='width:100%;border-collapse:collapse;text-align:center;'><thead style='background:#1F4E79;color:white;'><tr><th style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;'>날짜</th><th style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;'>하락기간</th><th style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;'>사건 내용</th><th style='border:1px solid #555;padding:4px;text-align:center;white-space:nowrap;'>하락률</th></tr></thead><tbody>{rows_html}</tbody></table></div>", unsafe_allow_html=True)


# [KR_DISABLED] def render_bottom_panic_kr():
# [KR_DISABLED]     five_years_ago = pd.to_datetime('2020-01-01')
# [KR_DISABLED]     df1_kr = df_kr[df_kr.index >= five_years_ago]
# [KR_DISABLED] 
# [KR_DISABLED]     v2_black = ((df1_kr['FearGreedIndex'] <= 18) & (df1_kr['VKOSPI'] >= 26)) | ((df1_kr['FearGreedIndex'] == 50) & (df1_kr['VKOSPI'] >= 30) & (df1_kr['KOSPI_%B'] <= 0.05))
# [KR_DISABLED]     v2_red = (((df1_kr['FearGreedIndex'] >= 19) & (df1_kr['FearGreedIndex'] <= 25)) & (df1_kr['VKOSPI'] >= 22)) | ((df1_kr['FearGreedIndex'] == 50) & (df1_kr['VKOSPI'] >= 24) & (df1_kr['VKOSPI'] < 30) & (df1_kr['KOSPI_%B'] <= 0.10))
# [KR_DISABLED]     v2_yellow = (((df1_kr['FearGreedIndex'] >= 26) & (df1_kr['FearGreedIndex'] <= 32)) & (df1_kr['VKOSPI'] >= 18)) | ((df1_kr['FearGreedIndex'] == 50) & (df1_kr['VKOSPI'] >= 20) & (df1_kr['VKOSPI'] < 24) & (df1_kr['KOSPI_%B'] <= 0.20))
# [KR_DISABLED]     v2_green = (((df1_kr['FearGreedIndex'] >= 33) & (df1_kr['FearGreedIndex'] <= 40)) & (df1_kr['VKOSPI'] >= 14)) | ((df1_kr['FearGreedIndex'] == 50) & (df1_kr['VKOSPI'] >= 20) & (df1_kr['VKOSPI'] < 24) & (df1_kr['KOSPI_%B'] <= 0.20))
# [KR_DISABLED] 
# [KR_DISABLED]     color_cond_map_kr = [
# [KR_DISABLED]         (v2_black,  '#595959', '#FFFFFF', 'rgba(0, 0, 0, 0.5)'),
# [KR_DISABLED]         (v2_red,    '#D50000', '#FFFFFF', 'rgba(213, 0, 0, 1.0)'),
# [KR_DISABLED]         (v2_yellow, '#FBC02D', '#000000', 'rgba(251, 192, 45, 1.0)'),
# [KR_DISABLED]         (v2_green,  '#4CAF50', '#000000', 'rgba(76, 175, 80, 1.0)'),
# [KR_DISABLED]     ]
# [KR_DISABLED] 
# [KR_DISABLED]     date_color_map_kr = {}
# [KR_DISABLED]     for cond, bg, fg, _ in reversed(color_cond_map_kr):
# [KR_DISABLED]         for d in df1_kr[cond].index:
# [KR_DISABLED]             date_color_map_kr[d] = (bg, fg)
# [KR_DISABLED]     all_detected_sorted_kr = sorted(date_color_map_kr.keys(), reverse=True)[:100]
# [KR_DISABLED] 
# [KR_DISABLED]     TH_SIG = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;"
# [KR_DISABLED]     TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;"
# [KR_DISABLED] 
# [KR_DISABLED]     date_cells_kr = "".join([f"<td style='background:{date_color_map_kr[d][0]};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(d)}</td>" for d in all_detected_sorted_kr]) if all_detected_sorted_kr else ""
# [KR_DISABLED]     vix_cells_kr = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df1_kr.loc[d, 'VKOSPI']:.2f}</td>" for d in all_detected_sorted_kr]) if all_detected_sorted_kr else ""
# [KR_DISABLED]     fgi_cells_kr = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df1_kr.loc[d, 'FearGreedIndex']:.1f}</td>" for d in all_detected_sorted_kr]) if all_detected_sorted_kr else ""
# [KR_DISABLED]     fv5_cells_kr = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df1_kr.loc[d, '(FGI-VIX)/5']:.2f}</td>" for d in all_detected_sorted_kr]) if all_detected_sorted_kr else ""
# [KR_DISABLED] 
# [KR_DISABLED]     _html_summary_kr_low_1_panic = (
# [KR_DISABLED]         f"<div style='margin-bottom:0.2rem;'>"
# [KR_DISABLED]         f"<span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 색깔 감지 날짜 (최근 100개)</span>"
# [KR_DISABLED]         f"<div style='overflow-x:auto;margin-top:3px;'>"
# [KR_DISABLED]         f"<table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>"
# [KR_DISABLED]         f"<tbody>"
# [KR_DISABLED]         f"<tr><th style='{TH_SIG}'>날짜</th>{date_cells_kr}</tr>"
# [KR_DISABLED]         f"<tr><th style='{TH_SIG}'>VKOSPI</th>{vix_cells_kr}</tr>"
# [KR_DISABLED]         f"<tr><th style='{TH_SIG}'>FGI</th>{fgi_cells_kr}</tr>"
# [KR_DISABLED]         f"<tr><th style='{TH_SIG}'>FV5</th>{fv5_cells_kr}</tr>"
# [KR_DISABLED]         f"</tbody>"
# [KR_DISABLED]         f"</table></div></div>"
# [KR_DISABLED]     )
# [KR_DISABLED]     st.session_state['summary_kr_low_1_panic'] = _html_summary_kr_low_1_panic
# [KR_DISABLED]     st.markdown(_html_summary_kr_low_1_panic, unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     fig_kr = make_subplots(specs=[[{"secondary_y": True}]])
# [KR_DISABLED]     hd1_kr = [fmt_date_kor(d) for d in df1_kr.index]
# [KR_DISABLED] 
# [KR_DISABLED]     fig_kr.add_trace(go.Scatter(x=hd1_kr, y=df1_kr['KOSPI'], name='KOSPI', mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3), marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)), hovertemplate='KOSPI: %{y:.2f}<extra></extra>'), secondary_y=False)
# [KR_DISABLED]     fig_kr.add_trace(go.Scatter(x=hd1_kr, y=df1_kr['VKOSPI'], name='VKOSPI', line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), hovertemplate='VKOSPI: %{y:.2f}<extra></extra>'), secondary_y=True)
# [KR_DISABLED]     fig_kr.add_trace(go.Scatter(x=hd1_kr, y=df1_kr['FearGreedIndex'], name='FGI', line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7), hovertemplate='FGI: %{y:.1f}<extra></extra>'), secondary_y=True)
# [KR_DISABLED]     fig_kr.add_trace(go.Scatter(x=hd1_kr, y=df1_kr['(FGI-VIX)/5'], name='(FGI-VKOSPI)/5', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), hovertemplate='(FGI-VKOSPI)/5: %{y:.2f}<extra></extra>'), secondary_y=True)
# [KR_DISABLED] 
# [KR_DISABLED]     # 한국 색상바 추가 (미국과 동일 양식 설정)
# [KR_DISABLED]     max_kospi = float(df1_kr['KOSPI'].max()) * 1.2
# [KR_DISABLED]     for cond, _bg, _fg, fc in color_cond_map_kr:
# [KR_DISABLED]         fig_kr.add_trace(go.Bar(x=hd1_kr, y=np.where(cond, max_kospi, np.nan), 
# [KR_DISABLED]             marker_color=fc, showlegend=False, 
# [KR_DISABLED]             marker_line_width=0.5,
# [KR_DISABLED]             marker_line_color='white', hovertemplate=get_color_hover(fc, cond)), secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]     if active_period_days:
# [KR_DISABLED]         target_date_kr = datetime.date.today() - datetime.timedelta(days=active_period_days)
# [KR_DISABLED]         detected_indices_kr = [i for i, d in enumerate(df1_kr.index) if d >= pd.to_datetime(target_date_kr)]
# [KR_DISABLED]         initial_x_range_kr = [detected_indices_kr[0], len(hd1_kr) - 1] if detected_indices_kr else None
# [KR_DISABLED]         if detected_indices_kr:
# [KR_DISABLED]             kospi_1y = df1_kr['KOSPI'].iloc[detected_indices_kr[0]:]
# [KR_DISABLED]             k_min, k_max = float(kospi_1y.min()), float(kospi_1y.max())
# [KR_DISABLED]             kospi_y_range = [k_min * 0.95, k_max * 1.05]
# [KR_DISABLED]         else:
# [KR_DISABLED]             kospi_y_range = [float(df1_kr['KOSPI'].min()) * 0.95, float(df1_kr['KOSPI'].max()) * 1.05]
# [KR_DISABLED]     else:
# [KR_DISABLED]         initial_x_range_kr = None
# [KR_DISABLED]         k_min, k_max = float(df1_kr['KOSPI'].min()), float(df1_kr['KOSPI'].max())
# [KR_DISABLED]         kospi_y_range = [k_min * 0.95, k_max * 1.05]
# [KR_DISABLED] 
# [KR_DISABLED]     fig_kr.update_layout(
# [KR_DISABLED]         **COMMON_LAYOUT, 
# [KR_DISABLED]         height=480,
# [KR_DISABLED]         margin=dict(l=0, r=65, t=45, b=10),
# [KR_DISABLED]         showlegend=False,
# [KR_DISABLED]         barmode='overlay',
# [KR_DISABLED]         bargap=0
# [KR_DISABLED]     )
# [KR_DISABLED]     if initial_x_range_kr:
# [KR_DISABLED]         fig_kr.update_xaxes(range=initial_x_range_kr, type='category', **crosshair_xaxis())
# [KR_DISABLED]     else:
# [KR_DISABLED]         fig_kr.update_xaxes(type='category', **crosshair_xaxis())
# [KR_DISABLED] 
# [KR_DISABLED]     fig_kr.update_yaxes(range=kospi_y_range, **crosshair_yaxis(), secondary_y=False)
# [KR_DISABLED]     fig_kr.update_yaxes(**crosshair_yaxis(range=[-10,120]), secondary_y=True)
# [KR_DISABLED] 
# [KR_DISABLED]     fig_kr.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]     fig_kr.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]     fig_kr.update_annotations(font_size=10, yshift=8, yanchor='bottom')
# [KR_DISABLED]     st.plotly_chart(fig_kr, use_container_width=True, config=COMMON_CONFIG, key="tab1_kr_fgi_chart_v400")
# [KR_DISABLED] 
# [KR_DISABLED]     # 실시간 지표검증결과 자동 계산 (KOSPI 기준)
# [KR_DISABLED]     v2_black_all = ((df_kr['FearGreedIndex'] <= 18) & (df_kr['VKOSPI'] >= 26)) | ((df_kr['FearGreedIndex'] == 50) & (df_kr['VKOSPI'] >= 30) & (df_kr['KOSPI_%B'] <= 0.05))
# [KR_DISABLED]     v2_red_all = (((df_kr['FearGreedIndex'] >= 19) & (df_kr['FearGreedIndex'] <= 25)) & (df_kr['VKOSPI'] >= 22)) | ((df_kr['FearGreedIndex'] == 50) & (df_kr['VKOSPI'] >= 24) & (df_kr['VKOSPI'] < 30) & (df_kr['KOSPI_%B'] <= 0.10))
# [KR_DISABLED]     v2_yellow_all = (((df_kr['FearGreedIndex'] >= 26) & (df_kr['FearGreedIndex'] <= 32)) & (df_kr['VKOSPI'] >= 18)) | ((df_kr['FearGreedIndex'] == 50) & (df_kr['VKOSPI'] >= 20) & (df_kr['VKOSPI'] < 24) & (df_kr['KOSPI_%B'] <= 0.20))
# [KR_DISABLED]     v2_green_all = (((df_kr['FearGreedIndex'] >= 33) & (df_kr['FearGreedIndex'] <= 40)) & (df_kr['VKOSPI'] >= 14)) | ((df_kr['FearGreedIndex'] == 50) & (df_kr['VKOSPI'] >= 20) & (df_kr['VKOSPI'] < 24) & (df_kr['KOSPI_%B'] <= 0.20))
# [KR_DISABLED] 
# [KR_DISABLED]     fgi_conditions_kr = {
# [KR_DISABLED]         "**[검정] 극단적 패닉**": (v2_black_all, "극단적 패닉 (KR FGI <= 18 & VKOSPI >= 26)"),
# [KR_DISABLED]         "**[빨강] 강한 패닉**": (v2_red_all, "강한 패닉 (19 <= KR FGI <= 25 & VKOSPI >= 22)"),
# [KR_DISABLED]         "**[노랑] 약세 패닉**": (v2_yellow_all, "약세 패닉 (26 <= KR FGI <= 32 & VKOSPI >= 18)"),
# [KR_DISABLED]         "**[초록] 주의 구간**": (v2_green_all, "주의 구간 (33 <= KR FGI <= 40 & VKOSPI >= 14)"),
# [KR_DISABLED]         "**공탐변동 종합 감지**": (
# [KR_DISABLED]             v2_black_all | v2_red_all | v2_yellow_all | v2_green_all,
# [KR_DISABLED]             "위 4가지 색 중 하나 이상 감지"
# [KR_DISABLED]         )
# [KR_DISABLED]     }
# [KR_DISABLED]     stats_kr = calculate_indicator_stats(df_kr, 'KOSPI', fgi_conditions_kr)
# [KR_DISABLED]     st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]     render_stats_table(stats_kr, "지표검증결과 (2018.01 ~ 현재 KOSPI 저점 대비 실시간 자동 업데이트)")


def render_bottom_slope_us():
    target_asset = "QQQ"
    SLOPE_BOTTOM_CHARTS_NEW = [
        (2, 10, '신규슬로프10일합', -17.5),
        (3, 20, '신규슬로프20일합', -19.4),
        (4, 30, '신규슬로프30일합', -22.5),
        (5, 40, '신규슬로프40일합', -25.2),
        (6, 50, '신규슬로프50일합', -41.5),
        (7, 60, '신규슬로프60일합', -47.4),
        (8, 70, '신규슬로프70일합', -52.0),
    ]

    bottom_ma_valid = df['qqq_bottom_ma_filter'].fillna(False) if 'qqq_bottom_ma_filter' in df.columns else pd.Series(True, index=df.index)

    # 동시 감지 갯수 계산 및 저장
    slope_detect_count = sum(((df[sfc] <= thresh) & bottom_ma_valid).astype(int) for _, _, sfc, thresh in SLOPE_BOTTOM_CHARTS_NEW if sfc in df.columns)
    df['slope_detect_count'] = slope_detect_count
    df['qqq_bottom_slope_flag'] = (df['slope_detect_count'] >= 1)

    # 하한 돌파 신호 감지표
    all_low_sl = []
    for _, days_t, sfc, thresh in SLOPE_BOTTOM_CHARTS_NEW:
        if sfc in df.columns:
            _cond_sl = (df[sfc] <= thresh) & bottom_ma_valid
            all_low_sl.extend(df[_cond_sl].index.tolist())
    dc_low_sl = Counter(all_low_sl)
    parent_dates_sl_new = sorted(list(set(all_low_sl)), reverse=True)

    # 7단계 동시 감지 갯수 (1~7개)
    sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

    if parent_dates_sl_new:
        r100_sl_new = parent_dates_sl_new[:100]
        dates_row_sl_new = []
        counts_row_sl_new = []
        for dt in r100_sl_new:
            cnt = dc_low_sl.get(dt, 1)
            bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
            fg = "#FFF"
            dates_row_sl_new.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

            detected_items = []
            for _, days, sc_col, th in SLOPE_BOTTOM_CHARTS_NEW:
                if sc_col in df.columns and dt in df.index and df.loc[dt, sc_col] <= th:
                    val_diff_pct = (th - df.loc[dt, sc_col]) / abs(th)
                    if 0.0 <= val_diff_pct <= 0.15:
                        color = '#4CAF50'
                    elif 0.15 < val_diff_pct <= 0.30:
                        color = '#FBC02D'
                    elif 0.30 < val_diff_pct <= 0.45:
                        color = '#D50000'
                    else:
                        color = '#595959'
                    detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
                else:
                    detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")

            val_str = "<br>".join(detected_items)
            counts_row_sl_new.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")

        _slope_html = f"""
        <div style='margin-bottom:0.3rem;overflow-x:auto;'>
        <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 종합 최근 이탈 신호 (최근 100개)</span>
        <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
             <tr>
                <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
                {"".join(dates_row_sl_new)}
             </tr>
             <tr>
                <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>이탈</th>
                {"".join(counts_row_sl_new)}
             </tr>
        </table>
        </div>
        """
        st.session_state['summary_us_low_2_slope'] = _slope_html
        st.markdown(_slope_html, unsafe_allow_html=True)


    hd_df = [fmt_date_kor(d) for d in df.index]
    bottom_slope_options_new = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
    selected_bottom_slopes_new = ["슬로프통합"]

    if not selected_bottom_slopes_new:
        st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
    else:
        num_charts_new = len(selected_bottom_slopes_new)
        fig_dsi_new = make_subplots(rows=num_charts_new, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(480, num_charts_new * 480), 4) if num_charts_new > 1 else 0.0),
            subplot_titles=tuple(selected_bottom_slopes_new),
            specs=[[{"secondary_y": True}]]*num_charts_new)

        chart_info_map_new = {
            10: ('신규슬로프10일합', -17.5),
            20: ('신규슬로프20일합', -19.4),
            30: ('신규슬로프30일합', -22.5),
            40: ('신규슬로프40일합', -25.2),
            50: ('신규슬로프50일합', -41.5),
            60: ('신규슬로프60일합', -47.4),
            70: ('신규슬로프70일합', -52.0),
    }

        for idx, choice in enumerate(selected_bottom_slopes_new):
            row_i = idx + 1
            sf = (idx == 0)

            if choice == "슬로프통합":
                add_ma_lines_to_chart(fig_dsi_new, df, 'QQQ', hd_df, row=row_i, col=1, secondary_y=False)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)

                detect_levels_new = [
                    ((df['slope_detect_count'] >= sl_r) & (df['slope_detect_count'] < sl_o), 'rgba(213, 0, 0, 1.0)'),
                    ((df['slope_detect_count'] >= sl_o) & (df['slope_detect_count'] < sl_y), 'rgba(239, 108, 0, 1.0)'),
                    ((df['slope_detect_count'] >= sl_y) & (df['slope_detect_count'] < sl_g), 'rgba(251, 192, 45, 1.0)'),
                    ((df['slope_detect_count'] >= sl_g) & (df['slope_detect_count'] < sl_s), 'rgba(76, 175, 80, 1.0)'),
                    ((df['slope_detect_count'] >= sl_s) & (df['slope_detect_count'] < sl_n), 'rgba(129, 212, 250, 1.0)'),
                    ((df['slope_detect_count'] >= sl_n) & (df['slope_detect_count'] < sl_p), 'rgba(40, 53, 147, 1.0)'),
                    ((df['slope_detect_count'] >= sl_p), 'rgba(156, 39, 176, 1.0)'),
                ]
                for cond_bar, bar_color in detect_levels_new:
                    fig_dsi_new.add_trace(go.Bar(x=hd_df,
                        y=np.where(cond_bar, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
                        marker_line_width=0.5,
                        marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

            else:
                days = int(choice.replace("일합", ""))
                sc, thresh = chart_info_map_new[days]

                add_ma_lines_to_chart(fig_dsi_new, df, 'QQQ', hd_df, row=row_i, col=1, secondary_y=False)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=df[sc],name=f'신규슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'신규슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=[-thresh]*len(hd_df),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=[thresh]*len(hd_df),name='하한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='lower',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                # 초과 비율(%)에 따른 막대 그래프 렌더링 (0% 초과부터 표시)
                diff_pct = (thresh - df[sc]) / abs(thresh)
                bottom_cond_vals_new = [
                    ((diff_pct >= 0.0) & (diff_pct <= 0.15) & bottom_ma_valid, 'rgba(76, 175, 80, 1.0)'),   # 0~15%: 초록
                    ((diff_pct > 0.15) & (diff_pct <= 0.30) & bottom_ma_valid, 'rgba(251, 192, 45, 1.0)'),    # 15~30%: 노랑
                    ((diff_pct > 0.30) & (diff_pct <= 0.45) & bottom_ma_valid, 'rgba(213, 0, 0, 1.0)'),    # 30~45%: 빨강
                    ((diff_pct > 0.45) & bottom_ma_valid, 'rgba(0, 0, 0, 0.5)'),                             # 45% 초과: 검정
                ]
                for tc, tfc in bottom_cond_vals_new:
                    fig_dsi_new.add_trace(go.Bar(x=hd_df, y=np.where(tc, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

        if active_period_days:
            target_date_dsi = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_indices_dsi = [i for i, d in enumerate(df.index) if d >= pd.to_datetime(target_date_dsi)]
            initial_x_range_dsi_new = [detected_indices_dsi[0], len(hd_df) - 1] if detected_indices_dsi else None
            if detected_indices_dsi:
                qqq_1y_dsi = df['QQQ'].iloc[detected_indices_dsi[0]:]
                qmin_dsi, qmax_dsi = float(qqq_1y_dsi.min()), float(qqq_1y_dsi.max())
            else:
                qmin_dsi, qmax_dsi = float(df['QQQ'].min()), float(df['QQQ'].max())
        else:
            initial_x_range_dsi_new = None
            qmin_dsi, qmax_dsi = float(df['QQQ'].min()), float(df['QQQ'].max())

        chart_height_new = max(480, num_charts_new * 480)
        layout_params_new = COMMON_LAYOUT.copy()
        layout_params_new.pop('shapes', None)

        shapes_new = []
        for idx in range(num_charts_new):
            y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
        # rect shape removed

        fig_dsi_new.update_layout(**layout_params_new, height=chart_height_new, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes_new)

        for idx, choice in enumerate(selected_bottom_slopes_new):
            row_i = idx + 1
            fig_dsi_new.update_yaxes(range=[qmin_dsi*0.95,qmax_dsi*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
            if choice == "슬로프통합":
                fig_dsi_new.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
            else:
                fig_dsi_new.update_yaxes(range=[-120,180],tick0=-120,dtick=20,**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)

        if initial_x_range_dsi_new:
            fig_dsi_new.update_xaxes(range=initial_x_range_dsi_new, type='category', **crosshair_xaxis())
        else:
            fig_dsi_new.update_xaxes(type='category', **crosshair_xaxis())
        fig_dsi_new.update_annotations(font_size=10, yshift=8, yanchor='bottom')

        fig_dsi_new.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi_new.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi_new.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_dsi_new, use_container_width=True, config=COMMON_CONFIG, key="tab2_us_slope_new_chart_v400")

    # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (QQQ 신규 슬로프합 기준)
    slope_rainbow_conditions_us = {
        f"**[보라] 7단계 ({sl_p}개 이상)**": (df['slope_detect_count'] >= sl_p, f"동시 감지 {sl_p}개 이상"),
        f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df['slope_detect_count'] >= sl_n) & (df['slope_detect_count'] < sl_p), f"동시 감지 {sl_n}~{sl_p-1}개"),
        f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df['slope_detect_count'] >= sl_s) & (df['slope_detect_count'] < sl_n), f"동시 감지 {sl_s}~{sl_n-1}개"),
        f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df['slope_detect_count'] >= sl_g) & (df['slope_detect_count'] < sl_s), f"동시 감지 {sl_g}~{sl_s-1}개"),
        f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df['slope_detect_count'] >= sl_y) & (df['slope_detect_count'] < sl_g), f"동시 감지 {sl_y}~{sl_g-1}개"),
        f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df['slope_detect_count'] >= sl_o) & (df['slope_detect_count'] < sl_y), f"동시 감지 {sl_o}~{sl_y-1}개"),
        f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df['slope_detect_count'] >= sl_r) & (df['slope_detect_count'] < sl_o), f"동시 감지 {sl_r}~{sl_o-1}개"),
        "**종합감지(1단계이상)**": (df['slope_detect_count'] >= sl_r, f"동시 감지 {sl_r}개 이상"),
        f"**강력돌파(5단계이상)**": (df['slope_detect_count'] >= sl_s, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
    stats_slope_rainbow_us = calculate_indicator_stats(df, target_asset, slope_rainbow_conditions_us)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_slope_rainbow_us, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")
    slope_conditions_us = {
        f"**{days}일합 하한이탈**": ((df[sfc] <= thresh) & bottom_ma_valid, f"{sfc} <= {thresh}") for days, sfc, thresh in [(10, '신규슬로프10일합', -17.5), (20, '신규슬로프20일합', -19.4), (30, '신규슬로프30일합', -22.5), (40, '신규슬로프40일합', -25.2), (50, '신규슬로프50일합', -41.5), (60, '신규슬로프60일합', -47.4), (70, '신규슬로프70일합', -52.0)]
    }
    slope_conditions_us["**슬로프합 종합 감지**"] = (
        (((df['신규슬로프10일합'] <= -17.5) | (df['신규슬로프20일합'] <= -19.4) | (df['신규슬로프30일합'] <= -22.5) | (df['신규슬로프40일합'] <= -25.2) | (df['신규슬로프50일합'] <= -41.5) | (df['신규슬로프60일합'] <= -47.4) | (df['신규슬로프70일합'] <= -52.0)) & bottom_ma_valid), "1개 이상 하한선 이탈"
        )
    stats_slope_us = calculate_indicator_stats(df, target_asset, slope_conditions_us)
    render_stats_table(stats_slope_us, f"슬로프 10~70일합 저점 검증결과 통계 ({target_asset} 저점 대비 실시간 자동 업데이트)")




# [KR_DISABLED] def render_bottom_slope_kr():
# [KR_DISABLED]     SLOPE_BOTTOM_CHARTS_KR = [
# [KR_DISABLED]     (2, 10, '슬로프10일합', -90),
# [KR_DISABLED]     (3, 20, '슬로프20일합', -140),
# [KR_DISABLED]     (4, 30, '슬로프30일합', -170),
# [KR_DISABLED]     (5, 40, '슬로프40일합', -200),
# [KR_DISABLED]     (6, 50, '슬로프50일합', -230),
# [KR_DISABLED]     (7, 60, '슬로프60일합', -260),
# [KR_DISABLED]     (8, 70, '슬로프70일합', -290),
# [KR_DISABLED]     ]
# [KR_DISABLED] 
# [KR_DISABLED]     # 동시 감지 갯수 계산 및 저장
# [KR_DISABLED]     slope_detect_count_kr = sum(((df_kr[sfc] <= thresh)).astype(int) for _, _, sfc, thresh in SLOPE_BOTTOM_CHARTS_KR)
# [KR_DISABLED]     df_kr['slope_detect_count'] = slope_detect_count_kr
# [KR_DISABLED] 
# [KR_DISABLED]     # 상한 돌파 신호 감지표 (하한 돌파 저점 신호 수집)
# [KR_DISABLED]     all_top_sl_kr = []
# [KR_DISABLED]     for _, days_t, sfc, thresh in SLOPE_BOTTOM_CHARTS_KR:
# [KR_DISABLED]         _cond_sl = (df_kr[sfc] <= thresh)
# [KR_DISABLED]         all_top_sl_kr.extend(df_kr[_cond_sl].index.tolist())
# [KR_DISABLED]     dc_top_sl_kr = Counter(all_top_sl_kr)
# [KR_DISABLED]     parent_dates_sl_kr = sorted(list(set(all_top_sl_kr)), reverse=True)
# [KR_DISABLED]     if parent_dates_sl_kr:
# [KR_DISABLED]         r100_sl_kr = parent_dates_sl_kr[:100]
# [KR_DISABLED]         dates_row_sl_kr = []
# [KR_DISABLED]         counts_row_sl_kr = []
# [KR_DISABLED]         for dt in r100_sl_kr:
# [KR_DISABLED]             cnt = dc_top_sl_kr.get(dt, 1)
# [KR_DISABLED]             bg = "#D50000" if cnt==1 else "#EF6C00" if cnt==2 else '#FBC02D' if cnt==3 else "#4CAF50" if cnt==4 else "#81D4FA" if cnt==5 else "#283593" if cnt==6 else "#9C27B0"
# [KR_DISABLED]             fg = "#FFF"
# [KR_DISABLED]             dates_row_sl_kr.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")
# [KR_DISABLED] 
# [KR_DISABLED]             detected_items = []
# [KR_DISABLED]             for _, days, sc_col, th in SLOPE_BOTTOM_CHARTS_KR:
# [KR_DISABLED]                 if dt in df_kr.index and df_kr.loc[dt, sc_col] <= th:
# [KR_DISABLED]                     val_diff_pct = (th - df_kr.loc[dt, sc_col]) / abs(th)
# [KR_DISABLED]                     if 0.0 <= val_diff_pct <= 0.40:
# [KR_DISABLED]                         color = '#4CAF50'
# [KR_DISABLED]                     elif 0.40 < val_diff_pct <= 0.60:
# [KR_DISABLED]                         color = '#FBC02D'
# [KR_DISABLED]                     elif 0.60 < val_diff_pct <= 0.80:
# [KR_DISABLED]                         color = '#D50000'
# [KR_DISABLED]                     else:
# [KR_DISABLED]                         color = '#595959'
# [KR_DISABLED]                     detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
# [KR_DISABLED]                 else:
# [KR_DISABLED]                     detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")
# [KR_DISABLED] 
# [KR_DISABLED]             val_str = "<br>".join(detected_items)
# [KR_DISABLED]             counts_row_sl_kr.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")
# [KR_DISABLED] 
# [KR_DISABLED]         _html_summary_kr_low_2_slope = f"""
# [KR_DISABLED]         <div style='margin-bottom:0.3rem;overflow-x:auto;'>
# [KR_DISABLED]         <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 종합 최근 이탈 신호 (최근 100개)</span>
# [KR_DISABLED]         <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
# [KR_DISABLED]             <tr>
# [KR_DISABLED]                 <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
# [KR_DISABLED]                 {"".join(dates_row_sl_kr)}
# [KR_DISABLED]             </tr>
# [KR_DISABLED]             <tr>
# [KR_DISABLED]                 <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>이탈</th>
# [KR_DISABLED]                 {"".join(counts_row_sl_kr)}
# [KR_DISABLED]             </tr>
# [KR_DISABLED]         </table>
# [KR_DISABLED]         </div>
# [KR_DISABLED]         """
# [KR_DISABLED]         st.session_state['summary_kr_low_2_slope'] = _html_summary_kr_low_2_slope
# [KR_DISABLED]         st.markdown(_html_summary_kr_low_2_slope, unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     hd_df_kr = [fmt_date_kor(d) for d in df_kr.index]
# [KR_DISABLED] 
# [KR_DISABLED]     bottom_slope_options_kr = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
# [KR_DISABLED]     selected_bottom_slopes_kr = ["슬로프통합"]
# [KR_DISABLED] 
# [KR_DISABLED]     if not selected_bottom_slopes_kr:
# [KR_DISABLED]         st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
# [KR_DISABLED]     else:
# [KR_DISABLED]         num_charts_kr = len(selected_bottom_slopes_kr)
# [KR_DISABLED]         fig_dsi_kr = make_subplots(rows=num_charts_kr, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(400, num_charts_kr * 400), 4) if num_charts_kr > 1 else 0.0),
# [KR_DISABLED]             subplot_titles=tuple(selected_bottom_slopes_kr),
# [KR_DISABLED]             specs=[[{"secondary_y": True}]]*num_charts_kr)
# [KR_DISABLED] 
# [KR_DISABLED]         chart_info_map_kr = {
# [KR_DISABLED]             10: ('슬로프10일합', -15),
# [KR_DISABLED]             20: ('슬로프20일합', -20),
# [KR_DISABLED]             30: ('슬로프30일합', -25),
# [KR_DISABLED]             40: ('슬로프40일합', -30),
# [KR_DISABLED]             50: ('슬로프50일합', -35),
# [KR_DISABLED]             60: ('슬로프60일합', -40),
# [KR_DISABLED]             70: ('슬로프70일합', -45),
# [KR_DISABLED]     }
# [KR_DISABLED] 
# [KR_DISABLED]         for idx, choice in enumerate(selected_bottom_slopes_kr):
# [KR_DISABLED]             row_i = idx + 1
# [KR_DISABLED]             sf = (idx == 0)
# [KR_DISABLED] 
# [KR_DISABLED]             if choice == "슬로프통합":
# [KR_DISABLED]                 fig_dsi_kr.add_trace(go.Scatter(x=hd_df_kr,y=df_kr['KOSPI'],name='KOSPI 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='kospi',hovertemplate='KOSPI: %{y:.2f}<extra></extra>'),row=row_i,col=1,secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]                 detect_colors = {
# [KR_DISABLED]                     1: 'rgba(213, 0, 0, 1.0)', # 빨강
# [KR_DISABLED]                     2: 'rgba(239, 108, 0, 1.0)',   # 주황
# [KR_DISABLED]                     3: 'rgba(251, 192, 45, 1.0)', # 노랑
# [KR_DISABLED]                     4: 'rgba(76, 175, 80, 1.0)', # 초록
# [KR_DISABLED]                     5: 'rgba(129, 212, 250, 1.0)', # 하늘
# [KR_DISABLED]                     6: 'rgba(40, 53, 147, 1.0)',     # 남색
# [KR_DISABLED]                     7: 'rgba(156, 39, 176, 1.0)'    # 보라
# [KR_DISABLED]         }
# [KR_DISABLED]                 for cnt_val, bar_color in detect_colors.items():
# [KR_DISABLED]                     cond_bar = (df_kr['slope_detect_count'] == cnt_val)
# [KR_DISABLED]                     fig_dsi_kr.add_trace(go.Bar(x=hd_df_kr,
# [KR_DISABLED]                         y=np.where(cond_bar, float(df_kr['KOSPI'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
# [KR_DISABLED]                         marker_line_width=0.5,
# [KR_DISABLED]                         marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]             else:
# [KR_DISABLED]                 days = int(choice.replace("일합", ""))
# [KR_DISABLED]                 sc, thresh = chart_info_map_kr[days]
# [KR_DISABLED] 
# [KR_DISABLED]                 fig_dsi_kr.add_trace(go.Scatter(x=hd_df_kr,y=df_kr['KOSPI'],name='KOSPI 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='kospi',hovertemplate='KOSPI: %{y:.2f}<extra></extra>'),row=row_i,col=1,secondary_y=False)
# [KR_DISABLED]                 fig_dsi_kr.add_trace(go.Scatter(x=hd_df_kr,y=df_kr[sc],name=f'슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
# [KR_DISABLED]                 fig_dsi_kr.add_trace(go.Scatter(x=hd_df_kr,y=[-thresh]*len(hd_df_kr),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper_kr',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)
# [KR_DISABLED]                 fig_dsi_kr.add_trace(go.Scatter(x=hd_df_kr,y=[thresh]*len(hd_df_kr),name='하한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='lower_kr',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)
# [KR_DISABLED] 
# [KR_DISABLED]                 # 초과 비율(%)에 따른 막대 그래프 렌더링 (0% 초과부터 표시)
# [KR_DISABLED]                 diff_pct = (thresh - df_kr[sc]) / abs(thresh)
# [KR_DISABLED]                 bottom_cond_vals = [
# [KR_DISABLED]                     ((diff_pct >= 0.0) & (diff_pct <= 0.40), 'rgba(76, 175, 80, 1.0)'),
# [KR_DISABLED]                     ((diff_pct > 0.40) & (diff_pct <= 0.60), 'rgba(251, 192, 45, 1.0)'),
# [KR_DISABLED]                     ((diff_pct > 0.60) & (diff_pct <= 0.80), 'rgba(213, 0, 0, 1.0)'),
# [KR_DISABLED]                     ((diff_pct > 0.80), 'rgba(0, 0, 0, 0.5)'),
# [KR_DISABLED]                 ]
# [KR_DISABLED]                 for tc, tfc in bottom_cond_vals:
# [KR_DISABLED]                     fig_dsi_kr.add_trace(go.Bar(x=hd_df_kr, y=np.where(tc, float(df_kr['KOSPI'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]         if active_period_days:
# [KR_DISABLED]             target_date_dsi_kr = datetime.date.today() - datetime.timedelta(days=active_period_days)
# [KR_DISABLED]             detected_indices_dsi_kr = [i for i, d in enumerate(df_kr.index) if d >= pd.to_datetime(target_date_dsi_kr)]
# [KR_DISABLED]             initial_x_range_dsi_kr = [detected_indices_dsi_kr[0], len(hd_df_kr) - 1] if detected_indices_dsi_kr else None
# [KR_DISABLED]             if detected_indices_dsi_kr:
# [KR_DISABLED]                 kospi_1y_dsi = df_kr['KOSPI'].iloc[detected_indices_dsi_kr[0]:]
# [KR_DISABLED]                 kmin_dsi, kmax_dsi = float(kospi_1y_dsi.min()), float(kospi_1y_dsi.max())
# [KR_DISABLED]             else:
# [KR_DISABLED]                 kmin_dsi, kmax_dsi = float(df_kr['KOSPI'].min()), float(df_kr['KOSPI'].max())
# [KR_DISABLED]         else:
# [KR_DISABLED]             initial_x_range_dsi_kr = None
# [KR_DISABLED]             kmin_dsi, kmax_dsi = float(df_kr['KOSPI'].min()), float(df_kr['KOSPI'].max())
# [KR_DISABLED] 
# [KR_DISABLED]         chart_height_kr = max(400, num_charts_kr * 400)
# [KR_DISABLED]         layout_params_kr = COMMON_LAYOUT.copy()
# [KR_DISABLED]         layout_params_kr.pop('shapes', None)
# [KR_DISABLED] 
# [KR_DISABLED]         shapes_kr = []
# [KR_DISABLED]         for idx in range(num_charts_kr):
# [KR_DISABLED]             y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
# [KR_DISABLED]         # rect shape removed
# [KR_DISABLED] 
# [KR_DISABLED]         fig_dsi_kr.update_layout(**layout_params_kr, height=chart_height_kr, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes_kr)
# [KR_DISABLED] 
# [KR_DISABLED]         for idx, choice in enumerate(selected_bottom_slopes_kr):
# [KR_DISABLED]             row_i = idx + 1
# [KR_DISABLED]             fig_dsi_kr.update_yaxes(range=[kmin_dsi*0.95,kmax_dsi*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
# [KR_DISABLED]             if choice == "슬로프통합":
# [KR_DISABLED]                 fig_dsi_kr.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
# [KR_DISABLED]             else:
# [KR_DISABLED]                 fig_dsi_kr.update_yaxes(range=[-120,180],tick0=-120,dtick=20,**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)
# [KR_DISABLED] 
# [KR_DISABLED]         if initial_x_range_dsi_kr:
# [KR_DISABLED]             fig_dsi_kr.update_xaxes(range=initial_x_range_dsi_kr, type='category', **crosshair_xaxis())
# [KR_DISABLED]         else:
# [KR_DISABLED]             fig_dsi_kr.update_xaxes(type='category', **crosshair_xaxis())
# [KR_DISABLED]         fig_dsi_kr.update_annotations(font_size=10, yshift=8, yanchor='bottom')
# [KR_DISABLED] 
# [KR_DISABLED]         fig_dsi_kr.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]         fig_dsi_kr.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]         fig_dsi_kr.update_annotations(font_size=10, yshift=8, yanchor='bottom')
# [KR_DISABLED]         st.plotly_chart(fig_dsi_kr, use_container_width=True, config=COMMON_CONFIG, key="tab2_kr_slope_chart_v400")
# [KR_DISABLED] 
# [KR_DISABLED]     # 실시간 지표검증결과 자동 계산 (KOSPI 슬로프합 기준)
# [KR_DISABLED]     slope_conditions_kr = {
# [KR_DISABLED]         "**10일합 이탈**": (df_kr['슬로프10일합'] <= -90, "10일슬로프합 <= -90"),
# [KR_DISABLED]         "**20일합 이탈**": (df_kr['슬로프20일합'] <= -140, "20일슬로프합 <= -140"),
# [KR_DISABLED]         "**30일합 이탈**": (df_kr['슬로프30일합'] <= -170, "30일슬로프합 <= -170"),
# [KR_DISABLED]         "**40일합 이탈**": (df_kr['슬로프40일합'] <= -200, "40일슬로프합 <= -200"),
# [KR_DISABLED]         "**50일합 이탈**": (df_kr['슬로프50일합'] <= -230, "50일슬로프합 <= -230"),
# [KR_DISABLED]         "**60일합 이탈**": (df_kr['슬로프60일합'] <= -260, "60일슬로프합 <= -260"),
# [KR_DISABLED]         "**70일합 이탈**": (df_kr['슬로프70일합'] <= -290, "70일슬로프합 <= -290"),
# [KR_DISABLED]         "**슬로프합 종합 감지**": (
# [KR_DISABLED]             (df_kr['슬로프10일합'] <= -90) | (df_kr['슬로프20일합'] <= -140) | (df_kr['슬로프30일합'] <= -170) | 
# [KR_DISABLED]             (df_kr['슬로프40일합'] <= -200) | (df_kr['슬로프50일합'] <= -230) | (df_kr['슬로프60일합'] <= -260) | (df_kr['슬로프70일합'] <= -290),
# [KR_DISABLED]             "1개 이상 지표 이탈"
# [KR_DISABLED]         ),
# [KR_DISABLED]         "**강력돌파(5단계이상)**": (
# [KR_DISABLED]             ((df_kr['슬로프10일합'] <= -90).astype(int) + 
# [KR_DISABLED]              (df_kr['슬로프20일합'] <= -140).astype(int) + 
# [KR_DISABLED]              (df_kr['슬로프30일합'] <= -170).astype(int) + 
# [KR_DISABLED]              (df_kr['슬로프40일합'] <= -200).astype(int) + 
# [KR_DISABLED]              (df_kr['슬로프50일합'] <= -230).astype(int) + 
# [KR_DISABLED]              (df_kr['슬로프60일합'] <= -260).astype(int) + 
# [KR_DISABLED]              (df_kr['슬로프70일합'] <= -290).astype(int)) >= 4,
# [KR_DISABLED]             "4개 이상 지표 동시 이탈"
# [KR_DISABLED]         )
# [KR_DISABLED]     }
# [KR_DISABLED]     df_kr_past = df_kr[df_kr.index < pd.to_datetime(datetime.date.today())]
# [KR_DISABLED]     stats_slope_kr = calculate_indicator_stats(df_kr_past, 'KOSPI', slope_conditions_kr)
# [KR_DISABLED]     st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]     render_stats_table(stats_slope_kr, "지표검증결과 (2018.01 ~ 현재 KOSPI 저점 대비 실시간 자동 업데이트 - 당일 제외)")
# [KR_DISABLED] 
# [KR_DISABLED]     v2_slope_rainbow_verify_kr = {
# [KR_DISABLED]         "빨간색 (1개 감지)": (df_kr_past['slope_detect_count'] == 1, "동시 감지 1개"),
# [KR_DISABLED]         "주황색 (2개 감지)": (df_kr_past['slope_detect_count'] == 2, "동시 감지 2개"),
# [KR_DISABLED]         "노란색 (3개 감지)": (df_kr_past['slope_detect_count'] == 3, "동시 감지 3개"),
# [KR_DISABLED]         "초록색 (4개 감지)": (df_kr_past['slope_detect_count'] == 4, "동시 감지 4개"),
# [KR_DISABLED]         "하늘색 (5개 감지)": (df_kr_past['slope_detect_count'] == 5, "동시 감지 5개"),
# [KR_DISABLED]         "남색 (6개 감지)": (df_kr_past['slope_detect_count'] == 6, "동시 감지 6개"),
# [KR_DISABLED]         "보라색 (7개 감지)": (df_kr_past['slope_detect_count'] == 7, "동시 감지 7개")
# [KR_DISABLED]     }
# [KR_DISABLED]     stats_slope_rainbow_kr = calculate_indicator_stats(df_kr_past, 'KOSPI', v2_slope_rainbow_verify_kr)
# [KR_DISABLED]     st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]     render_stats_table(stats_slope_rainbow_kr, "슬로프합 최종본 다중 감지 검증 결과 (당일 제외)")


def render_bottom_multi_us():
    target_asset = "QQQ"
    df_multi = df.copy()

    # 49개의 후보 지표 조건들을 하나의 리스트로 통합
    all_conditions = [
        # 지표개발 19개
        (df_multi['QQQ_%B'] * (df_multi['HYG_RSI'] / 100) <= 0.010),
        (df_multi['FearGreedIndex'] * np.exp(df_multi['TNX_ROC'] * 2) / (df_multi['VIX'] + 1e-10) <= 0.35),
        (((df_multi['FearGreedIndex'] - 50) / 20 + (df_multi['QQQ_RSI'] - 50) / 15 + (df_multi['QQQ_%B'] - 0.5) / 0.25 - df_multi['VIX_Z']) <= -5.0),
        ((df_multi['QQQ_%B'] <= 0.01) & (df_multi['FearGreedIndex'] <= 6) & (df_multi['VIX'] >= 25)),
        ((df_multi['QQQ_%B'] <= -0.05) & (df_multi['FearGreedIndex'] <= 7)),
        ((df_multi['슬로프10일합'] <= -26.0) & (df_multi['VIX'] >= 30) & (df_multi['FearGreedIndex'] <= 9)),
        ((df_multi['슬로프40일합'] <= -33.0) & (df_multi['FearGreedIndex'] <= 8) & (df_multi['QQQ_%B'] <= 0.02)),
        ((df_multi['HYG_RSI'] <= 18) & (df_multi['VIX'] >= 32)),
        ((df_multi['FearGreedIndex'] <= 8) & (df_multi['VIX'] >= 28) & (df_multi['HYG_RSI'] <= 22)),
        ((df_multi['슬로프5일합'] <= -20.0) & (df_multi['QQQ_RSI'] <= 22) & (df_multi['VIX'] >= 28)),
        ((df_multi['QQQ_RSI7'] <= 15) & (df_multi['FearGreedIndex'] <= 15)),
        ((df_multi['QQQ_RSI7'] <= 18) & (df_multi['FearGreedIndex'] <= 12)),
        ((df_multi['QQQ_RSI7'] <= 20) & (df_multi['FearGreedIndex'] <= 12)),
        ((df_multi['QQQ_RSI7'] <= 22) & (df_multi['FearGreedIndex'] <= 12)),
        ((df_multi['VVIX_Z'] >= 3.0) & (df_multi['FearGreedIndex'] <= 15)),
        ((df_multi['VVIX_Z'] >= 2.5) & (df_multi['FearGreedIndex'] <= 20)),
        ((df_multi['VVIX_Pct'] >= 0.90) & (df_multi['FearGreedIndex'] <= 10)),
        ((df_multi['VVIX_Pct'] >= 0.90) & (df_multi['QQQ_RSI7'] <= 22)),
        ((df_multi['FearGreedIndex'].diff(7) <= -20) & (df_multi['VIX_Pct'] >= 0.85)),
        # 적중집중 10개
        (((30 - df_multi['FearGreedIndex']) * (1 - df_multi['QQQ_%B']) >= 18) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((25 - df_multi['FearGreedIndex']) * (1 - df_multi['QQQ_%B']) >= 12) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((df_multi['VVIX'] / (df_multi['QQQ_RSI7'] + 1e-5)) >= 5.0) & (df_multi['FearGreedIndex'] <= 18) & (df_multi['QQQ_DD'] >= 0.05)),
        (((df_multi['VIX'] * df_multi['VVIX'] / 1000) >= 2.5) & (df_multi['FearGreedIndex'] <= 10) & (df_multi['QQQ_DD'] >= 0.04)),
        (((df_multi['VIX'] * df_multi['VVIX'] / 1000) >= 2.5) & (df_multi['FearGreedIndex'] <= 10) & (df_multi['QQQ_DD'] >= 0.05)),
        (((25 - df_multi['FearGreedIndex']) * (1 - df_multi['QQQ_%B']) >= 15) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((20 - df_multi['FearGreedIndex']) * (1 - df_multi['QQQ_%B']) >= 10) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((30 - df_multi['FearGreedIndex']) * (1 - df_multi['QQQ_%B']) >= 18) & (df_multi['VVIX_Pct'] >= 0.80)),
        ((np.log(np.maximum(df_multi['VVIX_Z'] + 5.0, 1e-5)) * df_multi['VIX_Pct'] >= 1.0) & (df_multi['FearGreedIndex'] <= 12) & (df_multi['QQQ_%B'] <= 0.15)),
        ((df_multi['FearGreedIndex'] * np.exp(df_multi['TNX_ROC'] * 3) <= 15) & (df_multi['QQQ_RSI7'] <= 28) & (df_multi['VIX_Pct'] >= 0.80)),
        # 균형집중 10개
        (((df_multi['VVIX'] / (df_multi['QQQ_RSI7'] + 1e-5)) >= 4.5) & (df_multi['FearGreedIndex'] <= 30) & (df_multi['QQQ_DD'] >= 0.05)),
        (((df_multi['VVIX'] / (df_multi['QQQ_RSI7'] + 1e-5)) >= 3.5) & (df_multi['FearGreedIndex'] <= 22) & (df_multi['QQQ_DD'] >= 0.05)),
        ((df_multi['QQQ_%B'] <= 0.10) & (df_multi['QQQ_RSI7'] <= 40) & (df_multi['FearGreedIndex'] <= 30) & (df_multi['VIX_Pct'] >= 0.60) & (df_multi['VVIX_Pct'] >= 0.50)),
        ((100 / (df_multi['QQQ_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 3 >= 7.0) & (df_multi['FGI_Pct'] <= 0.30)),
        ((100 / (df_multi['QQQ_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 4 >= 8.0) & (df_multi['FGI_Pct'] <= 0.30)),
        ((df_multi['QQQ_%B'] <= 0.15) & (df_multi['QQQ_RSI7'] <= 35) & (df_multi['FearGreedIndex'] <= 20) & (df_multi['VIX_Pct'] >= 0.60) & (df_multi['VVIX_Pct'] >= 0.50)),
        (((25 - df_multi['FearGreedIndex']) * (1.5 - df_multi['QQQ_%B'] * 1.5) >= 18) & (df_multi['VVIX_Pct'] >= 0.50) & (df_multi['DD_Pct'] >= 0.70)),
        (((30 - df_multi['FearGreedIndex']) * (1.5 - df_multi['QQQ_%B'] * 1.5) >= 25) & (df_multi['VVIX_Pct'] >= 0.50) & (df_multi['DD_Pct'] >= 0.40)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 1.2) & (df_multi['FearGreedIndex'] <= 12) & (df_multi['QQQ_DD'] >= 0.05)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 1.5) & (df_multi['FearGreedIndex'] <= 12) & (df_multi['QQQ_DD'] >= 0.05)),
        # 포착집중 10개
        (((df_multi['VVIX'] / (df_multi['QQQ_RSI7'] + 1e-5)) >= 2.5) & (df_multi['FearGreedIndex'] <= 40) & (df_multi['QQQ_DD'] >= 0.05)),
        (((df_multi['VVIX'] / (df_multi['QQQ_RSI7'] + 1e-5)) >= 3.0) & (df_multi['FearGreedIndex'] <= 45) & (df_multi['QQQ_DD'] >= 0.05)),
        ((df_multi['QQQ_%B'] <= 0.25) & (df_multi['QQQ_RSI7'] <= 50) & (df_multi['FearGreedIndex'] <= 40) & (df_multi['VIX_Pct'] >= 0.40) & (df_multi['VVIX_Pct'] >= 0.40)),
        ((140 / (df_multi['QQQ_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 2 >= 6.0) & (df_multi['FGI_Pct'] <= 0.35)),
        ((df_multi['QQQ_%B'] <= 0.20) & (df_multi['QQQ_RSI7'] <= 50) & (df_multi['FearGreedIndex'] <= 45) & (df_multi['VIX_Pct'] >= 0.40) & (df_multi['VVIX_Pct'] >= 0.40)),
        ((100 / (df_multi['QQQ_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 2 >= 5.0) & (df_multi['FGI_Pct'] <= 0.35)),
        (((40 - df_multi['FearGreedIndex']) * (1.5 - df_multi['QQQ_%B'] * 1.5) >= 25) & (df_multi['VVIX_Pct'] >= 0.30) & (df_multi['DD_Pct'] >= 0.50)),
        (((35 - df_multi['FearGreedIndex']) * (1.5 - df_multi['QQQ_%B'] * 1.5) >= 20) & (df_multi['VVIX_Pct'] >= 0.30) & (df_multi['DD_Pct'] >= 0.50)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 0.5) & (df_multi['FearGreedIndex'] <= 18) & (df_multi['QQQ_DD'] >= 0.05)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 0.8) & (df_multi['FearGreedIndex'] <= 18) & (df_multi['QQQ_DD'] >= 0.05))
    ]

    # 합산(개수 세기) - 10~70MA 하회 조건 적용
    bottom_ma_valid = df_multi['qqq_bottom_ma_filter'].fillna(False) if 'qqq_bottom_ma_filter' in df_multi.columns else pd.Series(True, index=df_multi.index)
    df_multi['multi_count'] = sum((cond & bottom_ma_valid).fillna(False).astype(int) for cond in all_conditions)
    df['qqq_bottom_multi_flag'] = (df_multi['multi_count'] >= get_7step_quantiles_int(df_multi['multi_count'], min_val=1)[0])

    # 날짜 범위 설정 (기간 필터링)
    if active_period_days:
        target_date_multi = datetime.date.today() - datetime.timedelta(days=active_period_days)
        detected_indices = [i for i, d in enumerate(df_multi.index) if d >= pd.to_datetime(target_date_multi)]
        initial_x_range_multi = [detected_indices[0], len(df_multi.index) - 1] if detected_indices else None
        if detected_indices:
            qqq_1y = df_multi['QQQ'].iloc[detected_indices[0]:]
            q_min, q_max = float(qqq_1y.min()), float(qqq_1y.max())
            qqq_y_range = [q_min * 0.95, q_max * 1.05]
        else:
            qqq_y_range = [float(df_multi['QQQ'].min()) * 0.95, float(df_multi['QQQ'].max()) * 1.05]
    else:
        initial_x_range_multi = None
        q_min, q_max = float(df_multi['QQQ'].min()), float(df_multi['QQQ'].max())
        qqq_y_range = [q_min * 0.95, q_max * 1.05]

    max_qqq_multi = float(df_multi['QQQ'].max()) * 1.2

    # 7단계 다중지표 분위수 임계값 (보라 5~10, 남 11~20, 하 21~30)
    m_r, m_o, m_y, m_g, m_s, m_n, m_p = get_7step_quantiles_int(df_multi['multi_count'], min_val=1)
    cond_map = [
        ((df_multi['multi_count'] >= m_r) & (df_multi['multi_count'] < m_o), '#D50000', f'{m_r}~{m_o-1}개 감지'), # 빨간색
        ((df_multi['multi_count'] >= m_o) & (df_multi['multi_count'] < m_y), '#EF6C00', f'{m_o}~{m_y-1}개 감지'), # 주황색
        ((df_multi['multi_count'] >= m_y) & (df_multi['multi_count'] < m_g), '#FBC02D', f'{m_y}~{m_g-1}개 감지'), # 노란색
        ((df_multi['multi_count'] >= m_g) & (df_multi['multi_count'] < m_s), '#4CAF50', f'{m_g}~{m_s-1}개 감지'), # 초록색
        ((df_multi['multi_count'] >= m_s) & (df_multi['multi_count'] < m_n), '#81D4FA', f'{m_s}~{m_n-1}개 감지'), # 하늘색
        ((df_multi['multi_count'] >= m_n) & (df_multi['multi_count'] < m_p), '#283593', f'{m_n}~{m_p-1}개 감지'), # 남색
        ((df_multi['multi_count'] >= m_p), '#9C27B0', f'{m_p}개 이상 감지'), # 보라색
    ]

    # 표 생성을 위한 데이터 준비 (최근 100개)
    df_sig = df_multi[df_multi['multi_count'] >= m_r].sort_index(ascending=False).head(100)

    if not df_sig.empty:
        dates_row_multi = []
        counts_row_multi = []

        for dt, row in df_sig.iterrows():
            cnt = row['multi_count']
            bg = '#D50000'
            for c, color, lbl in cond_map:
                if c.loc[dt]:
                    bg = color
                    break

            TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;"
            dates_row_multi.append(f"<td style='background:{bg};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
            counts_row_multi.append(f"<td style='color:black;font-weight:bold;{TD_SIG}'>{int(cnt)}</td>")

        top_html_multi = f"""
        <div style='margin-bottom:0.3rem;overflow-x:auto;'>
        <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 49지표 갯수 감지 신호 (최근 100개)</span>
        <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
            <tr>
                <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
                {"".join(dates_row_multi)}
            </tr>
            <tr>
                <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>갯수</th>
                {"".join(counts_row_multi)}
            </tr>
        </table>
        </div>
        """
        st.session_state['summary_us_low_4_multi'] = top_html_multi
        st.markdown(top_html_multi, unsafe_allow_html=True)
    else:
        st.info("조건을 만족하는 감지 신호가 없습니다.")

    # 색깔별로 막대그래프를 그리기 위해 figure 생성
    fig_multi = make_subplots(specs=[[{"secondary_y": True}]])
    hd_multi = [fmt_date_kor(d) for d in df_multi.index]

    add_ma_lines_to_chart(fig_multi, df_multi, 'QQQ', hd_multi, secondary_y=False)
    # QQQ 라인 그래프 (슬로프합탭과 동일한 설정)
    fig_multi.add_trace(go.Scatter(
        x=hd_multi, y=df_multi['QQQ'], name=f'{target_asset} 가격', mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)

    # 감지 막대그래프 추가
    bar_colors = {
        '#D50000': 'rgba(213, 0, 0, 1.0)',
        '#EF6C00': 'rgba(239, 108, 0, 1.0)',
        '#FBC02D': 'rgba(251, 192, 45, 1.0)',
        '#4CAF50': 'rgba(76, 175, 80, 1.0)',
        '#81D4FA': 'rgba(129, 212, 250, 1.0)',
        '#283593': 'rgba(40, 53, 147, 1.0)',
        '#9C27B0': 'rgba(156, 39, 176, 1.0)'
    }
    for cond, color, label in cond_map:
        fig_multi.add_trace(go.Bar(x=hd_multi, y=np.where(cond, max_qqq_multi, np.nan),
            marker_color=bar_colors.get(color, 'rgba(0, 0, 0, 0.8)'),
            showlegend=False,

            marker_line_width=0.5,
            marker_line_color='white', hovertemplate=get_color_hover(bar_colors.get(color, 'rgba(0, 0, 0, 0.8)'), cond)), secondary_y=False)

    fig_multi.update_layout(
        **COMMON_LAYOUT, 
        height=480,
        margin=dict(l=0, r=65, t=45, b=10),
        showlegend=False,
        barmode='overlay',
        bargap=0
    )
    if initial_x_range_multi:
        fig_multi.update_xaxes(range=initial_x_range_multi, type='category', **crosshair_xaxis())
    else:
        fig_multi.update_xaxes(type='category', **crosshair_xaxis())

    fig_multi.update_yaxes(range=qqq_y_range, **crosshair_yaxis(), secondary_y=False, title_text="")
    fig_multi.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)

    fig_multi.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_multi.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_multi.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_multi, use_container_width=True, config=COMMON_CONFIG, key="tab5_multi_chart_v400")

    # 지표 검증 결과
    multi_conditions = {
        f"**[빨강] 1단계 ({m_r}~{m_o-1}개)**": (cond_map[0][0], f"49개 저점 지표 중 {m_r}~{m_o-1}개 동시 감지"),
        f"**[주황] 2단계 ({m_o}~{m_y-1}개)**": (cond_map[1][0], f"49개 저점 지표 중 {m_o}~{m_y-1}개 동시 감지"),
        f"**[노랑] 3단계 ({m_y}~{m_g-1}개)**": (cond_map[2][0], f"49개 저점 지표 중 {m_y}~{m_g-1}개 동시 감지"),
        f"**[초록] 4단계 ({m_g}~{m_s-1}개)**": (cond_map[3][0], f"49개 저점 지표 중 {m_g}~{m_s-1}개 동시 감지"),
        f"**[하늘] 5단계 ({m_s}~{m_n-1}개)**": (cond_map[4][0], f"49개 저점 지표 중 {m_s}~{m_n-1}개 동시 감지"),
        f"**[남색] 6단계 ({m_n}~{m_p-1}개)**": (cond_map[5][0], f"49개 저점 지표 중 {m_n}~{m_p-1}개 동시 감지"),
        f"**[보라] 7단계 ({m_p}개 이상)**": (cond_map[6][0], f"49개 저점 지표 중 {m_p}개 이상 동시 감지"),
        f"**종합감지(1단계이상)**": (df_multi['multi_count'] >= m_r, f"49개 저점 지표 중 {m_r}개 이상 동시 감지"),
        f"**강력돌파(5단계이상)**": (df_multi['multi_count'] >= m_s, f"49개 저점 지표 중 {m_s}개 이상 동시 감지 (5~7단계)")
    }
    stats_multi = calculate_indicator_stats(df_multi, target_asset, multi_conditions)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_multi, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")


# [KR_DISABLED] def render_bottom_multi_kr():
# [KR_DISABLED]     df_multi_kr = df_kr.copy()
# [KR_DISABLED] 
# [KR_DISABLED]     # 보조 지표 계산 (임시비교 탭의 계산 방식과 100% 일치)
# [KR_DISABLED]     ema12_c = df_multi_kr['KOSPI'].ewm(span=12, adjust=False).mean()
# [KR_DISABLED]     ema26_c = df_multi_kr['KOSPI'].ewm(span=26, adjust=False).mean()
# [KR_DISABLED]     df_multi_kr['MACD'] = ema12_c - ema26_c
# [KR_DISABLED]     df_multi_kr['MACD_Signal'] = df_multi_kr['MACD'].ewm(span=9, adjust=False).mean()
# [KR_DISABLED]     df_multi_kr['MACD_Hist'] = df_multi_kr['MACD'] - df_multi_kr['MACD_Signal']
# [KR_DISABLED]     df_multi_kr['SKEW_Z'] = (df_multi_kr['SKEW'] - df_multi_kr['SKEW'].rolling(252).mean()) / (df_multi_kr['SKEW'].rolling(252).std() + 1e-5)
# [KR_DISABLED] 
# [KR_DISABLED]     # KOSPI Volume & Vol_Z
# [KR_DISABLED]     _vol_kr = yf.download('^KS11', start="2020-01-01", progress=False)
# [KR_DISABLED]     vol_data_kr = _vol_kr['Volume'] if not _vol_kr.empty and 'Volume' in _vol_kr.columns else pd.Series()
# [KR_DISABLED]     if isinstance(vol_data_kr, pd.DataFrame): 
# [KR_DISABLED]         vol_data_kr = vol_data_kr.iloc[:, 0]
# [KR_DISABLED]     if hasattr(vol_data_kr.index, 'normalize'): vol_data_kr.index = vol_data_kr.index.normalize()
# [KR_DISABLED]     df_multi_kr['Volume'] = vol_data_kr.reindex(df_multi_kr.index).ffill()
# [KR_DISABLED]     df_multi_kr['Vol_Z'] = (df_multi_kr['Volume'] - df_multi_kr['Volume'].rolling(50).mean()) / (df_multi_kr['Volume'].rolling(50).std() + 1e-5)
# [KR_DISABLED] 
# [KR_DISABLED]     # Velocity, Accel, VVIX_Vel
# [KR_DISABLED]     x_arr = np.arange(10)
# [KR_DISABLED]     var_x = np.var(x_arr)
# [KR_DISABLED]     def calc_slope(y):
# [KR_DISABLED]         if len(y) < 10: return 0
# [KR_DISABLED]         return np.cov(x_arr, y)[0,1] / var_x
# [KR_DISABLED]     df_multi_kr['KOSPI_Slope10'] = df_multi_kr['KOSPI'].rolling(10).apply(calc_slope, raw=True)
# [KR_DISABLED]     df_multi_kr['KOSPI_Vel'] = df_multi_kr['KOSPI'].pct_change(5)
# [KR_DISABLED]     df_multi_kr['KOSPI_Accel'] = df_multi_kr['KOSPI_Vel'].diff(3)
# [KR_DISABLED]     df_multi_kr['VVIX_Vel'] = df_multi_kr['VVIX'].diff(3)
# [KR_DISABLED] 
# [KR_DISABLED]     # RSI
# [KR_DISABLED]     delta_comp = df_multi_kr['KOSPI'].diff()
# [KR_DISABLED]     up_comp = delta_comp.clip(lower=0)
# [KR_DISABLED]     down_comp = -1 * delta_comp.clip(upper=0)
# [KR_DISABLED]     rs14_comp = up_comp.rolling(14).mean() / (down_comp.rolling(14).mean() + 1e-5)
# [KR_DISABLED]     df_multi_kr['KOSPI_RSI14'] = 100 - (100 / (1 + rs14_comp))
# [KR_DISABLED]     rs7_comp = up_comp.rolling(7).mean() / (down_comp.rolling(7).mean() + 1e-5)
# [KR_DISABLED]     df_multi_kr['KOSPI_RSI7'] = 100 - (100 / (1 + rs7_comp))
# [KR_DISABLED] 
# [KR_DISABLED]     df_multi_kr['DD_Sq'] = df_multi_kr['KOSPI_DD'] ** 2
# [KR_DISABLED]     df_multi_kr['FGI_Proxy'] = 100 - (df_multi_kr['VKOSPI'] / df_multi_kr['VKOSPI'].rolling(252).max() * 100)
# [KR_DISABLED]     df_multi_kr['VKOSPI_Pct'] = (df_multi_kr['VKOSPI'] - df_multi_kr['VKOSPI'].rolling(252).min()) / (df_multi_kr['VKOSPI'].rolling(252).max() - df_multi_kr['VKOSPI'].rolling(252).min() + 1e-5)
# [KR_DISABLED] 
# [KR_DISABLED]     # 슬로프합 보조 연산 (df_multi_kr에 슬로프5~70일합 연산)
# [KR_DISABLED]     df_multi_s = df_multi_kr.copy().reset_index()
# [KR_DISABLED]     df_multi_s.rename(columns={df_multi_s.columns[0]: 'Date'}, inplace=True)
# [KR_DISABLED]     df_multi_s['Date'] = pd.to_datetime(df_multi_s['Date'])
# [KR_DISABLED]     df_multi_s = df_multi_s.sort_values('Date').reset_index(drop=True)
# [KR_DISABLED]     df_multi_s['슬로프'] = df_multi_s['KOSPI'].diff()
# [KR_DISABLED]     sl_multi = df_multi_s['슬로프'].values
# [KR_DISABLED] 
# [KR_DISABLED]     df_multi_kr['슬로프5일합'] = slope_sum_lagged(sl_multi, 5)
# [KR_DISABLED]     df_multi_kr['슬로프10일합'] = slope_sum_lagged(sl_multi, 10)
# [KR_DISABLED]     df_multi_kr['슬로프20일합'] = slope_sum_lagged(sl_multi, 20)
# [KR_DISABLED]     df_multi_kr['슬로프30일합'] = slope_sum_lagged(sl_multi, 30)
# [KR_DISABLED]     df_multi_kr['슬로프40일합'] = slope_sum_lagged(sl_multi, 40)
# [KR_DISABLED]     df_multi_kr['슬로프50일합'] = slope_sum_lagged(sl_multi, 50)
# [KR_DISABLED]     df_multi_kr['슬로프60일합'] = slope_sum_lagged(sl_multi, 60)
# [KR_DISABLED]     df_multi_kr['슬로프70일합'] = slope_sum_lagged(sl_multi, 70)
# [KR_DISABLED] 
# [KR_DISABLED]     # 49개의 후보 지표 조건들을 KOSPI 및 연동된 글로벌 피처들을 활용한 조건식으로 정의
# [KR_DISABLED]     all_conditions_kr = [
# [KR_DISABLED]         (df_multi_kr['KOSPI_%B'] * (df_multi_kr['HYG_RSI'] / 100) <= 0.11) & (df_multi_kr['KOSPI_DD'] >= 0.038), 
# [KR_DISABLED]         (((df_multi_kr['FearGreedIndex'] <= 18) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.045))) & (np.exp(df_multi_kr['TNX_ROC'] * 2) / (df_multi_kr['VKOSPI'] + 1e-10) <= 0.12)), 
# [KR_DISABLED]         ((((df_multi_kr['FearGreedIndex'] - 50) / 20 if df_multi_kr['FearGreedIndex'].mean() != 50 else 0) + (df_multi_kr['KOSPI_RSI'] - 50) / 15 + (df_multi_kr['KOSPI_%B'] - 0.5) / 0.25 - df_multi_kr['VKOSPI_Z']) <= -1.5) & (df_multi_kr['KOSPI_DD'] >= 0.04), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_%B'] <= 0.22) & ((df_multi_kr['FearGreedIndex'] <= 18) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.045))) & (df_multi_kr['VKOSPI'] >= 22)), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_%B'] <= 0.18) & ((df_multi_kr['FearGreedIndex'] <= 22) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.045)))), 
# [KR_DISABLED]         ((df_multi_kr['슬로프10일합'] <= -70) & (df_multi_kr['VKOSPI'] >= 20) & ((df_multi_kr['FearGreedIndex'] <= 20) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04)))), 
# [KR_DISABLED]         ((df_multi_kr['슬로프40일합'] <= -130) & ((df_multi_kr['FearGreedIndex'] <= 20) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.045))) & (df_multi_kr['KOSPI_%B'] <= 0.16)), 
# [KR_DISABLED]         ((df_multi_kr['HYG_RSI'] <= 38) & (df_multi_kr['VKOSPI'] >= 22) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (((df_multi_kr['FearGreedIndex'] <= 22) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.045))) & (df_multi_kr['VKOSPI'] >= 20) & (df_multi_kr['HYG_RSI'] <= 38)), 
# [KR_DISABLED]         ((df_multi_kr['슬로프5일합'] <= -30) & (df_multi_kr['KOSPI_RSI'] <= 40) & (df_multi_kr['VKOSPI'] >= 19) & (df_multi_kr['KOSPI_DD'] >= 0.035)), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_RSI7'] <= 33) & ((df_multi_kr['FearGreedIndex'] <= 26) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.035)))), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_RSI7'] <= 35) & ((df_multi_kr['FearGreedIndex'] <= 24) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.035)))), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_RSI7'] <= 37) & ((df_multi_kr['FearGreedIndex'] <= 24) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04)))), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_RSI7'] <= 39) & ((df_multi_kr['FearGreedIndex'] <= 24) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04)))), 
# [KR_DISABLED]         ((df_multi_kr['VVIX_Z'] >= 1.2) & ((df_multi_kr['FearGreedIndex'] <= 26) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.035)))), 
# [KR_DISABLED]         ((df_multi_kr['VVIX_Z'] >= 1.0) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04)))), 
# [KR_DISABLED]         ((df_multi_kr['VVIX_Pct'] >= 0.55) & ((df_multi_kr['FearGreedIndex'] <= 24) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04)))), 
# [KR_DISABLED]         ((df_multi_kr['VVIX_Pct'] >= 0.55) & (df_multi_kr['KOSPI_RSI7'] <= 40) & (df_multi_kr['KOSPI_DD'] >= 0.035)), 
# [KR_DISABLED]         (((df_multi_kr['FearGreedIndex'].diff(7) <= -6) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.035))) & (df_multi_kr['VKOSPI_Pct'] >= 0.65)),
# [KR_DISABLED]         (((50 - df_multi_kr['FearGreedIndex']) * (2.0 - df_multi_kr['KOSPI_%B']) >= 12) & (df_multi_kr['VVIX_Pct'] >= 0.50) & (df_multi_kr['KOSPI_DD'] >= 0.035)), 
# [KR_DISABLED]         (((45 - df_multi_kr['FearGreedIndex']) * (2.0 - df_multi_kr['KOSPI_%B']) >= 9) & (df_multi_kr['VVIX_Pct'] >= 0.50) & (df_multi_kr['KOSPI_DD'] >= 0.035)), 
# [KR_DISABLED]         (((df_multi_kr['VVIX'] / (df_multi_kr['KOSPI_RSI7'] + 1e-5)) >= 2.0) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         (((df_multi_kr['VKOSPI'] * df_multi_kr['VVIX'] / 1000) >= 1.2) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.035))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         (((df_multi_kr['VKOSPI'] * df_multi_kr['VVIX'] / 1000) >= 1.2) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.03)), 
# [KR_DISABLED]         (((45 - df_multi_kr['FearGreedIndex']) * (2.0 - df_multi_kr['KOSPI_%B']) >= 10) & (df_multi_kr['VVIX_Pct'] >= 0.50) & (df_multi_kr['KOSPI_DD'] >= 0.035)), 
# [KR_DISABLED]         (((40 - df_multi_kr['FearGreedIndex']) * (2.0 - df_multi_kr['KOSPI_%B']) >= 8) & (df_multi_kr['VVIX_Pct'] >= 0.50) & (df_multi_kr['KOSPI_DD'] >= 0.035)), 
# [KR_DISABLED]         (((50 - df_multi_kr['FearGreedIndex']) * (2.0 - df_multi_kr['KOSPI_%B']) >= 12) & (df_multi_kr['VVIX_Pct'] >= 0.60) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         ((np.log(np.maximum(df_multi_kr['VVIX_Z'] + 5.0, 1e-5)) * df_multi_kr['VKOSPI_Pct'] >= 0.6) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_%B'] <= 0.30)), 
# [KR_DISABLED]         ((((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & np.exp(df_multi_kr['TNX_ROC'] * 3) <= 52) & (df_multi_kr['KOSPI_RSI7'] <= 40) & (df_multi_kr['VKOSPI_Pct'] >= 0.60)), 
# [KR_DISABLED]         (((df_multi_kr['VVIX'] / (df_multi_kr['KOSPI_RSI7'] + 1e-5)) >= 1.6) & ((df_multi_kr['FearGreedIndex'] <= 32) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         (((df_multi_kr['VVIX'] / (df_multi_kr['KOSPI_RSI7'] + 1e-5)) >= 1.4) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_%B'] <= 0.30) & (df_multi_kr['KOSPI_RSI7'] <= 40) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['VKOSPI_Pct'] >= 0.50) & (df_multi_kr['VVIX_Pct'] >= 0.50)), 
# [KR_DISABLED]         ((100 / (df_multi_kr['KOSPI_RSI7'] + 1e-5) + df_multi_kr['K_DD_Pct'] * 3 >= 4.5) & (df_multi_kr['FGI_Pct'] <= 0.40) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         ((100 / (df_multi_kr['KOSPI_RSI7'] + 1e-5) + df_multi_kr['K_DD_Pct'] * 4 >= 5.5) & (df_multi_kr['FGI_Pct'] <= 0.40) & (df_multi_kr['KOSPI_DD'] >= 0.045)), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_%B'] <= 0.32) & (df_multi_kr['KOSPI_RSI7'] <= 44) & ((df_multi_kr['FearGreedIndex'] <= 28) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['VKOSPI_Pct'] >= 0.50) & (df_multi_kr['VVIX_Pct'] >= 0.50)), 
# [KR_DISABLED]         (((50 - df_multi_kr['FearGreedIndex']) * (2.5 - df_multi_kr['KOSPI_%B'] * 1.5) >= 16) & (df_multi_kr['VVIX_Pct'] >= 0.50) & (df_multi_kr['K_DD_Pct'] >= 0.50) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (((55 - df_multi_kr['FearGreedIndex']) * (2.5 - df_multi_kr['KOSPI_%B'] * 1.5) >= 20) & (df_multi_kr['VVIX_Pct'] >= 0.50) & (df_multi_kr['K_DD_Pct'] >= 0.40) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         ((df_multi_kr['VKOSPI_Z'] * df_multi_kr['VVIX_Z'] >= 0.6) & ((df_multi_kr['FearGreedIndex'] <= 26) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         ((df_multi_kr['VKOSPI_Z'] * df_multi_kr['VVIX_Z'] >= 0.9) & ((df_multi_kr['FearGreedIndex'] <= 26) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         (((df_multi_kr['VVIX'] / (df_multi_kr['KOSPI_RSI7'] + 1e-5)) >= 1.4) & ((df_multi_kr['FearGreedIndex'] <= 36) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         (((df_multi_kr['VVIX'] / (df_multi_kr['KOSPI_RSI7'] + 1e-5)) >= 1.6) & ((df_multi_kr['FearGreedIndex'] <= 42) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_%B'] <= 0.38) & (df_multi_kr['KOSPI_RSI7'] <= 48) & ((df_multi_kr['FearGreedIndex'] <= 36) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['VKOSPI_Pct'] >= 0.40) & (df_multi_kr['VVIX_Pct'] >= 0.40)), 
# [KR_DISABLED]         ((140 / (df_multi_kr['KOSPI_RSI7'] + 1e-5) + df_multi_kr['K_DD_Pct'] * 2 >= 2.8) & (df_multi_kr['FGI_Pct'] <= 0.45) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         ((df_multi_kr['KOSPI_%B'] <= 0.36) & (df_multi_kr['KOSPI_RSI7'] <= 48) & ((df_multi_kr['FearGreedIndex'] <= 38) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['VKOSPI_Pct'] >= 0.40) & (df_multi_kr['VVIX_Pct'] >= 0.40)), 
# [KR_DISABLED]         ((100 / (df_multi_kr['KOSPI_RSI7'] + 1e-5) + df_multi_kr['K_DD_Pct'] * 2 >= 2.8) & (df_multi_kr['FGI_Pct'] <= 0.45) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (((75 - df_multi_kr['FearGreedIndex']) * (2.5 - df_multi_kr['KOSPI_%B'] * 1.5) >= 20) & (df_multi_kr['VVIX_Pct'] >= 0.32) & (df_multi_kr['K_DD_Pct'] >= 0.32) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         (((70 - df_multi_kr['FearGreedIndex']) * (2.5 - df_multi_kr['KOSPI_%B'] * 1.5) >= 16) & (df_multi_kr['VVIX_Pct'] >= 0.32) & (df_multi_kr['K_DD_Pct'] >= 0.32) & (df_multi_kr['KOSPI_DD'] >= 0.04)), 
# [KR_DISABLED]         ((df_multi_kr['VKOSPI_Z'] * df_multi_kr['VVIX_Z'] >= 0.38) & ((df_multi_kr['FearGreedIndex'] <= 32) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025)), 
# [KR_DISABLED]         ((df_multi_kr['VKOSPI_Z'] * df_multi_kr['VVIX_Z'] >= 0.45) & ((df_multi_kr['FearGreedIndex'] <= 32) | ((df_multi_kr['FearGreedIndex'] == 50) & (df_multi_kr['KOSPI_DD'] >= 0.04))) & (df_multi_kr['KOSPI_DD'] >= 0.025))  
# [KR_DISABLED]     ]
# [KR_DISABLED] 
# [KR_DISABLED]     # 합산(개수 세기)
# [KR_DISABLED]     df_multi_kr['multi_count'] = sum(cond.fillna(False).astype(int) for cond in all_conditions_kr)
# [KR_DISABLED] 
# [KR_DISABLED]     # 날짜 범위 설정 (기간 필터링)
# [KR_DISABLED]     if active_period_days:
# [KR_DISABLED]         target_date_multi_kr = datetime.date.today() - datetime.timedelta(days=active_period_days)
# [KR_DISABLED]         detected_indices_kr = [i for i, d in enumerate(df_multi_kr.index) if d >= pd.to_datetime(target_date_multi_kr)]
# [KR_DISABLED]         initial_x_range_multi_kr = [detected_indices_kr[0], len(df_multi_kr.index) - 1] if detected_indices_kr else None
# [KR_DISABLED]         if detected_indices_kr:
# [KR_DISABLED]             kospi_1y_multi = df_multi_kr['KOSPI'].iloc[detected_indices_kr[0]:]
# [KR_DISABLED]             k_min, k_max = float(kospi_1y_multi.min()), float(kospi_1y_multi.max())
# [KR_DISABLED]             kospi_y_range = [k_min * 0.95, k_max * 1.05]
# [KR_DISABLED]         else:
# [KR_DISABLED]             kospi_y_range = [float(df_multi_kr['KOSPI'].min()) * 0.95, float(df_multi_kr['KOSPI'].max()) * 1.05]
# [KR_DISABLED]     else:
# [KR_DISABLED]         initial_x_range_multi_kr = None
# [KR_DISABLED]         k_min, k_max = float(df_multi_kr['KOSPI'].min()), float(df_multi_kr['KOSPI'].max())
# [KR_DISABLED]         kospi_y_range = [k_min * 0.95, k_max * 1.05]
# [KR_DISABLED] 
# [KR_DISABLED]     max_kospi_multi = float(df_multi_kr['KOSPI'].max()) * 1.2
# [KR_DISABLED] 
# [KR_DISABLED]     # 색상 매핑
# [KR_DISABLED]     cond_map_kr = [
# [KR_DISABLED]         ((df_multi_kr['multi_count'] >= 1) & (df_multi_kr['multi_count'] <= 7), '#D50000', '1~7개 감지'), # 빨간색
# [KR_DISABLED]         ((df_multi_kr['multi_count'] >= 8) & (df_multi_kr['multi_count'] <= 14), '#EF6C00', '8~14개 감지'), 
# [KR_DISABLED]         ((df_multi_kr['multi_count'] >= 15) & (df_multi_kr['multi_count'] <= 21), '#FBC02D', '15~21개 감지'), 
# [KR_DISABLED]         ((df_multi_kr['multi_count'] >= 22) & (df_multi_kr['multi_count'] <= 28), '#4CAF50', '22~28개 감지'), 
# [KR_DISABLED]         ((df_multi_kr['multi_count'] >= 29) & (df_multi_kr['multi_count'] <= 35), '#81D4FA', '29~35개 감지'), 
# [KR_DISABLED]         ((df_multi_kr['multi_count'] >= 36) & (df_multi_kr['multi_count'] <= 42), '#283593', '36~42개 감지'), 
# [KR_DISABLED]         ((df_multi_kr['multi_count'] >= 43) & (df_multi_kr['multi_count'] <= 49), '#9C27B0', '43~49개 감지'), 
# [KR_DISABLED]     ]
# [KR_DISABLED] 
# [KR_DISABLED]     # 표 생성을 위한 데이터 준비 (최근 100개)
# [KR_DISABLED]     df_sig_kr = df_multi_kr[df_multi_kr['multi_count'] >= 1].sort_index(ascending=False).head(100)
# [KR_DISABLED] 
# [KR_DISABLED]     if not df_sig_kr.empty:
# [KR_DISABLED]         dates_row_tm_kr = []
# [KR_DISABLED]         counts_row_tm_kr = []
# [KR_DISABLED]         for dt in df_sig_kr.index:
# [KR_DISABLED]             cnt = df_sig_kr.loc[dt, 'multi_count']
# [KR_DISABLED]             bg_color = '#D50000' if cnt <= 7 else '#EF6C00' if cnt <= 14 else '#FBC02D' if cnt <= 21 else '#4CAF50' if cnt <= 28 else '#81D4FA' if cnt <= 35 else '#283593' if cnt <= 42 else '#9C27B0'
# [KR_DISABLED]             TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;"
# [KR_DISABLED]             dates_row_tm_kr.append(f"<td style='background:{bg_color};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
# [KR_DISABLED]             counts_row_tm_kr.append(f"<td style='color:black;font-weight:bold;{TD_SIG}'>{cnt}개</td>")
# [KR_DISABLED] 
# [KR_DISABLED]         _multi_html_kr = f"""
# [KR_DISABLED]         <div style='margin-bottom:0.3rem;overflow-x:auto;'>
# [KR_DISABLED]         <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 49지표 저점 감지 신호 (최근 100개)</span>
# [KR_DISABLED]         <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
# [KR_DISABLED]             <tr>
# [KR_DISABLED]                 <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
# [KR_DISABLED]                 {"".join(dates_row_tm_kr)}
# [KR_DISABLED]             </tr>
# [KR_DISABLED]             <tr>
# [KR_DISABLED]                 <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>갯수</th>
# [KR_DISABLED]                 {"".join(counts_row_tm_kr)}
# [KR_DISABLED]             </tr>
# [KR_DISABLED]         </table>
# [KR_DISABLED]         </div>
# [KR_DISABLED]         """
# [KR_DISABLED]         st.session_state['summary_kr_low_4_multi'] = _multi_html_kr
# [KR_DISABLED]         st.markdown(_multi_html_kr, unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     fig_multi_kr = make_subplots(specs=[[{"secondary_y": True}]])
# [KR_DISABLED]     hd_multi_kr = [fmt_date_kor(d) for d in df_multi_kr.index]
# [KR_DISABLED] 
# [KR_DISABLED]     fig_multi_kr.add_trace(go.Scatter(x=hd_multi_kr, y=df_multi_kr['KOSPI'], name='KOSPI 가격', mode='lines+markers',
# [KR_DISABLED]         line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
# [KR_DISABLED]         marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
# [KR_DISABLED]         hovertemplate='KOSPI: %{y:.2f}<extra></extra>'), secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]     bar_colors_kr = {
# [KR_DISABLED]         '#D50000': 'rgba(213, 0, 0, 1.0)',
# [KR_DISABLED]         '#EF6C00': 'rgba(239, 108, 0, 1.0)',
# [KR_DISABLED]         '#FBC02D': 'rgba(251, 192, 45, 1.0)',
# [KR_DISABLED]         '#4CAF50': 'rgba(76, 175, 80, 1.0)',
# [KR_DISABLED]         '#81D4FA': 'rgba(129, 212, 250, 1.0)',
# [KR_DISABLED]         '#283593': 'rgba(40, 53, 147, 1.0)',
# [KR_DISABLED]         '#9C27B0': 'rgba(156, 39, 176, 1.0)'
# [KR_DISABLED]     }
# [KR_DISABLED]     for cond, color, label in cond_map_kr:
# [KR_DISABLED]         fig_multi_kr.add_trace(go.Bar(x=hd_multi_kr, y=np.where(cond, max_kospi_multi, np.nan),
# [KR_DISABLED]             marker_color=bar_colors_kr.get(color, 'rgba(0, 0, 0, 0.8)'),
# [KR_DISABLED]             showlegend=False,
# [KR_DISABLED] 
# [KR_DISABLED]             marker_line_width=0.5,
# [KR_DISABLED]             marker_line_color='white', hovertemplate=get_color_hover(bar_colors_kr.get(color, 'rgba(0, 0, 0, 0.8)'), cond)), secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]     fig_multi_kr.update_layout(
# [KR_DISABLED]         **COMMON_LAYOUT, 
# [KR_DISABLED]         height=480,
# [KR_DISABLED]         margin=dict(l=0, r=65, t=45, b=10),
# [KR_DISABLED]         showlegend=False,
# [KR_DISABLED]         barmode='overlay',
# [KR_DISABLED]         bargap=0
# [KR_DISABLED]     )
# [KR_DISABLED]     if initial_x_range_multi_kr:
# [KR_DISABLED]         fig_multi_kr.update_xaxes(range=initial_x_range_multi_kr, type='category', **crosshair_xaxis())
# [KR_DISABLED]     else:
# [KR_DISABLED]         fig_multi_kr.update_xaxes(type='category', **crosshair_xaxis())
# [KR_DISABLED] 
# [KR_DISABLED]     fig_multi_kr.update_yaxes(range=kospi_y_range, **crosshair_yaxis(), secondary_y=False, title_text="")
# [KR_DISABLED]     fig_multi_kr.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
# [KR_DISABLED] 
# [KR_DISABLED]     fig_multi_kr.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]     fig_multi_kr.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]     fig_multi_kr.update_annotations(font_size=10, yshift=8, yanchor='bottom')
# [KR_DISABLED]     st.plotly_chart(fig_multi_kr, use_container_width=True, config=COMMON_CONFIG, key="tab5_multi_chart_kr_v400")
# [KR_DISABLED] 
# [KR_DISABLED]     # 지표 검증 결과
# [KR_DISABLED]     multi_conditions_kr = {
# [KR_DISABLED]         "**빨간색**": (cond_map_kr[0][0], cond_map_kr[0][2]),
# [KR_DISABLED]         "**주황색**": (cond_map_kr[1][0], cond_map_kr[1][2]),
# [KR_DISABLED]         "**노란색**": (cond_map_kr[2][0], cond_map_kr[2][2]),
# [KR_DISABLED]         "**초록색**": (cond_map_kr[3][0], cond_map_kr[3][2]),
# [KR_DISABLED]         "**하늘색**": (cond_map_kr[4][0], cond_map_kr[4][2]),
# [KR_DISABLED]         "**남색**":   (cond_map_kr[5][0], cond_map_kr[5][2]),
# [KR_DISABLED]         "**보라색**": (cond_map_kr[6][0], cond_map_kr[6][2]),
# [KR_DISABLED]     }
# [KR_DISABLED]     stats_multi_kr = calculate_indicator_stats(df_multi_kr, 'KOSPI', multi_conditions_kr)
# [KR_DISABLED]     st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]     render_stats_table(stats_multi_kr, "지표검증결과 (2018.01 ~ 현재 KOSPI 저점 대비 실시간 자동 업데이트)")


def render_bottom_unified_us():
    target_asset = "QQQ"
    with st.spinner("통합지표 데이터를 계산 중입니다..."):
        df_pre = df.copy()
        bottom_ma_valid = df_pre['qqq_bottom_ma_filter'].fillna(False) if 'qqq_bottom_ma_filter' in df_pre.columns else pd.Series(True, index=df_pre.index)
        c_all_1 = (df_pre['c_all_1'] if 'c_all_1' in df_pre.columns else pd.Series(False, index=df_pre.index)) & bottom_ma_valid
        c2_2 = (df_pre['c2_2'] if 'c2_2' in df_pre.columns else pd.Series(False, index=df_pre.index)) & bottom_ma_valid
        c4_2 = (df_pre['c4_2'] if 'c4_2' in df_pre.columns else pd.Series(False, index=df_pre.index)) & bottom_ma_valid
        c_or_final = (df_pre['c_or_final'] if 'c_or_final' in df_pre.columns else pd.Series(False, index=df_pre.index)) & bottom_ma_valid

    triggered_dates = df_pre[c_or_final].index.sort_values(ascending=False)
    recent_100 = triggered_dates[:100]
    if len(recent_100) > 0:
        dates_row = ""
        for dt in recent_100:
            dates_row += f"<td style='background:#9C27B0;color:white;font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>"

        table_html = f"""
        <div style='margin-bottom:0.3rem;overflow-x:auto;'>
        <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 3대 기발한 아이디어 감지 신호 (최근 100개)</span>
        <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
            <tr>
                <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
                {dates_row}
            </tr>
        </table>
        </div>
        """
        st.session_state['summary_us_low_5_unified'] = table_html
        st.markdown(table_html, unsafe_allow_html=True)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)

    pre_conditions = {
        "**최종 3대 통합 괴물지표 (OR)**": (c_or_final, '3대 조건 중 1개 이상 충족 (10~70MA 하회 필터 적용)'),
        "1. 4종 통합(AND)": (c_all_1, '(SKEW_Z>0.5|HYG_RSI<=25) & MACD_Hist<-1&Slope10<-1 & DD>=6%&FGI<=15 & DD>=5%&RSI<=45'),
        "2. 물리학적 에너지 역전 법칙": (c2_2, '투매 운동에너지(KE*20) > 공포 위치에너지(PE) & Vol_Z>0.1 & %B<=0.10'),
        "3. 푸리에 변환 모방 위상 천이": (c4_2, 'FGI<=40 & DD>=9% & %B<=0.02 & 5일속도<=-3.5% (위상 반전)'),
    }

    df_pre_plot = df_pre.copy()
    initial_x_range = None
    qqq_y_range = None
    if not df_pre_plot.empty:
        if active_period_days:
            target_date = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
            detected_indices = [i for i, d in enumerate(df_pre_plot.index) if d >= target_date]
            if detected_indices:
                initial_x_range = [detected_indices[0], len(df_pre_plot) - 1]
                sub_q = df_pre_plot['QQQ'].iloc[detected_indices[0]:]
                qqq_y_range = [float(sub_q.min()) * 0.95, float(sub_q.max()) * 1.05]
        if qqq_y_range is None:
            qqq_y_range = [float(df_pre_plot['QQQ'].min()) * 0.95, float(df_pre_plot['QQQ'].max()) * 1.05]

    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)

    fig_pre = make_subplots(specs=[[{"secondary_y": True}]])
    hd_pre = [fmt_date_kor(d) for d in df_pre_plot.index]

    add_ma_lines_to_chart(fig_pre, df_pre_plot, 'QQQ', hd_pre, secondary_y=False)
    fig_pre.add_trace(go.Scatter(
        x=hd_pre, y=df_pre_plot['QQQ'], name=f'{target_asset} 가격', mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)

    fig_pre.add_trace(go.Bar(x=hd_pre, y=np.where(c_or_final.reindex(df_pre_plot.index), qqq_y_range[1], np.nan), name='통합 감지 신호 (OR)',
        marker_color='rgba(156, 39, 176, 1.0)',
        marker_line_width=0.5,
        marker_line_color='white',
        hovertemplate=get_color_hover('rgba(156, 39, 176, 1.0)', (c_or_final.reindex(df_pre_plot.index).astype(int) * qqq_y_range[1] > 0))), secondary_y=False)

    fig_pre.update_layout(
        **COMMON_LAYOUT,
        height=480,
        margin=dict(l=0, r=65, t=10, b=10),
        showlegend=False
    )
    fig_pre.update_xaxes(type='category', categoryorder='array', categoryarray=hd_pre, **crosshair_xaxis())
    if initial_x_range:
        fig_pre.update_xaxes(range=initial_x_range)

    fig_pre.update_yaxes(title_text="", range=qqq_y_range, **crosshair_yaxis(), secondary_y=False)
    fig_pre.update_yaxes(range=[0, 1.2], showticklabels=False, showgrid=False, secondary_y=True)

    fig_pre.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_pre.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_pre.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_pre, use_container_width=True, config=COMMON_CONFIG, key="pre_chart_final_or_v400")

    stats_pre = calculate_indicator_stats(df_pre, target_asset, pre_conditions)
    render_stats_table(stats_pre, f"통합지표 통합 검증 결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")


# [KR_DISABLED] def render_bottom_unified_kr():
# [KR_DISABLED]     with st.spinner("통합지표 데이터를 계산 중입니다..."):
# [KR_DISABLED]         df_pre_kr = df_kr.copy()
# [KR_DISABLED]         c_all_1 = df_pre_kr['c_all_1_kr'] if 'c_all_1_kr' in df_pre_kr.columns else pd.Series(False, index=df_pre_kr.index)
# [KR_DISABLED]         c2_2 = df_pre_kr['c2_2_kr'] if 'c2_2_kr' in df_pre_kr.columns else pd.Series(False, index=df_pre_kr.index)
# [KR_DISABLED]         c4_2 = df_pre_kr['c4_2_kr'] if 'c4_2_kr' in df_pre_kr.columns else pd.Series(False, index=df_pre_kr.index)
# [KR_DISABLED]         c_or_final = df_pre_kr['c_or_final_kr'] if 'c_or_final_kr' in df_pre_kr.columns else pd.Series(False, index=df_pre_kr.index)
# [KR_DISABLED] 
# [KR_DISABLED]         triggered_dates = df_pre_kr[c_or_final].index.sort_values(ascending=False)
# [KR_DISABLED]         recent_100 = triggered_dates[:100]
# [KR_DISABLED]         if len(recent_100) > 0:
# [KR_DISABLED]             dates_row = ""
# [KR_DISABLED]             for dt in recent_100:
# [KR_DISABLED]                 dates_row += f"<td style='background:#9C27B0;color:white;font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>"
# [KR_DISABLED] 
# [KR_DISABLED]             table_html = f"""
# [KR_DISABLED]             <div style='margin-bottom:0.3rem;overflow-x:auto;'>
# [KR_DISABLED]             <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 통합지표 저점 감지 신호 (최근 100개)</span>
# [KR_DISABLED]             <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
# [KR_DISABLED]                 <tr>
# [KR_DISABLED]                     <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
# [KR_DISABLED]                     {dates_row}
# [KR_DISABLED]                 </tr>
# [KR_DISABLED]             </table>
# [KR_DISABLED]             </div>
# [KR_DISABLED]             """
# [KR_DISABLED]             st.session_state['summary_kr_low_5_unified'] = table_html
# [KR_DISABLED]             st.markdown(table_html, unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]         pre_conditions_kr = {
# [KR_DISABLED]             "**최종 3대 통합 괴물지표 (OR)**": (c_or_final, "4종 통합(AND), 물리학적 에너지, 푸리에 변환 중 하나 이상 저점 신호 감지"),
# [KR_DISABLED]             "4종 통합(AND)": (c_all_1, "매크로/마이크로, 유동성/심리, 중력/변동성, 옵션/금리/기술적 4개 조건 모두 만족"),
# [KR_DISABLED]             "물리학적 에너지 역전 법칙": (c2_2, "Vol_Z기반 KOSPI 운동에너지가 VKOSPI & KOSPI_DD기반 위치에너지 이상으로 과도 분출"),
# [KR_DISABLED]             "푸리에 변환 모방 위상 천이": (c4_2, "한국 FGI Proxy 기반 위상 주기함수 주기 반전 구간 & KOSPI 하강 속도 & VKOSPI 급등 동시 만족"),
# [KR_DISABLED]     }
# [KR_DISABLED] 
# [KR_DISABLED]         df_pre_plot = df_pre_kr.copy()
# [KR_DISABLED]     initial_x_range = None
# [KR_DISABLED]     kospi_y_range = None
# [KR_DISABLED]     if not df_pre_plot.empty:
# [KR_DISABLED]         if active_period_days:
# [KR_DISABLED]             target_date = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
# [KR_DISABLED]             detected_indices = [i for i, d in enumerate(df_pre_plot.index) if d >= target_date]
# [KR_DISABLED]             if detected_indices:
# [KR_DISABLED]                 initial_x_range = [detected_indices[0], len(df_pre_plot) - 1]
# [KR_DISABLED]                 sub_q = df_pre_plot['KOSPI'].iloc[detected_indices[0]:]
# [KR_DISABLED]                 kospi_y_range = [float(sub_q.min()) * 0.95, float(sub_q.max()) * 1.05]
# [KR_DISABLED]         if kospi_y_range is None:
# [KR_DISABLED]             kospi_y_range = [float(df_pre_plot['KOSPI'].min()) * 0.95, float(df_pre_plot['KOSPI'].max()) * 1.05]
# [KR_DISABLED] 
# [KR_DISABLED]         st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]         fig_pre = make_subplots(specs=[[{"secondary_y": True}]])
# [KR_DISABLED]         hd_pre = [fmt_date_kor(d) for d in df_pre_plot.index]
# [KR_DISABLED] 
# [KR_DISABLED]         fig_pre.add_trace(go.Scatter(
# [KR_DISABLED]             x=hd_pre, y=df_pre_plot['KOSPI'], name='KOSPI 가격', mode='lines+markers',
# [KR_DISABLED]             line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
# [KR_DISABLED]             marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
# [KR_DISABLED]             hovertemplate='KOSPI: %{y:.2f}<extra></extra>'
# [KR_DISABLED]         ), secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]         fig_pre.add_trace(go.Bar(x=hd_pre, y=np.where(c_or_final.reindex(df_pre_plot.index), (kospi_y_range[1] if kospi_y_range else 3000), np.nan), name='통합 감지 신호 (OR)',
# [KR_DISABLED]             marker_color='rgba(156, 39, 176, 1.0)',
# [KR_DISABLED]             marker_line_width=0.5,
# [KR_DISABLED]             marker_line_color='white',
# [KR_DISABLED]             hovertemplate=get_color_hover('rgba(156, 39, 176, 1.0)', (c_or_final.reindex(df_pre_plot.index).astype(int) * (kospi_y_range[1] if kospi_y_range else 3000) > 0))), secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]         fig_pre.update_layout(
# [KR_DISABLED]             **COMMON_LAYOUT,
# [KR_DISABLED]             height=480,
# [KR_DISABLED]             margin=dict(l=0, r=65, t=10, b=10),
# [KR_DISABLED]             showlegend=False
# [KR_DISABLED]         )
# [KR_DISABLED]         fig_pre.update_xaxes(type='category', categoryorder='array', categoryarray=hd_pre, **crosshair_xaxis())
# [KR_DISABLED]         if initial_x_range:
# [KR_DISABLED]             fig_pre.update_xaxes(range=initial_x_range)
# [KR_DISABLED] 
# [KR_DISABLED]         fig_pre.update_yaxes(title_text="", range=kospi_y_range, **crosshair_yaxis(), secondary_y=False)
# [KR_DISABLED]         fig_pre.update_yaxes(range=[0, 1.2], showticklabels=False, showgrid=False, secondary_y=True)
# [KR_DISABLED] 
# [KR_DISABLED]         fig_pre.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]         fig_pre.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]         fig_pre.update_annotations(font_size=10, yshift=8, yanchor='bottom')
# [KR_DISABLED]         st.plotly_chart(fig_pre, use_container_width=True, config=COMMON_CONFIG, key="pre_chart_final_or_kr_v400")
# [KR_DISABLED] 
# [KR_DISABLED]         stats_pre_kr = calculate_indicator_stats(df_pre_kr, 'KOSPI', pre_conditions_kr)
# [KR_DISABLED]         render_stats_table(stats_pre_kr, "통합지표 통합 검증 결과 (2018.01 ~ 현재 KOSPI 저점 대비 실시간 자동 업데이트)")


def render_bottom_angle_us():
    target_asset = "QQQ"
    SLOPE_BOTTOM_CHARTS_TEST = [
        (2, 10, '테스트_슬로프10일합', -15.0),
        (3, 20, '테스트_슬로프20일합', -17.6),
        (4, 30, '테스트_슬로프30일합', -17.7),
        (5, 40, '테스트_슬로프40일합', -21.2),
        (6, 50, '테스트_슬로프50일합', -38.5),
        (7, 60, '테스트_슬로프60일합', -38.7),
        (8, 70, '테스트_슬로프70일합', -39.0),
    ]

    # 동시 감지 갯수 계산 및 저장 (10~70MA 하회 조건 적용)
    bottom_ma_valid = df['qqq_bottom_ma_filter'].fillna(False) if 'qqq_bottom_ma_filter' in df.columns else pd.Series(True, index=df.index)
    angle_detect_count = sum(((df[sfc] <= thresh) & bottom_ma_valid).astype(int) for _, _, sfc, thresh in SLOPE_BOTTOM_CHARTS_TEST if sfc in df.columns)
    df['angle_detect_count'] = angle_detect_count
    df['qqq_bottom_angle_flag'] = (df['angle_detect_count'] >= 1)

    # 하한 돌파 신호 감지표
    all_low_ang = []
    for _, days_t, sfc, thresh in SLOPE_BOTTOM_CHARTS_TEST:
        if sfc in df.columns:
            _cond_ang = (df[sfc] <= thresh) & bottom_ma_valid
            all_low_ang.extend(df[_cond_ang].index.tolist())
    dc_low_ang = Counter(all_low_ang)
    parent_dates_sl_test = sorted(list(set(all_low_ang)), reverse=True)

    # 7단계 분위수 임계값 (단일 감지 기준 1~7 고정)
    sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

    if parent_dates_sl_test:
        r100_sl_test = parent_dates_sl_test[:100]
        dates_row_sl_test = []
        counts_row_sl_test = []
        for dt in r100_sl_test:
            cnt = dc_low_ang.get(dt, 1)
            bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
            fg = "#FFF"
            dates_row_sl_test.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

            detected_items = []
            for _, days, sc_col, th in SLOPE_BOTTOM_CHARTS_TEST:
                if sc_col in df.columns and dt in df.index and df.loc[dt, sc_col] <= th:
                    val_diff_pct = (th - df.loc[dt, sc_col]) / abs(th)
                    if 0.0 <= val_diff_pct <= 0.15:
                        color = '#4CAF50'
                    elif 0.15 < val_diff_pct <= 0.30:
                        color = '#FBC02D'
                    elif 0.30 < val_diff_pct <= 0.45:
                        color = '#D50000'
                    else:
                        color = '#595959'
                    detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
                else:
                    detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")

            val_str = "<br>".join(detected_items)
            counts_row_sl_test.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")

        _angle_html = f"""
        <div style='margin-bottom:0.3rem;overflow-x:auto;'>
        <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 종합 최근 이탈 신호 (최근 100개)</span>
        <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
             <tr>
                <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
                {"".join(dates_row_sl_test)}
             </tr>
             <tr>
                <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>이탈</th>
                {"".join(counts_row_sl_test)}
             </tr>
        </table>
        </div>
        """
        st.session_state['summary_us_low_3_slope_angle'] = _angle_html
        st.markdown(_angle_html, unsafe_allow_html=True)


    hd_df = [fmt_date_kor(d) for d in df.index]
    bottom_slope_options_test = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
    selected_bottom_slopes_test = ["슬로프통합"]

    if not selected_bottom_slopes_test:
        st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
    else:
        num_charts_test = len(selected_bottom_slopes_test)
        fig_dsi_test = make_subplots(rows=num_charts_test, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(480, num_charts_test * 480), 4) if num_charts_test > 1 else 0.0),
            subplot_titles=tuple(selected_bottom_slopes_test),
            specs=[[{"secondary_y": True}]]*num_charts_test)

        chart_info_map_test = {
            10: ('테스트_슬로프10일합', -15.0),
            20: ('테스트_슬로프20일합', -17.6),
            30: ('테스트_슬로프30일합', -17.7),
            40: ('테스트_슬로프40일합', -21.2),
            50: ('테스트_슬로프50일합', -38.5),
            60: ('테스트_슬로프60일합', -38.7),
            70: ('테스트_슬로프70일합', -39.0),
    }

        for idx, choice in enumerate(selected_bottom_slopes_test):
            row_i = idx + 1
            sf = (idx == 0)

            if choice == "슬로프통합":
                add_ma_lines_to_chart(fig_dsi_test, df, 'QQQ', hd_df, row=row_i, col=1, secondary_y=False)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)

                detect_levels_test = [
                    ((df['angle_detect_count'] >= sl_r) & (df['angle_detect_count'] < sl_o), 'rgba(213, 0, 0, 1.0)'),
                    ((df['angle_detect_count'] >= sl_o) & (df['angle_detect_count'] < sl_y), 'rgba(239, 108, 0, 1.0)'),
                    ((df['angle_detect_count'] >= sl_y) & (df['angle_detect_count'] < sl_g), 'rgba(251, 192, 45, 1.0)'),
                    ((df['angle_detect_count'] >= sl_g) & (df['angle_detect_count'] < sl_s), 'rgba(76, 175, 80, 1.0)'),
                    ((df['angle_detect_count'] >= sl_s) & (df['angle_detect_count'] < sl_n), 'rgba(129, 212, 250, 1.0)'),
                    ((df['angle_detect_count'] >= sl_n) & (df['angle_detect_count'] < sl_p), 'rgba(40, 53, 147, 1.0)'),
                    ((df['angle_detect_count'] >= sl_p), 'rgba(156, 39, 176, 1.0)'),
                ]
                for cond_bar, bar_color in detect_levels_test:
                    fig_dsi_test.add_trace(go.Bar(x=hd_df,
                        y=np.where(cond_bar, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
                        marker_line_width=0.5,
                        marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

            else:
                days = int(choice.replace("일합", ""))
                sc, thresh = chart_info_map_test[days]

                add_ma_lines_to_chart(fig_dsi_test, df, 'QQQ', hd_df, row=row_i, col=1, secondary_y=False)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=df[sc],name=f'테스트슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'테스트슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=[-thresh]*len(hd_df),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=[thresh]*len(hd_df),name='하한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='lower',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                # 초과 비율(%)에 따른 막대 그래프 렌더링 (0% 초과부터 표시)
                diff_pct = (thresh - df[sc]) / abs(thresh)
                bottom_cond_vals_test = [
                    ((diff_pct >= 0.0) & (diff_pct <= 0.15) & bottom_ma_valid, 'rgba(76, 175, 80, 1.0)'),   # 0~15%: 초록
                    ((diff_pct > 0.15) & (diff_pct <= 0.30) & bottom_ma_valid, 'rgba(251, 192, 45, 1.0)'),    # 15~30%: 노랑
                    ((diff_pct > 0.30) & (diff_pct <= 0.45) & bottom_ma_valid, 'rgba(213, 0, 0, 1.0)'),    # 30~45%: 빨강
                    ((diff_pct > 0.45) & bottom_ma_valid, 'rgba(0, 0, 0, 0.5)'),                             # 45% 초과: 검정
                ]
                for tc, tfc in bottom_cond_vals_test:
                    fig_dsi_test.add_trace(go.Bar(x=hd_df, y=np.where(tc, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

        if active_period_days:
            target_date_dsi = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_indices_dsi = [i for i, d in enumerate(df.index) if d >= pd.to_datetime(target_date_dsi)]
            initial_x_range_dsi_test = [detected_indices_dsi[0], len(hd_df) - 1] if detected_indices_dsi else None
            if detected_indices_dsi:
                qqq_1y_dsi = df['QQQ'].iloc[detected_indices_dsi[0]:]
                qmin_dsi, qmax_dsi = float(qqq_1y_dsi.min()), float(qqq_1y_dsi.max())
            else:
                qmin_dsi, qmax_dsi = float(df['QQQ'].min()), float(df['QQQ'].max())
        else:
            initial_x_range_dsi_test = None
            qmin_dsi, qmax_dsi = float(df['QQQ'].min()), float(df['QQQ'].max())

        chart_height_test = max(480, num_charts_test * 480)
        layout_params_test = COMMON_LAYOUT.copy()
        layout_params_test.pop('shapes', None)

        shapes_test = []
        for idx in range(num_charts_test):
            y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
        # rect shape removed

        fig_dsi_test.update_layout(**layout_params_test, height=chart_height_test, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes_test)

        for idx, choice in enumerate(selected_bottom_slopes_test):
            row_i = idx + 1
            fig_dsi_test.update_yaxes(range=[qmin_dsi*0.95,qmax_dsi*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
            if choice == "슬로프통합":
                fig_dsi_test.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
            else:
                fig_dsi_test.update_yaxes(range=[-120,180],tick0=-120,dtick=20,**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)

        if initial_x_range_dsi_test:
            fig_dsi_test.update_xaxes(range=initial_x_range_dsi_test, type='category', **crosshair_xaxis())
        else:
            fig_dsi_test.update_xaxes(type='category', **crosshair_xaxis())
        fig_dsi_test.update_annotations(font_size=10, yshift=8, yanchor='bottom')

        fig_dsi_test.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi_test.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi_test.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_dsi_test, use_container_width=True, config=COMMON_CONFIG, key="tab2_us_slope_test_chart_v400")

    # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (QQQ 테스트 슬로프합 기준)
    slope_rainbow_conditions_test = {
        f"**[보라] 7단계 ({sl_p}개 이상)**": (df['angle_detect_count'] >= sl_p, f"동시 감지 {sl_p}개 이상"),
        f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df['angle_detect_count'] >= sl_n) & (df['angle_detect_count'] < sl_p), f"동시 감지 {sl_n}~{sl_p-1}개"),
        f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df['angle_detect_count'] >= sl_s) & (df['angle_detect_count'] < sl_n), f"동시 감지 {sl_s}~{sl_n-1}개"),
        f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df['angle_detect_count'] >= sl_g) & (df['angle_detect_count'] < sl_s), f"동시 감지 {sl_g}~{sl_s-1}개"),
        f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df['angle_detect_count'] >= sl_y) & (df['angle_detect_count'] < sl_g), f"동시 감지 {sl_y}~{sl_g-1}개"),
        f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df['angle_detect_count'] >= sl_o) & (df['angle_detect_count'] < sl_y), f"동시 감지 {sl_o}~{sl_y-1}개"),
        f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df['angle_detect_count'] >= sl_r) & (df['angle_detect_count'] < sl_o), f"동시 감지 {sl_r}~{sl_o-1}개"),
        "**종합감지(1단계이상)**": (df['angle_detect_count'] >= sl_r, f"동시 감지 {sl_r}개 이상"),
        f"**강력돌파(5단계이상)**": (df['angle_detect_count'] >= sl_s, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
    stats_slope_rainbow_test = calculate_indicator_stats(df, target_asset, slope_rainbow_conditions_test)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_slope_rainbow_test, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")
    slope_conditions_test = {
        f"**{days}일합 하한이탈**": ((df[sfc] <= thresh) & bottom_ma_valid, f"{sfc} <= {thresh}") for days, sfc, thresh in [(10, '테스트_슬로프10일합', -15.0), (20, '테스트_슬로프20일합', -17.6), (30, '테스트_슬로프30일합', -17.7), (40, '테스트_슬로프40일합', -21.2), (50, '테스트_슬로프50일합', -38.5), (60, '테스트_슬로프60일합', -38.7), (70, '테스트_슬로프70일합', -39.0)]
    }
    slope_conditions_test["**기울기합 종합 감지**"] = (
        (((df['테스트_슬로프10일합'] <= -15.0) | (df['테스트_슬로프20일합'] <= -17.6) | (df['테스트_슬로프30일합'] <= -17.7) | (df['테스트_슬로프40일합'] <= -21.2) | (df['테스트_슬로프50일합'] <= -38.5) | (df['테스트_슬로프60일합'] <= -38.7) | (df['테스트_슬로프70일합'] <= -39.0)) & bottom_ma_valid), "1개 이상 하한선 이탈"
        )
    stats_slope_test = calculate_indicator_stats(df, target_asset, slope_conditions_test)
    render_stats_table(stats_slope_test, f"기울기합 저점 검증결과 통계 ({target_asset} 저점 대비 실시간 자동 업데이트)")



# [KR_DISABLED] def render_bottom_angle_kr():
# [KR_DISABLED]     SLOPE_BOTTOM_CHARTS_TEST_KR = [
# [KR_DISABLED]         (2, 10, '테스트_슬로프10일합', -15),
# [KR_DISABLED]         (3, 20, '테스트_슬로프20일합', -20),
# [KR_DISABLED]         (4, 30, '테스트_슬로프30일합', -25),
# [KR_DISABLED]         (5, 40, '테스트_슬로프40일합', -30),
# [KR_DISABLED]         (6, 50, '테스트_슬로프50일합', -35),
# [KR_DISABLED]         (7, 60, '테스트_슬로프60일합', -40),
# [KR_DISABLED]         (8, 70, '테스트_슬로프70일합', -45),
# [KR_DISABLED]     ]
# [KR_DISABLED] 
# [KR_DISABLED]     # 동시 감지 갯수 계산 및 저장
# [KR_DISABLED]     slope_detect_count_test_kr = sum(((df_kr[sfc] <= thresh)).astype(int) for _, _, sfc, thresh in SLOPE_BOTTOM_CHARTS_TEST_KR)
# [KR_DISABLED]     df_kr['slope_detect_count_test_kr'] = slope_detect_count_test_kr
# [KR_DISABLED] 
# [KR_DISABLED]     # 상한 돌파 신호 감지표 (하한 돌파 저점 신호 수집)
# [KR_DISABLED]     all_top_sl_test_kr = []
# [KR_DISABLED]     for _, days_t, sfc, thresh in SLOPE_BOTTOM_CHARTS_TEST_KR:
# [KR_DISABLED]         _cond_sl = (df_kr[sfc] <= thresh)
# [KR_DISABLED]         all_top_sl_test_kr.extend(df_kr[_cond_sl].index.tolist())
# [KR_DISABLED]     dc_top_sl_test_kr = Counter(all_top_sl_test_kr)
# [KR_DISABLED]     parent_dates_sl_test_kr = sorted(list(set(all_top_sl_test_kr)), reverse=True)
# [KR_DISABLED] 
# [KR_DISABLED]     if parent_dates_sl_test_kr:
# [KR_DISABLED]         r100_sl_test_kr = parent_dates_sl_test_kr[:100]
# [KR_DISABLED]         dates_row_sl_test_kr = []
# [KR_DISABLED]         counts_row_sl_test_kr = []
# [KR_DISABLED]         for dt in r100_sl_test_kr:
# [KR_DISABLED]             cnt = dc_top_sl_test_kr.get(dt, 1)
# [KR_DISABLED]             bg = "#D50000" if cnt==1 else "#EF6C00" if cnt==2 else '#FBC02D' if cnt==3 else "#4CAF50" if cnt==4 else "#81D4FA" if cnt==5 else "#283593" if cnt==6 else "#9C27B0"
# [KR_DISABLED]             fg = "#FFF"
# [KR_DISABLED]             dates_row_sl_test_kr.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")
# [KR_DISABLED] 
# [KR_DISABLED]             detected_items = []
# [KR_DISABLED]             for _, days, sc_col, th in SLOPE_BOTTOM_CHARTS_TEST_KR:
# [KR_DISABLED]                 if dt in df_kr.index and df_kr.loc[dt, sc_col] <= th:
# [KR_DISABLED]                     val_diff_pct = (th - df_kr.loc[dt, sc_col]) / abs(th)
# [KR_DISABLED]                     if 0.0 <= val_diff_pct <= 0.40:
# [KR_DISABLED]                         color = '#4CAF50'
# [KR_DISABLED]                     elif 0.40 < val_diff_pct <= 0.60:
# [KR_DISABLED]                         color = '#FBC02D'
# [KR_DISABLED]                     elif 0.60 < val_diff_pct <= 0.80:
# [KR_DISABLED]                         color = '#D50000'
# [KR_DISABLED]                     else:
# [KR_DISABLED]                         color = '#595959'
# [KR_DISABLED]                     detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
# [KR_DISABLED]                 else:
# [KR_DISABLED]                     detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")
# [KR_DISABLED] 
# [KR_DISABLED]             val_str = "<br>".join(detected_items)
# [KR_DISABLED]             counts_row_sl_test_kr.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")
# [KR_DISABLED] 
# [KR_DISABLED]         _angle_html_kr = f"""
# [KR_DISABLED]         <div style='margin-bottom:0.3rem;overflow-x:auto;'>
# [KR_DISABLED]         <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 저점 지표 감지 날짜 (기울기합 최근 100개, 신호 발생일)</span>
# [KR_DISABLED]         <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
# [KR_DISABLED]             <tr>
# [KR_DISABLED]                 <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>
# [KR_DISABLED]                 {"".join(dates_row_sl_test_kr)}
# [KR_DISABLED]             </tr>
# [KR_DISABLED]             <tr>
# [KR_DISABLED]                 <th style='border:1px solid #555;border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>감지</th>
# [KR_DISABLED]                 {"".join(counts_row_sl_test_kr)}
# [KR_DISABLED]             </tr>
# [KR_DISABLED]         </table>
# [KR_DISABLED]         </div>
# [KR_DISABLED]         """
# [KR_DISABLED]         st.session_state['summary_kr_low_3_slope_angle'] = _angle_html_kr
# [KR_DISABLED]         st.markdown(_angle_html_kr, unsafe_allow_html=True)
# [KR_DISABLED] 
# [KR_DISABLED]     hd_df_kr_test = [fmt_date_kor(d) for d in df_kr.index]
# [KR_DISABLED] 
# [KR_DISABLED]     bottom_slope_options_test_kr = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
# [KR_DISABLED]     selected_bottom_slopes_test_kr = ["슬로프통합"]
# [KR_DISABLED] 
# [KR_DISABLED]     if not selected_bottom_slopes_test_kr:
# [KR_DISABLED]         st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
# [KR_DISABLED]     else:
# [KR_DISABLED]         num_charts_test_kr = len(selected_bottom_slopes_test_kr)
# [KR_DISABLED]         fig_dsi_test_kr = make_subplots(rows=num_charts_test_kr, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(400, num_charts_test_kr * 400), 4) if num_charts_test_kr > 1 else 0.0),
# [KR_DISABLED]             subplot_titles=tuple(selected_bottom_slopes_test_kr),
# [KR_DISABLED]             specs=[[{"secondary_y": True}]]*num_charts_test_kr)
# [KR_DISABLED] 
# [KR_DISABLED]         chart_info_map_test_kr = {
# [KR_DISABLED]             10: ('테스트_슬로프10일합', -15),
# [KR_DISABLED]             20: ('테스트_슬로프20일합', -20),
# [KR_DISABLED]             30: ('테스트_슬로프30일합', -25),
# [KR_DISABLED]             40: ('테스트_슬로프40일합', -30),
# [KR_DISABLED]             50: ('테스트_슬로프50일합', -35),
# [KR_DISABLED]             60: ('테스트_슬로프60일합', -40),
# [KR_DISABLED]             70: ('테스트_슬로프70일합', -45),
# [KR_DISABLED]     }
# [KR_DISABLED] 
# [KR_DISABLED]         for idx, choice in enumerate(selected_bottom_slopes_test_kr):
# [KR_DISABLED]             row_i = idx + 1
# [KR_DISABLED]             sf = (idx == 0)
# [KR_DISABLED] 
# [KR_DISABLED]             if choice == "슬로프통합":
# [KR_DISABLED]                 fig_dsi_test_kr.add_trace(go.Scatter(x=hd_df_kr_test,y=df_kr['KOSPI'],name='KOSPI 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='kospi',hovertemplate='KOSPI: %{y:.2f}<extra></extra>'),row=row_i,col=1,secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]                 detect_colors = {
# [KR_DISABLED]                     1: 'rgba(213, 0, 0, 1.0)',
# [KR_DISABLED]                     2: 'rgba(239, 108, 0, 1.0)',
# [KR_DISABLED]                     3: 'rgba(251, 192, 45, 1.0)',
# [KR_DISABLED]                     4: 'rgba(76, 175, 80, 1.0)',
# [KR_DISABLED]                     5: 'rgba(129, 212, 250, 1.0)',
# [KR_DISABLED]                     6: 'rgba(40, 53, 147, 1.0)',
# [KR_DISABLED]                     7: 'rgba(156, 39, 176, 1.0)'
# [KR_DISABLED]         }
# [KR_DISABLED]                 for cnt_val, bar_color in detect_colors.items():
# [KR_DISABLED]                     cond_bar = (df_kr['slope_detect_count_test_kr'] == cnt_val)
# [KR_DISABLED]                     fig_dsi_test_kr.add_trace(go.Bar(x=hd_df_kr_test,
# [KR_DISABLED]                         y=np.where(cond_bar, float(df_kr['KOSPI'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
# [KR_DISABLED]                         marker_line_width=0.5,
# [KR_DISABLED]                         marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]             else:
# [KR_DISABLED]                 days = int(choice.replace("일합", ""))
# [KR_DISABLED]                 sc, thresh = chart_info_map_test_kr[days]
# [KR_DISABLED] 
# [KR_DISABLED]                 fig_dsi_test_kr.add_trace(go.Scatter(x=hd_df_kr_test,y=df_kr['KOSPI'],name='KOSPI 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='kospi',hovertemplate='KOSPI: %{y:.2f}<extra></extra>'),row=row_i,col=1,secondary_y=False)
# [KR_DISABLED]                 fig_dsi_test_kr.add_trace(go.Scatter(x=hd_df_kr_test,y=df_kr[sc],name=f'테스트 슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'테스트슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
# [KR_DISABLED]                 fig_dsi_test_kr.add_trace(go.Scatter(x=hd_df_kr_test, y=[thresh]*len(hd_df_kr_test), name='하한선', line=dict(color='gray', width=0.7, dash='dash'), showlegend=sf, legendgroup='lower', hoverinfo='skip'), row=row_i, col=1, secondary_y=True)
# [KR_DISABLED] 
# [KR_DISABLED]                 diff_pct = (thresh - df_kr[sc]) / abs(thresh)
# [KR_DISABLED]                 bottom_cond_vals = [
# [KR_DISABLED]                     (((diff_pct >= 0.0) & (diff_pct <= 0.40)), 'rgba(76, 175, 80, 1.0)'),
# [KR_DISABLED]                     (((diff_pct > 0.40) & (diff_pct <= 0.60)), 'rgba(251, 192, 45, 1.0)'),
# [KR_DISABLED]                     (((diff_pct > 0.60) & (diff_pct <= 0.80)), 'rgba(213, 0, 0, 1.0)'),
# [KR_DISABLED]                     ((diff_pct > 0.80), 'rgba(0, 0, 0, 0.5)'),
# [KR_DISABLED]                 ]
# [KR_DISABLED]                 for tc, tfc in bottom_cond_vals:
# [KR_DISABLED]                     fig_dsi_test_kr.add_trace(go.Bar(x=hd_df_kr_test, y=np.where(tc, float(df_kr['KOSPI'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)
# [KR_DISABLED] 
# [KR_DISABLED]         if active_period_days:
# [KR_DISABLED]             target_date_dsi_test_kr = datetime.date.today() - datetime.timedelta(days=active_period_days)
# [KR_DISABLED]             detected_indices_dsi_test_kr = [i for i, d in enumerate(df_kr.index) if d >= pd.to_datetime(target_date_dsi_test_kr)]
# [KR_DISABLED]             initial_x_range_dsi_test_kr = [detected_indices_dsi_test_kr[0], len(hd_df_kr_test) - 1] if detected_indices_dsi_test_kr else None
# [KR_DISABLED]             if detected_indices_dsi_test_kr:
# [KR_DISABLED]                 kospi_1y_dsi_test = df_kr['KOSPI'].iloc[detected_indices_dsi_test_kr[0]:]
# [KR_DISABLED]                 kmin_dsi_test, kmax_dsi_test = float(kospi_1y_dsi_test.min()), float(kospi_1y_dsi_test.max())
# [KR_DISABLED]             else:
# [KR_DISABLED]                 kmin_dsi_test, kmax_dsi_test = float(df_kr['KOSPI'].min()), float(df_kr['KOSPI'].max())
# [KR_DISABLED]         else:
# [KR_DISABLED]             initial_x_range_dsi_test_kr = None
# [KR_DISABLED]             kmin_dsi_test, kmax_dsi_test = float(df_kr['KOSPI'].min()), float(df_kr['KOSPI'].max())
# [KR_DISABLED] 
# [KR_DISABLED]         chart_height_test_kr = max(400, num_charts_test_kr * 400)
# [KR_DISABLED]         layout_params_test_kr = COMMON_LAYOUT.copy()
# [KR_DISABLED]         layout_params_test_kr.pop('shapes', None)
# [KR_DISABLED] 
# [KR_DISABLED]         shapes_test_kr = []
# [KR_DISABLED]         for idx in range(num_charts_test_kr):
# [KR_DISABLED]             y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
# [KR_DISABLED]         # rect shape removed
# [KR_DISABLED] 
# [KR_DISABLED]         fig_dsi_test_kr.update_layout(**layout_params_test_kr, height=chart_height_test_kr, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes_test_kr)
# [KR_DISABLED] 
# [KR_DISABLED]         for idx, choice in enumerate(selected_bottom_slopes_test_kr):
# [KR_DISABLED]             row_i = idx + 1
# [KR_DISABLED]             fig_dsi_test_kr.update_yaxes(range=[kmin_dsi_test*0.95,kmax_dsi_test*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
# [KR_DISABLED]             if choice == "슬로프통합":
# [KR_DISABLED]                 fig_dsi_test_kr.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
# [KR_DISABLED]             else:
# [KR_DISABLED]                 fig_dsi_test_kr.update_yaxes(range=[-120,180],tick0=-120,dtick=20,tickfont=dict(size=9),**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)
# [KR_DISABLED] 
# [KR_DISABLED]         if initial_x_range_dsi_test_kr:
# [KR_DISABLED]             fig_dsi_test_kr.update_xaxes(range=initial_x_range_dsi_test_kr, type='category', **crosshair_xaxis())
# [KR_DISABLED]         else:
# [KR_DISABLED]             fig_dsi_test_kr.update_xaxes(type='category', **crosshair_xaxis())
# [KR_DISABLED]         fig_dsi_test_kr.update_annotations(font_size=10, yshift=8, yanchor='bottom')
# [KR_DISABLED] 
# [KR_DISABLED]         fig_dsi_test_kr.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]         fig_dsi_test_kr.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
# [KR_DISABLED]         fig_dsi_test_kr.update_annotations(font_size=10, yshift=8, yanchor='bottom')
# [KR_DISABLED]         st.plotly_chart(fig_dsi_test_kr, use_container_width=True, config=COMMON_CONFIG, key="tab2_kr_slope_test_chart_v400")
# [KR_DISABLED] 
# [KR_DISABLED]     # 실시간 지표검증결과 자동 계산 (KOSPI 테스트 슬로프합 기준)
# [KR_DISABLED]     slope_conditions_test_kr = {
# [KR_DISABLED]         "**10일합 이탈**": (df_kr['테스트_슬로프10일합'] <= -15, "10일테스트슬로프합 <= -15"),
# [KR_DISABLED]         "**20일합 이탈**": (df_kr['테스트_슬로프20일합'] <= -20, "20일테스트슬로프합 <= -20"),
# [KR_DISABLED]         "**30일합 이탈**": (df_kr['테스트_슬로프30일합'] <= -25, "30일테스트슬로프합 <= -25"),
# [KR_DISABLED]         "**40일합 이탈**": (df_kr['테스트_슬로프40일합'] <= -30, "40일테스트슬로프합 <= -30"),
# [KR_DISABLED]         "**50일합 이탈**": (df_kr['테스트_슬로프50일합'] <= -35, "50일테스트슬로프합 <= -35"),
# [KR_DISABLED]         "**60일합 이탈**": (df_kr['테스트_슬로프60일합'] <= -40, "60일테스트슬로프합 <= -40"),
# [KR_DISABLED]         "**70일합 이탈**": (df_kr['테스트_슬로프70일합'] <= -45, "70일테스트슬로프합 <= -45"),
# [KR_DISABLED]         "**슬로프합 종합 감지**": (
# [KR_DISABLED]             (df_kr['테스트_슬로프10일합'] <= -15) | (df_kr['테스트_슬로프20일합'] <= -20) | (df_kr['테스트_슬로프30일합'] <= -25) | 
# [KR_DISABLED]             (df_kr['테스트_슬로프40일합'] <= -30) | (df_kr['테스트_슬로프50일합'] <= -35) | (df_kr['테스트_슬로프60일합'] <= -40) | (df_kr['테스트_슬로프70일합'] <= -45),
# [KR_DISABLED]             "1개 이상 지표 이탈"
# [KR_DISABLED]         ),
# [KR_DISABLED]         "**강력돌파(5단계이상)**": (
# [KR_DISABLED]             ((df_kr['테스트_슬로프10일합'] <= -15).astype(int) + 
# [KR_DISABLED]              (df_kr['테스트_슬로프20일합'] <= -20).astype(int) + 
# [KR_DISABLED]              (df_kr['테스트_슬로프30일합'] <= -25).astype(int) + 
# [KR_DISABLED]              (df_kr['테스트_슬로프40일합'] <= -30).astype(int) + 
# [KR_DISABLED]              (df_kr['테스트_슬로프50일합'] <= -35).astype(int) + 
# [KR_DISABLED]              (df_kr['테스트_슬로프60일합'] <= -40).astype(int) + 
# [KR_DISABLED]              (df_kr['테스트_슬로프70일합'] <= -45).astype(int)) >= 4,
# [KR_DISABLED]             "4개 이상 지표 동시 이탈"
# [KR_DISABLED]         )
# [KR_DISABLED]     }
# [KR_DISABLED]     stats_slope_test_kr = calculate_indicator_stats(df_kr, 'KOSPI', slope_conditions_test_kr)
# [KR_DISABLED]     st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]     render_stats_table(stats_slope_test_kr, "지표검증결과 (2018.10 ~ 현재 KOSPI 저점 대비 실시간 자동 업데이트)")
# [KR_DISABLED] 
# [KR_DISABLED]     # 빨주노초하남보 다중 감지 검증 결과 추가
# [KR_DISABLED]     v2_slope_rainbow_verify_test_kr = {
# [KR_DISABLED]         "빨간색 (1개 감지)": (df_kr['slope_detect_count_test_kr'] == 1, "동시 감지 1개"),
# [KR_DISABLED]         "주황색 (2개 감지)": (df_kr['slope_detect_count_test_kr'] == 2, "동시 감지 2개"),
# [KR_DISABLED]         "노란색 (3개 감지)": (df_kr['slope_detect_count_test_kr'] == 3, "동시 감지 3개"),
# [KR_DISABLED]         "초록색 (4개 감지)": (df_kr['slope_detect_count_test_kr'] == 4, "동시 감지 4개"),
# [KR_DISABLED]         "하늘색 (5개 감지)": (df_kr['slope_detect_count_test_kr'] == 5, "동시 감지 5개"),
# [KR_DISABLED]         "남색 (6개 감지)": (df_kr['slope_detect_count_test_kr'] == 6, "동시 감지 6개"),
# [KR_DISABLED]         "보라색 (7개 감지)": (df_kr['slope_detect_count_test_kr'] == 7, "동시 감지 7개")
# [KR_DISABLED]     }
# [KR_DISABLED]     stats_slope_rainbow_test_kr = calculate_indicator_stats(df_kr, 'KOSPI', v2_slope_rainbow_verify_test_kr)
# [KR_DISABLED]     st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
# [KR_DISABLED]     render_stats_table(stats_slope_rainbow_test_kr, "슬로프합 최종본 다중 감지 검증 결과")


def render_gamma_us():
    target_asset = "QQQ"
    if not df.empty:
        df_gex = df.copy()
        hd_gex = [fmt_date_kor(d) for d in df_gex.index]

        # Determine X range based on active_period_days or entire range
        if active_period_days:
            target_start = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
            detected_indices = [i for i, d in enumerate(df_gex.index) if d >= target_start]
            initial_x_range_gex = [detected_indices[0], len(hd_gex) - 1] if detected_indices else None
        else:
            initial_x_range_gex = None

        # QQQ Y-range calculation for better scaling
        if active_period_days and detected_indices:
            q_prices = df_gex['QQQ'].iloc[detected_indices[0]:]
            qmin, qmax = float(q_prices.min()), float(q_prices.max())
        else:
            qmin, qmax = float(df_gex['QQQ'].min()), float(df_gex['QQQ'].max())

        # ── 1. 감마풋콜 단독 저점 지표 & 7단계 감지 차트 ──
        # 단독 저점 강도 지표 (PCR이 높고 GEX가 낮을수록 강력한 저점, 10~70MA 하회 필터 적용)
        _gex_bm_valid = df_gex['qqq_bottom_ma_filter'].fillna(False) if 'qqq_bottom_ma_filter' in df_gex.columns else pd.Series(True, index=df_gex.index)
        _gex_tp_valid = df_gex['qqq_top_ma_filter'].fillna(False) if 'qqq_top_ma_filter' in df_gex.columns else pd.Series(True, index=df_gex.index)
        df_gex['Single_Bottom_Val'] = (df_gex['PutCallRatio'] - 1.0) * 8.0 - (df_gex['GEX_Bil'] * 1.5)
        sb_q = df_gex['Single_Bottom_Val'].where(_gex_bm_valid, -999.0)
    # 7단계 임계값 매핑 (보라 5~10, 남 11~30, 하 31~50, 초 51~80, 노 81~110, 주 111~150, 빨 151~200)
        sb_th_red, sb_th_orange, sb_th_yellow, sb_th_green, sb_th_sky, sb_th_navy, sb_th_purple = get_7step_target_cutoffs_float(df_gex.loc[_gex_bm_valid, 'Single_Bottom_Val'].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])

        sb_conds = [
            ((sb_q >= sb_th_red) & (sb_q < sb_th_orange), '#D50000', 'rgba(213, 0, 0, 1.0)', '1단계(빨강)'),
            ((sb_q >= sb_th_orange) & (sb_q < sb_th_yellow), '#EF6C00', 'rgba(239, 108, 0, 1.0)', '2단계(주황)'),
            ((sb_q >= sb_th_yellow) & (sb_q < sb_th_green), '#FBC02D', 'rgba(251, 192, 45, 1.0)', '3단계(노랑)'),
            ((sb_q >= sb_th_green) & (sb_q < sb_th_sky), '#4CAF50', 'rgba(76, 175, 80, 1.0)', '4단계(초록)'),
            ((sb_q >= sb_th_sky) & (sb_q < sb_th_navy), '#81D4FA', 'rgba(129, 212, 250, 1.0)', '5단계(하늘)'),
            ((sb_q >= sb_th_navy) & (sb_q < sb_th_purple), '#283593', 'rgba(40, 53, 147, 1.0)', '6단계(남색)'),
            ((sb_q >= sb_th_purple), '#9C27B0', 'rgba(156, 39, 176, 1.0)', '7단계(보라)'),
        ]

        TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

        # 단독 저점 색깔 감지 날짜 표 (최근 100개)
        sb_sig_dates = df_gex[sb_q >= sb_th_red].index.sort_values(ascending=False)[:100]
        if len(sb_sig_dates) > 0:
            sb_dates_row = []
            sb_levels_row = []
            for dt in sb_sig_dates:
                v = df_gex.loc[dt, 'Single_Bottom_Val']
                bg = '#9C27B0' if v >= sb_th_purple else '#283593' if v >= sb_th_navy else '#81D4FA' if v >= sb_th_sky else '#4CAF50' if v >= sb_th_green else '#FBC02D' if v >= sb_th_yellow else '#EF6C00' if v >= sb_th_orange else '#D50000'
                lvl = "7단계" if v >= sb_th_purple else "6단계" if v >= sb_th_navy else "5단계" if v >= sb_th_sky else "4단계" if v >= sb_th_green else "3단계" if v >= sb_th_yellow else "2단계" if v >= sb_th_orange else "1단계"
                sb_dates_row.append(f"<td style='background:{bg};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
                sb_levels_row.append(f"<td style='color:black;font-weight:bold;{TD_SIG}'>{lvl}</td>")

            sb_table_html = f"""
            <div style='margin-bottom:0.3rem;overflow-x:auto;'>
            <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 감마풋콜 단독 저점 신호 감지 날짜 (최근 100개)</span>
            <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
                <tr>
                    <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>날짜</th>
                    {"".join(sb_dates_row)}
                </tr>
                <tr>
                    <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>단계</th>
                    {"".join(sb_levels_row)}
                </tr>
            </table>
            </div>
            """
            st.session_state['summary_us_low_6_gamma_single'] = sb_table_html
            st.markdown(sb_table_html, unsafe_allow_html=True)

        # ── 단독 저점 차트 (fig_single_bottom) ──
        fig_single_bottom = make_subplots(specs=[[{"secondary_y": True}]])
        for cond_b, _c_hex, c_rgba, lbl_b in sb_conds:
            fig_single_bottom.add_trace(
                go.Bar(x=hd_gex, y=np.where(cond_b, qmax * 1.5, np.nan),
                    name=lbl_b, marker_color=c_rgba,
                    marker_line_width=0.5, marker_line_color='white',
                    showlegend=False, hovertemplate=get_color_hover(c_rgba, cond_b)),
                secondary_y=False
            )
        add_ma_lines_to_chart(fig_single_bottom, df_gex, 'QQQ', hd_gex, secondary_y=False)
        fig_single_bottom.add_trace(
            go.Scatter(x=hd_gex, y=df_gex['QQQ'], name=f'{target_asset} 가격', mode="lines+markers",
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                hovertemplate="QQQ: %{y:,.2f}<extra></extra>", showlegend=False),
            secondary_y=False
        )
        fig_single_bottom.add_trace(
            go.Scatter(x=hd_gex, y=df_gex['GEX_Bil'] / 10.0, name="감마익스포저 (십억)",
                line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
                hovertemplate="GEX: %{y:.2f}B<extra></extra>", showlegend=False),
            secondary_y=True
        )
        fig_single_bottom.add_trace(
            go.Scatter(x=hd_gex, y=df_gex['PutCallRatio'], name="풋콜레이쇼",
                line=dict(color='rgba(0, 0, 255, 0.7)', width=0.7),
                hovertemplate="PCR: %{y:.2f}<extra></extra>", showlegend=False),
            secondary_y=True
        )
        fig_single_bottom.update_layout(**COMMON_LAYOUT, height=480, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay')
        fig_single_bottom.update_yaxes(range=[qmin*0.95, qmax*1.05], **crosshair_yaxis(), secondary_y=False)
        fig_single_bottom.update_yaxes(range=[-0.75, 2.25], **crosshair_yaxis(), secondary_y=True)
        fig_single_bottom.update_xaxes(type="category", **crosshair_xaxis())
        if initial_x_range_gex:
            fig_single_bottom.update_xaxes(range=initial_x_range_gex)
        fig_single_bottom.add_hline(y=1.0, line_dash="dash", line_color="gray", line_width=0.7, secondary_y=True)
        fig_single_bottom.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_single_bottom.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_single_bottom.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_single_bottom, use_container_width=True, config=COMMON_CONFIG, key="single_bottom_subplots_v400")
    single_bottom_conditions = {
        f"**[빨강] 1단계 ({sb_th_red:.2f}~{sb_th_orange:.2f})**": ((sb_q >= sb_th_red) & (sb_q < sb_th_orange), f"단독저점지수 {sb_th_red:.2f} ~ {sb_th_orange:.2f}"),
        f"**[주황] 2단계 ({sb_th_orange:.2f}~{sb_th_yellow:.2f})**": ((sb_q >= sb_th_orange) & (sb_q < sb_th_yellow), f"단독저점지수 {sb_th_orange:.2f} ~ {sb_th_yellow:.2f}"),
        f"**[노랑] 3단계 ({sb_th_yellow:.2f}~{sb_th_green:.2f})**": ((sb_q >= sb_th_yellow) & (sb_q < sb_th_green), f"단독저점지수 {sb_th_yellow:.2f} ~ {sb_th_green:.2f}"),
        f"**[초록] 4단계 ({sb_th_green:.2f}~{sb_th_sky:.2f})**": ((sb_q >= sb_th_green) & (sb_q < sb_th_sky), f"단독저점지수 {sb_th_green:.2f} ~ {sb_th_sky:.2f}"),
        f"**[하늘] 5단계 ({sb_th_sky:.2f}~{sb_th_navy:.2f})**": ((sb_q >= sb_th_sky) & (sb_q < sb_th_navy), f"단독저점지수 {sb_th_sky:.2f} ~ {sb_th_navy:.2f}"),
        f"**[남색] 6단계 ({sb_th_navy:.2f}~{sb_th_purple:.2f})**": ((sb_q >= sb_th_navy) & (sb_q < sb_th_purple), f"단독저점지수 {sb_th_navy:.2f} ~ {sb_th_purple:.2f}"),
        f"**[보라] 7단계 ({sb_th_purple:.2f} 이상)**": ((sb_q >= sb_th_purple), f"단독저점지수 >= {sb_th_purple:.2f}"),
        f"**종합감지(1단계이상)**": ((sb_q >= sb_th_red), f"단독저점지수 >= {sb_th_red:.2f} (1단계 이상)"),
        f"**강력돌파(5단계이상)**": ((sb_q >= sb_th_sky), f"단독저점지수 >= {sb_th_sky:.2f} (5~7단계)"),
    }
    single_stats_bottom_raw = calculate_indicator_stats(df_gex, 'QQQ', single_bottom_conditions, window=41, dd_threshold=0.05)
    single_bottom_rows = []
    for item in single_stats_bottom_raw:
        single_bottom_rows.append({"감지 조건": item['name'], "조건 세부 내용": item['desc'], "발생 횟수": item['triggered'], "적중률 (Hit Rate)": item['hit_rate'], "포착률 (Recall)": item['recall'], "종합 점수": item['score']})
    single_bottom_stats = pd.DataFrame(single_bottom_rows)
    render_gamma_stats_table(single_bottom_stats, '감마풋콜 단독 저점 지표 성능 검증')

    # ── 2. 감마풋콜 단독 고점 지표 & 7단계 감지 차트 ──
    # 단독 고점 강도 지표 (PCR이 낮고 GEX가 높을수록 강력한 고점, 10~70MA 상회 필터 적용)
    df_gex['Single_Top_Val'] = (1.0 - df_gex['PutCallRatio']) * 8.0 + (df_gex['GEX_Bil'] * 1.5)
    _st_valid_mask = _gex_tp_valid & (~(sb_q >= sb_th_red))
    st_q = df_gex['Single_Top_Val'].where(_st_valid_mask, -999.0)
    # 7단계 임계값 매핑 (유효 고점 후보 구간 기준 정밀 산출)
    st_th_red, st_th_orange, st_th_yellow, st_th_green, st_th_sky, st_th_navy, st_th_purple = get_7step_target_cutoffs_float(df_gex.loc[_st_valid_mask, 'Single_Top_Val'].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])

    st_conds = [
        ((st_q >= st_th_red) & (st_q < st_th_orange), '#D50000', 'rgba(213, 0, 0, 1.0)', '1단계(빨강)'),
        ((st_q >= st_th_orange) & (st_q < st_th_yellow), '#EF6C00', 'rgba(239, 108, 0, 1.0)', '2단계(주황)'),
        ((st_q >= st_th_yellow) & (st_q < st_th_green), '#FBC02D', 'rgba(251, 192, 45, 1.0)', '3단계(노랑)'),
        ((st_q >= st_th_green) & (st_q < st_th_sky), '#4CAF50', 'rgba(76, 175, 80, 1.0)', '4단계(초록)'),
        ((st_q >= st_th_sky) & (st_q < st_th_navy), '#81D4FA', 'rgba(129, 212, 250, 1.0)', '5단계(하늘)'),
        ((st_q >= st_th_navy) & (st_q < st_th_purple), '#283593', 'rgba(40, 53, 147, 1.0)', '6단계(남색)'),
        ((st_q >= st_th_purple), '#9C27B0', 'rgba(156, 39, 176, 1.0)', '7단계(보라)'),
    ]

    # 단독 고점 색깔 감지 날짜 표 (최근 100개)
    st_sig_dates = df_gex[st_q >= st_th_red].index.sort_values(ascending=False)[:100]
    if len(st_sig_dates) > 0:
        st_dates_row = []
        st_levels_row = []
        for dt in st_sig_dates:
            v = df_gex.loc[dt, 'Single_Top_Val']
            bg = '#9C27B0' if v >= st_th_purple else '#283593' if v >= st_th_navy else '#81D4FA' if v >= st_th_sky else '#4CAF50' if v >= st_th_green else '#FBC02D' if v >= st_th_yellow else '#EF6C00' if v >= st_th_orange else '#D50000'
            lvl = "7단계" if v >= st_th_purple else "6단계" if v >= st_th_navy else "5단계" if v >= st_th_sky else "4단계" if v >= st_th_green else "3단계" if v >= st_th_yellow else "2단계" if v >= st_th_orange else "1단계"
            st_dates_row.append(f"<td style='background:{bg};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
            st_levels_row.append(f"<td style='color:black;font-weight:bold;{TD_SIG}'>{lvl}</td>")
    
        st_table_html = f"""
        <div style='margin-bottom:0.3rem;overflow-x:auto;'>
        <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 감마풋콜 단독 고점 신호 감지 날짜 (최근 100개)</span>
        <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
                <tr>
                <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>날짜</th>
                {"".join(st_dates_row)}
            </tr>
            <tr>
                <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>단계</th>
                {"".join(st_levels_row)}
            </tr>
        </table>
        </div>
        """
        st.session_state['summary_us_high_6_gamma_single'] = st_table_html
        st.markdown(st_table_html, unsafe_allow_html=True)

    # ── 단독 고점 차트 (fig_single_top) ──
    fig_single_top = make_subplots(specs=[[{"secondary_y": True}]])
    for cond_t, _c_hex, c_rgba, lbl_t in st_conds:
        fig_single_top.add_trace(
            go.Bar(x=hd_gex, y=np.where(cond_t, qmax * 1.5, np.nan),
                name=lbl_t, marker_color=c_rgba,
                marker_line_width=0.5, marker_line_color='white',
                showlegend=False, hovertemplate=get_color_hover(c_rgba, cond_t)),
            secondary_y=False
        )
    add_ma_lines_to_chart(fig_single_top, df_gex, 'QQQ', hd_gex, secondary_y=False)
    fig_single_top.add_trace(
        go.Scatter(x=hd_gex, y=df_gex['QQQ'], name=f'{target_asset} 가격', mode="lines+markers",
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate="QQQ: %{y:,.2f}<extra></extra>", showlegend=False),
        secondary_y=False
    )
    fig_single_top.add_trace(
        go.Scatter(x=hd_gex, y=df_gex['GEX_Bil'] / 10.0, name="감마익스포저 (십억)",
            line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),
            hovertemplate="GEX: %{y:.2f}B<extra></extra>", showlegend=False),
        secondary_y=True
    )
    fig_single_top.add_trace(
        go.Scatter(x=hd_gex, y=df_gex['PutCallRatio'], name="풋콜레이쇼",
            line=dict(color='rgba(0, 0, 255, 0.7)', width=0.7),
            hovertemplate="PCR: %{y:.2f}<extra></extra>", showlegend=False),
        secondary_y=True
    )
    fig_single_top.update_layout(**COMMON_LAYOUT, height=480, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay')
    fig_single_top.update_yaxes(range=[qmin*0.95, qmax*1.05], **crosshair_yaxis(), secondary_y=False)
    fig_single_top.update_yaxes(range=[-0.75, 2.25], **crosshair_yaxis(), secondary_y=True)
    fig_single_top.update_xaxes(type="category", **crosshair_xaxis())
    if initial_x_range_gex:
        fig_single_top.update_xaxes(range=initial_x_range_gex)
    fig_single_top.add_hline(y=1.0, line_dash="dash", line_color="gray", line_width=0.7, secondary_y=True)
    fig_single_top.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_single_top.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_single_top.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_single_top, use_container_width=True, config=COMMON_CONFIG, key="single_top_subplots_v400")
    single_top_conditions = {
        f"**[빨강] 1단계 ({st_th_red:.2f}~{st_th_orange:.2f})**": ((st_q >= st_th_red) & (st_q < st_th_orange), f"단독고점지수 {st_th_red:.2f} ~ {st_th_orange:.2f}"),
        f"**[주황] 2단계 ({st_th_orange:.2f}~{st_th_yellow:.2f})**": ((st_q >= st_th_orange) & (st_q < st_th_yellow), f"단독고점지수 {st_th_orange:.2f} ~ {st_th_yellow:.2f}"),
        f"**[노랑] 3단계 ({st_th_yellow:.2f}~{st_th_green:.2f})**": ((st_q >= st_th_yellow) & (st_q < st_th_green), f"단독고점지수 {st_th_yellow:.2f} ~ {st_th_green:.2f}"),
        f"**[초록] 4단계 ({st_th_green:.2f}~{st_th_sky:.2f})**": ((st_q >= st_th_green) & (st_q < st_th_sky), f"단독고점지수 {st_th_green:.2f} ~ {st_th_sky:.2f}"),
        f"**[하늘] 5단계 ({st_th_sky:.2f}~{st_th_navy:.2f})**": ((st_q >= st_th_sky) & (st_q < st_th_navy), f"단독고점지수 {st_th_sky:.2f} ~ {st_th_navy:.2f}"),
        f"**[남색] 6단계 ({st_th_navy:.2f}~{st_th_purple:.2f})**": ((st_q >= st_th_navy) & (st_q < st_th_purple), f"단독고점지수 {st_th_navy:.2f} ~ {st_th_purple:.2f}"),
        f"**[보라] 7단계 ({st_th_purple:.2f} 이상)**": ((st_q >= st_th_purple), f"단독고점지수 >= {st_th_purple:.2f}"),
        f"**종합감지(1단계이상)**": ((st_q >= st_th_red), f"단독고점지수 >= {st_th_red:.2f} (1단계 이상)"),
        f"**강력돌파(5단계이상)**": ((st_q >= st_th_sky), f"단독고점지수 >= {st_th_sky:.2f} (5~7단계)"),
    }
    single_stats_top_raw = calculate_top_stats(df_gex, 'QQQ', single_top_conditions, window=41, ru_threshold=0.10)
    single_top_rows = []
    for item in single_stats_top_raw:
        single_top_rows.append({"감지 조건": item['name'], "조건 세부 내용": item['desc'], "발생 횟수": item['triggered'], "적중률 (Hit Rate)": item['hit_rate'], "포착률 (Recall)": item['recall'], "종합 점수": item['score']})
    single_top_stats = pd.DataFrame(single_top_rows)
    render_gamma_stats_table(single_top_stats, '감마풋콜 단독 고점 지표 성능 검증')

    # 접기(expander) 형태로 GEX 설명 노출 (기본값: False 닫힘)
    with st.expander("💡 감마 익스포저(GEX) 및 풋콜레이쇼(PCR) 지표 설명 및 활용 가이드", expanded=False):
        st.markdown("""
        - **감마 익스포저 (Gamma Exposure, GEX)**: 옵션 마켓메이커(딜러)들의 포지션 변동으로 인한 헤지 압력을 수치화한 지표입니다.
          - **양의 감마 (Positive Gamma, GEX > 0)**: 시장 변동성을 낮춥니다. 주가 변동 시 마켓메이커들이 반대 매매로 대처하여 주가가 박스권에 머무는 성향이 있습니다.
          - **음의 감마 (Negative Gamma, GEX < 0)**: 시장 변동성을 폭발적으로 확장시킵니다. 하락장에서 마켓메이커들의 헤지용 매도가 쏟아지기 때문에 폭락 속도를 더 빠르게 만드는 경향이 있습니다. 역사적 통계에 따라 GEX가 **-8.0B(하위 10% 수준) 이하**로 하락할 때 극심한 변동성/저점 국면이 나타날 수 있습니다.
        - **풋콜레이쇼 (Put/Call Ratio, PCR)**: 시장 심리를 대변하며, 높은 수치는 시장의 과도한 공포를 나타냅니다.
        """)

    # ── 감마풋콜 혼합 저점/고점 차트 및 검증표 ──
    ht_dates_row = []
    ht_levels_row = []
    # 혼합 저점 감지 날짜 표
    if 'df_gex' in dir():
        # 혼합 저점 7단계 분위수 임계값 (유효 저점 후보 구간 기준 정밀 산출)
        hb_s = df_gex['Score_Bottom'].where(_gex_bm_valid, -999.0)
        hb_th_red, hb_th_orange, hb_th_yellow, hb_th_green, hb_th_sky, hb_th_navy, hb_th_purple = get_7step_target_cutoffs_float(df_gex.loc[_gex_bm_valid, 'Score_Bottom'].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])

        # 혼합 고점 7단계 분위수 임계값 (유효 고점 후보 구간 기준 정밀 산출)
        _ht_valid_mask = _gex_tp_valid & (~(hb_s >= hb_th_red))
        ht_s = df_gex['Score_Top'].where(_ht_valid_mask, -999.0)
        ht_th_red, ht_th_orange, ht_th_yellow, ht_th_green, ht_th_sky, ht_th_navy, ht_th_purple = get_7step_target_cutoffs_float(df_gex.loc[_ht_valid_mask, 'Score_Top'].dropna(), ascending=False, cums_override=[7, 22, 47, 72, 112, 152, 192])

        # 혼합 저점 감지 날짜 표 (최근 100개)
        hb_sig_dates = df_gex[hb_s >= hb_th_red].index.sort_values(ascending=False)[:100]
        hb_dates_row = []
        hb_levels_row = []
        for dt in hb_sig_dates:
            cnt = df_gex.loc[dt, 'Score_Bottom']
            bg = '#9C27B0' if cnt >= hb_th_purple else '#283593' if cnt >= hb_th_navy else '#81D4FA' if cnt >= hb_th_sky else '#4CAF50' if cnt >= hb_th_green else '#FBC02D' if cnt >= hb_th_yellow else '#EF6C00' if cnt >= hb_th_orange else '#D50000'
            lvl = "7단계" if cnt >= hb_th_purple else "6단계" if cnt >= hb_th_navy else "5단계" if cnt >= hb_th_sky else "4단계" if cnt >= hb_th_green else "3단계" if cnt >= hb_th_yellow else "2단계" if cnt >= hb_th_orange else "1단계"
            hb_dates_row.append(f"<td style='background:{bg};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
            hb_levels_row.append(f"<td style='color:black;font-weight:bold;{TD_SIG}'>{lvl}</td>")
        hb_table_html = f"""
        <div style='margin-bottom:0.3rem;overflow-x:auto;'>
        <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 혼합 저점 신호 감지 날짜 (최근 100개)</span>
        <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
        <tr>
            <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>날짜</th>
            {"".join(hb_dates_row)}
        </tr>
        <tr>
            <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>단계</th>
            {"".join(hb_levels_row)}
        </tr>
        </table>
        </div>
        """
        st.session_state['summary_us_low_7_gamma_hybrid'] = hb_table_html
        st.markdown(hb_table_html, unsafe_allow_html=True)

        # 혼합 고점 감지 날짜 표 (최근 100개)
        ht_sig_dates = df_gex[ht_s >= ht_th_red].index.sort_values(ascending=False)[:100]
        for dt in ht_sig_dates:
            cnt = df_gex.loc[dt, 'Score_Top']
            bg = '#9C27B0' if cnt >= ht_th_purple else '#283593' if cnt >= ht_th_navy else '#81D4FA' if cnt >= ht_th_sky else '#4CAF50' if cnt >= ht_th_green else '#FBC02D' if cnt >= ht_th_yellow else '#EF6C00' if cnt >= ht_th_orange else '#D50000'
            lvl = "7단계" if cnt >= ht_th_purple else "6단계" if cnt >= ht_th_navy else "5단계" if cnt >= ht_th_sky else "4단계" if cnt >= ht_th_green else "3단계" if cnt >= ht_th_yellow else "2단계" if cnt >= ht_th_orange else "1단계"
            ht_dates_row.append(f"<td style='background:{bg};color:white;font-weight:bold;{TD_SIG}'>{fmt_date_kor(dt)}</td>")
            ht_levels_row.append(f"<td style='color:black;font-weight:bold;{TD_SIG}'>{lvl}</td>")
        ht_table_html = f"""
        <div style='margin-bottom:0.3rem;overflow-x:auto;'>
        <span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 혼합 고점 신호 감지 날짜 (최근 100개)</span>
        <table style='border-collapse:collapse;margin-top:3px;text-align:center;'>
        <tr>
            <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>날짜</th>
            {"".join(ht_dates_row)}
        </tr>
        <tr>
            <th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;'>단계</th>
            {"".join(ht_levels_row)}
        </tr>
        </table>
        </div>
        """
        st.session_state['summary_us_high_7_gamma_hybrid'] = ht_table_html
        st.markdown(ht_table_html, unsafe_allow_html=True)

    # 감마풋콜 혼합 차트 통합 생성
    fig_hybrid_combined = make_subplots(
    rows=2, cols=1, 
    shared_xaxes=True, 
    vertical_spacing=(round(35.0 / max(480, 2 * 480), 4) if 2 > 1 else 0.0), 
    subplot_titles=["📊 \"감마풋콜기타 혼합 저점\" 지표 및 7단계(빨주노초하남보) 감지 시각화", "📊 \"감마풋콜기타 혼합 고점\" 지표 및 7단계(빨주노초하남보) 감지 시각화"],
    specs=[[{"secondary_y": True}], [{"secondary_y": True}]]
    )

    # Row 1 (저점 7단계)
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((hb_s >= hb_th_red) & (hb_s < hb_th_orange), qmax * 1.5, np.nan),
            name="저점 1단계 (빨강)", marker_color="rgba(213, 0, 0, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(213, 0, 0, 1.0)", (hb_s >= hb_th_red) & (hb_s < hb_th_orange))), row=1, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((hb_s >= hb_th_orange) & (hb_s < hb_th_yellow), qmax * 1.5, np.nan),
            name="저점 2단계 (주황)", marker_color="rgba(239, 108, 0, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(239, 108, 0, 1.0)", (hb_s >= hb_th_orange) & (hb_s < hb_th_yellow))), row=1, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((hb_s >= hb_th_yellow) & (hb_s < hb_th_green), qmax * 1.5, np.nan),
            name="저점 3단계 (노랑)", marker_color="rgba(251, 192, 45, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(251, 192, 45, 1.0)", (hb_s >= hb_th_yellow) & (hb_s < hb_th_green))), row=1, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((hb_s >= hb_th_green) & (hb_s < hb_th_sky), qmax * 1.5, np.nan),
            name="저점 4단계 (초록)", marker_color="rgba(76, 175, 80, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(76, 175, 80, 1.0)", (hb_s >= hb_th_green) & (hb_s < hb_th_sky))), row=1, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((hb_s >= hb_th_sky) & (hb_s < hb_th_navy), qmax * 1.5, np.nan),
            name="저점 5단계 (하늘)", marker_color="rgba(129, 212, 250, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(129, 212, 250, 1.0)", (hb_s >= hb_th_sky) & (hb_s < hb_th_navy))), row=1, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((hb_s >= hb_th_navy) & (hb_s < hb_th_purple), qmax * 1.5, np.nan),
            name="저점 6단계 (남색)", marker_color="rgba(40, 53, 147, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(40, 53, 147, 1.0)", (hb_s >= hb_th_navy) & (hb_s < hb_th_purple))), row=1, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where(hb_s >= hb_th_purple, qmax * 1.5, np.nan),
            name="저점 7단계 (보라)", marker_color="rgba(156, 39, 176, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(156, 39, 176, 1.0)", hb_s >= hb_th_purple)), row=1, col=1, secondary_y=False
    )
    add_ma_lines_to_chart(fig_hybrid_combined, df_gex, 'QQQ', hd_gex, row=1, col=1, secondary_y=False)
    # QQQ 가격 (Row 1)
    fig_hybrid_combined.add_trace(
        go.Scatter(
            x=hd_gex, y=df_gex['QQQ'],
            name=f'{target_asset} 가격', mode="lines+markers",
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate="QQQ: %{y:,.2f}<extra></extra>", showlegend=False
            ), row=1, col=1, secondary_y=False
    )
    # Row 2 (고점 7단계)
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((ht_s >= ht_th_red) & (ht_s < ht_th_orange), qmax * 1.5, np.nan),
            name="고점 1단계 (빨강)", marker_color="rgba(213, 0, 0, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(213, 0, 0, 1.0)", (ht_s >= ht_th_red) & (ht_s < ht_th_orange))), row=2, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((ht_s >= ht_th_orange) & (ht_s < ht_th_yellow), qmax * 1.5, np.nan),
            name="고점 2단계 (주황)", marker_color="rgba(239, 108, 0, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(239, 108, 0, 1.0)", (ht_s >= ht_th_orange) & (ht_s < ht_th_yellow))), row=2, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((ht_s >= ht_th_yellow) & (ht_s < ht_th_green), qmax * 1.5, np.nan),
            name="고점 3단계 (노랑)", marker_color="rgba(251, 192, 45, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(251, 192, 45, 1.0)", (ht_s >= ht_th_yellow) & (ht_s < ht_th_green))), row=2, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((ht_s >= ht_th_green) & (ht_s < ht_th_sky), qmax * 1.5, np.nan),
            name="고점 4단계 (초록)", marker_color="rgba(76, 175, 80, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(76, 175, 80, 1.0)", (ht_s >= ht_th_green) & (ht_s < ht_th_sky))), row=2, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((ht_s >= ht_th_sky) & (ht_s < ht_th_navy), qmax * 1.5, np.nan),
            name="고점 5단계 (하늘)", marker_color="rgba(129, 212, 250, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(129, 212, 250, 1.0)", (ht_s >= ht_th_sky) & (ht_s < ht_th_navy))), row=2, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where((ht_s >= ht_th_navy) & (ht_s < ht_th_purple), qmax * 1.5, np.nan),
            name="고점 6단계 (남색)", marker_color="rgba(40, 53, 147, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(40, 53, 147, 1.0)", (ht_s >= ht_th_navy) & (ht_s < ht_th_purple))), row=2, col=1, secondary_y=False
    )
    fig_hybrid_combined.add_trace(
        go.Bar(x=hd_gex, y=np.where(ht_s >= ht_th_purple, qmax * 1.5, np.nan),
            name="고점 7단계 (보라)", marker_color="rgba(156, 39, 176, 1.0)",
            marker_line_width=0.5, marker_line_color='white',
            showlegend=False, hovertemplate=get_color_hover("rgba(156, 39, 176, 1.0)", ht_s >= ht_th_purple)), row=2, col=1, secondary_y=False
    )
    add_ma_lines_to_chart(fig_hybrid_combined, df_gex, 'QQQ', hd_gex, row=2, col=1, secondary_y=False)
    # QQQ 가격 (Row 2)
    fig_hybrid_combined.add_trace(
        go.Scatter(
            x=hd_gex, y=df_gex['QQQ'],
            name=f'{target_asset} 가격', mode="lines+markers",
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate="QQQ: %{y:,.2f}<extra></extra>", showlegend=False
        ), row=2, col=1, secondary_y=False
    )
    fig_hybrid_combined.update_layout(
        **COMMON_LAYOUT,
        height=960,
        margin=dict(l=0, r=65, t=45, b=10),
        showlegend=False,
        barmode='overlay'
    )
    fig_hybrid_combined.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    fig_hybrid_combined.update_yaxes(range=[qmin*0.95, qmax*1.05], **crosshair_yaxis(), row=1, col=1, secondary_y=False)
    fig_hybrid_combined.update_yaxes(**crosshair_yaxis(), row=1, col=1, secondary_y=True)
    fig_hybrid_combined.update_yaxes(range=[qmin*0.95, qmax*1.05], **crosshair_yaxis(), row=2, col=1, secondary_y=False)
    fig_hybrid_combined.update_yaxes(**crosshair_yaxis(), row=2, col=1, secondary_y=True)
    fig_hybrid_combined.update_xaxes(type="category", **crosshair_xaxis())
    if initial_x_range_gex:
        fig_hybrid_combined.update_xaxes(range=initial_x_range_gex)
    fig_hybrid_combined.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_hybrid_combined.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_hybrid_combined.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_hybrid_combined, use_container_width=True, config=COMMON_CONFIG, key="hybrid_combined_subplots_v400")

    # 감마풋콜 혼합 지표 성능 검증 표 추가
    hybrid_bottom_conditions = {
        f"**[빨강] 혼합 저점 1단계 ({hb_th_red:.1f}~{hb_th_orange:.1f}점)**": ((hb_s >= hb_th_red) & (hb_s < hb_th_orange), f"Score_Bottom {hb_th_red:.1f} ~ {hb_th_orange:.1f}점"),
        f"**[주황] 혼합 저점 2단계 ({hb_th_orange:.1f}~{hb_th_yellow:.1f}점)**": ((hb_s >= hb_th_orange) & (hb_s < hb_th_yellow), f"Score_Bottom {hb_th_orange:.1f} ~ {hb_th_yellow:.1f}점"),
        f"**[노랑] 혼합 저점 3단계 ({hb_th_yellow:.1f}~{hb_th_green:.1f}점)**": ((hb_s >= hb_th_yellow) & (hb_s < hb_th_green), f"Score_Bottom {hb_th_yellow:.1f} ~ {hb_th_green:.1f}점"),
        f"**[초록] 혼합 저점 4단계 ({hb_th_green:.1f}~{hb_th_sky:.1f}점)**": ((hb_s >= hb_th_green) & (hb_s < hb_th_sky), f"Score_Bottom {hb_th_green:.1f} ~ {hb_th_sky:.1f}점"),
        f"**[하늘] 혼합 저점 5단계 ({hb_th_sky:.1f}~{hb_th_navy:.1f}점)**": ((hb_s >= hb_th_sky) & (hb_s < hb_th_navy), f"Score_Bottom {hb_th_sky:.1f} ~ {hb_th_navy:.1f}점"),
        f"**[남색] 혼합 저점 6단계 ({hb_th_navy:.1f}~{hb_th_purple:.1f}점)**": ((hb_s >= hb_th_navy) & (hb_s < hb_th_purple), f"Score_Bottom {hb_th_navy:.1f} ~ {hb_th_purple:.1f}점"),
        f"**[보라] 혼합 저점 7단계 ({hb_th_purple:.1f}점 이상)**": (hb_s >= hb_th_purple, f"Score_Bottom >= {hb_th_purple:.1f}점"),
        f"**종합감지(1단계이상)**": (hb_s >= hb_th_red, f"Score_Bottom >= {hb_th_red:.1f}점 (1단계 이상)"),
        f"**강력돌파(5단계이상)**": (hb_s >= hb_th_sky, f"Score_Bottom >= {hb_th_sky:.1f}점 (5~7단계)")
    }
    hybrid_stats_bottom = calculate_indicator_stats(df_gex, 'QQQ', hybrid_bottom_conditions, window=41, dd_threshold=0.05)
    hybrid_top_conditions = {
        f"**[빨강] 혼합 고점 1단계 ({ht_th_red:.1f}~{ht_th_orange:.1f}점)**": ((ht_s >= ht_th_red) & (ht_s < ht_th_orange), f"Score_Top {ht_th_red:.1f} ~ {ht_th_orange:.1f}점"),
        f"**[주황] 혼합 고점 2단계 ({ht_th_orange:.1f}~{ht_th_yellow:.1f}점)**": ((ht_s >= ht_th_orange) & (ht_s < ht_th_yellow), f"Score_Top {ht_th_orange:.1f} ~ {ht_th_yellow:.1f}점"),
        f"**[노랑] 혼합 고점 3단계 ({ht_th_yellow:.1f}~{ht_th_green:.1f}점)**": ((ht_s >= ht_th_yellow) & (ht_s < ht_th_green), f"Score_Top {ht_th_yellow:.1f} ~ {ht_th_green:.1f}점"),
        f"**[초록] 혼합 고점 4단계 ({ht_th_green:.1f}~{ht_th_sky:.1f}점)**": ((ht_s >= ht_th_green) & (ht_s < ht_th_sky), f"Score_Top {ht_th_green:.1f} ~ {ht_th_sky:.1f}점"),
        f"**[하늘] 혼합 고점 5단계 ({ht_th_sky:.1f}~{ht_th_navy:.1f}점)**": ((ht_s >= ht_th_sky) & (ht_s < ht_th_navy), f"Score_Top {ht_th_sky:.1f} ~ {ht_th_navy:.1f}점"),
        f"**[남색] 혼합 고점 6단계 ({ht_th_navy:.1f}~{ht_th_purple:.1f}점)**": ((ht_s >= ht_th_navy) & (ht_s < ht_th_purple), f"Score_Top {ht_th_navy:.1f} ~ {ht_th_purple:.1f}점"),
        f"**[보라] 혼합 고점 7단계 ({ht_th_purple:.1f}점 이상)**": (ht_s >= ht_th_purple, f"Score_Top >= {ht_th_purple:.1f}점"),
        f"**종합감지(1단계이상)**": (ht_s >= ht_th_red, f"Score_Top >= {ht_th_red:.1f}점 (1단계 이상)"),
        f"**강력돌파(5단계이상)**": (ht_s >= ht_th_sky, f"Score_Top >= {ht_th_sky:.1f}점 (5~7단계)")
    }
    hybrid_stats_top = calculate_top_stats(df_gex, 'QQQ', hybrid_top_conditions, window=41, ru_threshold=0.10)
    hybrid_bottom_rows = []
    for item in hybrid_stats_bottom:
        hybrid_bottom_rows.append({"감지 조건": item['name'], "조건 세부 내용": item['desc'], "발생 횟수": item['triggered'], "적중률 (Hit Rate)": item['hit_rate'], "포착률 (Recall)": item['recall'], "종합 점수": item['score']})
    hybrid_bottom_stats = pd.DataFrame(hybrid_bottom_rows)
    render_gamma_stats_table(hybrid_bottom_stats, '감마풋콜 혼합 저점 지표 성능 검증')
    st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
    hybrid_top_rows = []
    for item in hybrid_stats_top:
        hybrid_top_rows.append({"감지 조건": item['name'], "조건 세부 내용": item['desc'], "발생 횟수": item['triggered'], "적중률 (Hit Rate)": item['hit_rate'], "포착률 (Recall)": item['recall'], "종합 점수": item['score']})
    hybrid_top_stats = pd.DataFrame(hybrid_top_rows)
    render_gamma_stats_table(hybrid_top_stats, '감마풋콜 혼합 고점 지표 성능 검증')
    st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)



# ── 대용량 파일 에디터 Diff Preview 350KB 잘림 방지를 위한 분할 로드 ──
_app_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_app_dir, "app_part1b.txt"), "r", encoding="utf-8") as _f1b, \
     open(os.path.join(_app_dir, "app_part2.txt"), "r", encoding="utf-8") as _f2, \
     open(os.path.join(_app_dir, "app_part3.txt"), "r", encoding="utf-8") as _f3:
    exec(compile(_f1b.read() + "\n" + _f2.read() + "\n" + _f3.read(), __file__, "exec"), globals())

