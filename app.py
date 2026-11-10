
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



def render_monitoring():
    sub_tab_names = ['기관동향', '대체자산', '매매동향', '등락현황', '채권환율', '메모리']
    sub_tabs = st.tabs(sub_tab_names)


    # ── 소분류 0: 테스트 ──
    with sub_tabs[0]:
        st.markdown("### 테스트 (TIC 및 버크셔 13F 모니터링)")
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
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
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
                vertical_spacing=(round(35.0 / max(480, 2 * 480), 4) if 2 > 1 else 0.0),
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
                height=960,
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
                margin=dict(l=0, r=65, t=45, b=10)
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
            vertical_spacing=(round(35.0 / max(480, 4 * 480), 4) if 4 > 1 else 0.0),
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
        fig_mon_all.add_shape(type="line", xref="x3 domain", yref="y6", x0=0, x1=1, y0=1.0, y1=1.0, line=dict(color="gray", width=0.7, dash="dash"), row=3, col=1)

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
            height=1920,
            margin=dict(l=0, r=65, t=45, b=10),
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
            vertical_spacing=(round(35.0 / max(480, 3 * 480), 4) if 3 > 1 else 0.0),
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
            height=1440,
            margin=dict(l=0, r=65, t=45, b=10),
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
                vertical_spacing=(round(35.0 / max(480, 3 * 480), 4) if 3 > 1 else 0.0),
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
                height=1440,
                showlegend=False,
                barmode='overlay',
                margin=dict(l=0, r=65, t=45, b=10),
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
                    shared_xaxes=True, vertical_spacing=(round(35.0 / max(480, total_rows * 480), 4) if total_rows > 1 else 0.0),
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
                    height=3360,
                    margin=dict(l=0, r=65, t=30, b=10),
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
    target_asset = "QQQ"
    if 'df_pre' in locals():
        df_top = df_pre.copy()
    else:
        df_top = df.copy()

    top_ma_valid = df['qqq_top_ma_filter'].reindex(df.index).fillna(False) if 'qqq_top_ma_filter' in df.columns else (
        (df['QQQ'] >= df['QQQ'].rolling(10).mean()) &
        (df['QQQ'] >= df['QQQ'].rolling(20).mean()) &
        (df['QQQ'] >= df['QQQ'].rolling(30).mean()) &
        (df['QQQ'] >= df['QQQ'].rolling(40).mean()) &
        (df['QQQ'] >= df['QQQ'].rolling(50).mean()) &
        (df['QQQ'] >= df['QQQ'].rolling(60).mean()) &
        (df['QQQ'] >= df['QQQ'].rolling(70).mean())
    )

    if '_not_bottom' not in locals():
        _not_bottom = ~df.get('c_or_final', pd.Series(False, index=df.index)).fillna(False)
    _nb_top = _not_bottom.reindex(df_top.index).fillna(True) & top_ma_valid.reindex(df_top.index).fillna(False)
    _nb_top2 = _nb_top

    # 56지표 및 4대통합 고점 분석용 파생 지표 완벽 준비 (2018~2019 룩백 보존)
    if 'QQQ_Low252' not in df_top.columns:
        df_top['QQQ_Low252'] = df_top['QQQ'].rolling(252, min_periods=1).min()
    if 'QQQ_RU' not in df_top.columns:
        df_top['QQQ_RU'] = (df_top['QQQ'] - df_top['QQQ_Low252']) / (df_top['QQQ_Low252'] + 1e-10)
    if 'RSI_Div' not in df_top.columns:
        df_top['QQQ_20H'] = df_top['QQQ'].rolling(20, min_periods=1).max()
        if 'QQQ_RSI7' in df_top.columns:
            df_top['RSI7_20H'] = df_top['QQQ_RSI7'].rolling(20, min_periods=1).max()
            df_top['RSI_Div'] = (df_top['QQQ'] >= df_top['QQQ_20H'] * 0.99) & (df_top['QQQ_RSI7'] < df_top['RSI7_20H'] - 5)
        elif 'RSI_7' in df_top.columns:
            df_top['QQQ_RSI7'] = df_top['RSI_7']
            df_top['RSI7_20H'] = df_top['QQQ_RSI7'].rolling(20, min_periods=1).max()
            df_top['RSI_Div'] = (df_top['QQQ'] >= df_top['QQQ_20H'] * 0.99) & (df_top['QQQ_RSI7'] < df_top['RSI7_20H'] - 5)
        else:
            df_top['RSI_Div'] = False
    if 'RU_Pct' not in df_top.columns:
        df_top['RU_Pct'] = df_top['QQQ_RU'].rolling(252, min_periods=60).rank(pct=True)

    top_sub_tabs = st.tabs(['7대지표', '공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'])

    df_test = df.copy()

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
        vix_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, 'VIX']:.2f}</td>" for d in all_detected_sorted])
        fgi_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, 'FearGreedIndex']:.1f}</td>" for d in all_detected_sorted])

        if '(FGI-VIX)/5' in df.columns:
            fv5_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, '(FGI-VIX)/5']:.2f}</td>" for d in all_detected_sorted])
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

    color_map = {
        1: 'rgba(213, 0, 0, 1.0)',
        2: 'rgba(239, 108, 0, 1.0)',
        3: 'rgba(251, 192, 45, 1.0)',
        4: 'rgba(76, 175, 80, 1.0)',
        5: 'rgba(129, 212, 250, 1.0)',
        6: 'rgba(40, 53, 147, 1.0)',
        7: 'rgba(156, 39, 176, 1.0)'
    }
    color_name_map = {1: '빨간색', 2: '주황색', 3: '노란색', 4: '초록색', 5: '하늘색', 6: '남색', 7: '보라색'}
    hd = [fmt_date_kor(d) for d in df_test.index]
    bg_height = float(df_test['QQQ'].max()) * 1.2

    if active_period_days:
        target_dt = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
        try:
            start_idx = df_test.index.get_indexer([target_dt], method='nearest')[0]
        except:
            start_idx = max(0, len(df_test) - active_period_days)
    else:
        start_idx = 0
    end_idx = len(df_test) - 1

    if start_idx < len(df_test):
        qqq_slice = df_test['QQQ'].iloc[start_idx:end_idx+1]
        qmin = float(qqq_slice.min())
        qmax = float(qqq_slice.max())
    else:
        qmin = float(df_test['QQQ'].min())
        qmax = float(df_test['QQQ'].max())

    with top_sub_tabs[1]:
        # QQQ 고점 공탐변동 (저점 공탐변동과 100% 동일한 VIX / FGI / (FGI-VIX)/5 구성)
        qqq_filter = top_ma_valid
        _not_bottom = (~df['qqq_bottom_Panic_flag']) if 'qqq_bottom_Panic_flag' in df.columns else pd.Series(True, index=df.index)
        _cond_base = _not_bottom & qqq_filter

        fv_r, fv_o, fv_y, fv_g, fv_s, fv_n, fv_p = get_7step_target_cutoffs_float(df.loc[_cond_base, '(FGI-VIX)/5'], ascending=False)

        # 0~7단계 점수를 df['fv5_slope_detect_count']에 저장하여 7대지표 탭과 실시간 1:1 연동
        _fv_sc = np.zeros(len(df), dtype=int)
        _fv_sc = np.where((df['(FGI-VIX)/5'] >= fv_r) & _cond_base, 1, _fv_sc)
        _fv_sc = np.where((df['(FGI-VIX)/5'] >= fv_o) & _cond_base, 2, _fv_sc)
        _fv_sc = np.where((df['(FGI-VIX)/5'] >= fv_y) & _cond_base, 3, _fv_sc)
        _fv_sc = np.where((df['(FGI-VIX)/5'] >= fv_g) & _cond_base, 4, _fv_sc)
        _fv_sc = np.where((df['(FGI-VIX)/5'] >= fv_s) & _cond_base, 5, _fv_sc)
        _fv_sc = np.where((df['(FGI-VIX)/5'] >= fv_n) & _cond_base, 6, _fv_sc)
        _fv_sc = np.where((df['(FGI-VIX)/5'] >= fv_p) & _cond_base, 7, _fv_sc)
        df['fv5_slope_detect_count'] = pd.Series(_fv_sc, index=df.index)

        color_cond_map_top = [
            ((df['(FGI-VIX)/5'] >= fv_p) & _cond_base, '#9C27B0', '#FFFFFF', 'rgba(156, 39, 176, 1.0)'),
            ((df['(FGI-VIX)/5'] >= fv_n) & (df['(FGI-VIX)/5'] < fv_p) & _cond_base, '#283593', '#FFFFFF', 'rgba(40, 53, 147, 1.0)'),
            ((df['(FGI-VIX)/5'] >= fv_s) & (df['(FGI-VIX)/5'] < fv_n) & _cond_base, '#81D4FA', '#000000', 'rgba(129, 212, 250, 1.0)'),
            ((df['(FGI-VIX)/5'] >= fv_g) & (df['(FGI-VIX)/5'] < fv_s) & _cond_base, '#4CAF50', '#FFFFFF', 'rgba(76, 175, 80, 1.0)'),
            ((df['(FGI-VIX)/5'] >= fv_y) & (df['(FGI-VIX)/5'] < fv_g) & _cond_base, '#FBC02D', '#000000', 'rgba(251, 192, 45, 1.0)'),
            ((df['(FGI-VIX)/5'] >= fv_o) & (df['(FGI-VIX)/5'] < fv_y) & _cond_base, '#EF6C00', '#000000', 'rgba(239, 108, 0, 1.0)'),
            ((df['(FGI-VIX)/5'] >= fv_r) & (df['(FGI-VIX)/5'] < fv_o) & _cond_base, '#D50000', '#FFFFFF', 'rgba(213, 0, 0, 1.0)'),
        ]

        date_color_map_top = {}
        for cond, bg, fg, _ in reversed(color_cond_map_top):
            for d in df[cond].index:
                date_color_map_top[d] = (bg, fg)
        all_detected_top_sorted = sorted(date_color_map_top.keys(), reverse=True)[:100]

        TH_SIG_TOP = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"
        TD_SIG_TOP = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

        date_cells_top = "".join([f"<td style='background:{date_color_map_top[d][0]};color:white;font-weight:bold;{TD_SIG_TOP}'>{fmt_date_kor(d)}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""
        vix_cells_top = "".join([f"<td style='color:{date_color_map_top[d][0]};font-weight:bold;{TD_SIG_TOP}'>{df.loc[d, 'VIX']:.2f}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""
        fgi_cells_top = "".join([f"<td style='color:{date_color_map_top[d][0]};font-weight:bold;{TD_SIG_TOP}'>{df.loc[d, 'FearGreedIndex']:.1f}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""
        fv5_cells_top = "".join([f"<td style='color:{date_color_map_top[d][0]};font-weight:bold;{TD_SIG_TOP}'>{df.loc[d, '(FGI-VIX)/5']:.2f}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""

        _u1 = (
            f"<div style='margin-bottom:0.2rem;'>"
            f"<span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 색깔 감지 날짜 (최근 100개)</span>"
            f"<div style='overflow-x:auto;margin-top:3px;'>"
            f"<table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>"
            f"<tbody>"
            f"<tr><th style='{TH_SIG_TOP}'>날짜</th>{date_cells_top}</tr>"
            f"<tr><th style='{TH_SIG_TOP}'>VIX</th>{vix_cells_top}</tr>"
            f"<tr><th style='{TH_SIG_TOP}'>FGI</th>{fgi_cells_top}</tr>"
            f"<tr><th style='{TH_SIG_TOP}'>FV5</th>{fv5_cells_top}</tr>"
            f"</tbody>"
            f"</table></div></div>"
        )
        st.session_state['summary_us_high_1_panic'] = _u1
        st.markdown(_u1, unsafe_allow_html=True)

        hd_df = [fmt_date_kor(d) for d in df.index]

        fig_dsi = make_subplots(specs=[[{"secondary_y": True}]])
        add_ma_lines_to_chart(fig_dsi, df, 'QQQ', hd_df, secondary_y=False)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df['QQQ'], name=target_asset, mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3), marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)), showlegend=False, hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'), secondary_y=False)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df['VIX'], name='VIX', line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), showlegend=False, hovertemplate='VIX: %{y:.2f}<extra></extra>'), secondary_y=True)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df['FearGreedIndex'], name='FGI', line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7), showlegend=False, hovertemplate='FGI: %{y:.1f}<extra></extra>'), secondary_y=True)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df['(FGI-VIX)/5'], name='(FGI-VIX)/5', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='(FGI-VIX)/5: %{y:.2f}<extra></extra>'), secondary_y=True)

        max_qqq_top_p = float(df['QQQ'].max()) * 1.2
        for cond_bar, _bg, _fg, bar_color in color_cond_map_top:
            fig_dsi.add_trace(go.Bar(x=hd_df, y=np.where(cond_bar, max_qqq_top_p, np.nan), marker_color=bar_color, showlegend=False, marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), secondary_y=False)

        if active_period_days:
            target_date_dsi = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_dsi = [i for i, d in enumerate(df.index) if d >= pd.to_datetime(target_date_dsi)]
            initial_x_dsi = [detected_dsi[0], len(hd_df) - 1] if detected_dsi else None
            if detected_dsi:
                qqq_1y_dsi = df['QQQ'].iloc[detected_dsi[0]:]
                qmin_dsi, qmax_dsi = float(qqq_1y_dsi.min()), float(qqq_1y_dsi.max())
            else:
                qmin_dsi, qmax_dsi = float(df['QQQ'].min()), float(df['QQQ'].max())
        else:
            initial_x_dsi = None
            qmin_dsi, qmax_dsi = float(df['QQQ'].min()), float(df['QQQ'].max())

        fig_dsi.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        if initial_x_dsi:
            fig_dsi.update_xaxes(range=initial_x_dsi, type='category', **crosshair_xaxis())
        else:
            fig_dsi.update_xaxes(type='category', **crosshair_xaxis())

        fig_dsi.update_yaxes(range=[qmin_dsi * 0.95, qmax_dsi * 1.05], **crosshair_yaxis(), secondary_y=False)
        fig_dsi.update_yaxes(**crosshair_yaxis(range=[-10, 120]), secondary_y=True)
        fig_dsi.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_dsi, use_container_width=True, config=COMMON_CONFIG, key="tab_top1_dsi_chart_v480_qqq")

        fgi_top_conditions_us = {
            f"**[빨간색] 1단계 (FV5 {fv_r:.2f}~{fv_o:.2f})**": ((df['(FGI-VIX)/5'] >= fv_r) & (df['(FGI-VIX)/5'] < fv_o) & _cond_base, f"FV5 {fv_r:.2f} ~ {fv_o:.2f}"),
            f"**[주황색] 2단계 (FV5 {fv_o:.2f}~{fv_y:.2f})**": ((df['(FGI-VIX)/5'] >= fv_o) & (df['(FGI-VIX)/5'] < fv_y) & _cond_base, f"FV5 {fv_o:.2f} ~ {fv_y:.2f}"),
            f"**[노란색] 3단계 (FV5 {fv_y:.2f}~{fv_g:.2f})**": ((df['(FGI-VIX)/5'] >= fv_y) & (df['(FGI-VIX)/5'] < fv_g) & _cond_base, f"FV5 {fv_y:.2f} ~ {fv_g:.2f}"),
            f"**[초록색] 4단계 (FV5 {fv_g:.2f}~{fv_s:.2f})**": ((df['(FGI-VIX)/5'] >= fv_g) & (df['(FGI-VIX)/5'] < fv_s) & _cond_base, f"FV5 {fv_g:.2f} ~ {fv_s:.2f}"),
            f"**[하늘색] 5단계 (FV5 {fv_s:.2f}~{fv_n:.2f})**": ((df['(FGI-VIX)/5'] >= fv_s) & (df['(FGI-VIX)/5'] < fv_n) & _cond_base, f"FV5 {fv_s:.2f} ~ {fv_n:.2f}"),
            f"**[남색] 6단계 (FV5 {fv_n:.2f}~{fv_p:.2f})**": ((df['(FGI-VIX)/5'] >= fv_n) & (df['(FGI-VIX)/5'] < fv_p) & _cond_base, f"FV5 {fv_n:.2f} ~ {fv_p:.2f}"),
            f"**[보라색] 7단계 (FV5 >= {fv_p:.2f})**": ((df['(FGI-VIX)/5'] >= fv_p) & _cond_base, f"FV5 >= {fv_p:.2f}"),
            f"**공탐변동 종합 감지 (FV5 >= {fv_r:.2f})**": ((df['(FGI-VIX)/5'] >= fv_r) & _cond_base, f"FV5 >= {fv_r:.2f} (1단계 이상 감지)"),
            f"**강력돌파(5단계이상, FV5 >= {fv_s:.2f})**": ((df['(FGI-VIX)/5'] >= fv_s) & _cond_base, f"FV5 >= {fv_s:.2f} (5~7단계 감지)")
        }
        stats_top_fv5_multi = calculate_top_stats(df, target_asset, fgi_top_conditions_us, ru_threshold=0.10)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_fv5_multi, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")


    with top_sub_tabs[2]:
        SLOPE_TOP_CHARTS = [
        (2, 10, '슬로프10일합', 24.9),
        (3, 20, '슬로프20일합', 31.9),
        (4, 30, '슬로프30일합', 40.9),
        (5, 40, '슬로프40일합', 43.9),
        (6, 50, '슬로프50일합', 48.1),
        (7, 60, '슬로프60일합', 58.5),
        (8, 70, '슬로프70일합', 70.0),
    ]

        # 동시 감지 갯수 계산 및 저장 (저점일 및 10~70일선 하회 제외)
        _not_bottom_slope = (~df.get('qqq_bottom_slope_flag', pd.Series(False, index=df.index)).fillna(False)) & top_ma_valid
        _raw_top_sl = sum(((df[sfc] >= thresh) & _not_bottom_slope).astype(int) for _, _, sfc, thresh in SLOPE_TOP_CHARTS if sfc in df.columns)
        top_slope_detect_count = pd.Series(np.where(
            ((_raw_top_sl == 1) & (df['QQQ_RSI7'] >= 85.0)) |
            ((_raw_top_sl == 2) & (df['QQQ_RSI7'] >= 75.7)) |
            ((_raw_top_sl == 3) & (df['QQQ_RSI7'] >= 57.9)) |
            (_raw_top_sl >= 4), _raw_top_sl, 0), index=df.index)
        df['top_slope_detect_count'] = top_slope_detect_count
# 상한 돌파 신호 감지표 (저점일 제외, 1~3단계 단기 과열 필터 적용)
        all_top_sl = []
        for _, days_t, sfc, thresh in SLOPE_TOP_CHARTS:
            if sfc in df.columns:
                _cond_sl = (df[sfc] >= thresh) & _not_bottom_slope
                all_top_sl.extend(df[_cond_sl].index.tolist())
        dc_top_sl = Counter(all_top_sl)
        parent_dates_sl = [dt for dt in sorted(list(set(all_top_sl)), reverse=True) if df.loc[dt, 'top_slope_detect_count'] >= 1]

        # 7단계 슬로프합 동시 감지 갯수 단계 (1~7개 고정)
        sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

        if parent_dates_sl:
            r100_sl = parent_dates_sl[:100]
            dates_row_sl = []
            counts_row_sl = []
            for dt in r100_sl:
                cnt = dc_top_sl.get(dt, 1)
                bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
                fg = "#FFF"
                dates_row_sl.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

                detected_items = []
                for _, days, sc_col, th in SLOPE_TOP_CHARTS:
                    if sc_col in df.columns and dt in df.index and df.loc[dt, sc_col] >= th:
                        val_diff_pct = (df.loc[dt, sc_col] - th) / th
                        if 0.0 <= val_diff_pct <= 0.40:
                            color = '#4CAF50'
                        elif 0.40 < val_diff_pct <= 0.60:
                            color = '#FBC02D'
                        elif 0.60 < val_diff_pct <= 0.80:
                            color = '#D50000'
                        else:
                            color = '#595959'
                        detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
                    else:
                        detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")

                val_str = "<br>".join(detected_items)
                counts_row_sl.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")

            dates_str_val2 = "".join(dates_row_sl)
            counts_str_val2 = "".join(counts_row_sl)
            _u2 = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 고점 과열 감지 날짜 (최근 100개, 저점 감지일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_val2}</tr>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>감지</th>{counts_str_val2}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_2_slope'] = _u2
            st.markdown(_u2, unsafe_allow_html=True)

        slope_options = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
        selected_slopes = ["슬로프통합"]

        hd_top_sl = [fmt_date_kor(d) for d in df.index]

        if not selected_slopes:
            st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
        else:
            num_charts = len(selected_slopes)
            fig_top_sl = make_subplots(rows=num_charts, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(480, num_charts * 480), 4) if num_charts > 1 else 0.0),
                subplot_titles=tuple(selected_slopes),
                specs=[[{"secondary_y": True}]]*num_charts)

            chart_info_map = {
                10: ('슬로프10일합', 24.9),
                20: ('슬로프20일합', 31.9),
                30: ('슬로프30일합', 40.9),
                40: ('슬로프40일합', 43.9),
                50: ('슬로프50일합', 48.1),
                60: ('슬로프60일합', 58.5),
                70: ('슬로프70일합', 70.0),
        }

            for idx, choice in enumerate(selected_slopes):
                row_i = idx + 1
                sf = (idx == 0)

                if choice == "슬로프통합":
                    add_ma_lines_to_chart(fig_top_sl, df, 'QQQ', hd_top_sl, row=row_i, col=1, secondary_y=False)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)

                    detect_levels_sl = [
                        ((df['top_slope_detect_count'] >= sl_r) & (df['top_slope_detect_count'] < sl_o), 'rgba(213, 0, 0, 1.0)'),
                        ((df['top_slope_detect_count'] >= sl_o) & (df['top_slope_detect_count'] < sl_y), 'rgba(239, 108, 0, 1.0)'),
                        ((df['top_slope_detect_count'] >= sl_y) & (df['top_slope_detect_count'] < sl_g), 'rgba(251, 192, 45, 1.0)'),
                        ((df['top_slope_detect_count'] >= sl_g) & (df['top_slope_detect_count'] < sl_s), 'rgba(76, 175, 80, 1.0)'),
                        ((df['top_slope_detect_count'] >= sl_s) & (df['top_slope_detect_count'] < sl_n), 'rgba(129, 212, 250, 1.0)'),
                        ((df['top_slope_detect_count'] >= sl_n) & (df['top_slope_detect_count'] < sl_p), 'rgba(40, 53, 147, 1.0)'),
                        ((df['top_slope_detect_count'] >= sl_p), 'rgba(156, 39, 176, 1.0)'),
                    ]
                    for cond_bar, bar_color in detect_levels_sl:
                        fig_top_sl.add_trace(go.Bar(x=hd_top_sl,
                            y=np.where(cond_bar, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
                            marker_line_width=0.5,
                            marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

                else:
                    days = int(choice.replace("일합", ""))
                    sc, thresh = chart_info_map[days]

                    add_ma_lines_to_chart(fig_top_sl, df, 'QQQ', hd_top_sl, row=row_i, col=1, secondary_y=False)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=df[sc],name=f'슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=[thresh]*len(hd_top_sl),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper_top',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                    diff_pct = (df[sc] - thresh) / thresh
                    top_cond_vals = [
                        (((diff_pct >= 0.0) & (diff_pct <= 0.40)) & _not_bottom_slope, 'rgba(76, 175, 80, 1.0)'),
                        (((diff_pct > 0.40) & (diff_pct <= 0.60)) & _not_bottom_slope, 'rgba(251, 192, 45, 1.0)'),
                        (((diff_pct > 0.60) & (diff_pct <= 0.80)) & _not_bottom_slope, 'rgba(213, 0, 0, 1.0)'),
                        ((diff_pct > 0.80) & _not_bottom_slope, 'rgba(0, 0, 0, 0.5)'),
                    ]
                    for tc, tfc in top_cond_vals:
                        fig_top_sl.add_trace(go.Bar(x=hd_top_sl, y=np.where(tc, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

            if active_period_days:
                target_date_tsl = datetime.date.today() - datetime.timedelta(days=active_period_days)
                detected_tsl = [i for i, d in enumerate(df.index) if d >= pd.to_datetime(target_date_tsl)]
                initial_x_tsl = [detected_tsl[0], len(hd_top_sl) - 1] if detected_tsl else None
                if detected_tsl:
                    qqq_1y_tsl = df['QQQ'].iloc[detected_tsl[0]:]
                    qmin_tsl, qmax_tsl = float(qqq_1y_tsl.min()), float(qqq_1y_tsl.max())
                else:
                    qmin_tsl, qmax_tsl = float(df['QQQ'].min()), float(df['QQQ'].max())
            else:
                initial_x_tsl = None
                qmin_tsl, qmax_tsl = float(df['QQQ'].min()), float(df['QQQ'].max())

            chart_height = max(480, num_charts * 480)
            layout_params_tsl = COMMON_LAYOUT.copy()
            layout_params_tsl.pop('shapes', None)

            shapes = []
            for idx in range(num_charts):
                y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
        # rect shape removed

            fig_top_sl.update_layout(**layout_params_tsl, height=chart_height, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes)

            for idx, choice in enumerate(selected_slopes):
                row_i = idx + 1
                fig_top_sl.update_yaxes(range=[qmin_tsl*0.95,qmax_tsl*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
                if choice == "슬로프통합":
                    fig_top_sl.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
                else:
                    fig_top_sl.update_yaxes(range=[-180,250],tick0=-180,dtick=30,**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)

            if initial_x_tsl:
                fig_top_sl.update_xaxes(range=initial_x_tsl, type='category', **crosshair_xaxis())
            else:
                fig_top_sl.update_xaxes(type='category', **crosshair_xaxis())
            fig_top_sl.update_annotations(font_size=10, yshift=8, yanchor='bottom')

            fig_top_sl.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_top_sl, use_container_width=True, config=COMMON_CONFIG, key="top_tab_slope_chart_v400")

        # 슬로프합 고점 검증결과 표
        slope_top_conditions = {
            "**10일합 상한돌파**": ((df['슬로프10일합'] >= 24.9) & _not_bottom_slope, "슬로프10일합 ≥ 24.9"),
            "**20일합 상한돌파**": ((df['슬로프20일합'] >= 31.9) & _not_bottom_slope, "슬로프20일합 ≥ 31.9"),
            "**30일합 상한돌파**": ((df['슬로프30일합'] >= 40.9) & _not_bottom_slope, "슬로프30일합 ≥ 40.9"),
            "**40일합 상한돌파**": ((df['슬로프40일합'] >= 43.9) & _not_bottom_slope, "슬로프40일합 ≥ 43.9"),
            "**50일합 상한돌파**": ((df['슬로프50일합'] >= 48.1) & _not_bottom_slope, "슬로프50일합 ≥ 48.1"),
            "**60일합 상한돌파**": ((df['슬로프60일합'] >= 58.5) & _not_bottom_slope, "슬로프60일합 ≥ 58.5"),
            "**70일합 상한돌파**": ((df['슬로프70일합'] >= 70.0) & _not_bottom_slope, "슬로프70일합 ≥ 70.0"),
            "**슬로프합 고점 종합**": (
                ((df['슬로프10일합'] >= 24.9) | (df['슬로프20일합'] >= 31.9) | (df['슬로프30일합'] >= 40.9) | (df['슬로프40일합'] >= 43.9) | (df['슬로프50일합'] >= 48.1) | (df['슬로프60일합'] >= 58.5) | (df['슬로프70일합'] >= 70.0)) & _not_bottom_slope,
                "1개 이상 상한선 돌파 (저점일 및 10~70MA 하회 제외)"
            )
    }
        # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (QQQ 고점 슬로프합 기준)
        slope_multi_conditions_us = {
            f"**[보라] 7단계 ({sl_p}개 이상)**": (df['top_slope_detect_count'] >= sl_p, f"동시 감지 {sl_p}개 이상"),
            f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df['top_slope_detect_count'] >= sl_n) & (df['top_slope_detect_count'] < sl_p), f"동시 감지 {sl_n}~{sl_p-1}개"),
            f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df['top_slope_detect_count'] >= sl_s) & (df['top_slope_detect_count'] < sl_n), f"동시 감지 {sl_s}~{sl_n-1}개"),
            f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df['top_slope_detect_count'] >= sl_g) & (df['top_slope_detect_count'] < sl_s), f"동시 감지 {sl_g}~{sl_s-1}개"),
            f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df['top_slope_detect_count'] >= sl_y) & (df['top_slope_detect_count'] < sl_g), f"동시 감지 {sl_y}개 & RSI7 >= 57.9"),
            f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df['top_slope_detect_count'] >= sl_o) & (df['top_slope_detect_count'] < sl_y), f"동시 감지 {sl_o}개 & RSI7 >= 75.7"),
            f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df['top_slope_detect_count'] >= sl_r) & (df['top_slope_detect_count'] < sl_o), f"동시 감지 {sl_r}개 & RSI7 >= 85.0"),
        "**종합감지(1단계이상)**": (df['top_slope_detect_count'] >= sl_r, f"동시 감지 {sl_r}개 이상"),
            f"**강력돌파(5단계이상)**": (df['top_slope_detect_count'] >= sl_s, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
        stats_top_sl_multi = calculate_top_stats(df, target_asset, slope_multi_conditions_us)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_sl_multi, f"고점 지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")
        stats_top_sl = calculate_top_stats(df, target_asset, slope_top_conditions)
        render_top_stats_table(stats_top_sl, f"슬로프 10~70일합 고점 검증결과 통계 ({target_asset} 고점 대비)")

    # ── 소분류 4: 다중지표 고점 ──
    with top_sub_tabs[4]:
        _not_bottom_multi = ~df.get('qqq_bottom_multi_flag', pd.Series(False, index=df.index)).fillna(False)
        _nb_top = _not_bottom_multi.reindex(df_top.index).fillna(True) & top_ma_valid.reindex(df_top.index).fillna(False)

        # QQQ_RU 백분위 추가 (저점 DD_Pct 대칭용, 2018~2019 룩백 보존)
        if 'RU_Pct' not in df_top.columns:
            df_top['RU_Pct'] = df_top['QQQ_RU'].rolling(252, min_periods=60).rank(pct=True)

        # 신규 7개 고점 과열 보조지표 (RSI2, StochRSI, MACD_Hist_Z, ROC10, CCI_Proxy)
        if 'QQQ_RSI2' not in df_top.columns:
            _d_qqq = df_top['QQQ'].diff()
            _g2 = _d_qqq.clip(lower=0).rolling(2, min_periods=1).mean()
            _l2 = (-_d_qqq.clip(upper=0)).rolling(2, min_periods=1).mean()
            df_top['QQQ_RSI2'] = 100.0 - (100.0 / (1.0 + _g2 / (_l2 + 1e-9)))
        if 'QQQ_StochRSI' not in df_top.columns:
            _rsi_min14 = df_top['QQQ_RSI'].rolling(14, min_periods=1).min()
            _rsi_max14 = df_top['QQQ_RSI'].rolling(14, min_periods=1).max()
            df_top['QQQ_StochRSI'] = (df_top['QQQ_RSI'] - _rsi_min14) / (_rsi_max14 - _rsi_min14 + 1e-9)
        if 'QQQ_MACD_Hist_Z' not in df_top.columns:
            _mh_m = df_top['MACD_Hist'].rolling(60, min_periods=10).mean()
            _mh_s = df_top['MACD_Hist'].rolling(60, min_periods=10).std()
            df_top['QQQ_MACD_Hist_Z'] = (df_top['MACD_Hist'] - _mh_m) / (_mh_s + 1e-9)
        if 'QQQ_ROC10' not in df_top.columns:
            df_top['QQQ_ROC10'] = df_top['QQQ'].pct_change(10) * 100.0
        if 'QQQ_CCI_Proxy' not in df_top.columns:
            _ma20_q = df_top['QQQ'].rolling(20, min_periods=1).mean()
            _md20_q = (df_top['QQQ'] - _ma20_q).abs().rolling(20, min_periods=1).mean()
            df_top['QQQ_CCI_Proxy'] = (df_top['QQQ'] - _ma20_q) / (0.015 * _md20_q + 1e-9) / 100.0

        factor = 0.65

        # 56개 고점 후보 조건들 (기존 49개 + 신규 고점 과열 보조지표 7개)
        top_multi_conditions_list = [
            # 지표개발 반전 19개
            (df_top['QQQ_%B'] * (df_top['HYG_RSI'] / 100) >= 0.75 * factor) & _nb_top,
            ((100 - df_top['FearGreedIndex']) * np.exp(-df_top['TNX_ROC'] * 2) / (df_top['VIX'] + 1e-10) >= 6.0 * factor) & _nb_top,
            (((df_top['FearGreedIndex'] - 50) / 20 + (df_top['QQQ_RSI'] - 50) / 15 + (df_top['QQQ_%B'] - 0.5) / 0.25 - df_top['VIX_Z']) >= 4.0 * factor) & _nb_top,
            ((df_top['QQQ_%B'] >= 0.99 * factor) & (df_top['FearGreedIndex'] >= 94 * factor) & (df_top['VIX'] <= 12 / factor)) & _nb_top,
            ((df_top['QQQ_%B'] >= 1.05 * factor) & (df_top['FearGreedIndex'] >= 93 * factor)) & _nb_top,
            ((df_top['슬로프10일합'] >= 16.5) & (df_top['VIX'] <= 12 / factor) & (df_top['FearGreedIndex'] >= 91 * factor)) & _nb_top,
            ((df_top['슬로프40일합'] >= 31.0) & (df_top['FearGreedIndex'] >= 92 * factor) & (df_top['QQQ_%B'] >= 0.98 * factor)) & _nb_top,
            ((df_top['HYG_RSI'] >= 82 * factor) & (df_top['VIX'] <= 11 / factor)) & _nb_top,
            ((df_top['FearGreedIndex'] >= 92 * factor) & (df_top['VIX'] <= 13 / factor) & (df_top['HYG_RSI'] >= 78 * factor)) & _nb_top,
            ((df_top['슬로프5일합'] >= 12.5) & (df_top['QQQ_RSI'] >= 78 * factor) & (df_top['VIX'] <= 13 / factor)) & _nb_top,
            ((df_top['QQQ_RSI7'] >= 85 * factor) & (df_top['FearGreedIndex'] >= 85 * factor)) & _nb_top,
            ((df_top['QQQ_RSI7'] >= 82 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
            ((df_top['QQQ_RSI7'] >= 80 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
            ((df_top['QQQ_RSI7'] >= 78 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
            ((df_top['VVIX_Z'] <= -2.5 * factor) & (df_top['FearGreedIndex'] >= 85 * factor)) & _nb_top,
            ((df_top['VVIX_Z'] <= -2.0 * factor) & (df_top['FearGreedIndex'] >= 80 * factor)) & _nb_top,
            ((df_top['VVIX_Pct'] <= 0.10 * factor) & (df_top['FearGreedIndex'] >= 90 * factor)) & _nb_top,
            ((df_top['VVIX_Pct'] <= 0.10 * factor) & (df_top['QQQ_RSI7'] >= 78 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'].diff(7) >= 20 * factor) & (df_top['VIX_Pct'] <= 0.15 * factor)) & _nb_top,
            # 적중집중 반전 10개
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 72 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 60 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 6.5 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            (((1000 / (df_top['VIX'] * df_top['VVIX'] + 1e-5)) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 90 * factor) & (df_top['QQQ_RU'] >= 0.25 * factor)) & _nb_top,
            (((1000 / (df_top['VIX'] * df_top['VVIX'] + 1e-5)) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 90 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 65 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 50 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 72 * factor) & (df_top['VVIX_Pct'] <= 0.20 * factor)) & _nb_top,
            ((np.log(np.maximum(-df_top['VVIX_Z'] + 5.0, 1e-5)) * (1 - df_top['VIX_Pct']) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['QQQ_%B'] >= 0.85 * factor)) & _nb_top,
            (((100 - df_top['FearGreedIndex']) * np.exp(-df_top['TNX_ROC'] * 3) <= 15 / factor) & (df_top['QQQ_RSI7'] >= 72 * factor) & (df_top['VIX_Pct'] <= 0.20 * factor)) & _nb_top,
            # 균형집중 반전 10개
            (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 5.5 * factor) & (df_top['FearGreedIndex'] >= 70 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 4.5 * factor) & (df_top['FearGreedIndex'] >= 78 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['QQQ_%B'] >= 0.90 * factor) & (df_top['QQQ_RSI7'] >= 60 * factor) & (df_top['FearGreedIndex'] >= 70 * factor) & (df_top['VIX_Pct'] <= 0.40 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor)) & _nb_top,
            (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 3 >= 2.5 * factor) & (df_top['FGI_Pct'] >= 0.70 * factor)) & _nb_top,
            (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 4 >= 3.0 * factor) & (df_top['FGI_Pct'] >= 0.70 * factor)) & _nb_top,
            ((df_top['QQQ_%B'] >= 0.85 * factor) & (df_top['QQQ_RSI7'] >= 65 * factor) & (df_top['FearGreedIndex'] >= 80 * factor) & (df_top['VIX_Pct'] <= 0.40 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 60 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor) & (df_top['RU_Pct'] >= 0.70 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 70 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor) & (df_top['RU_Pct'] >= 0.40 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.8 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            # 포착집중 반전 10개
            (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 3.5 * factor) & (df_top['FearGreedIndex'] >= 60 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            (((df_top['QQQ_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 4.0 * factor) & (df_top['FearGreedIndex'] >= 55 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['QQQ_%B'] >= 0.75 * factor) & (df_top['QQQ_RSI7'] >= 50 * factor) & (df_top['FearGreedIndex'] >= 60 * factor) & (df_top['VIX_Pct'] <= 0.60 * factor) & (df_top['VVIX_Pct'] <= 0.60 * factor)) & _nb_top,
            (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 2 >= 2.0 * factor) & (df_top['FGI_Pct'] >= 0.65 * factor)) & _nb_top,
            ((df_top['QQQ_%B'] >= 0.80 * factor) & (df_top['QQQ_RSI7'] >= 50 * factor) & (df_top['FearGreedIndex'] >= 55 * factor) & (df_top['VIX_Pct'] <= 0.60 * factor) & (df_top['VVIX_Pct'] <= 0.60 * factor)) & _nb_top,
            (((df_top['QQQ_RSI7'] / 100) + df_top['RU_Pct'] * 2 >= 1.5 * factor) & (df_top['FGI_Pct'] >= 0.65 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 45 * factor) & (df_top['VVIX_Pct'] <= 0.70 * factor) & (df_top['RU_Pct'] >= 0.50 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['QQQ_%B'] >= 50 * factor) & (df_top['VVIX_Pct'] <= 0.70 * factor) & (df_top['RU_Pct'] >= 0.50 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.3 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.5 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['QQQ_RU'] >= 0.30 * factor)) & _nb_top,
            # 신규 과열 보조지표 7개 (총 56지표)
            ((df_top['QQQ_RSI2'] >= 95.0) & (df_top['QQQ_%B'] >= 0.95) & (df_top['FearGreedIndex'] >= 70)) & _nb_top,
            ((df_top['QQQ_StochRSI'] >= 0.98) & (df_top['QQQ_RSI7'] >= 78) & (df_top['VIX_Pct'] <= 0.25)) & _nb_top,
            ((df_top['QQQ_MACD_Hist_Z'] >= 1.8) & (df_top['QQQ_%B'] >= 0.95) & (df_top['FearGreedIndex'] >= 72)) & _nb_top,
            ((df_top['QQQ_ROC10'] >= 5.5) & (df_top['QQQ_RSI'] >= 70) & (df_top['FearGreedIndex'] >= 75)) & _nb_top,
            ((df_top['QQQ_CCI_Proxy'] >= 1.8) & (df_top['VIX_Z'] <= -0.8) & (df_top['FearGreedIndex'] >= 75)) & _nb_top,
            ((df_top['QQQ_%B'] >= 1.02) & (df_top['QQQ_RSI7'] >= 80) & (df_top['VVIX_Pct'] <= 0.25)) & _nb_top,
            ((df_top['슬로프10일합'] >= 16.5) & (df_top['QQQ_RSI7'] >= 78) & (df_top['FearGreedIndex'] >= 72)) & _nb_top,
        ]

        df_top['top_multi_count'] = sum(cond.reindex(df_top.index).fillna(False).astype(int) for cond in top_multi_conditions_list)

        if active_period_days:
            target_date_tm = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_tm = [i for i, d in enumerate(df_top.index) if d >= pd.to_datetime(target_date_tm)]
            initial_x_tm = [detected_tm[0], len(df_top.index) - 1] if detected_tm else None
            if detected_tm:
                qqq_1y_tm = df_top['QQQ'].iloc[detected_tm[0]:]
                qqq_yr_tm = [float(qqq_1y_tm.min()) * 0.95, float(qqq_1y_tm.max()) * 1.05]
            else:
                qqq_yr_tm = [float(df_top['QQQ'].min()) * 0.95, float(df_top['QQQ'].max()) * 1.05]
        else:
            initial_x_tm = None
            qqq_yr_tm = [float(df_top['QQQ'].min()) * 0.95, float(df_top['QQQ'].max()) * 1.05]

        max_qqq_tm = float(df_top['QQQ'].max()) * 1.2

        # 56개 지표 동시 감지 갯수 기반 정수 구간 임계값 산출 (저점 다중지표와 동일 방식, 고유 발생 빈도 보존)
        tm_r, tm_o, tm_y, tm_g, tm_s, tm_n, tm_p = get_7step_quantiles_int(df_top['top_multi_count'], min_val=1)
        _tm_arr = np.zeros(len(df_top), dtype=int)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_r, 1, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_o, 2, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_y, 3, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_g, 4, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_s, 5, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_n, 6, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_p, 7, _tm_arr)
        tm_score = pd.Series(_tm_arr, index=df_top.index)
        _tm_clr = {1:'#D50000', 2:'#EF6C00', 3:'#FBC02D', 4:'#4CAF50', 5:'#81D4FA', 6:'#283593', 7:'#9C27B0'}
        _tm_bounds = {1:(tm_r, tm_o-1), 2:(tm_o, tm_y-1), 3:(tm_y, tm_g-1), 4:(tm_g, tm_s-1), 5:(tm_s, tm_n-1), 6:(tm_n, tm_p-1), 7:(tm_p, 999)}
        def _tm_range_str(st_num):
            _mn, _mx = _tm_bounds.get(st_num, (st_num, st_num))
            return f"{_mn}개 이상" if st_num == 7 else (f"{_mn}개" if _mn == _mx else f"{_mn}~{_mx}개")
        top_cond_map = [
            ((df_top['top_multi_count'] >= tm_r) & (df_top['top_multi_count'] < tm_o), 'rgba(213, 0, 0, 1.0)',   '#D50000', f"56개 고점 지표 중 {_tm_range_str(1)} 동시 감지"),  # 빨간색
            ((df_top['top_multi_count'] >= tm_o) & (df_top['top_multi_count'] < tm_y), 'rgba(239, 108, 0, 1.0)', '#EF6C00', f"56개 고점 지표 중 {_tm_range_str(2)} 동시 감지"),  # 주황색
            ((df_top['top_multi_count'] >= tm_y) & (df_top['top_multi_count'] < tm_g), 'rgba(251, 192, 45, 1.0)','#FBC02D', f"56개 고점 지표 중 {_tm_range_str(3)} 동시 감지"),  # 노란색
            ((df_top['top_multi_count'] >= tm_g) & (df_top['top_multi_count'] < tm_s), 'rgba(76, 175, 80, 1.0)', '#4CAF50', f"56개 고점 지표 중 {_tm_range_str(4)} 동시 감지"),  # 초록색
            ((df_top['top_multi_count'] >= tm_s) & (df_top['top_multi_count'] < tm_n), 'rgba(129, 212, 250, 1.0)','#81D4FA',f"56개 고점 지표 중 {_tm_range_str(5)} 동시 감지"),  # 하늘색
            ((df_top['top_multi_count'] >= tm_n) & (df_top['top_multi_count'] < tm_p), 'rgba(40, 53, 147, 1.0)', '#283593', f"56개 고점 지표 중 {_tm_range_str(6)} 동시 감지"),  # 남색
            ((df_top['top_multi_count'] >= tm_p), 'rgba(156, 39, 176, 1.0)','#9C27B0', f"56개 고점 지표 중 {_tm_range_str(7)} 동시 감지"),  # 보라색
        ]

        # 감지 신호표 (1개 이상 감지된 날 기준)
        df_sig_tm = df_top[tm_score >= 1].sort_index(ascending=False).head(100)
        if not df_sig_tm.empty:
            dates_row_tm = []
            counts_row_tm = []
            for dt, row in df_sig_tm.iterrows():
                cnt = row['top_multi_count']
                sc_tm = int(tm_score.loc[dt]) if dt in tm_score.index else 1
                bg = _tm_clr.get(sc_tm, '#D50000')
                fg = "#FFF"
                dates_row_tm.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")
                counts_row_tm.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{int(cnt)}</td>")

            dates_str_tm = "".join(dates_row_tm)
            counts_str_tm = "".join(counts_row_tm)
            _html_summary_us_high_4_multi = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 56지표 고점 감지 신호 (최근 100개, 저점일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_tm}</tr>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>갯수</th>{counts_str_tm}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_4_multi'] = _html_summary_us_high_4_multi
            st.markdown(_html_summary_us_high_4_multi, unsafe_allow_html=True)

        fig_top_multi = make_subplots(specs=[[{"secondary_y": True}]])
        hd_top_multi = [fmt_date_kor(d) for d in df_top.index]

        add_ma_lines_to_chart(fig_top_multi, df_top, 'QQQ', hd_top_multi, secondary_y=False)
        fig_top_multi.add_trace(go.Scatter(x=hd_top_multi, y=df_top['QQQ'], name=f'{target_asset} 가격', mode='lines+markers',
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'), secondary_y=False)

        # 그래프 막대: top_cond_map의 bar_color 사용 (표와 동일 계열)
        for cond, bar_color, tbl_color, label in top_cond_map:
            fig_top_multi.add_trace(go.Bar(x=hd_top_multi, y=np.where(cond, max_qqq_tm, np.nan), marker_color=bar_color, showlegend=False,  marker_line_width=0.5, marker_line_color='white'
                , hovertemplate=get_color_hover(bar_color, cond)), secondary_y=False)

        fig_top_multi.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        if initial_x_tm:
            fig_top_multi.update_xaxes(range=initial_x_tm, type='category', **crosshair_xaxis())
        else:
            fig_top_multi.update_xaxes(type='category', **crosshair_xaxis())
        fig_top_multi.update_yaxes(range=qqq_yr_tm, **crosshair_yaxis(), secondary_y=False, title_text="")
        fig_top_multi.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)

        fig_top_multi.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_top_multi.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_top_multi.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_top_multi, use_container_width=True, config=COMMON_CONFIG, key="top_tab_multi_chart_v400")

        # 다중지표 고점 검증결과 (저점 다중지표 탭과 동일하게 7단계 구간 통계)
        _tm_min_all = int(df_top.loc[tm_score >= 1, 'top_multi_count'].min()) if (tm_score >= 1).any() else 1
        _tm_min_s5 = int(df_top.loc[tm_score >= 5, 'top_multi_count'].min()) if (tm_score >= 5).any() else 5
        top_multi_verify = {
            f"**[빨강] 1단계 ({_tm_range_str(1)})**": (top_cond_map[0][0], top_cond_map[0][3]),
            f"**[주황] 2단계 ({_tm_range_str(2)})**": (top_cond_map[1][0], top_cond_map[1][3]),
            f"**[노랑] 3단계 ({_tm_range_str(3)})**": (top_cond_map[2][0], top_cond_map[2][3]),
            f"**[초록] 4단계 ({_tm_range_str(4)})**": (top_cond_map[3][0], top_cond_map[3][3]),
            f"**[하늘] 5단계 ({_tm_range_str(5)})**": (top_cond_map[4][0], top_cond_map[4][3]),
            f"**[남색] 6단계 ({_tm_range_str(6)})**": (top_cond_map[5][0], top_cond_map[5][3]),
            f"**[보라] 7단계 ({_tm_range_str(7)})**": (top_cond_map[6][0], top_cond_map[6][3]),
            f"**종합감지(1단계이상)**": (tm_score >= 1, f"56개 고점 지표 중 {_tm_min_all}개 이상 동시 감지 (1단계 이상)"),
            f"**강력돌파(5단계이상)**": (tm_score >= 5, f"56개 고점 지표 중 {_tm_min_s5}개 이상 동시 감지 (5~7단계)"),
    }
        stats_top_multi = calculate_top_stats(df_top, target_asset, top_multi_verify)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_multi, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")

    # ── 소분류 5: 통합지표 고점 ──
    with top_sub_tabs[5]:
        _not_bottom_unified = ~df.get('c_or_final', pd.Series(False, index=df.index)).fillna(False)
        _nb_top2 = _not_bottom_unified.reindex(df_top.index).fillna(True) & top_ma_valid.reindex(df_top.index).fillna(False)

        # 후보1: 과열 에너지 공식 (80회 이하 최적화)
        energy_top = (df_top['FearGreedIndex']/100) * df_top['QQQ_%B'] * (df_top['QQQ_RSI7']/100)
        c_top_1 = ((energy_top >= 0.63) & (df_top['VIX_Pct'] <= 0.15)) & _nb_top2

        # 후보2: RSI 다이버전스 + Rally-Up 복합 (80회 이하 최적화)
        c_top_2 = ((df_top['RSI_Div']) & (df_top['QQQ_RU'] >= 0.50) & (df_top['SKEW'] >= 140) & (df_top['VIX_Pct'] <= 0.15)) & _nb_top2

        # 후보3: MACD 전환 + %B 과매수 + VIX 안일 (80회 이하 최적화)
        c_top_3 = ((df_top['MACD_Hist'].diff() < 0) & (df_top['MACD_Hist'] > 0) & (df_top['QQQ_%B'] >= 0.95) & (df_top['VIX_Pct'] <= 0.15)) & _nb_top2

        # 후보4: SKEW 급등 + VIX 저위 + RSI7 과매수 (80회 이하 최적화)
        c_top_4 = ((df_top['SKEW'] >= 140) & (df_top['VIX'] <= 14.5) & (df_top['QQQ_RSI7'] >= 90)) & _nb_top2

        # 후보5: 통합 (OR)
        c_top_all = c_top_1 | c_top_2 | c_top_3 | c_top_4

        # 감지 신호표
        triggered_dates_top = df_top[c_top_all].index.sort_values(ascending=False)
        recent_100_top = triggered_dates_top[:100]
        if len(recent_100_top) > 0:
            dates_row_top = ""
            for dt in recent_100_top:
                cnt = int(c_top_1.loc[dt]) + int(c_top_2.loc[dt]) + int(c_top_3.loc[dt]) + int(c_top_4.loc[dt])
                bg = '#9C27B0'
                fg = '#FFF'
                dates_row_top += f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>"

            dates_str_tu = dates_row_top
            _html_summary_us_high_5_unified = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 4대 통합 고점 감지 신호 (최근 100개, 저점일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_tu}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_5_unified'] = _html_summary_us_high_5_unified
            st.markdown(_html_summary_us_high_5_unified, unsafe_allow_html=True)
            st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)

        # 차트
        df_top_plot = df_top.copy()
        initial_x_tt = None
        qqq_yr_tt = None
        if not df_top_plot.empty:
            if active_period_days:
                target_date_tt = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                detected_indices = [i for i, d in enumerate(df_top_plot.index) if d >= target_date_tt]
                if detected_indices:
                    initial_x_tt = [detected_indices[0], len(df_top_plot) - 1]
                    sub_q = df_top_plot['QQQ'].iloc[detected_indices[0]:]
                    qqq_yr_tt = [float(sub_q.min()) * 0.95, float(sub_q.max()) * 1.05]
            if qqq_yr_tt is None:
                qqq_yr_tt = [float(df_top_plot['QQQ'].min()) * 0.95, float(df_top_plot['QQQ'].max()) * 1.05]

            fig_top_final = make_subplots(specs=[[{"secondary_y": True}]])
            hd_top_final = [fmt_date_kor(d) for d in df_top_plot.index]

            add_ma_lines_to_chart(fig_top_final, df_top_plot, 'QQQ', hd_top_final, secondary_y=False)
            fig_top_final.add_trace(go.Scatter(
                x=hd_top_final, y=df_top_plot['QQQ'], name=f'{target_asset} 가격', mode='lines+markers',
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
            ), secondary_y=False)

            fig_top_final.add_trace(go.Bar(x=hd_top_final, y=np.where(c_top_all.reindex(df_top_plot.index), (qqq_yr_tt[1] if qqq_yr_tt else 600), np.nan), name='통합 고점 감지 (OR)',
                marker_color='rgba(156, 39, 176, 1.0)',
                marker_line_width=0.5, marker_line_color='white',
                hovertemplate=get_color_hover('rgba(156, 39, 176, 1.0)', (c_top_all.reindex(df_top_plot.index).astype(int).values * (qqq_yr_tt[1] if qqq_yr_tt else 600) > 0))), secondary_y=False)

            fig_top_final.update_layout(**COMMON_LAYOUT, height=480, margin=dict(l=0,r=65,t=10,b=10), showlegend=False)
            fig_top_final.update_xaxes(type='category', categoryorder='array', categoryarray=hd_top_final, **crosshair_xaxis())
            if initial_x_tt:
                fig_top_final.update_xaxes(range=initial_x_tt)
            fig_top_final.update_yaxes(title_text="", range=qqq_yr_tt, **crosshair_yaxis(), secondary_y=False)
            fig_top_final.update_yaxes(range=[0, 1.2], showticklabels=False, showgrid=False, secondary_y=True)

            fig_top_final.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_final.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_final.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_top_final, use_container_width=True, config=COMMON_CONFIG, key="top_tab_final_chart_v400")

            # 통합지표 고점 검증결과 표
            top_final_conditions = {
                "**최종 4대 통합 고점지표 (OR)**": (c_top_all, '4대 고점 조건 중 1개 이상 충족 (저점일 및 10~70MA 하회 제외)'),
                "1. 과열 에너지 공식": (c_top_1, '과열에너지((FGI/100)*%B*(RSI7/100)) >= 0.63 & VIX_Pct <= 0.15'),
                "2. RSI 다이버전스 + RU 복합": (c_top_2, '20일 신고가 RSI7 하락다이버전스 & RU >= 50% & SKEW >= 140 & VIX_Pct <= 0.15'),
                "3. MACD 데드크로스 전환 + %B 과열": (c_top_3, 'MACD_Hist 양수 하락전환 & %B >= 0.95 & VIX_Pct <= 0.15'),
                "4. SKEW 블랙스완 + VIX 안일 + RSI7 극과열": (c_top_4, 'SKEW >= 140 & VIX <= 14.5 & RSI7 >= 90'),
        }
            stats_top_final = calculate_top_stats(df_top, target_asset, top_final_conditions)
            render_top_stats_table(stats_top_final, f"통합 고점지표 검증 결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")

    # ── 소분류 3: 기울기합 고점 ──
    with top_sub_tabs[3]:
        SLOPE_TOP_CHARTS_TEST = [
        (2, 10, '테스트_슬로프10일합', 17.1),
        (3, 20, '테스트_슬로프20일합', 28.1),
        (4, 30, '테스트_슬로프30일합', 29.5),
        (5, 40, '테스트_슬로프40일합', 36.6),
        (6, 50, '테스트_슬로프50일합', 43.3),
        (7, 60, '테스트_슬로프60일합', 48.8),
        (8, 70, '테스트_슬로프70일합', 64.2),
    ]

        # 동시 감지 갯수 계산 및 저장 (저점일 및 10~70일선 하회 제외, 1~3단계 단기 과열 필터 적용)
        _not_bottom_angle = (~df.get('qqq_bottom_angle_flag', pd.Series(False, index=df.index)).fillna(False)) & top_ma_valid
        _raw_top_ang = sum(((df[sfc] >= thresh) & _not_bottom_angle).astype(int) for _, _, sfc, thresh in SLOPE_TOP_CHARTS_TEST if sfc in df.columns)
        top_angle_detect_count = pd.Series(np.where(
            ((_raw_top_ang == 1) & (df['QQQ_RSI7'] >= 84.2)) |
            ((_raw_top_ang == 2) & (df['QQQ_RSI7'] >= 76.6)) |
            ((_raw_top_ang == 3) & (df['QQQ_RSI7'] >= 65.4)) |
            (_raw_top_ang >= 4), _raw_top_ang, 0), index=df.index)
        df['top_angle_detect_count'] = top_angle_detect_count
# 상한 돌파 신호 감지표 (저점일 제외, 1~3단계 단기 과열 필터 적용)
        all_top_ang = []
        for _, days_t, sfc, thresh in SLOPE_TOP_CHARTS_TEST:
            if sfc in df.columns:
                _cond_ang = (df[sfc] >= thresh) & _not_bottom_angle
                all_top_ang.extend(df[_cond_ang].index.tolist())
        dc_top_ang = Counter(all_top_ang)
        parent_dates_sl_test = [dt for dt in sorted(list(set(all_top_ang)), reverse=True) if df.loc[dt, 'top_angle_detect_count'] >= 1]

        # 7단계 기울기합 동시 감지 갯수 단계 (1~7개 고정)
        sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

        if parent_dates_sl_test:
            r100_sl_test = parent_dates_sl_test[:100]
            dates_row_sl_test = []
            counts_row_sl_test = []
            for dt in r100_sl_test:
                cnt = dc_top_ang.get(dt, 1)
                bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
                fg = "#FFF"
                dates_row_sl_test.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

                detected_items = []
                for _, days, sc_col, th in SLOPE_TOP_CHARTS_TEST:
                    if sc_col in df.columns and dt in df.index and df.loc[dt, sc_col] >= th:
                        val_diff_pct = (df.loc[dt, sc_col] - th) / th
                        if 0.0 <= val_diff_pct <= 0.40:
                            color = '#4CAF50'
                        elif 0.40 < val_diff_pct <= 0.60:
                            color = '#FBC02D'
                        elif 0.60 < val_diff_pct <= 0.80:
                            color = '#D50000'
                        else:
                            color = '#595959'
                        detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
                    else:
                        detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")

                val_str = "<br>".join(detected_items)
                counts_row_sl_test.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")

            dates_str_ush3 = "".join(dates_row_sl_test)
            counts_str_ush3 = "".join(counts_row_sl_test)
            _html_ush3 = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 고점 과열 감지 날짜 (최근 100개, 저점 감지일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_ush3}</tr>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>감지</th>{counts_str_ush3}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_3_slope_angle'] = _html_ush3
            st.markdown(_html_ush3, unsafe_allow_html=True)

        hd_df_test = [fmt_date_kor(d) for d in df.index]

        bottom_slope_options_test = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
        selected_slopes_test = ["슬로프통합"]

        if not selected_slopes_test:
            st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
        else:
            num_charts_test = len(selected_slopes_test)
            fig_top_sl_test = make_subplots(rows=num_charts_test, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(480, num_charts_test * 480), 4) if num_charts_test > 1 else 0.0),
                subplot_titles=tuple(selected_slopes_test),
                specs=[[{"secondary_y": True}]]*num_charts_test)

            chart_info_map_test = {
                10: ('테스트_슬로프10일합', 17.1),
                20: ('테스트_슬로프20일합', 28.1),
                30: ('테스트_슬로프30일합', 29.5),
                40: ('테스트_슬로프40일합', 36.6),
                50: ('테스트_슬로프50일합', 43.3),
                60: ('테스트_슬로프60일합', 48.8),
                70: ('테스트_슬로프70일합', 64.2),
        }

            for idx, choice in enumerate(selected_slopes_test):
                row_i = idx + 1
                sf = (idx == 0)

                if choice == "슬로프통합":
                    add_ma_lines_to_chart(fig_top_sl_test, df, 'QQQ', hd_df_test, row=row_i, col=1, secondary_y=False)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)

                    detect_levels_test = [
                        ((df['top_angle_detect_count'] >= sl_r) & (df['top_angle_detect_count'] < sl_o), 'rgba(213, 0, 0, 1.0)'),
                        ((df['top_angle_detect_count'] >= sl_o) & (df['top_angle_detect_count'] < sl_y), 'rgba(239, 108, 0, 1.0)'),
                        ((df['top_angle_detect_count'] >= sl_y) & (df['top_angle_detect_count'] < sl_g), 'rgba(251, 192, 45, 1.0)'),
                        ((df['top_angle_detect_count'] >= sl_g) & (df['top_angle_detect_count'] < sl_s), 'rgba(76, 175, 80, 1.0)'),
                        ((df['top_angle_detect_count'] >= sl_s) & (df['top_angle_detect_count'] < sl_n), 'rgba(129, 212, 250, 1.0)'),
                        ((df['top_angle_detect_count'] >= sl_n) & (df['top_angle_detect_count'] < sl_p), 'rgba(40, 53, 147, 1.0)'),
                        ((df['top_angle_detect_count'] >= sl_p), 'rgba(156, 39, 176, 1.0)'),
                    ]
                    for cond_bar, bar_color in detect_levels_test:
                        fig_top_sl_test.add_trace(go.Bar(x=hd_df_test, y=np.where(cond_bar, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False, marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

                else:
                    days = int(choice.replace("일합", ""))
                    sc, thresh = chart_info_map_test[days]

                    add_ma_lines_to_chart(fig_top_sl_test, df, 'QQQ', hd_df_test, row=row_i, col=1, secondary_y=False)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=df['QQQ'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='qqq',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=df[sc],name=f'테스트 슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'테스트슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=[thresh]*len(hd_df_test),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                    diff_pct = (df[sc] - thresh) / abs(thresh)
                    top_cond_vals = [
                        (((diff_pct >= 0.0) & (diff_pct <= 0.40)) & _not_bottom_angle, 'rgba(76, 175, 80, 1.0)'),
                        (((diff_pct > 0.40) & (diff_pct <= 0.60)) & _not_bottom_angle, 'rgba(251, 192, 45, 1.0)'),
                        (((diff_pct > 0.60) & (diff_pct <= 0.80)) & _not_bottom_angle, 'rgba(213, 0, 0, 1.0)'),
                        ((diff_pct > 0.80) & _not_bottom_angle, 'rgba(0, 0, 0, 0.5)'),
                    ]
                    for tc, tfc in top_cond_vals:
                        fig_top_sl_test.add_trace(go.Bar(x=hd_df_test, y=np.where(tc, float(df['QQQ'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

            if active_period_days:
                target_date_tsl_test = datetime.date.today() - datetime.timedelta(days=active_period_days)
                detected_tsl_test = [i for i, d in enumerate(df.index) if d >= pd.to_datetime(target_date_tsl_test)]
                initial_x_tsl_test = [detected_tsl_test[0], len(hd_df_test) - 1] if detected_tsl_test else None
                if detected_tsl_test:
                    qqq_1y_tsl_test = df['QQQ'].iloc[detected_tsl_test[0]:]
                    qmin_tsl_test, qmax_tsl_test = float(qqq_1y_tsl_test.min()), float(qqq_1y_tsl_test.max())
                else:
                    qmin_tsl_test, qmax_tsl_test = float(df['QQQ'].min()), float(df['QQQ'].max())
            else:
                initial_x_tsl_test = None
                qmin_tsl_test, qmax_tsl_test = float(df['QQQ'].min()), float(df['QQQ'].max())

            chart_height_test = max(480, num_charts_test * 480)
            layout_params_tsl_test = COMMON_LAYOUT.copy()
            layout_params_tsl_test.pop('shapes', None)

            shapes_test = []
            for idx in range(num_charts_test):
                y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
        # rect shape removed

            fig_top_sl_test.update_layout(**layout_params_tsl_test, height=chart_height_test, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes_test)

            for idx, choice in enumerate(selected_slopes_test):
                row_i = idx + 1
                fig_top_sl_test.update_yaxes(range=[qmin_tsl_test*0.95,qmax_tsl_test*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
                if choice == "슬로프통합":
                    fig_top_sl_test.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
                else:
                    fig_top_sl_test.update_yaxes(range=[-180,250],tick0=-180,dtick=30,**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)

            if initial_x_tsl_test:
                fig_top_sl_test.update_xaxes(range=initial_x_tsl_test, type='category', **crosshair_xaxis())
            else:
                fig_top_sl_test.update_xaxes(type='category', **crosshair_xaxis())
            fig_top_sl_test.update_annotations(font_size=10, yshift=8, yanchor='bottom')

            fig_top_sl_test.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl_test.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl_test.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_top_sl_test, use_container_width=True, config=COMMON_CONFIG, key="top_tab_slope_test_chart_v400")

        # 슬로프합 고점 검증결과 표
        slope_top_conditions_test = {
            "**10일합 상한돌파**": ((df['테스트_슬로프10일합'] >= 17.1) & _not_bottom_angle, "테스트_슬로프10일합 ≥ 17.1"),
            "**20일합 상한돌파**": ((df['테스트_슬로프20일합'] >= 28.1) & _not_bottom_angle, "테스트_슬로프20일합 ≥ 28.1"),
            "**30일합 상한돌파**": ((df['테스트_슬로프30일합'] >= 29.5) & _not_bottom_angle, "테스트_슬로프30일합 ≥ 29.5"),
            "**40일합 상한돌파**": ((df['테스트_슬로프40일합'] >= 36.6) & _not_bottom_angle, "테스트_슬로프40일합 ≥ 36.6"),
            "**50일합 상한돌파**": ((df['테스트_슬로프50일합'] >= 43.3) & _not_bottom_angle, "테스트_슬로프50일합 ≥ 43.3"),
            "**60일합 상한돌파**": ((df['테스트_슬로프60일합'] >= 48.8) & _not_bottom_angle, "테스트_슬로프60일합 ≥ 48.8"),
            "**70일합 상한돌파**": ((df['테스트_슬로프70일합'] >= 64.2) & _not_bottom_angle, "테스트_슬로프70일합 ≥ 64.2"),
            "**슬로프합 고점 종합**": (
            ((df['테스트_슬로프10일합'] >= 17.1) | (df['테스트_슬로프20일합'] >= 28.1) | (df['테스트_슬로프30일합'] >= 29.5) | (df['테스트_슬로프40일합'] >= 36.6) | (df['테스트_슬로프50일합'] >= 43.3) | (df['테스트_슬로프60일합'] >= 48.8) | (df['테스트_슬로프70일합'] >= 64.2)) & _not_bottom_angle,
                "1개 이상 상한선 돌파 (저점일 및 10~70MA 하회 제외)"
            ),
            "**슬로프합 고점 강력**": (
                (((df['테스트_슬로프10일합'] >= 17.1).astype(int) + 
                  (df['테스트_슬로프20일합'] >= 28.1).astype(int) + 
                  (df['테스트_슬로프30일합'] >= 29.5).astype(int) + 
                  (df['테스트_슬로프40일합'] >= 36.6).astype(int) + 
                  (df['테스트_슬로프50일합'] >= 43.3).astype(int) + 
                  (df['테스트_슬로프60일합'] >= 48.8).astype(int) + 
                  (df['테스트_슬로프70일합'] >= 64.2).astype(int)) >= 4) & _not_bottom_angle,
                "4개 이상 상한선 동시 돌파 (저점일 및 10~70MA 하회 제외)"
            )
    }
        # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (QQQ 고점 기울기합 기준)
        slope_multi_conditions_us_test = {
            f"**[보라] 7단계 ({sl_p}개 이상)**": (df['top_angle_detect_count'] >= sl_p, f"동시 감지 {sl_p}개 이상"),
            f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df['top_angle_detect_count'] >= sl_n) & (df['top_angle_detect_count'] < sl_p), f"동시 감지 {sl_n}~{sl_p-1}개"),
            f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df['top_angle_detect_count'] >= sl_s) & (df['top_angle_detect_count'] < sl_n), f"동시 감지 {sl_s}~{sl_n-1}개"),
            f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df['top_angle_detect_count'] >= sl_g) & (df['top_angle_detect_count'] < sl_s), f"동시 감지 {sl_g}~{sl_s-1}개"),
            f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df['top_angle_detect_count'] >= sl_y) & (df['top_angle_detect_count'] < sl_g), f"동시 감지 {sl_y}개 & RSI7 >= 65.4"),
            f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df['top_angle_detect_count'] >= sl_o) & (df['top_angle_detect_count'] < sl_y), f"동시 감지 {sl_o}개 & RSI7 >= 76.6"),
            f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df['top_angle_detect_count'] >= sl_r) & (df['top_angle_detect_count'] < sl_o), f"동시 감지 {sl_r}개 & RSI7 >= 84.2"),
        "**종합감지(1단계이상)**": (df['top_angle_detect_count'] >= sl_r, f"동시 감지 {sl_r}개 이상"),
            f"**강력돌파(5단계이상)**": (df['top_angle_detect_count'] >= sl_s, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
        stats_top_sl_multi_test = calculate_top_stats(df, target_asset, slope_multi_conditions_us_test)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_sl_multi_test, f"고점 지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")
        stats_top_sl_test = calculate_top_stats(df, target_asset, slope_top_conditions_test)
        render_top_stats_table(stats_top_sl_test, f"기울기합 고점 검증결과 통계 ({target_asset} 고점 대비)")


    # ── 7대지표 탭 (QQQ 고점 7대지표, 기존 7개 탭 연동) ──
    with top_sub_tabs[0]:
        # ── QQQ 고점 7대지표 (QQQ 저점 7대지표와 100% 동일한 구조: 1번 갯수별 신호 / 2번 점수합산 49점 만점 신호) ──
        score_top_panic = np.where(top_ma_valid, df['fv5_slope_detect_count'].fillna(0).astype(int).clip(0, 7), 0)
        is_top_panic = (score_top_panic >= 1)

        score_top_slope = np.where(top_ma_valid, df['top_slope_detect_count'].fillna(0).astype(int).clip(0, 7), 0)
        is_top_slope = (score_top_slope >= 1)

        score_top_angle = np.where(top_ma_valid, df['top_angle_detect_count'].fillna(0).astype(int).clip(0, 7), 0)
        is_top_angle = (score_top_angle >= 1)

        _tmc = df_top['top_multi_count'].reindex(df.index).fillna(0).astype(int)
        _sc_tm = np.zeros(len(df), dtype=int)
        _sc_tm = np.where(_tmc >= tm_r, 1, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_o, 2, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_y, 3, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_g, 4, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_s, 5, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_n, 6, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_p, 7, _sc_tm)
        score_top_multi = np.where(top_ma_valid, _sc_tm, 0)
        is_top_multi = (score_top_multi >= 1)

        is_top_unified = ((c_top_all.reindex(df.index).fillna(False).astype(bool)) if 'c_top_all' in locals() else pd.Series(False, index=df.index)) & top_ma_valid
        score_top_unified = np.where(is_top_unified, 7, 0)

        is_top_gamma_single = (df['GammaPutCall_Top_Signal'].fillna(False).astype(bool) if 'GammaPutCall_Top_Signal' in df.columns else pd.Series(False, index=df.index)) & top_ma_valid
        score_top_gamma_single = np.where(top_ma_valid, df['GammaPutCall_Top_Score'].fillna(0).astype(int), 0) if 'GammaPutCall_Top_Score' in df.columns else np.where(is_top_gamma_single, 7, 0)

        is_top_gamma_hybrid = (df['Hybrid_Top_Signal'].fillna(False).astype(bool) if 'Hybrid_Top_Signal' in df.columns else pd.Series(False, index=df.index)) & top_ma_valid
        score_top_gamma_hybrid = np.where(top_ma_valid, df['Hybrid_Top_Score'].fillna(0).astype(int), 0) if 'Hybrid_Top_Score' in df.columns else np.where(is_top_gamma_hybrid, 7, 0)

        count_u2 = (
            is_top_panic.astype(int) +
            is_top_slope.astype(int) +
            is_top_angle.astype(int) +
            is_top_multi.astype(int) +
            is_top_unified.astype(int) +
            is_top_gamma_single.astype(int) +
            is_top_gamma_hybrid.astype(int)
        ) * top_ma_valid.astype(int)
        df['top_total_detected_count'] = count_u2

        total_score_u2 = (
            score_top_panic +
            score_top_slope +
            score_top_angle +
            score_top_multi +
            score_top_unified +
            score_top_gamma_single +
            score_top_gamma_hybrid
        ) * top_ma_valid.astype(int)
        df['top_total_score_sum'] = total_score_u2

        TH_SIG_T7 = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"
        TD_SIG_T7 = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

        # ══════════════════════════════════════════════════════════
        # 1. 1번 차트 : 7개 미국고점 지표 감지 갯수별 시각화 (빨주노초하남보)
        # ══════════════════════════════════════════════════════════
        st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 1. 미국고점 7대 지표 감지 갯수별 신호 (빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

        count_color_map_top = [
            (df['top_total_detected_count'] == 1, '#D50000', 'rgba(213, 0, 0, 1.0)', '1개 감지 (빨강)'),
            (df['top_total_detected_count'] == 2, '#EF6C00', 'rgba(239, 108, 0, 1.0)', '2개 감지 (주황)'),
            (df['top_total_detected_count'] == 3, '#FBC02D', 'rgba(251, 192, 45, 1.0)', '3개 감지 (노랑)'),
            (df['top_total_detected_count'] == 4, '#4CAF50', 'rgba(76, 175, 80, 1.0)', '4개 감지 (초록)'),
            (df['top_total_detected_count'] == 5, '#81D4FA', 'rgba(129, 212, 250, 1.0)', '5개 감지 (하늘)'),
            (df['top_total_detected_count'] == 6, '#283593', 'rgba(40, 53, 147, 1.0)', '6개 감지 (남색)'),
            (df['top_total_detected_count'] >= 7, '#9C27B0', 'rgba(156, 39, 176, 1.0)', '7개 감지 (보라)'),
        ]

        sig_dates_t1 = df[df['top_total_detected_count'] >= 1].index.sort_values(ascending=False)[:100]
        if len(sig_dates_t1) > 0:
            dates_row_t1 = []
            counts_row_t1 = []
            cnt_color_dict_t = {1: '#D50000', 2: '#EF6C00', 3: '#FBC02D', 4: '#4CAF50', 5: '#81D4FA', 6: '#283593', 7: '#9C27B0'}
            for dt in sig_dates_t1:
                cnt_v = int(df.loc[dt, 'top_total_detected_count'])
                bg_col = cnt_color_dict_t.get(cnt_v, '#9C27B0')
                dates_row_t1.append(f"<td style='background:{bg_col};color:white;font-weight:bold;{TD_SIG_T7}'>{fmt_date_kor(dt)}</td>")
                counts_row_t1.append(f"<td style='color:{bg_col};font-weight:bold;{TD_SIG_T7}'>{cnt_v}개</td>")

            table_html_t1 = f"""
            <div style='margin-bottom:0.2rem;'>
            <span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 7대 고점 지표 동시 감지 갯수 신호 (최근 100개)</span>
            <div style='overflow-x:auto;margin-top:3px;'>
            <table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>
            <tbody>
            <tr><th style='{TH_SIG_T7}'>날짜</th>{"".join(dates_row_t1)}</tr>
            <tr><th style='{TH_SIG_T7}'>갯수</th>{"".join(counts_row_t1)}</tr>
            </tbody>
            </table></div></div>
            """
            st.markdown(table_html_t1, unsafe_allow_html=True)

        fig_c = make_subplots(specs=[[{"secondary_y": True}]])
        add_ma_lines_to_chart(fig_c, df_test, 'QQQ', hd, secondary_y=False)
        fig_c.add_trace(go.Scatter(
            x=hd, y=df_test['QQQ'], name=target_asset, mode='lines+markers',
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
        ), secondary_y=False)

        for cond_c, hex_c, rgba_c, lbl in count_color_map_top:
            fig_c.add_trace(go.Bar(
                x=hd, y=np.where(cond_c, bg_height, np.nan),
                name=lbl, marker_color=rgba_c, showlegend=False,
                marker_line_width=0.5, marker_line_color='white',
                hovertemplate=get_color_hover(rgba_c, cond_c)
            ), secondary_y=False)

        fig_c.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        fig_c.update_xaxes(type='category', range=[start_idx, end_idx], **crosshair_xaxis())
        fig_c.update_yaxes(range=[qmin * 0.95, qmax * 1.05], **crosshair_yaxis(), secondary_y=False)
        fig_c.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
        fig_c.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_c.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_c.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_c, use_container_width=True, config=COMMON_CONFIG, key="tab_test_top_count_chart_v480_qqq")

        conds_dict_c = {
            "**[빨강] 1단계 (1개 지표 감지)**": (df['top_total_detected_count'] == 1, "7대 지표 중 1개 감지"),
            "**[주황] 2단계 (2개 동시 감지)**": (df['top_total_detected_count'] == 2, "7대 지표 중 2개 동시 감지"),
            "**[노랑] 3단계 (3개 동시 감지)**": (df['top_total_detected_count'] == 3, "7대 지표 중 3개 동시 감지"),
            "**[초록] 4단계 (4개 동시 감지)**": (df['top_total_detected_count'] == 4, "7대 지표 중 4개 동시 감지"),
            "**[하늘] 5단계 (5개 동시 감지)**": (df['top_total_detected_count'] == 5, "7대 지표 중 5개 동시 감지"),
            "**[남색] 6단계 (6개 동시 감지)**": (df['top_total_detected_count'] == 6, "7대 지표 중 6개 동시 감지"),
            "**[보라] 7단계 (7개 모두 감지)**": (df['top_total_detected_count'] >= 7, "7대 지표 7개 모두 동시 감지"),
            "**갯수 종합 감지 (1개 이상)**": (df['top_total_detected_count'] >= 1, "7대 지표 중 1개 이상 감지"),
            "**갯수 강력 감지 (5개 이상)**": (df['top_total_detected_count'] >= 5, "7대 지표 중 5개 이상 동시 감지"),
        }
        stats_df_c = calculate_top_stats(df, target_asset, conds_dict_c)
        render_stats_table(stats_df_c, f"1번 차트: 7대 고점 지표 갯수별 검증결과 ({target_asset} 고점 대비 실시간 자동 업데이트)", target_type="고점")

        st.markdown("<hr style='margin:16px 0;border:0;border-top:1px solid #ddd;'>", unsafe_allow_html=True)

        # ══════════════════════════════════════════════════════════
        # 2. 2번 차트 : 7개 지표 색깔별 점수합산 신호 (1~49점 -> 빨주노초하남보)
        # ══════════════════════════════════════════════════════════
        st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 2. 미국고점 7대 지표 색깔별 점수합산 신호 (총합 49점 만점 ➔ 빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

        th_r, th_o, th_y, th_g, th_s, th_n, th_p = get_7step_quantiles_int(df['top_total_score_sum'], min_val=1)
        score_color_map_top = [
            ((df['top_total_score_sum'] >= th_r) & (df['top_total_score_sum'] < th_o), '#D50000', 'rgba(213, 0, 0, 1.0)', f'1단계: {th_r}~{th_o-1}점 (빨강)'),
            ((df['top_total_score_sum'] >= th_o) & (df['top_total_score_sum'] < th_y), '#EF6C00', 'rgba(239, 108, 0, 1.0)', f'2단계: {th_o}~{th_y-1}점 (주황)'),
            ((df['top_total_score_sum'] >= th_y) & (df['top_total_score_sum'] < th_g), '#FBC02D', 'rgba(251, 192, 45, 1.0)', f'3단계: {th_y}~{th_g-1}점 (노랑)'),
            ((df['top_total_score_sum'] >= th_g) & (df['top_total_score_sum'] < th_s), '#4CAF50', 'rgba(76, 175, 80, 1.0)', f'4단계: {th_g}~{th_s-1}점 (초록)'),
            ((df['top_total_score_sum'] >= th_s) & (df['top_total_score_sum'] < th_n), '#81D4FA', 'rgba(129, 212, 250, 1.0)', f'5단계: {th_s}~{th_n-1}점 (하늘)'),
            ((df['top_total_score_sum'] >= th_n) & (df['top_total_score_sum'] < th_p), '#283593', 'rgba(40, 53, 147, 1.0)', f'6단계: {th_n}~{th_p-1}점 (남색)'),
            ((df['top_total_score_sum'] >= th_p), '#9C27B0', 'rgba(156, 39, 176, 1.0)', f'7단계: {th_p}점 이상 (보라)'),
        ]

        sig_dates_t2 = df[df['top_total_score_sum'] >= th_r].index.sort_values(ascending=False)[:100]
        if len(sig_dates_t2) > 0:
            dates_row_t2 = []
            scores_row_t2 = []
            for dt in sig_dates_t2:
                sc_v = int(df.loc[dt, 'top_total_score_sum'])
                if sc_v >= th_p: bg_col = '#9C27B0'
                elif sc_v >= th_n: bg_col = '#283593'
                elif sc_v >= th_s: bg_col = '#81D4FA'
                elif sc_v >= th_g: bg_col = '#4CAF50'
                elif sc_v >= th_y: bg_col = '#FBC02D'
                elif sc_v >= th_o: bg_col = '#EF6C00'
                else: bg_col = '#D50000'
                dates_row_t2.append(f"<td style='background:{bg_col};color:white;font-weight:bold;{TD_SIG_T7}'>{fmt_date_kor(dt)}</td>")
                scores_row_t2.append(f"<td style='color:{bg_col};font-weight:bold;{TD_SIG_T7}'>{sc_v}점</td>")

            table_html_t2 = f"""
            <div style='margin-bottom:0.2rem;'>
            <span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 7대 고점 지표 합산 점수(1~49점) 신호 (최근 100개)</span>
            <div style='overflow-x:auto;margin-top:3px;'>
            <table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>
            <tbody>
            <tr><th style='{TH_SIG_T7}'>날짜</th>{"".join(dates_row_t2)}</tr>
            <tr><th style='{TH_SIG_T7}'>점수</th>{"".join(scores_row_t2)}</tr>
            </tbody>
            </table></div></div>
            """
            st.markdown(table_html_t2, unsafe_allow_html=True)

        fig_s = make_subplots(specs=[[{"secondary_y": True}]])
        add_ma_lines_to_chart(fig_s, df_test, 'QQQ', hd, secondary_y=False)
        fig_s.add_trace(go.Scatter(
            x=hd, y=df_test['QQQ'], name=target_asset, mode='lines+markers',
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
        ), secondary_y=False)

        for cond_s, hex_s, rgba_s, lbl_s in score_color_map_top:
            fig_s.add_trace(go.Bar(
                x=hd, y=np.where(cond_s, bg_height, np.nan),
                name=lbl_s, marker_color=rgba_s, showlegend=False,
                marker_line_width=0.5, marker_line_color='white',
                hovertemplate=get_color_hover(rgba_s, cond_s)
            ), secondary_y=False)

        fig_s.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        fig_s.update_xaxes(type='category', range=[start_idx, end_idx], **crosshair_xaxis())
        fig_s.update_yaxes(range=[qmin * 0.95, qmax * 1.05], **crosshair_yaxis(), secondary_y=False)
        fig_s.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
        fig_s.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_s.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_s.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_s, use_container_width=True, config=COMMON_CONFIG, key="tab_test_top_score_chart_v480_qqq")

        conds_dict_s = {
            f"**[빨강] 1단계 ({th_r}~{th_o-1}점)**": ((df['top_total_score_sum'] >= th_r) & (df['top_total_score_sum'] < th_o), f"합산 점수 {th_r}~{th_o-1}점 (단독 감지)"),
            f"**[주황] 2단계 ({th_o}~{th_y-1}점)**": ((df['top_total_score_sum'] >= th_o) & (df['top_total_score_sum'] < th_y), f"합산 점수 {th_o}~{th_y-1}점 (단독 감지)"),
            f"**[노랑] 3단계 ({th_y}~{th_g-1}점)**": ((df['top_total_score_sum'] >= th_y) & (df['top_total_score_sum'] < th_g), f"합산 점수 {th_y}~{th_g-1}점 (단독 감지)"),
            f"**[초록] 4단계 ({th_g}~{th_s-1}점)**": ((df['top_total_score_sum'] >= th_g) & (df['top_total_score_sum'] < th_s), f"합산 점수 {th_g}~{th_s-1}점 (단독 감지)"),
            f"**[하늘] 5단계 ({th_s}~{th_n-1}점)**": ((df['top_total_score_sum'] >= th_s) & (df['top_total_score_sum'] < th_n), f"합산 점수 {th_s}~{th_n-1}점 (단독 감지)"),
            f"**[남색] 6단계 ({th_n}~{th_p-1}점)**": ((df['top_total_score_sum'] >= th_n) & (df['top_total_score_sum'] < th_p), f"합산 점수 {th_n}~{th_p-1}점 (단독 감지)"),
            f"**[보라] 7단계 ({th_p}점 이상)**": ((df['top_total_score_sum'] >= th_p), f"합산 점수 {th_p}점 이상 (단독 감지)"),
            f"**점수합 종합 감지 ({th_r}점 이상)**": ((df['top_total_score_sum'] >= th_r), f"합산 점수 {th_r}점 이상 (1단계 이상)"),
            f"**점수합 강력 감지 ({th_s}점 이상)**": ((df['top_total_score_sum'] >= th_s), f"합산 점수 {th_s}점 이상 (5~7단계)"),
        }
        stats_df_s = calculate_top_stats(df, target_asset, conds_dict_s)
        render_stats_table(stats_df_s, f"2번 차트: 7대 고점 지표 점수합 검증결과 ({target_asset} 고점 대비 실시간 자동 업데이트)", target_type="고점")

# [KR_DISABLED] def render_top_kr(): pass


# ══════════════════════════════════════════════════════════════════════
# SOXX 대시보드 전용 함수군 (100% 순수 SOXX 전용 지표 및 차트)
# ══════════════════════════════════════════════════════════════════════

def render_bottom_test_soxx():
    target_asset = "SOXX"
    five_years_ago = pd.to_datetime('2020-01-01')
    df_test = df_soxx[df_soxx.index >= five_years_ago].copy()
    bottom_ma_valid = df_soxx['soxx_bottom_ma_filter'].reindex(df_test.index).fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df_test.index)

    # 1. 공탐변동 저점 점수 (0~7)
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

    # 2. 슬로프합 저점 점수 (0~7)
    if 'slope_detect_count_new' in df_test.columns:
        score_slope = df_test['slope_detect_count_new'].fillna(0).astype(int).values
    else:
        score_slope = (
            ((df_test['신규슬로프10일합'] <= -13.3) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프20일합'] <= -13.6) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프30일합'] <= -13.6) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프40일합'] <= -14.6) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프50일합'] <= -18.1) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프60일합'] <= -23.2) & bottom_ma_valid).astype(int) +
            ((df_test['신규슬로프70일합'] <= -24.1) & bottom_ma_valid).astype(int)
        ).values
    is_slope = (score_slope > 0)

    # 3. 기울기합 저점 점수 (0~7)
    if 'slope_detect_count_test' in df_test.columns:
        score_angle = df_test['slope_detect_count_test'].fillna(0).astype(int).values
    else:
        score_angle = (
            ((df_test['테스트_슬로프10일합'] <= -11.9) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프20일합'] <= -14.2) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프30일합'] <= -14.2) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프40일합'] <= -14.4) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프50일합'] <= -16.6) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프60일합'] <= -17.0) & bottom_ma_valid).astype(int) +
            ((df_test['테스트_슬로프70일합'] <= -27.8) & bottom_ma_valid).astype(int)
        ).values
    is_angle = (score_angle > 0)

    # 4. 다중지표 저점 점수 (49개 조건 복합 계산)
    all_multi_conditions = [
        (df_test['SOXX_%B'] * (df_test['HYG_RSI'] / 100) <= 0.010),
        (df_test['FearGreedIndex'] * np.exp(df_test['TNX_ROC'] * 2) / (df_test['VIX'] + 1e-10) <= 0.35),
        (((df_test['FearGreedIndex'] - 50) / 20 + (df_test['SOXX_RSI'] - 50) / 15 + (df_test['SOXX_%B'] - 0.5) / 0.25 - df_test['VIX_Z']) <= -5.0),
        ((df_test['SOXX_%B'] <= 0.01) & (df_test['FearGreedIndex'] <= 6) & (df_test['VIX'] >= 25)),
        ((df_test['SOXX_%B'] <= -0.05) & (df_test['FearGreedIndex'] <= 7)),
        ((df_test['신규슬로프10일합'] <= -20.9) & (df_test['VIX'] >= 30) & (df_test['FearGreedIndex'] <= 9)),
        ((df_test['신규슬로프40일합'] <= -21.0) & (df_test['FearGreedIndex'] <= 8) & (df_test['SOXX_%B'] <= 0.02)),
        ((df_test['HYG_RSI'] <= 18) & (df_test['VIX'] >= 32)),
        ((df_test['FearGreedIndex'] <= 8) & (df_test['VIX'] >= 28) & (df_test['HYG_RSI'] <= 22)),
        ((df_test['신규슬로프5일합'] <= -15.0 if '신규슬로프5일합' in df_test.columns else df_test['신규슬로프10일합'] <= -15.0) & (df_test['SOXX_RSI'] <= 22) & (df_test['VIX'] >= 28)),
        ((df_test['SOXX_RSI7'] <= 15) & (df_test['FearGreedIndex'] <= 15)),
        ((df_test['SOXX_RSI7'] <= 18) & (df_test['FearGreedIndex'] <= 12)),
        ((df_test['SOXX_RSI7'] <= 20) & (df_test['FearGreedIndex'] <= 12)),
        ((df_test['SOXX_RSI7'] <= 22) & (df_test['FearGreedIndex'] <= 12)),
        ((df_test['VVIX_Z'] >= 3.0) & (df_test['FearGreedIndex'] <= 15)),
        ((df_test['VVIX_Z'] >= 2.5) & (df_test['FearGreedIndex'] <= 20)),
        ((df_test['VVIX_Pct'] >= 0.90) & (df_test['FearGreedIndex'] <= 10)),
        ((df_test['VVIX_Pct'] >= 0.90) & (df_test['SOXX_RSI7'] <= 22)),
        ((df_test['FearGreedIndex'].diff(7) <= -20) & (df_test['VIX_Pct'] >= 0.85)),
        (((30 - df_test['FearGreedIndex']) * (1 - df_test['SOXX_%B']) >= 18) & (df_test['VVIX_Pct'] >= 0.70)),
        (((25 - df_test['FearGreedIndex']) * (1 - df_test['SOXX_%B']) >= 12) & (df_test['VVIX_Pct'] >= 0.70)),
        (((df_test['VVIX'] / (df_test['SOXX_RSI7'] + 1e-5)) >= 5.0) & (df_test['FearGreedIndex'] <= 18) & (df_test['SOXX_DD'] >= 0.05)),
        (((df_test['VIX'] * df_test['VVIX'] / 1000) >= 2.5) & (df_test['FearGreedIndex'] <= 10) & (df_test['SOXX_DD'] >= 0.04)),
        (((df_test['VIX'] * df_test['VVIX'] / 1000) >= 2.5) & (df_test['FearGreedIndex'] <= 10) & (df_test['SOXX_DD'] >= 0.05)),
        (((25 - df_test['FearGreedIndex']) * (1 - df_test['SOXX_%B']) >= 15) & (df_test['VVIX_Pct'] >= 0.70)),
        (((20 - df_test['FearGreedIndex']) * (1 - df_test['SOXX_%B']) >= 10) & (df_test['VVIX_Pct'] >= 0.70)),
        (((30 - df_test['FearGreedIndex']) * (1 - df_test['SOXX_%B']) >= 18) & (df_test['VVIX_Pct'] >= 0.80)),
        ((np.log(np.maximum(df_test['VVIX_Z'] + 5.0, 1e-5)) * df_test['VIX_Pct'] >= 1.0) & (df_test['FearGreedIndex'] <= 12) & (df_test['SOXX_%B'] <= 0.15)),
        ((df_test['FearGreedIndex'] * np.exp(df_test['TNX_ROC'] * 3) <= 15) & (df_test['SOXX_RSI7'] <= 28) & (df_test['VIX_Pct'] >= 0.80)),
        (((df_test['VVIX'] / (df_test['SOXX_RSI7'] + 1e-5)) >= 4.5) & (df_test['FearGreedIndex'] <= 30) & (df_test['SOXX_DD'] >= 0.05)),
        (((df_test['VVIX'] / (df_test['SOXX_RSI7'] + 1e-5)) >= 3.5) & (df_test['FearGreedIndex'] <= 22) & (df_test['SOXX_DD'] >= 0.05)),
        ((df_test['SOXX_%B'] <= 0.10) & (df_test['SOXX_RSI7'] <= 40) & (df_test['FearGreedIndex'] <= 30) & (df_test['VIX_Pct'] >= 0.60) & (df_test['VVIX_Pct'] >= 0.50)),
        ((100 / (df_test['SOXX_RSI7'] + 1e-5) + df_test['DD_Pct'] * 3 >= 7.0) & (df_test['FGI_Pct'] <= 0.30)),
        ((100 / (df_test['SOXX_RSI7'] + 1e-5) + df_test['DD_Pct'] * 4 >= 8.0) & (df_test['FGI_Pct'] <= 0.30)),
        ((df_test['SOXX_%B'] <= 0.15) & (df_test['SOXX_RSI7'] <= 35) & (df_test['FearGreedIndex'] <= 20) & (df_test['VIX_Pct'] >= 0.60) & (df_test['VVIX_Pct'] >= 0.50)),
        (((25 - df_test['FearGreedIndex']) * (1.5 - df_test['SOXX_%B'] * 1.5) >= 18) & (df_test['VVIX_Pct'] >= 0.50) & (df_test['DD_Pct'] >= 0.70)),
        (((30 - df_test['FearGreedIndex']) * (1.5 - df_test['SOXX_%B'] * 1.5) >= 25) & (df_test['VVIX_Pct'] >= 0.50) & (df_test['DD_Pct'] >= 0.40)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 1.2) & (df_test['FearGreedIndex'] <= 12) & (df_test['SOXX_DD'] >= 0.05)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 1.5) & (df_test['FearGreedIndex'] <= 12) & (df_test['SOXX_DD'] >= 0.05)),
        (((df_test['VVIX'] / (df_test['SOXX_RSI7'] + 1e-5)) >= 2.5) & (df_test['FearGreedIndex'] <= 40) & (df_test['SOXX_DD'] >= 0.05)),
        (((df_test['VVIX'] / (df_test['SOXX_RSI7'] + 1e-5)) >= 3.0) & (df_test['FearGreedIndex'] <= 45) & (df_test['SOXX_DD'] >= 0.05)),
        ((df_test['SOXX_%B'] <= 0.25) & (df_test['SOXX_RSI7'] <= 50) & (df_test['FearGreedIndex'] <= 40) & (df_test['VIX_Pct'] >= 0.40) & (df_test['VVIX_Pct'] >= 0.40)),
        ((140 / (df_test['SOXX_RSI7'] + 1e-5) + df_test['DD_Pct'] * 2 >= 6.0) & (df_test['FGI_Pct'] <= 0.35)),
        ((df_test['SOXX_%B'] <= 0.20) & (df_test['SOXX_RSI7'] <= 50) & (df_test['FearGreedIndex'] <= 45) & (df_test['VIX_Pct'] >= 0.40) & (df_test['VVIX_Pct'] >= 0.40)),
        ((100 / (df_test['SOXX_RSI7'] + 1e-5) + df_test['DD_Pct'] * 2 >= 5.0) & (df_test['FGI_Pct'] <= 0.35)),
        (((40 - df_test['FearGreedIndex']) * (1.5 - df_test['SOXX_%B'] * 1.5) >= 25) & (df_test['VVIX_Pct'] >= 0.30) & (df_test['DD_Pct'] >= 0.50)),
        (((35 - df_test['FearGreedIndex']) * (1.5 - df_test['SOXX_%B'] * 1.5) >= 20) & (df_test['VVIX_Pct'] >= 0.30) & (df_test['DD_Pct'] >= 0.50)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 0.5) & (df_test['FearGreedIndex'] <= 18) & (df_test['SOXX_DD'] >= 0.05)),
        ((df_test['VIX_Z'] * df_test['VVIX_Z'] >= 0.8) & (df_test['FearGreedIndex'] <= 18) & (df_test['SOXX_DD'] >= 0.05))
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
    c_or_final = df_test['c_or_final'] if 'c_or_final' in df_test.columns else (is_panic | is_slope | is_angle | is_multi)
    is_unified = c_or_final.fillna(False).astype(bool) & bottom_ma_valid
    score_unified = np.where(is_unified, 7, 0)

    # 6. 감마 하이브리드 (0~7단계 점수 연동)
    is_gamma_hybrid = (df_test['Hybrid_Bottom_Signal'].fillna(False).astype(bool) if 'Hybrid_Bottom_Signal' in df_test.columns else ((df_test['SOXX_RSI7'] <= 25) & (df_test['FearGreedIndex'] <= 20))) & bottom_ma_valid
    score_gamma_hybrid = np.where(bottom_ma_valid, df_test['Hybrid_Bottom_Score'].fillna(0).astype(int), 0) if 'Hybrid_Bottom_Score' in df_test.columns else np.where(is_gamma_hybrid, 7, 0)

    # 7. 감마 싱글 (0~7단계 점수 연동)
    is_gamma_single = (df_test['GammaPutCall_Bottom_Signal'].fillna(False).astype(bool) if 'GammaPutCall_Bottom_Signal' in df_test.columns else (df_test['SOXX_RSI7'] <= 20)) & bottom_ma_valid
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
    ) * bottom_ma_valid.astype(int)
    df_test['total_detected_count'] = total_detected_count

    # ── 2번 차트 데이터: 7개 지표 점수 총합 (0~49점) ──
    total_score_sum = (
        score_panic +
        score_slope +
        score_angle +
        score_multi +
        score_unified +
        score_gamma_hybrid +
        score_gamma_single
    ) * bottom_ma_valid.astype(int)
    df_test['total_score_sum'] = total_score_sum

    hd_test = [fmt_date_kor(d) for d in df_test.index]
    max_soxx_test = float(df_test['SOXX'].max()) * 1.2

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
        soxx_slice_test = df_test['SOXX'].iloc[start_idx_test:end_idx_test+1]
        s_min_t, s_max_t = float(soxx_slice_test.min()), float(soxx_slice_test.max())
    else:
        s_min_t, s_max_t = float(df_test['SOXX'].min()), float(df_test['SOXX'].max())
    soxx_y_range_test = [s_min_t * 0.95, s_max_t * 1.05]

    TH_SIG = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"
    TD_SIG = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

    # ══════════════════════════════════════════════════════════
    # 1. 1번 차트 : 7개 SOXX 저점 지표 감지 갯수별 시각화 (빨주노초하남보)
    # ══════════════════════════════════════════════════════════
    st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 1. SOXX 저점 7대 지표 감지 갯수별 신호 (빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

    count_color_map = [
        (df_test['total_detected_count'] == 1, '#D50000', 'rgba(213, 0, 0, 1.0)', '1개 감지 (빨강)'),
        (df_test['total_detected_count'] == 2, '#EF6C00', 'rgba(239, 108, 0, 1.0)', '2개 감지 (주황)'),
        (df_test['total_detected_count'] == 3, '#FBC02D', 'rgba(251, 192, 45, 1.0)', '3개 감지 (노랑)'),
        (df_test['total_detected_count'] == 4, '#4CAF50', 'rgba(76, 175, 80, 1.0)', '4개 감지 (초록)'),
        (df_test['total_detected_count'] == 5, '#81D4FA', 'rgba(129, 212, 250, 1.0)', '5개 감지 (하늘)'),
        (df_test['total_detected_count'] == 6, '#283593', 'rgba(40, 53, 147, 1.0)', '6개 감지 (남색)'),
        (df_test['total_detected_count'] >= 7, '#9C27B0', 'rgba(156, 39, 176, 1.0)', '7개 감지 (보라)'),
    ]

    # 1번 차트 상단 색깔 감지표 (최근 100개)
    sig_dates_1 = df_test[df_test['total_detected_count'] >= 1].index.sort_values(ascending=False)[:100]
    if len(sig_dates_1) > 0:
        dates_row_1 = []
        counts_row_1 = []
        cnt_color_dict = {1: '#D50000', 2: '#EF6C00', 3: '#FBC02D', 4: '#4CAF50', 5: '#81D4FA', 6: '#283593', 7: '#9C27B0'}
        for dt in sig_dates_1:
            cnt_v = int(df_test.loc[dt, 'total_detected_count'])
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
    add_ma_lines_to_chart(fig_test_1, df_test, 'SOXX', hd_test, secondary_y=False)
    # SOXX 주축 라인
    fig_test_1.add_trace(go.Scatter(
        x=hd_test, y=df_test['SOXX'], name=target_asset, mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)

    # 감지막대그래프
    for cond_c, hex_c, rgba_c, lbl in count_color_map:
        fig_test_1.add_trace(go.Bar(
            x=hd_test, y=np.where(cond_c, max_soxx_test, np.nan),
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
    fig_test_1.update_yaxes(range=soxx_y_range_test, **crosshair_yaxis(), secondary_y=False)
    fig_test_1.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
    fig_test_1.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_1.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_1.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_test_1, use_container_width=True, config=COMMON_CONFIG, key="tab_test_bottom_count_chart_v400_soxx")

    # 1번 차트 하단 지표검증결과 통계표
    test_1_conditions = {
        "**[빨간색] 1단계 (1개 감지)**": (df_test['total_detected_count'] == 1, "7대 저점 지표 중 1개 단독 감지"),
        "**[주황색] 2단계 (2개 감지)**": (df_test['total_detected_count'] == 2, "7대 저점 지표 중 2개 동시 감지"),
        "**[노란색] 3단계 (3개 감지)**": (df_test['total_detected_count'] == 3, "7대 저점 지표 중 3개 동시 감지"),
        "**[초록색] 4단계 (4개 감지)**": (df_test['total_detected_count'] == 4, "7대 저점 지표 중 4개 동시 감지"),
        "**[하늘색] 5단계 (5개 감지)**": (df_test['total_detected_count'] == 5, "7대 저점 지표 중 5개 동시 감지"),
        "**[남색] 6단계 (6개 감지)**":   (df_test['total_detected_count'] == 6, "7대 저점 지표 중 6개 동시 감지"),
        "**[보라색] 7단계 (7개 전체)**": (df_test['total_detected_count'] >= 7, "7대 저점 지표 7개 전체 동시 감지"),
        "**7대 지표 종합 감지 (1개 이상)**": (df_test['total_detected_count'] >= 1, "7대 저점 지표 중 1개 이상 동시 감지"),
        "**7대 지표 강력 감지 (4개 이상)**": (df_test['total_detected_count'] >= 4, "7대 저점 지표 중 4개 이상 동시 감지 (4~7단계)")
    }
    stats_test_1 = calculate_indicator_stats(df_test, target_asset, test_1_conditions)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_test_1, f"1번 차트: 7대 저점 지표 갯수별 검증결과 ({target_asset} 저점 대비 실시간 자동 업데이트)")

    st.markdown("<br><hr style='border:1px solid #333;'><br>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════
    # 2. 2번 차트 : 각 감지색깔 점수합(1점~49점) 7구간 시각화 (빨주노초하남보)
    # ══════════════════════════════════════════════════════════
    st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 2. SOXX 저점 7대 지표 색깔별 점수합산 신호 (총합 49점 만점 ➔ 빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

    # 7단계 점수합 정수 분위수 임계값 (단일 감지: 보라 5~10개, 남 11~30개, 하 31~50개, 초 51~80개, 노 81~110개, 주 111~150개, 빨 151~200개)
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
    add_ma_lines_to_chart(fig_test_2, df_test, 'SOXX', hd_test, secondary_y=False)
    # SOXX 주축 라인
    fig_test_2.add_trace(go.Scatter(
        x=hd_test, y=df_test['SOXX'], name=target_asset, mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)

    # 감지막대그래프
    for cond_s, hex_s, rgba_s, lbl in score_color_map:
        fig_test_2.add_trace(go.Bar(
            x=hd_test, y=np.where(cond_s, max_soxx_test, np.nan),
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
    fig_test_2.update_yaxes(range=soxx_y_range_test, **crosshair_yaxis(), secondary_y=False)
    fig_test_2.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
    fig_test_2.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_2.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_test_2.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_test_2, use_container_width=True, config=COMMON_CONFIG, key="tab_test_bottom_score_chart_v400_soxx")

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


def render_bottom_panic_soxx():
    target_asset = "SOXX"
    five_years_ago = pd.to_datetime('2020-01-01')
    df1 = df_soxx[df_soxx.index >= five_years_ago]
    bottom_ma_valid = df_soxx['soxx_bottom_ma_filter'].reindex(df1.index).fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df1.index)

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
    st.session_state['summary_soxx_low_1_panic'] = _html_val
    st.markdown(_html_val, unsafe_allow_html=True)

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    for ev in static_historical_events:
        s_d, e_d = parse_period(ev['period'])
        fig.add_vrect(x0=s_d, x1=e_d, fillcolor="gray", opacity=0.8, layer="below", line_width=0,
                      annotation_text=ev['title'], annotation_position="top left", annotation_font_size=9, annotation_font_color="white")

    hd1 = [fmt_date_kor(d) for d in df1.index]

    add_ma_lines_to_chart(fig, df1, 'SOXX', hd1, secondary_y=False)
    fig.add_trace(go.Scatter(x=hd1, y=df1['SOXX'], name=target_asset, mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3), marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)), hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'), secondary_y=False)
    fig.add_trace(go.Scatter(x=hd1, y=df1['VIX'], name='VIX', line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), hovertemplate='VIX: %{y:.2f}<extra></extra>'), secondary_y=True)
    fig.add_trace(go.Scatter(x=hd1, y=df1['FearGreedIndex'], name='FGI', line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7), hovertemplate='FGI: %{y:.1f}<extra></extra>'), secondary_y=True)
    fig.add_trace(go.Scatter(x=hd1, y=df1['(FGI-VIX)/5'], name='(FGI-VIX)/5', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), hovertemplate='(FGI-VIX)/5: %{y:.2f}<extra></extra>'), secondary_y=True)

    # 색깔 감지 그래프 윤곽선 추가: 두께 0.25, 색깔 흰색
    max_soxx = float(df1['SOXX'].max()) * 1.2
    for cond, _bg, _fg, fc in color_cond_map:
        fig.add_trace(go.Bar(x=hd1, y=np.where(cond, max_soxx, np.nan), 
            marker_color=fc, showlegend=False, 
            marker_line_width=0.5,
            marker_line_color='white', hovertemplate=get_color_hover(fc, cond)), secondary_y=False)

    if active_period_days:
        target_date = datetime.date.today() - datetime.timedelta(days=active_period_days)
        detected_indices = [i for i, d in enumerate(df1.index) if d >= pd.to_datetime(target_date)]
        initial_x_range = [detected_indices[0], len(hd1) - 1] if detected_indices else None
        if detected_indices:
            soxx_1y = df1['SOXX'].iloc[detected_indices[0]:]
            q_min, q_max = float(soxx_1y.min()), float(soxx_1y.max())
            soxx_y_range = [q_min * 0.95, q_max * 1.05]
        else:
            soxx_y_range = [float(df1['SOXX'].min()) * 0.95, float(df1['SOXX'].max()) * 1.05]
    else:
        initial_x_range = None
        q_min, q_max = float(df1['SOXX'].min()), float(df1['SOXX'].max())
        soxx_y_range = [q_min * 0.95, q_max * 1.05]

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

    fig.update_yaxes(range=soxx_y_range, **crosshair_yaxis(), secondary_y=False)
    fig.update_yaxes(**crosshair_yaxis(range=[-10,120]), secondary_y=True)

    fig.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig, use_container_width=True, config=COMMON_CONFIG, key="tab1_us_fgi_chart_v400_soxx")

    # 실시간 지표검증결과 자동 계산 (SOXX 기준)
    _bm_all = df_soxx['soxx_bottom_ma_filter'].fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df_soxx.index)
    fgi_conditions = {
        f"**[빨간색] 1단계 (FV5 {fv_o:.2f}~{fv_r:.2f})**": ((df_soxx['(FGI-VIX)/5'] > fv_o) & (df_soxx['(FGI-VIX)/5'] <= fv_r) & _bm_all, f"FV5 {fv_o:.2f} ~ {fv_r:.2f}"),
        f"**[주황색] 2단계 (FV5 {fv_y:.2f}~{fv_o:.2f})**": ((df_soxx['(FGI-VIX)/5'] > fv_y) & (df_soxx['(FGI-VIX)/5'] <= fv_o) & _bm_all, f"FV5 {fv_y:.2f} ~ {fv_o:.2f}"),
        f"**[노란색] 3단계 (FV5 {fv_g:.2f}~{fv_y:.2f})**": ((df_soxx['(FGI-VIX)/5'] > fv_g) & (df_soxx['(FGI-VIX)/5'] <= fv_y) & _bm_all, f"FV5 {fv_g:.2f} ~ {fv_y:.2f}"),
        f"**[초록색] 4단계 (FV5 {fv_s:.2f}~{fv_g:.2f})**": ((df_soxx['(FGI-VIX)/5'] > fv_s) & (df_soxx['(FGI-VIX)/5'] <= fv_g) & _bm_all, f"FV5 {fv_s:.2f} ~ {fv_g:.2f}"),
        f"**[하늘색] 5단계 (FV5 {fv_n:.2f}~{fv_s:.2f})**": ((df_soxx['(FGI-VIX)/5'] > fv_n) & (df_soxx['(FGI-VIX)/5'] <= fv_s) & _bm_all, f"FV5 {fv_n:.2f} ~ {fv_s:.2f}"),
        f"**[남색] 6단계 (FV5 {fv_p:.2f}~{fv_n:.2f})**": ((df_soxx['(FGI-VIX)/5'] > fv_p) & (df_soxx['(FGI-VIX)/5'] <= fv_n) & _bm_all, f"FV5 {fv_p:.2f} ~ {fv_n:.2f}"),
        f"**[보라색] 7단계 (FV5 <= {fv_p:.2f})**": ((df_soxx['(FGI-VIX)/5'] <= fv_p) & _bm_all, f"FV5 <= {fv_p:.2f}"),
        f"**공탐변동 종합 감지 (FV5 <= {fv_r:.2f})**": (
            (df_soxx['(FGI-VIX)/5'] <= fv_r) & _bm_all,
            f"FV5 <= {fv_r:.2f} (1단계 이상 감지)"
        ),
        f"**강력돌파(5단계이상, FV5 <= {fv_s:.2f})**": (
            (df_soxx['(FGI-VIX)/5'] <= fv_s) & _bm_all,
            f"FV5 <= {fv_s:.2f} (5~7단계 감지)"
        )
    }
    stats = calculate_indicator_stats(df_soxx, target_asset, fgi_conditions)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")


    st.markdown("#### 📌 역사적 대폭락/하락장 주요 사건 및 하락률")

    # 역사적 고충격 사건 기본 리스트 로드 후 SOXX 실제 고점 대비 최대하락률(MDD)로 변환
    static_events = [dict(ev) for ev in load_historical_events_cache()]
    _soxx_full_s = df_soxx_raw['SOXX'].dropna() if ('df_soxx_raw' in globals() and 'SOXX' in df_soxx_raw.columns) else df_soxx['SOXX'].dropna()
    for _sev in static_events:
        try:
            _sd, _ed = parse_period(_sev['period'])
            _w_s = _soxx_full_s.loc[(_soxx_full_s.index >= pd.to_datetime(_sd) - pd.Timedelta(days=20)) & (_soxx_full_s.index <= pd.to_datetime(_ed) + pd.Timedelta(days=20))]
            if len(_w_s) >= 2:
                _roll_max = _w_s.cummax()
                _dd_min = float(((_w_s - _roll_max) / _roll_max).min()) * 100.0
                if _dd_min < -1.0:
                    _sev['fall_rate'] = f"{int(round(_dd_min))}%"
        except Exception:
            pass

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
    detected_evs = detect_recent_drawdowns(df_soxx, target_asset, 0.10)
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




def render_bottom_slope_soxx():
    target_asset = "SOXX"
    SLOPE_BOTTOM_CHARTS_NEW = [
        (2, 10, '신규슬로프10일합', -13.3),
        (3, 20, '신규슬로프20일합', -13.6),
        (4, 30, '신규슬로프30일합', -13.6),
        (5, 40, '신규슬로프40일합', -14.6),
        (6, 50, '신규슬로프50일합', -18.1),
        (7, 60, '신규슬로프60일합', -23.2),
        (8, 70, '신규슬로프70일합', -24.1),
    ]
    bottom_ma_valid = df_soxx['soxx_bottom_ma_filter'].fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df_soxx.index)

    # 동시 감지 갯수 계산 및 저장
    slope_detect_count_new = sum(((df_soxx[sfc] <= thresh) & bottom_ma_valid).astype(int) for _, _, sfc, thresh in SLOPE_BOTTOM_CHARTS_NEW)
    df_soxx['slope_detect_count_new'] = slope_detect_count_new
    df_soxx['soxx_bottom_slope_flag'] = (df_soxx['slope_detect_count_new'] >= 1)

    # 상한 돌파 신호 감지표 (하한 돌파 저점 신호 수집)
    all_top_sl_new = []
    for _, days_t, sfc, thresh in SLOPE_BOTTOM_CHARTS_NEW:
        _cond_sl = (df_soxx[sfc] <= thresh) & bottom_ma_valid
        all_top_sl_new.extend(df_soxx[_cond_sl].index.tolist())
    dc_top_sl_new = Counter(all_top_sl_new)
    parent_dates_sl_new = sorted(list(set(all_top_sl_new)), reverse=True)

    # 7단계 슬로프합 (1~7개 동시 감지)
    sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

    if parent_dates_sl_new:
        r100_sl_new = parent_dates_sl_new[:100]
        dates_row_sl_new = []
        counts_row_sl_new = []
        for dt in r100_sl_new:
            cnt = dc_top_sl_new.get(dt, 1)
            bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
            fg = "#FFF"
            dates_row_sl_new.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

            detected_items = []
            for _, days, sc_col, th in SLOPE_BOTTOM_CHARTS_NEW:
                if dt in df_soxx.index and df_soxx.loc[dt, sc_col] <= th:
                    val_diff_pct = (th - df_soxx.loc[dt, sc_col]) / abs(th)
                    if 0.0 <= val_diff_pct <= 0.40:
                        color = '#4CAF50'
                    elif 0.40 < val_diff_pct <= 0.60:
                        color = '#FBC02D'
                    elif 0.60 < val_diff_pct <= 0.80:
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


    hd_df = [fmt_date_kor(d) for d in df_soxx.index]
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
            10: ('신규슬로프10일합', -13.3),
            20: ('신규슬로프20일합', -13.6),
            30: ('신규슬로프30일합', -13.6),
            40: ('신규슬로프40일합', -14.6),
            50: ('신규슬로프50일합', -18.1),
            60: ('신규슬로프60일합', -23.2),
            70: ('신규슬로프70일합', -24.1),
    }

        for idx, choice in enumerate(selected_bottom_slopes_new):
            row_i = idx + 1
            sf = (idx == 0)

            if choice == "슬로프통합":
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                add_ma_lines_to_chart(fig_dsi_new, df_soxx, 'SOXX', hd_df, row=row_i, col=1, secondary_y=False)

                detect_levels_new = [
                    ((df_soxx['slope_detect_count_new'] >= sl_r) & (df_soxx['slope_detect_count_new'] < sl_o), 'rgba(213, 0, 0, 1.0)'),
                    ((df_soxx['slope_detect_count_new'] >= sl_o) & (df_soxx['slope_detect_count_new'] < sl_y), 'rgba(239, 108, 0, 1.0)'),
                    ((df_soxx['slope_detect_count_new'] >= sl_y) & (df_soxx['slope_detect_count_new'] < sl_g), 'rgba(251, 192, 45, 1.0)'),
                    ((df_soxx['slope_detect_count_new'] >= sl_g) & (df_soxx['slope_detect_count_new'] < sl_s), 'rgba(76, 175, 80, 1.0)'),
                    ((df_soxx['slope_detect_count_new'] >= sl_s) & (df_soxx['slope_detect_count_new'] < sl_n), 'rgba(129, 212, 250, 1.0)'),
                    ((df_soxx['slope_detect_count_new'] >= sl_n) & (df_soxx['slope_detect_count_new'] < sl_p), 'rgba(40, 53, 147, 1.0)'),
                    ((df_soxx['slope_detect_count_new'] >= sl_p), 'rgba(156, 39, 176, 1.0)'),
                ]
                for cond_bar, bar_color in detect_levels_new:
                    fig_dsi_new.add_trace(go.Bar(x=hd_df,
                        y=np.where(cond_bar, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
                        marker_line_width=0.5,
                        marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

            else:
                days = int(choice.replace("일합", ""))
                sc, thresh = chart_info_map_new[days]

                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                add_ma_lines_to_chart(fig_dsi_new, df_soxx, 'SOXX', hd_df, row=row_i, col=1, secondary_y=False)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=df_soxx[sc],name=f'신규슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'신규슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=[-thresh]*len(hd_df),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)
                fig_dsi_new.add_trace(go.Scatter(x=hd_df,y=[thresh]*len(hd_df),name='하한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='lower',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                # 초과 비율(%)에 따른 막대 그래프 렌더링 (0% 초과부터 표시)
                diff_pct = (thresh - df_soxx[sc]) / abs(thresh)
                bottom_cond_vals_new = [
                    ((diff_pct >= 0.0) & (diff_pct <= 0.40) & bottom_ma_valid, 'rgba(76, 175, 80, 1.0)'),   # 0~40%: 초록
                    ((diff_pct > 0.40) & (diff_pct <= 0.60) & bottom_ma_valid, 'rgba(251, 192, 45, 1.0)'),    # 40~60%: 노랑
                    ((diff_pct > 0.60) & (diff_pct <= 0.80) & bottom_ma_valid, 'rgba(213, 0, 0, 1.0)'),    # 60~80%: 빨강
                    ((diff_pct > 0.80) & bottom_ma_valid, 'rgba(0, 0, 0, 0.5)'),                             # 80% 초과: 검정
                ]
                for tc, tfc in bottom_cond_vals_new:
                    fig_dsi_new.add_trace(go.Bar(x=hd_df, y=np.where(tc, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

        if active_period_days:
            target_date_dsi = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_indices_dsi = [i for i, d in enumerate(df_soxx.index) if d >= pd.to_datetime(target_date_dsi)]
            initial_x_range_dsi_new = [detected_indices_dsi[0], len(hd_df) - 1] if detected_indices_dsi else None
            if detected_indices_dsi:
                soxx_1y_dsi = df_soxx['SOXX'].iloc[detected_indices_dsi[0]:]
                qmin_dsi, qmax_dsi = float(soxx_1y_dsi.min()), float(soxx_1y_dsi.max())
            else:
                qmin_dsi, qmax_dsi = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())
        else:
            initial_x_range_dsi_new = None
            qmin_dsi, qmax_dsi = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())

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
        st.plotly_chart(fig_dsi_new, use_container_width=True, config=COMMON_CONFIG, key="tab2_us_slope_new_chart_v400_soxx")

    # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (SOXX 신규 슬로프합 기준)
    slope_rainbow_conditions_us = {
        f"**[보라] 7단계 ({sl_p}개 이상)**": (df_soxx['slope_detect_count_new'] >= sl_p, f"동시 감지 {sl_p}개 이상"),
        f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df_soxx['slope_detect_count_new'] >= sl_n) & (df_soxx['slope_detect_count_new'] < sl_p), f"동시 감지 {sl_n}~{sl_p-1}개"),
        f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df_soxx['slope_detect_count_new'] >= sl_s) & (df_soxx['slope_detect_count_new'] < sl_n), f"동시 감지 {sl_s}~{sl_n-1}개"),
        f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df_soxx['slope_detect_count_new'] >= sl_g) & (df_soxx['slope_detect_count_new'] < sl_s), f"동시 감지 {sl_g}~{sl_s-1}개"),
        f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df_soxx['slope_detect_count_new'] >= sl_y) & (df_soxx['slope_detect_count_new'] < sl_g), f"동시 감지 {sl_y}~{sl_g-1}개"),
        f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df_soxx['slope_detect_count_new'] >= sl_o) & (df_soxx['slope_detect_count_new'] < sl_y), f"동시 감지 {sl_o}~{sl_y-1}개"),
        f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df_soxx['slope_detect_count_new'] >= sl_r) & (df_soxx['slope_detect_count_new'] < sl_o), f"동시 감지 {sl_r}~{sl_o-1}개"),
        "**종합감지(1단계이상)**": (df_soxx['slope_detect_count_new'] >= sl_r, f"동시 감지 {sl_r}개 이상"),
        f"**강력돌파(5단계이상)**": (df_soxx['slope_detect_count_new'] >= sl_s, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
    stats_slope_rainbow_us = calculate_indicator_stats(df_soxx, target_asset, slope_rainbow_conditions_us)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_slope_rainbow_us, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")
    slope_conditions_soxx = {
        f"**{days}일합 하한이탈**": ((df_soxx[sfc] <= thresh) & bottom_ma_valid, f"{sfc} <= {thresh}") for days, sfc, thresh in [(10, '신규슬로프10일합', -13.3), (20, '신규슬로프20일합', -13.6), (30, '신규슬로프30일합', -13.6), (40, '신규슬로프40일합', -14.6), (50, '신규슬로프50일합', -18.1), (60, '신규슬로프60일합', -23.2), (70, '신규슬로프70일합', -24.1)]
    }
    slope_conditions_soxx["**슬로프합 종합 감지**"] = (
        ((df_soxx['신규슬로프10일합'] <= -13.3) | (df_soxx['신규슬로프20일합'] <= -13.6) | (df_soxx['신규슬로프30일합'] <= -13.6) | (df_soxx['신규슬로프40일합'] <= -14.6) | (df_soxx['신규슬로프50일합'] <= -18.1) | (df_soxx['신규슬로프60일합'] <= -23.2) | (df_soxx['신규슬로프70일합'] <= -24.1)) & bottom_ma_valid, "1개 이상 하한선 이탈"
        )
    stats_slope_soxx = calculate_indicator_stats(df_soxx, target_asset, slope_conditions_soxx)
    render_stats_table(stats_slope_soxx, f"슬로프 10~70일합 저점 검증결과 통계 ({target_asset} 저점 대비 실시간 자동 업데이트)")






def render_bottom_multi_soxx():
    target_asset = "SOXX"
    df_multi = df_soxx.copy()
    bottom_ma_valid = df_soxx['soxx_bottom_ma_filter'].reindex(df_multi.index).fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df_multi.index)

    # 49개의 후보 지표 조건들을 하나의 리스트로 통합
    all_conditions = [
        # 지표개발 19개
        (df_multi['SOXX_%B'] * (df_multi['HYG_RSI'] / 100) <= 0.010),
        (df_multi['FearGreedIndex'] * np.exp(df_multi['TNX_ROC'] * 2) / (df_multi['VIX'] + 1e-10) <= 0.35),
        (((df_multi['FearGreedIndex'] - 50) / 20 + (df_multi['SOXX_RSI'] - 50) / 15 + (df_multi['SOXX_%B'] - 0.5) / 0.25 - df_multi['VIX_Z']) <= -5.0),
        ((df_multi['SOXX_%B'] <= 0.01) & (df_multi['FearGreedIndex'] <= 6) & (df_multi['VIX'] >= 25)),
        ((df_multi['SOXX_%B'] <= -0.05) & (df_multi['FearGreedIndex'] <= 7)),
        ((df_multi['슬로프10일합'] <= -20.9) & (df_multi['VIX'] >= 30) & (df_multi['FearGreedIndex'] <= 9)),
        ((df_multi['슬로프40일합'] <= -21.0) & (df_multi['FearGreedIndex'] <= 8) & (df_multi['SOXX_%B'] <= 0.02)),
        ((df_multi['HYG_RSI'] <= 18) & (df_multi['VIX'] >= 32)),
        ((df_multi['FearGreedIndex'] <= 8) & (df_multi['VIX'] >= 28) & (df_multi['HYG_RSI'] <= 22)),
        ((df_multi['슬로프5일합'] <= -15.0) & (df_multi['SOXX_RSI'] <= 22) & (df_multi['VIX'] >= 28)),
        ((df_multi['SOXX_RSI7'] <= 15) & (df_multi['FearGreedIndex'] <= 15)),
        ((df_multi['SOXX_RSI7'] <= 18) & (df_multi['FearGreedIndex'] <= 12)),
        ((df_multi['SOXX_RSI7'] <= 20) & (df_multi['FearGreedIndex'] <= 12)),
        ((df_multi['SOXX_RSI7'] <= 22) & (df_multi['FearGreedIndex'] <= 12)),
        ((df_multi['VVIX_Z'] >= 3.0) & (df_multi['FearGreedIndex'] <= 15)),
        ((df_multi['VVIX_Z'] >= 2.5) & (df_multi['FearGreedIndex'] <= 20)),
        ((df_multi['VVIX_Pct'] >= 0.90) & (df_multi['FearGreedIndex'] <= 10)),
        ((df_multi['VVIX_Pct'] >= 0.90) & (df_multi['SOXX_RSI7'] <= 22)),
        ((df_multi['FearGreedIndex'].diff(7) <= -20) & (df_multi['VIX_Pct'] >= 0.85)),
        # 적중집중 10개
        (((30 - df_multi['FearGreedIndex']) * (1 - df_multi['SOXX_%B']) >= 18) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((25 - df_multi['FearGreedIndex']) * (1 - df_multi['SOXX_%B']) >= 12) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((df_multi['VVIX'] / (df_multi['SOXX_RSI7'] + 1e-5)) >= 5.0) & (df_multi['FearGreedIndex'] <= 18) & (df_multi['SOXX_DD'] >= 0.05)),
        (((df_multi['VIX'] * df_multi['VVIX'] / 1000) >= 2.5) & (df_multi['FearGreedIndex'] <= 10) & (df_multi['SOXX_DD'] >= 0.04)),
        (((df_multi['VIX'] * df_multi['VVIX'] / 1000) >= 2.5) & (df_multi['FearGreedIndex'] <= 10) & (df_multi['SOXX_DD'] >= 0.05)),
        (((25 - df_multi['FearGreedIndex']) * (1 - df_multi['SOXX_%B']) >= 15) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((20 - df_multi['FearGreedIndex']) * (1 - df_multi['SOXX_%B']) >= 10) & (df_multi['VVIX_Pct'] >= 0.70)),
        (((30 - df_multi['FearGreedIndex']) * (1 - df_multi['SOXX_%B']) >= 18) & (df_multi['VVIX_Pct'] >= 0.80)),
        ((np.log(np.maximum(df_multi['VVIX_Z'] + 5.0, 1e-5)) * df_multi['VIX_Pct'] >= 1.0) & (df_multi['FearGreedIndex'] <= 12) & (df_multi['SOXX_%B'] <= 0.15)),
        ((df_multi['FearGreedIndex'] * np.exp(df_multi['TNX_ROC'] * 3) <= 15) & (df_multi['SOXX_RSI7'] <= 28) & (df_multi['VIX_Pct'] >= 0.80)),
        # 균형집중 10개
        (((df_multi['VVIX'] / (df_multi['SOXX_RSI7'] + 1e-5)) >= 4.5) & (df_multi['FearGreedIndex'] <= 30) & (df_multi['SOXX_DD'] >= 0.05)),
        (((df_multi['VVIX'] / (df_multi['SOXX_RSI7'] + 1e-5)) >= 3.5) & (df_multi['FearGreedIndex'] <= 22) & (df_multi['SOXX_DD'] >= 0.05)),
        ((df_multi['SOXX_%B'] <= 0.10) & (df_multi['SOXX_RSI7'] <= 40) & (df_multi['FearGreedIndex'] <= 30) & (df_multi['VIX_Pct'] >= 0.60) & (df_multi['VVIX_Pct'] >= 0.50)),
        ((100 / (df_multi['SOXX_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 3 >= 7.0) & (df_multi['FGI_Pct'] <= 0.30)),
        ((100 / (df_multi['SOXX_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 4 >= 8.0) & (df_multi['FGI_Pct'] <= 0.30)),
        ((df_multi['SOXX_%B'] <= 0.15) & (df_multi['SOXX_RSI7'] <= 35) & (df_multi['FearGreedIndex'] <= 20) & (df_multi['VIX_Pct'] >= 0.60) & (df_multi['VVIX_Pct'] >= 0.50)),
        (((25 - df_multi['FearGreedIndex']) * (1.5 - df_multi['SOXX_%B'] * 1.5) >= 18) & (df_multi['VVIX_Pct'] >= 0.50) & (df_multi['DD_Pct'] >= 0.70)),
        (((30 - df_multi['FearGreedIndex']) * (1.5 - df_multi['SOXX_%B'] * 1.5) >= 25) & (df_multi['VVIX_Pct'] >= 0.50) & (df_multi['DD_Pct'] >= 0.40)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 1.2) & (df_multi['FearGreedIndex'] <= 12) & (df_multi['SOXX_DD'] >= 0.05)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 1.5) & (df_multi['FearGreedIndex'] <= 12) & (df_multi['SOXX_DD'] >= 0.05)),
        # 포착집중 10개
        (((df_multi['VVIX'] / (df_multi['SOXX_RSI7'] + 1e-5)) >= 2.5) & (df_multi['FearGreedIndex'] <= 40) & (df_multi['SOXX_DD'] >= 0.05)),
        (((df_multi['VVIX'] / (df_multi['SOXX_RSI7'] + 1e-5)) >= 3.0) & (df_multi['FearGreedIndex'] <= 45) & (df_multi['SOXX_DD'] >= 0.05)),
        ((df_multi['SOXX_%B'] <= 0.25) & (df_multi['SOXX_RSI7'] <= 50) & (df_multi['FearGreedIndex'] <= 40) & (df_multi['VIX_Pct'] >= 0.40) & (df_multi['VVIX_Pct'] >= 0.40)),
        ((140 / (df_multi['SOXX_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 2 >= 6.0) & (df_multi['FGI_Pct'] <= 0.35)),
        ((df_multi['SOXX_%B'] <= 0.20) & (df_multi['SOXX_RSI7'] <= 50) & (df_multi['FearGreedIndex'] <= 45) & (df_multi['VIX_Pct'] >= 0.40) & (df_multi['VVIX_Pct'] >= 0.40)),
        ((100 / (df_multi['SOXX_RSI7'] + 1e-5) + df_multi['DD_Pct'] * 2 >= 5.0) & (df_multi['FGI_Pct'] <= 0.35)),
        (((40 - df_multi['FearGreedIndex']) * (1.5 - df_multi['SOXX_%B'] * 1.5) >= 25) & (df_multi['VVIX_Pct'] >= 0.30) & (df_multi['DD_Pct'] >= 0.50)),
        (((35 - df_multi['FearGreedIndex']) * (1.5 - df_multi['SOXX_%B'] * 1.5) >= 20) & (df_multi['VVIX_Pct'] >= 0.30) & (df_multi['DD_Pct'] >= 0.50)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 0.5) & (df_multi['FearGreedIndex'] <= 18) & (df_multi['SOXX_DD'] >= 0.05)),
        ((df_multi['VIX_Z'] * df_multi['VVIX_Z'] >= 0.8) & (df_multi['FearGreedIndex'] <= 18) & (df_multi['SOXX_DD'] >= 0.05))
    ]

    # 합산(개수 세기)
    df_multi['multi_count'] = sum((cond & bottom_ma_valid).fillna(False).astype(int) for cond in all_conditions)
    df_soxx['soxx_bottom_multi_flag'] = (df_multi['multi_count'] >= get_7step_quantiles_int(df_multi['multi_count'], min_val=1)[0])

    # 날짜 범위 설정 (기간 필터링)
    if active_period_days:
        target_date_multi = datetime.date.today() - datetime.timedelta(days=active_period_days)
        detected_indices = [i for i, d in enumerate(df_multi.index) if d >= pd.to_datetime(target_date_multi)]
        initial_x_range_multi = [detected_indices[0], len(df_multi.index) - 1] if detected_indices else None
        if detected_indices:
            soxx_1y = df_multi['SOXX'].iloc[detected_indices[0]:]
            q_min, q_max = float(soxx_1y.min()), float(soxx_1y.max())
            soxx_y_range = [q_min * 0.95, q_max * 1.05]
        else:
            soxx_y_range = [float(df_multi['SOXX'].min()) * 0.95, float(df_multi['SOXX'].max()) * 1.05]
    else:
        initial_x_range_multi = None
        q_min, q_max = float(df_multi['SOXX'].min()), float(df_multi['SOXX'].max())
        soxx_y_range = [q_min * 0.95, q_max * 1.05]

    max_soxx_multi = float(df_multi['SOXX'].max()) * 1.2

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

    # SOXX 라인 그래프 (슬로프합탭과 동일한 설정)
    fig_multi.add_trace(go.Scatter(
        x=hd_multi, y=df_multi['SOXX'], name=f'{target_asset} 가격', mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)
    add_ma_lines_to_chart(fig_multi, df_multi, 'SOXX', hd_multi, secondary_y=False)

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
        fig_multi.add_trace(go.Bar(x=hd_multi, y=np.where(cond, max_soxx_multi, np.nan),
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

    fig_multi.update_yaxes(range=soxx_y_range, **crosshair_yaxis(), secondary_y=False, title_text="")
    fig_multi.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)

    fig_multi.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_multi.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_multi.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_multi, use_container_width=True, config=COMMON_CONFIG, key="tab5_multi_chart_v400_soxx")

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




def render_bottom_unified_soxx():
    target_asset = "SOXX"
    with st.spinner("통합지표 데이터를 계산 중입니다..."):
        df_pre = df_soxx.copy()
        bottom_ma_valid = df_soxx['soxx_bottom_ma_filter'].reindex(df_pre.index).fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df_pre.index)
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
    soxx_y_range = None
    if not df_pre_plot.empty:
        if active_period_days:
            target_date = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
            detected_indices = [i for i, d in enumerate(df_pre_plot.index) if d >= target_date]
            if detected_indices:
                initial_x_range = [detected_indices[0], len(df_pre_plot) - 1]
                sub_soxx = df_pre_plot['SOXX'].iloc[detected_indices[0]:]
                soxx_y_range = [float(sub_soxx.min()) * 0.95, float(sub_soxx.max()) * 1.05]
        if soxx_y_range is None:
            soxx_y_range = [float(df_pre_plot['SOXX'].min()) * 0.95, float(df_pre_plot['SOXX'].max()) * 1.05]

    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)

    fig_pre = make_subplots(specs=[[{"secondary_y": True}]])
    hd_pre = [fmt_date_kor(d) for d in df_pre_plot.index]

    fig_pre.add_trace(go.Scatter(
        x=hd_pre, y=df_pre_plot['SOXX'], name=f'{target_asset} 가격', mode='lines+markers',
        line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
        marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
        hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
    ), secondary_y=False)
    add_ma_lines_to_chart(fig_pre, df_pre_plot, 'SOXX', hd_pre, secondary_y=False)

    fig_pre.add_trace(go.Bar(x=hd_pre, y=np.where(c_or_final.reindex(df_pre_plot.index), soxx_y_range[1], np.nan), name='통합 감지 신호 (OR)',
        marker_color='rgba(156, 39, 176, 1.0)',
        marker_line_width=0.5,
        marker_line_color='white',
        hovertemplate=get_color_hover('rgba(156, 39, 176, 1.0)', (c_or_final.reindex(df_pre_plot.index).astype(int) * soxx_y_range[1] > 0))), secondary_y=False)

    fig_pre.update_layout(
        **COMMON_LAYOUT,
        height=480,
        margin=dict(l=0, r=65, t=10, b=10),
        showlegend=False
    )
    fig_pre.update_xaxes(type='category', categoryorder='array', categoryarray=hd_pre, **crosshair_xaxis())
    if initial_x_range:
        fig_pre.update_xaxes(range=initial_x_range)

    fig_pre.update_yaxes(title_text="", range=soxx_y_range, **crosshair_yaxis(), secondary_y=False)
    fig_pre.update_yaxes(range=[0, 1.2], showticklabels=False, showgrid=False, secondary_y=True)

    fig_pre.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_pre.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
    fig_pre.update_annotations(font_size=10, yshift=8, yanchor='bottom')
    st.plotly_chart(fig_pre, use_container_width=True, config=COMMON_CONFIG, key="pre_chart_final_or_v400_soxx")

    stats_pre = calculate_indicator_stats(df_pre, target_asset, pre_conditions)
    render_stats_table(stats_pre, f"통합지표 통합 검증 결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")




def render_bottom_angle_soxx():
    target_asset = "SOXX"
    SLOPE_BOTTOM_CHARTS_TEST = [
        (2, 10, '테스트_슬로프10일합', -11.9),
        (3, 20, '테스트_슬로프20일합', -14.2),
        (4, 30, '테스트_슬로프30일합', -14.2),
        (5, 40, '테스트_슬로프40일합', -14.4),
        (6, 50, '테스트_슬로프50일합', -16.6),
        (7, 60, '테스트_슬로프60일합', -17.0),
        (8, 70, '테스트_슬로프70일합', -27.8),
    ]
    bottom_ma_valid = df_soxx['soxx_bottom_ma_filter'].fillna(False) if 'soxx_bottom_ma_filter' in df_soxx.columns else pd.Series(True, index=df_soxx.index)

    # 동시 감지 갯수 계산 및 저장
    slope_detect_count_test = sum(((df_soxx[sfc] <= thresh) & bottom_ma_valid).astype(int) for _, _, sfc, thresh in SLOPE_BOTTOM_CHARTS_TEST)
    df_soxx['slope_detect_count_test'] = slope_detect_count_test
    df_soxx['soxx_bottom_angle_flag'] = (df_soxx['slope_detect_count_test'] >= 1)

    # 상한 돌파 신호 감지표 (하한 돌파 저점 신호 수집)
    all_top_sl_test = []
    for _, days_t, sfc, thresh in SLOPE_BOTTOM_CHARTS_TEST:
        _cond_sl = (df_soxx[sfc] <= thresh) & bottom_ma_valid
        all_top_sl_test.extend(df_soxx[_cond_sl].index.tolist())
    dc_top_sl_test = Counter(all_top_sl_test)
    parent_dates_sl_test = sorted(list(set(all_top_sl_test)), reverse=True)

    # 7단계 기울기합 (1~7개 동시 감지)
    sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

    if parent_dates_sl_test:
        r100_sl_test = parent_dates_sl_test[:100]
        dates_row_sl_test = []
        counts_row_sl_test = []
        for dt in r100_sl_test:
            cnt = dc_top_sl_test.get(dt, 1)
            bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
            fg = "#FFF"
            dates_row_sl_test.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

            detected_items = []
            for _, days, sc_col, th in SLOPE_BOTTOM_CHARTS_TEST:
                if dt in df_soxx.index and df_soxx.loc[dt, sc_col] <= th:
                    val_diff_pct = (th - df_soxx.loc[dt, sc_col]) / abs(th)
                    if 0.0 <= val_diff_pct <= 0.40:
                        color = '#4CAF50'
                    elif 0.40 < val_diff_pct <= 0.60:
                        color = '#FBC02D'
                    elif 0.60 < val_diff_pct <= 0.80:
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


    hd_df = [fmt_date_kor(d) for d in df_soxx.index]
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
            10: ('테스트_슬로프10일합', -11.9),
            20: ('테스트_슬로프20일합', -14.2),
            30: ('테스트_슬로프30일합', -14.2),
            40: ('테스트_슬로프40일합', -14.4),
            50: ('테스트_슬로프50일합', -16.6),
            60: ('테스트_슬로프60일합', -17.0),
            70: ('테스트_슬로프70일합', -27.8),
    }

        for idx, choice in enumerate(selected_bottom_slopes_test):
            row_i = idx + 1
            sf = (idx == 0)

            if choice == "슬로프통합":
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                add_ma_lines_to_chart(fig_dsi_test, df_soxx, 'SOXX', hd_df, row=row_i, col=1, secondary_y=False)

                detect_levels_test = [
                    ((df_soxx['slope_detect_count_test'] >= sl_r) & (df_soxx['slope_detect_count_test'] < sl_o), 'rgba(213, 0, 0, 1.0)'),
                    ((df_soxx['slope_detect_count_test'] >= sl_o) & (df_soxx['slope_detect_count_test'] < sl_y), 'rgba(239, 108, 0, 1.0)'),
                    ((df_soxx['slope_detect_count_test'] >= sl_y) & (df_soxx['slope_detect_count_test'] < sl_g), 'rgba(251, 192, 45, 1.0)'),
                    ((df_soxx['slope_detect_count_test'] >= sl_g) & (df_soxx['slope_detect_count_test'] < sl_s), 'rgba(76, 175, 80, 1.0)'),
                    ((df_soxx['slope_detect_count_test'] >= sl_s) & (df_soxx['slope_detect_count_test'] < sl_n), 'rgba(129, 212, 250, 1.0)'),
                    ((df_soxx['slope_detect_count_test'] >= sl_n) & (df_soxx['slope_detect_count_test'] < sl_p), 'rgba(40, 53, 147, 1.0)'),
                    ((df_soxx['slope_detect_count_test'] >= sl_p), 'rgba(156, 39, 176, 1.0)'),
                ]
                for cond_bar, bar_color in detect_levels_test:
                    fig_dsi_test.add_trace(go.Bar(x=hd_df,
                        y=np.where(cond_bar, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
                        marker_line_width=0.5,
                        marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

            else:
                days = int(choice.replace("일합", ""))
                sc, thresh = chart_info_map_test[days]

                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                add_ma_lines_to_chart(fig_dsi_test, df_soxx, 'SOXX', hd_df, row=row_i, col=1, secondary_y=False)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=df_soxx[sc],name=f'테스트슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'테스트슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=[-thresh]*len(hd_df),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)
                fig_dsi_test.add_trace(go.Scatter(x=hd_df,y=[thresh]*len(hd_df),name='하한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='lower',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                # 초과 비율(%)에 따른 막대 그래프 렌더링 (0% 초과부터 표시)
                diff_pct = (thresh - df_soxx[sc]) / abs(thresh)
                bottom_cond_vals_test = [
                    ((diff_pct >= 0.0) & (diff_pct <= 0.40) & bottom_ma_valid, 'rgba(76, 175, 80, 1.0)'),   # 0~40%: 초록
                    ((diff_pct > 0.40) & (diff_pct <= 0.60) & bottom_ma_valid, 'rgba(251, 192, 45, 1.0)'),    # 40~60%: 노랑
                    ((diff_pct > 0.60) & (diff_pct <= 0.80) & bottom_ma_valid, 'rgba(213, 0, 0, 1.0)'),    # 60~80%: 빨강
                    ((diff_pct > 0.80) & bottom_ma_valid, 'rgba(0, 0, 0, 0.5)'),                             # 80% 초과: 검정
                ]
                for tc, tfc in bottom_cond_vals_test:
                    fig_dsi_test.add_trace(go.Bar(x=hd_df, y=np.where(tc, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

        if active_period_days:
            target_date_dsi = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_indices_dsi = [i for i, d in enumerate(df_soxx.index) if d >= pd.to_datetime(target_date_dsi)]
            initial_x_range_dsi_test = [detected_indices_dsi[0], len(hd_df) - 1] if detected_indices_dsi else None
            if detected_indices_dsi:
                soxx_1y_dsi = df_soxx['SOXX'].iloc[detected_indices_dsi[0]:]
                qmin_dsi, qmax_dsi = float(soxx_1y_dsi.min()), float(soxx_1y_dsi.max())
            else:
                qmin_dsi, qmax_dsi = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())
        else:
            initial_x_range_dsi_test = None
            qmin_dsi, qmax_dsi = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())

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
        st.plotly_chart(fig_dsi_test, use_container_width=True, config=COMMON_CONFIG, key="tab2_us_slope_test_chart_v400_soxx")

    # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (SOXX 테스트 슬로프합 기준)
    slope_rainbow_conditions_test = {
        f"**[보라] 7단계 ({sl_p}개 이상)**": (df_soxx['slope_detect_count_test'] >= sl_p, f"동시 감지 {sl_p}개 이상"),
        f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df_soxx['slope_detect_count_test'] >= sl_n) & (df_soxx['slope_detect_count_test'] < sl_p), f"동시 감지 {sl_n}~{sl_p-1}개"),
        f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df_soxx['slope_detect_count_test'] >= sl_s) & (df_soxx['slope_detect_count_test'] < sl_n), f"동시 감지 {sl_s}~{sl_n-1}개"),
        f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df_soxx['slope_detect_count_test'] >= sl_g) & (df_soxx['slope_detect_count_test'] < sl_s), f"동시 감지 {sl_g}~{sl_s-1}개"),
        f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df_soxx['slope_detect_count_test'] >= sl_y) & (df_soxx['slope_detect_count_test'] < sl_g), f"동시 감지 {sl_y}~{sl_g-1}개"),
        f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df_soxx['slope_detect_count_test'] >= sl_o) & (df_soxx['slope_detect_count_test'] < sl_y), f"동시 감지 {sl_o}~{sl_y-1}개"),
        f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df_soxx['slope_detect_count_test'] >= sl_r) & (df_soxx['slope_detect_count_test'] < sl_o), f"동시 감지 {sl_r}~{sl_o-1}개"),
        "**종합감지(1단계이상)**": (df_soxx['slope_detect_count_test'] >= sl_r, f"동시 감지 {sl_r}개 이상"),
        f"**강력돌파(5단계이상)**": (df_soxx['slope_detect_count_test'] >= sl_s, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
    stats_slope_rainbow_test = calculate_indicator_stats(df_soxx, target_asset, slope_rainbow_conditions_test)
    st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
    render_stats_table(stats_slope_rainbow_test, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 저점 대비 실시간 자동 업데이트)")
    slope_conditions_test_soxx = {
        f"**{days}일합 하한이탈**": ((df_soxx[sfc] <= thresh) & bottom_ma_valid, f"{sfc} <= {thresh}") for days, sfc, thresh in [(10, '테스트_슬로프10일합', -11.9), (20, '테스트_슬로프20일합', -14.2), (30, '테스트_슬로프30일합', -14.2), (40, '테스트_슬로프40일합', -14.4), (50, '테스트_슬로프50일합', -16.6), (60, '테스트_슬로프60일합', -17.0), (70, '테스트_슬로프70일합', -27.8)]
    }
    slope_conditions_test_soxx["**기울기합 종합 감지**"] = (
        ((df_soxx['테스트_슬로프10일합'] <= -11.9) | (df_soxx['테스트_슬로프20일합'] <= -14.2) | (df_soxx['테스트_슬로프30일합'] <= -14.2) | (df_soxx['테스트_슬로프40일합'] <= -14.4) | (df_soxx['테스트_슬로프50일합'] <= -16.6) | (df_soxx['테스트_슬로프60일합'] <= -17.0) | (df_soxx['테스트_슬로프70일합'] <= -27.8)) & bottom_ma_valid, "1개 이상 하한선 이탈"
        )
    stats_slope_test_soxx = calculate_indicator_stats(df_soxx, target_asset, slope_conditions_test_soxx)
    render_stats_table(stats_slope_test_soxx, f"기울기합 저점 검증결과 통계 ({target_asset} 저점 대비 실시간 자동 업데이트)")




def render_top_soxx():
    target_asset = "SOXX"
    if 'df_pre' in locals():
        df_top = df_pre.copy()
    else:
        df_top = df_soxx.copy()

    # SOXX 고점 10~70일 이평 상회 필터 (7개 이평선 중 단 하나라도 SOXX보다 높으면 모든 고점 신호 감지 제외)
    top_ma_valid = df_soxx['soxx_top_ma_filter'].reindex(df_soxx.index).fillna(False) if 'soxx_top_ma_filter' in df_soxx.columns else (
        (df_soxx['SOXX'] >= df_soxx['SOXX'].rolling(10).mean()) &
        (df_soxx['SOXX'] >= df_soxx['SOXX'].rolling(20).mean()) &
        (df_soxx['SOXX'] >= df_soxx['SOXX'].rolling(30).mean()) &
        (df_soxx['SOXX'] >= df_soxx['SOXX'].rolling(40).mean()) &
        (df_soxx['SOXX'] >= df_soxx['SOXX'].rolling(50).mean()) &
        (df_soxx['SOXX'] >= df_soxx['SOXX'].rolling(60).mean()) &
        (df_soxx['SOXX'] >= df_soxx['SOXX'].rolling(70).mean())
    )

    if '_not_bottom' not in locals():
        _not_bottom = ~df_soxx.get('c_or_final', pd.Series(False, index=df_soxx.index)).fillna(False)
    _nb_top = _not_bottom.reindex(df_top.index).fillna(True) & top_ma_valid.reindex(df_top.index).fillna(False)
    _nb_top2 = _nb_top

    # 56지표 및 4대통합 고점 분석용 파생 지표 완벽 준비 (2018~2019 룩백 보존)
    if 'SOXX_Low252' not in df_top.columns:
        df_top['SOXX_Low252'] = df_top['SOXX'].rolling(252, min_periods=1).min()
    if 'SOXX_RU' not in df_top.columns:
        df_top['SOXX_RU'] = (df_top['SOXX'] - df_top['SOXX_Low252']) / (df_top['SOXX_Low252'] + 1e-10)
    if 'RSI_Div' not in df_top.columns:
        df_top['SOXX_20H'] = df_top['SOXX'].rolling(20, min_periods=1).max()
        if 'SOXX_RSI7' in df_top.columns:
            df_top['RSI7_20H'] = df_top['SOXX_RSI7'].rolling(20, min_periods=1).max()
            df_top['RSI_Div'] = (df_top['SOXX'] >= df_top['SOXX_20H'] * 0.99) & (df_top['SOXX_RSI7'] < df_top['RSI7_20H'] - 5)
        elif 'RSI_7' in df_top.columns:
            df_top['SOXX_RSI7'] = df_top['RSI_7']
            df_top['RSI7_20H'] = df_top['SOXX_RSI7'].rolling(20, min_periods=1).max()
            df_top['RSI_Div'] = (df_top['SOXX'] >= df_top['SOXX_20H'] * 0.99) & (df_top['SOXX_RSI7'] < df_top['RSI7_20H'] - 5)
        else:
            df_top['RSI_Div'] = False
    if 'RU_Pct' not in df_top.columns:
        df_top['RU_Pct'] = df_top['SOXX_RU'].rolling(252, min_periods=60).rank(pct=True)

    top_sub_tabs = st.tabs(['7대지표', '공탐변동', '슬로프합', '기울기합', '다중지표', '통합지표'])

    df_test = df_soxx.copy()

    def render_color_dates_html_test_soxx(score_series, df):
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
        vix_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, 'VIX']:.2f}</td>" for d in all_detected_sorted])
        fgi_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, 'FearGreedIndex']:.1f}</td>" for d in all_detected_sorted])

        if '(FGI-VIX)/5' in df.columns:
            fv5_cells = "".join([f"<td style='color:black;font-weight:bold;{TD_SIG}'>{df.loc[d, '(FGI-VIX)/5']:.2f}</td>" for d in all_detected_sorted])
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

    color_map = {
        1: 'rgba(213, 0, 0, 1.0)',
        2: 'rgba(239, 108, 0, 1.0)',
        3: 'rgba(251, 192, 45, 1.0)',
        4: 'rgba(76, 175, 80, 1.0)',
        5: 'rgba(129, 212, 250, 1.0)',
        6: 'rgba(40, 53, 147, 1.0)',
        7: 'rgba(156, 39, 176, 1.0)'
    }
    color_name_map = {1: '빨간색', 2: '주황색', 3: '노란색', 4: '초록색', 5: '하늘색', 6: '남색', 7: '보라색'}
    hd = [fmt_date_kor(d) for d in df_test.index]
    bg_height = float(df_test['SOXX'].max()) * 1.2

    if active_period_days:
        target_dt = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
        try:
            start_idx = df_test.index.get_indexer([target_dt], method='nearest')[0]
        except:
            start_idx = max(0, len(df_test) - active_period_days)
    else:
        start_idx = 0
    end_idx = len(df_test) - 1

    if start_idx < len(df_test):
        soxx_slice = df_test['SOXX'].iloc[start_idx:end_idx+1]
        qmin = float(soxx_slice.min())
        qmax = float(soxx_slice.max())
    else:
        qmin = float(df_test['SOXX'].min())
        qmax = float(df_test['SOXX'].max())

    with top_sub_tabs[1]:
        # SOXX 고점 공탐변동 (저점 공탐변동과 100% 동일한 VIX / FGI / (FGI-VIX)/5 구성)
        soxx_filter = top_ma_valid
        _not_bottom = (~df_soxx['soxx_bottom_Panic_flag']) if 'soxx_bottom_Panic_flag' in df_soxx.columns else pd.Series(True, index=df_soxx.index)
        _cond_base = _not_bottom & soxx_filter

        fv_r, fv_o, fv_y, fv_g, fv_s, fv_n, fv_p = get_7step_target_cutoffs_float(df_soxx.loc[_cond_base, '(FGI-VIX)/5'], ascending=False)

        # 0~7단계 점수를 df_soxx['fv5_slope_detect_count']에 저장하여 7대지표 탭과 실시간 1:1 연동
        _fv_sc_s = np.zeros(len(df_soxx), dtype=int)
        _fv_sc_s = np.where((df_soxx['(FGI-VIX)/5'] >= fv_r) & _cond_base, 1, _fv_sc_s)
        _fv_sc_s = np.where((df_soxx['(FGI-VIX)/5'] >= fv_o) & _cond_base, 2, _fv_sc_s)
        _fv_sc_s = np.where((df_soxx['(FGI-VIX)/5'] >= fv_y) & _cond_base, 3, _fv_sc_s)
        _fv_sc_s = np.where((df_soxx['(FGI-VIX)/5'] >= fv_g) & _cond_base, 4, _fv_sc_s)
        _fv_sc_s = np.where((df_soxx['(FGI-VIX)/5'] >= fv_s) & _cond_base, 5, _fv_sc_s)
        _fv_sc_s = np.where((df_soxx['(FGI-VIX)/5'] >= fv_n) & _cond_base, 6, _fv_sc_s)
        _fv_sc_s = np.where((df_soxx['(FGI-VIX)/5'] >= fv_p) & _cond_base, 7, _fv_sc_s)
        df_soxx['fv5_slope_detect_count'] = pd.Series(_fv_sc_s, index=df_soxx.index)

        color_cond_map_top = [
            ((df_soxx['(FGI-VIX)/5'] >= fv_p) & _cond_base, '#9C27B0', '#FFFFFF', 'rgba(156, 39, 176, 1.0)'),
            ((df_soxx['(FGI-VIX)/5'] >= fv_n) & (df_soxx['(FGI-VIX)/5'] < fv_p) & _cond_base, '#283593', '#FFFFFF', 'rgba(40, 53, 147, 1.0)'),
            ((df_soxx['(FGI-VIX)/5'] >= fv_s) & (df_soxx['(FGI-VIX)/5'] < fv_n) & _cond_base, '#81D4FA', '#000000', 'rgba(129, 212, 250, 1.0)'),
            ((df_soxx['(FGI-VIX)/5'] >= fv_g) & (df_soxx['(FGI-VIX)/5'] < fv_s) & _cond_base, '#4CAF50', '#FFFFFF', 'rgba(76, 175, 80, 1.0)'),
            ((df_soxx['(FGI-VIX)/5'] >= fv_y) & (df_soxx['(FGI-VIX)/5'] < fv_g) & _cond_base, '#FBC02D', '#000000', 'rgba(251, 192, 45, 1.0)'),
            ((df_soxx['(FGI-VIX)/5'] >= fv_o) & (df_soxx['(FGI-VIX)/5'] < fv_y) & _cond_base, '#EF6C00', '#000000', 'rgba(239, 108, 0, 1.0)'),
            ((df_soxx['(FGI-VIX)/5'] >= fv_r) & (df_soxx['(FGI-VIX)/5'] < fv_o) & _cond_base, '#D50000', '#FFFFFF', 'rgba(213, 0, 0, 1.0)'),
        ]

        date_color_map_top = {}
        for cond, bg, fg, _ in reversed(color_cond_map_top):
            for d in df_soxx[cond].index:
                date_color_map_top[d] = (bg, fg)
        all_detected_top_sorted = sorted(date_color_map_top.keys(), reverse=True)[:100]

        TH_SIG_TOP = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"
        TD_SIG_TOP = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

        date_cells_top = "".join([f"<td style='background:{date_color_map_top[d][0]};color:white;font-weight:bold;{TD_SIG_TOP}'>{fmt_date_kor(d)}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""
        vix_cells_top = "".join([f"<td style='color:{date_color_map_top[d][0]};font-weight:bold;{TD_SIG_TOP}'>{df_soxx.loc[d, 'VIX']:.2f}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""
        fgi_cells_top = "".join([f"<td style='color:{date_color_map_top[d][0]};font-weight:bold;{TD_SIG_TOP}'>{df_soxx.loc[d, 'FearGreedIndex']:.1f}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""
        fv5_cells_top = "".join([f"<td style='color:{date_color_map_top[d][0]};font-weight:bold;{TD_SIG_TOP}'>{df_soxx.loc[d, '(FGI-VIX)/5']:.2f}</td>" for d in all_detected_top_sorted]) if all_detected_top_sorted else ""

        _u1 = (
            f"<div style='margin-bottom:0.2rem;'>"
            f"<span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 색깔 감지 날짜 (최근 100개)</span>"
            f"<div style='overflow-x:auto;margin-top:3px;'>"
            f"<table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>"
            f"<tbody>"
            f"<tr><th style='{TH_SIG_TOP}'>날짜</th>{date_cells_top}</tr>"
            f"<tr><th style='{TH_SIG_TOP}'>VIX</th>{vix_cells_top}</tr>"
            f"<tr><th style='{TH_SIG_TOP}'>FGI</th>{fgi_cells_top}</tr>"
            f"<tr><th style='{TH_SIG_TOP}'>FV5</th>{fv5_cells_top}</tr>"
            f"</tbody>"
            f"</table></div></div>"
        )
        st.session_state['summary_soxx_high_1_panic'] = _u1
        st.markdown(_u1, unsafe_allow_html=True)

        hd_df = [fmt_date_kor(d) for d in df_soxx.index]

        fig_dsi = make_subplots(specs=[[{"secondary_y": True}]])
        add_ma_lines_to_chart(fig_dsi, df_soxx, 'SOXX', hd_df, secondary_y=False)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df_soxx['SOXX'], name=target_asset, mode='lines+markers', line=dict(color='rgba(0, 0, 0, 0.5)', width=3), marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)), showlegend=False, hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'), secondary_y=False)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df_soxx['VIX'], name='VIX', line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7), showlegend=False, hovertemplate='VIX: %{y:.2f}<extra></extra>'), secondary_y=True)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df_soxx['FearGreedIndex'], name='FGI', line=dict(color='rgba(235, 170, 0, 0.95)', width=0.7), showlegend=False, hovertemplate='FGI: %{y:.1f}<extra></extra>'), secondary_y=True)
        fig_dsi.add_trace(go.Scatter(x=hd_df, y=df_soxx['(FGI-VIX)/5'], name='(FGI-VIX)/5', line=dict(color='rgba(0, 128, 0, 0.7)', width=0.7), showlegend=False, hovertemplate='(FGI-VIX)/5: %{y:.2f}<extra></extra>'), secondary_y=True)

        max_soxx_top_p = float(df_soxx['SOXX'].max()) * 1.2
        for cond_bar, _bg, _fg, bar_color in color_cond_map_top:
            fig_dsi.add_trace(go.Bar(x=hd_df, y=np.where(cond_bar, max_soxx_top_p, np.nan), marker_color=bar_color, showlegend=False, marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), secondary_y=False)

        if active_period_days:
            target_date_dsi = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_dsi = [i for i, d in enumerate(df_soxx.index) if d >= pd.to_datetime(target_date_dsi)]
            initial_x_dsi = [detected_dsi[0], len(hd_df) - 1] if detected_dsi else None
            if detected_dsi:
                soxx_1y_dsi = df_soxx['SOXX'].iloc[detected_dsi[0]:]
                qmin_dsi, qmax_dsi = float(soxx_1y_dsi.min()), float(soxx_1y_dsi.max())
            else:
                qmin_dsi, qmax_dsi = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())
        else:
            initial_x_dsi = None
            qmin_dsi, qmax_dsi = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())

        fig_dsi.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        if initial_x_dsi:
            fig_dsi.update_xaxes(range=initial_x_dsi, type='category', **crosshair_xaxis())
        else:
            fig_dsi.update_xaxes(type='category', **crosshair_xaxis())

        fig_dsi.update_yaxes(range=[qmin_dsi * 0.95, qmax_dsi * 1.05], **crosshair_yaxis(), secondary_y=False)
        fig_dsi.update_yaxes(**crosshair_yaxis(range=[-10, 120]), secondary_y=True)
        fig_dsi.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_dsi.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_dsi, use_container_width=True, config=COMMON_CONFIG, key="tab_top1_dsi_chart_v480_soxx")

        fgi_top_conditions_soxx = {
            f"**[빨간색] 1단계 (FV5 {fv_r:.2f}~{fv_o:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_r) & (df_soxx['(FGI-VIX)/5'] < fv_o) & _cond_base, f"FV5 {fv_r:.2f} ~ {fv_o:.2f}"),
            f"**[주황색] 2단계 (FV5 {fv_o:.2f}~{fv_y:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_o) & (df_soxx['(FGI-VIX)/5'] < fv_y) & _cond_base, f"FV5 {fv_o:.2f} ~ {fv_y:.2f}"),
            f"**[노란색] 3단계 (FV5 {fv_y:.2f}~{fv_g:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_y) & (df_soxx['(FGI-VIX)/5'] < fv_g) & _cond_base, f"FV5 {fv_y:.2f} ~ {fv_g:.2f}"),
            f"**[초록색] 4단계 (FV5 {fv_g:.2f}~{fv_s:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_g) & (df_soxx['(FGI-VIX)/5'] < fv_s) & _cond_base, f"FV5 {fv_g:.2f} ~ {fv_s:.2f}"),
            f"**[하늘색] 5단계 (FV5 {fv_s:.2f}~{fv_n:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_s) & (df_soxx['(FGI-VIX)/5'] < fv_n) & _cond_base, f"FV5 {fv_s:.2f} ~ {fv_n:.2f}"),
            f"**[남색] 6단계 (FV5 {fv_n:.2f}~{fv_p:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_n) & (df_soxx['(FGI-VIX)/5'] < fv_p) & _cond_base, f"FV5 {fv_n:.2f} ~ {fv_p:.2f}"),
            f"**[보라색] 7단계 (FV5 >= {fv_p:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_p) & _cond_base, f"FV5 >= {fv_p:.2f}"),
            f"**공탐변동 종합 감지 (FV5 >= {fv_r:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_r) & _cond_base, f"FV5 >= {fv_r:.2f} (1단계 이상 감지)"),
            f"**강력돌파(5단계이상, FV5 >= {fv_s:.2f})**": ((df_soxx['(FGI-VIX)/5'] >= fv_s) & _cond_base, f"FV5 >= {fv_s:.2f} (5~7단계 감지)")
        }
        stats_top_fv5_multi = calculate_top_stats(df_soxx, target_asset, fgi_top_conditions_soxx, ru_threshold=0.10)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_fv5_multi, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")


    with top_sub_tabs[2]:
        SLOPE_TOP_CHARTS = [
            (2, 10, '슬로프10일합', 18.5),
            (3, 20, '슬로프20일합', 18.5),
            (4, 30, '슬로프30일합', 21.4),
            (5, 40, '슬로프40일합', 26.0),
            (6, 50, '슬로프50일합', 33.2),
            (7, 60, '슬로프60일합', 42.6),
            (8, 70, '슬로프70일합', 54.1),
        ]

        # 동시 감지 갯수 계산 및 저장 (저점일 및 10~70일선 하회 제외)
        _not_bottom_slope = (~df_soxx.get('soxx_bottom_slope_flag', pd.Series(False, index=df_soxx.index)).fillna(False)) & top_ma_valid
        _raw_top_sl = sum(((df_soxx[sfc] >= thresh) & _not_bottom_slope).astype(int) for _, _, sfc, thresh in SLOPE_TOP_CHARTS)
        top_slope_detect_count = pd.Series(np.where(
            ((_raw_top_sl == 1) & (df_soxx['SOXX_RSI7'] >= 75.5)) |
            ((_raw_top_sl == 2) & (df_soxx['SOXX_RSI7'] >= 75.3)) |
            ((_raw_top_sl == 3) & (df_soxx['SOXX_RSI7'] >= 73.2)) |
            (_raw_top_sl >= 4), _raw_top_sl, 0), index=df_soxx.index)
        df_soxx['top_slope_detect_count'] = top_slope_detect_count

        # 상한 돌파 신호 감지표 (저점일 제외, 1~3단계 단기 과열 필터 적용)
        all_top_sl = []
        for _, days_t, sfc, thresh in SLOPE_TOP_CHARTS:
            _cond_sl = (df_soxx[sfc] >= thresh) & _not_bottom_slope
            all_top_sl.extend(df_soxx[_cond_sl].index.tolist())
        dc_top_sl = Counter(all_top_sl)
        parent_dates_sl = [dt for dt in sorted(list(set(all_top_sl)), reverse=True) if df_soxx.loc[dt, 'top_slope_detect_count'] >= 1]

        # 7단계 슬로프합 동시 감지 갯수 단계 (1~7개 고정)
        sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

        if parent_dates_sl:
            r100_sl = parent_dates_sl[:100]
            dates_row_sl = []
            counts_row_sl = []
            for dt in r100_sl:
                cnt = dc_top_sl.get(dt, 1)
                bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
                fg = "#FFF"
                dates_row_sl.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

                detected_items = []
                for _, days, sc_col, th in SLOPE_TOP_CHARTS:
                    if dt in df_soxx.index and df_soxx.loc[dt, sc_col] >= th:
                        val_diff_pct = (df_soxx.loc[dt, sc_col] - th) / th
                        if 0.0 <= val_diff_pct <= 0.40:
                            color = '#4CAF50'
                        elif 0.40 < val_diff_pct <= 0.60:
                            color = '#FBC02D'
                        elif 0.60 < val_diff_pct <= 0.80:
                            color = '#D50000'
                        else:
                            color = '#595959'
                        detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
                    else:
                        detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")

                val_str = "<br>".join(detected_items)
                counts_row_sl.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")

            dates_str_val2 = "".join(dates_row_sl)
            counts_str_val2 = "".join(counts_row_sl)
            _u2 = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 고점 과열 감지 날짜 (최근 100개, 저점 감지일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_val2}</tr>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>감지</th>{counts_str_val2}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_2_slope'] = _u2
            st.markdown(_u2, unsafe_allow_html=True)

        slope_options = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
        selected_slopes = ["슬로프통합"]

        hd_top_sl = [fmt_date_kor(d) for d in df_soxx.index]

        if not selected_slopes:
            st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
        else:
            num_charts = len(selected_slopes)
            fig_top_sl = make_subplots(rows=num_charts, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(480, num_charts * 480), 4) if num_charts > 1 else 0.0),
                subplot_titles=tuple(selected_slopes),
                specs=[[{"secondary_y": True}]]*num_charts)

            chart_info_map = {
                10: ('슬로프10일합', 18.5),
                20: ('슬로프20일합', 18.5),
                30: ('슬로프30일합', 21.4),
                40: ('슬로프40일합', 26.0),
                50: ('슬로프50일합', 33.2),
                60: ('슬로프60일합', 42.6),
                70: ('슬로프70일합', 54.1),
        }

            for idx, choice in enumerate(selected_slopes):
                row_i = idx + 1
                sf = (idx == 0)

                if choice == "슬로프통합":
                    add_ma_lines_to_chart(fig_top_sl, df_soxx, 'SOXX', hd_top_sl, row=row_i, col=1, secondary_y=False)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)

                    detect_levels_sl = [
                        ((df_soxx['top_slope_detect_count'] >= sl_r) & (df_soxx['top_slope_detect_count'] < sl_o), 'rgba(213, 0, 0, 1.0)'),
                        ((df_soxx['top_slope_detect_count'] >= sl_o) & (df_soxx['top_slope_detect_count'] < sl_y), 'rgba(239, 108, 0, 1.0)'),
                        ((df_soxx['top_slope_detect_count'] >= sl_y) & (df_soxx['top_slope_detect_count'] < sl_g), 'rgba(251, 192, 45, 1.0)'),
                        ((df_soxx['top_slope_detect_count'] >= sl_g) & (df_soxx['top_slope_detect_count'] < sl_s), 'rgba(76, 175, 80, 1.0)'),
                        ((df_soxx['top_slope_detect_count'] >= sl_s) & (df_soxx['top_slope_detect_count'] < sl_n), 'rgba(129, 212, 250, 1.0)'),
                        ((df_soxx['top_slope_detect_count'] >= sl_n) & (df_soxx['top_slope_detect_count'] < sl_p), 'rgba(40, 53, 147, 1.0)'),
                        ((df_soxx['top_slope_detect_count'] >= sl_p), 'rgba(156, 39, 176, 1.0)'),
                    ]
                    for cond_bar, bar_color in detect_levels_sl:
                        fig_top_sl.add_trace(go.Bar(x=hd_top_sl,
                            y=np.where(cond_bar, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False,
                            marker_line_width=0.5,
                            marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

                else:
                    days = int(choice.replace("일합", ""))
                    sc, thresh = chart_info_map[days]

                    add_ma_lines_to_chart(fig_top_sl, df_soxx, 'SOXX', hd_top_sl, row=row_i, col=1, secondary_y=False)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=df_soxx[sc],name=f'슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                    fig_top_sl.add_trace(go.Scatter(x=hd_top_sl,y=[thresh]*len(hd_top_sl),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper_top',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                    diff_pct = (df_soxx[sc] - thresh) / thresh
                    top_cond_vals = [
                        (((diff_pct >= 0.0) & (diff_pct <= 0.40)) & _not_bottom_slope, 'rgba(76, 175, 80, 1.0)'),
                        (((diff_pct > 0.40) & (diff_pct <= 0.60)) & _not_bottom_slope, 'rgba(251, 192, 45, 1.0)'),
                        (((diff_pct > 0.60) & (diff_pct <= 0.80)) & _not_bottom_slope, 'rgba(213, 0, 0, 1.0)'),
                        ((diff_pct > 0.80) & _not_bottom_slope, 'rgba(0, 0, 0, 0.5)'),
                    ]
                    for tc, tfc in top_cond_vals:
                        fig_top_sl.add_trace(go.Bar(x=hd_top_sl, y=np.where(tc, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

            if active_period_days:
                target_date_tsl = datetime.date.today() - datetime.timedelta(days=active_period_days)
                detected_tsl = [i for i, d in enumerate(df_soxx.index) if d >= pd.to_datetime(target_date_tsl)]
                initial_x_tsl = [detected_tsl[0], len(hd_top_sl) - 1] if detected_tsl else None
                if detected_tsl:
                    soxx_1y_tsl = df_soxx['SOXX'].iloc[detected_tsl[0]:]
                    qmin_tsl, qmax_tsl = float(soxx_1y_tsl.min()), float(soxx_1y_tsl.max())
                else:
                    qmin_tsl, qmax_tsl = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())
            else:
                initial_x_tsl = None
                qmin_tsl, qmax_tsl = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())

            chart_height = max(480, num_charts * 480)
            layout_params_tsl = COMMON_LAYOUT.copy()
            layout_params_tsl.pop('shapes', None)

            shapes = []
            for idx in range(num_charts):
                y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
        # rect shape removed

            fig_top_sl.update_layout(**layout_params_tsl, height=chart_height, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes)

            for idx, choice in enumerate(selected_slopes):
                row_i = idx + 1
                fig_top_sl.update_yaxes(range=[qmin_tsl*0.95,qmax_tsl*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
                if choice == "슬로프통합":
                    fig_top_sl.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
                else:
                    fig_top_sl.update_yaxes(range=[-180,250],tick0=-180,dtick=30,**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)

            if initial_x_tsl:
                fig_top_sl.update_xaxes(range=initial_x_tsl, type='category', **crosshair_xaxis())
            else:
                fig_top_sl.update_xaxes(type='category', **crosshair_xaxis())
            fig_top_sl.update_annotations(font_size=10, yshift=8, yanchor='bottom')

            fig_top_sl.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_top_sl, use_container_width=True, config=COMMON_CONFIG, key="top_tab_slope_chart_v400_soxx")

        # 슬로프합 고점 검증결과 표
        slope_top_conditions = {
            "**10일합 상한돌파**": ((df_soxx['슬로프10일합'] >= 18.5) & _not_bottom_slope, "슬로프10일합 ≥ 18.5"),
            "**20일합 상한돌파**": ((df_soxx['슬로프20일합'] >= 18.5) & _not_bottom_slope, "슬로프20일합 ≥ 18.5"),
            "**30일합 상한돌파**": ((df_soxx['슬로프30일합'] >= 21.4) & _not_bottom_slope, "슬로프30일합 ≥ 21.4"),
            "**40일합 상한돌파**": ((df_soxx['슬로프40일합'] >= 26.0) & _not_bottom_slope, "슬로프40일합 ≥ 26.0"),
            "**50일합 상한돌파**": ((df_soxx['슬로프50일합'] >= 33.2) & _not_bottom_slope, "슬로프50일합 ≥ 33.2"),
            "**60일합 상한돌파**": ((df_soxx['슬로프60일합'] >= 42.6) & _not_bottom_slope, "슬로프60일합 ≥ 42.6"),
            "**70일합 상한돌파**": ((df_soxx['슬로프70일합'] >= 54.1) & _not_bottom_slope, "슬로프70일합 ≥ 54.1"),
            "**슬로프합 고점 종합**": (
                ((df_soxx['슬로프10일합'] >= 18.5) | (df_soxx['슬로프20일합'] >= 18.5) | (df_soxx['슬로프30일합'] >= 21.4) | (df_soxx['슬로프40일합'] >= 26.0) | (df_soxx['슬로프50일합'] >= 33.2) | (df_soxx['슬로프60일합'] >= 42.6) | (df_soxx['슬로프70일합'] >= 54.1)) & _not_bottom_slope,
                "1개 이상 상한선 돌파 (저점일 및 10~70MA 하회 제외)"
            )
    }
        # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (SOXX 고점 슬로프합 기준)
        slope_multi_conditions_us = {
            f"**[보라] 7단계 ({sl_p}개 이상)**": (df_soxx['top_slope_detect_count'] >= sl_p, f"동시 감지 {sl_p}개 이상"),
            f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df_soxx['top_slope_detect_count'] >= sl_n) & (df_soxx['top_slope_detect_count'] < sl_p), f"동시 감지 {sl_n}~{sl_p-1}개"),
            f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df_soxx['top_slope_detect_count'] >= sl_s) & (df_soxx['top_slope_detect_count'] < sl_n), f"동시 감지 {sl_s}~{sl_n-1}개"),
            f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df_soxx['top_slope_detect_count'] >= sl_g) & (df_soxx['top_slope_detect_count'] < sl_s), f"동시 감지 {sl_g}~{sl_s-1}개"),
            f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df_soxx['top_slope_detect_count'] >= sl_y) & (df_soxx['top_slope_detect_count'] < sl_g), f"동시 감지 {sl_y}개 & RSI7 >= 73.2"),
            f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df_soxx['top_slope_detect_count'] >= sl_o) & (df_soxx['top_slope_detect_count'] < sl_y), f"동시 감지 {sl_o}개 & RSI7 >= 75.3"),
            f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df_soxx['top_slope_detect_count'] >= sl_r) & (df_soxx['top_slope_detect_count'] < sl_o), f"동시 감지 {sl_r}개 & RSI7 >= 75.5"),
        "**종합감지(1단계이상)**": (df_soxx['top_slope_detect_count'] >= sl_r, f"동시 감지 {sl_r}개 이상"),
            f"**강력돌파(5단계이상)**": (df_soxx['top_slope_detect_count'] >= sl_s, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
        stats_top_sl_multi = calculate_top_stats(df_soxx, target_asset, slope_multi_conditions_us)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_sl_multi, f"고점 지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")
        stats_top_sl = calculate_top_stats(df_soxx, target_asset, slope_top_conditions)
        render_top_stats_table(stats_top_sl, f"슬로프 10~70일합 고점 검증결과 통계 ({target_asset} 고점 대비)")

    # ── 소분류 4: 다중지표 고점 ──
    with top_sub_tabs[4]:
        _not_bottom_multi = ~df_soxx.get('soxx_bottom_multi_flag', pd.Series(False, index=df_soxx.index)).fillna(False)
        _nb_top = _not_bottom_multi.reindex(df_top.index).fillna(True) & top_ma_valid.reindex(df_top.index).fillna(False)

        # SOXX_RU 백분위 추가 (저점 DD_Pct 대칭용, 2018~2019 룩백 보존)
        if 'RU_Pct' not in df_top.columns:
            df_top['RU_Pct'] = df_top['SOXX_RU'].rolling(252, min_periods=60).rank(pct=True)

        # 신규 7개 고점 과열 보조지표 (RSI2, StochRSI, MACD_Hist_Z, ROC10, CCI_Proxy)
        if 'SOXX_RSI2' not in df_top.columns:
            _d_soxx = df_top['SOXX'].diff()
            _g2_s = _d_soxx.clip(lower=0).rolling(2, min_periods=1).mean()
            _l2_s = (-_d_soxx.clip(upper=0)).rolling(2, min_periods=1).mean()
            df_top['SOXX_RSI2'] = 100.0 - (100.0 / (1.0 + _g2_s / (_l2_s + 1e-9)))
        if 'SOXX_StochRSI' not in df_top.columns:
            _rsi_min14_s = df_top['SOXX_RSI'].rolling(14, min_periods=1).min()
            _rsi_max14_s = df_top['SOXX_RSI'].rolling(14, min_periods=1).max()
            df_top['SOXX_StochRSI'] = (df_top['SOXX_RSI'] - _rsi_min14_s) / (_rsi_max14_s - _rsi_min14_s + 1e-9)
        if 'SOXX_MACD_Hist_Z' not in df_top.columns:
            _mh_m_s = df_top['MACD_Hist'].rolling(60, min_periods=10).mean()
            _mh_s_s = df_top['MACD_Hist'].rolling(60, min_periods=10).std()
            df_top['SOXX_MACD_Hist_Z'] = (df_top['MACD_Hist'] - _mh_m_s) / (_mh_s_s + 1e-9)
        if 'SOXX_ROC10' not in df_top.columns:
            df_top['SOXX_ROC10'] = df_top['SOXX'].pct_change(10) * 100.0
        if 'SOXX_CCI_Proxy' not in df_top.columns:
            _ma20_s = df_top['SOXX'].rolling(20, min_periods=1).mean()
            _md20_s = (df_top['SOXX'] - _ma20_s).abs().rolling(20, min_periods=1).mean()
            df_top['SOXX_CCI_Proxy'] = (df_top['SOXX'] - _ma20_s) / (0.015 * _md20_s + 1e-9) / 100.0

        factor = 0.65

        # 56개 고점 후보 조건들 (저점 49개 조건과 1:1 매칭 반전 + 신규 고점 과열 보조지표 7개)
        top_multi_conditions_list = [
            # 지표개발 반전 19개
            (df_top['SOXX_%B'] * (df_top['HYG_RSI'] / 100) >= 0.75 * factor) & _nb_top,
            ((100 - df_top['FearGreedIndex']) * np.exp(-df_top['TNX_ROC'] * 2) / (df_top['VIX'] + 1e-10) >= 6.0 * factor) & _nb_top,
            (((df_top['FearGreedIndex'] - 50) / 20 + (df_top['SOXX_RSI'] - 50) / 15 + (df_top['SOXX_%B'] - 0.5) / 0.25 - df_top['VIX_Z']) >= 4.0 * factor) & _nb_top,
            ((df_top['SOXX_%B'] >= 0.99 * factor) & (df_top['FearGreedIndex'] >= 94 * factor) & (df_top['VIX'] <= 12 / factor)) & _nb_top,
            ((df_top['SOXX_%B'] >= 1.05 * factor) & (df_top['FearGreedIndex'] >= 93 * factor)) & _nb_top,
            ((df_top['슬로프10일합'] >= 15.5) & (df_top['VIX'] <= 12 / factor) & (df_top['FearGreedIndex'] >= 91 * factor)) & _nb_top,
            ((df_top['슬로프40일합'] >= 28.0) & (df_top['FearGreedIndex'] >= 92 * factor) & (df_top['SOXX_%B'] >= 0.98 * factor)) & _nb_top,
            ((df_top['HYG_RSI'] >= 82 * factor) & (df_top['VIX'] <= 11 / factor)) & _nb_top,
            ((df_top['FearGreedIndex'] >= 92 * factor) & (df_top['VIX'] <= 13 / factor) & (df_top['HYG_RSI'] >= 78 * factor)) & _nb_top,
            ((df_top['슬로프5일합'] >= 12.0) & (df_top['SOXX_RSI'] >= 78 * factor) & (df_top['VIX'] <= 13 / factor)) & _nb_top,
            ((df_top['SOXX_RSI7'] >= 85 * factor) & (df_top['FearGreedIndex'] >= 85 * factor)) & _nb_top,
            ((df_top['SOXX_RSI7'] >= 82 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
            ((df_top['SOXX_RSI7'] >= 80 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
            ((df_top['SOXX_RSI7'] >= 78 * factor) & (df_top['FearGreedIndex'] >= 88 * factor)) & _nb_top,
            ((df_top['VVIX_Z'] <= -2.5 * factor) & (df_top['FearGreedIndex'] >= 85 * factor)) & _nb_top,
            ((df_top['VVIX_Z'] <= -2.0 * factor) & (df_top['FearGreedIndex'] >= 80 * factor)) & _nb_top,
            ((df_top['VVIX_Pct'] <= 0.10 * factor) & (df_top['FearGreedIndex'] >= 90 * factor)) & _nb_top,
            ((df_top['VVIX_Pct'] <= 0.10 * factor) & (df_top['SOXX_RSI7'] >= 78 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'].diff(7) >= 20 * factor) & (df_top['VIX_Pct'] <= 0.15 * factor)) & _nb_top,
            # 적중집중 반전 10개
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 72 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 60 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            (((df_top['SOXX_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 6.5 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            (((1000 / (df_top['VIX'] * df_top['VVIX'] + 1e-5)) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 90 * factor) & (df_top['SOXX_RU'] >= 0.25 * factor)) & _nb_top,
            (((1000 / (df_top['VIX'] * df_top['VVIX'] + 1e-5)) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 90 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 65 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 50 * factor) & (df_top['VVIX_Pct'] <= 0.30 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 72 * factor) & (df_top['VVIX_Pct'] <= 0.20 * factor)) & _nb_top,
            ((np.log(np.maximum(-df_top['VVIX_Z'] + 5.0, 1e-5)) * (1 - df_top['VIX_Pct']) >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['SOXX_%B'] >= 0.85 * factor)) & _nb_top,
            (((100 - df_top['FearGreedIndex']) * np.exp(-df_top['TNX_ROC'] * 3) <= 15 / factor) & (df_top['SOXX_RSI7'] >= 72 * factor) & (df_top['VIX_Pct'] <= 0.20 * factor)) & _nb_top,
            # 균형집중 반전 10개
            (((df_top['SOXX_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 5.5 * factor) & (df_top['FearGreedIndex'] >= 70 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            (((df_top['SOXX_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 4.5 * factor) & (df_top['FearGreedIndex'] >= 78 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['SOXX_%B'] >= 0.90 * factor) & (df_top['SOXX_RSI7'] >= 60 * factor) & (df_top['FearGreedIndex'] >= 70 * factor) & (df_top['VIX_Pct'] <= 0.40 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor)) & _nb_top,
            (((df_top['SOXX_RSI7'] / 100) + df_top['RU_Pct'] * 3 >= 2.5 * factor) & (df_top['FGI_Pct'] >= 0.70 * factor)) & _nb_top,
            (((df_top['SOXX_RSI7'] / 100) + df_top['RU_Pct'] * 4 >= 3.0 * factor) & (df_top['FGI_Pct'] >= 0.70 * factor)) & _nb_top,
            ((df_top['SOXX_%B'] >= 0.85 * factor) & (df_top['SOXX_RSI7'] >= 65 * factor) & (df_top['FearGreedIndex'] >= 80 * factor) & (df_top['VIX_Pct'] <= 0.40 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 60 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor) & (df_top['RU_Pct'] >= 0.70 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 70 * factor) & (df_top['VVIX_Pct'] <= 0.50 * factor) & (df_top['RU_Pct'] >= 0.40 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.8 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 1.0 * factor) & (df_top['FearGreedIndex'] >= 88 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            # 포착집중 반전 10개
            (((df_top['SOXX_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 3.5 * factor) & (df_top['FearGreedIndex'] >= 60 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            (((df_top['SOXX_RSI7'] / (df_top['VVIX'] + 1e-5)) >= 4.0 * factor) & (df_top['FearGreedIndex'] >= 55 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['SOXX_%B'] >= 0.75 * factor) & (df_top['SOXX_RSI7'] >= 50 * factor) & (df_top['FearGreedIndex'] >= 60 * factor) & (df_top['VIX_Pct'] <= 0.60 * factor) & (df_top['VVIX_Pct'] <= 0.60 * factor)) & _nb_top,
            (((df_top['SOXX_RSI7'] / 100) + df_top['RU_Pct'] * 2 >= 2.0 * factor) & (df_top['FGI_Pct'] >= 0.65 * factor)) & _nb_top,
            ((df_top['SOXX_%B'] >= 0.80 * factor) & (df_top['SOXX_RSI7'] >= 50 * factor) & (df_top['FearGreedIndex'] >= 55 * factor) & (df_top['VIX_Pct'] <= 0.60 * factor) & (df_top['VVIX_Pct'] <= 0.60 * factor)) & _nb_top,
            (((df_top['SOXX_RSI7'] / 100) + df_top['RU_Pct'] * 2 >= 1.5 * factor) & (df_top['FGI_Pct'] >= 0.65 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 45 * factor) & (df_top['VVIX_Pct'] <= 0.70 * factor) & (df_top['RU_Pct'] >= 0.50 * factor)) & _nb_top,
            ((df_top['FearGreedIndex'] * df_top['SOXX_%B'] >= 50 * factor) & (df_top['VVIX_Pct'] <= 0.70 * factor) & (df_top['RU_Pct'] >= 0.50 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.3 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            ((df_top['VIX_Z'] * df_top['VVIX_Z'] >= 0.5 * factor) & (df_top['FearGreedIndex'] >= 82 * factor) & (df_top['SOXX_RU'] >= 0.30 * factor)) & _nb_top,
            # 신규 과열 보조지표 7개 (총 56지표)
            ((df_top['SOXX_RSI2'] >= 95.0) & (df_top['SOXX_%B'] >= 0.95) & (df_top['FearGreedIndex'] >= 70)) & _nb_top,
            ((df_top['SOXX_StochRSI'] >= 0.98) & (df_top['SOXX_RSI7'] >= 78) & (df_top['VIX_Pct'] <= 0.25)) & _nb_top,
            ((df_top['SOXX_MACD_Hist_Z'] >= 1.8) & (df_top['SOXX_%B'] >= 0.95) & (df_top['FearGreedIndex'] >= 72)) & _nb_top,
            ((df_top['SOXX_ROC10'] >= 5.5) & (df_top['SOXX_RSI'] >= 70) & (df_top['FearGreedIndex'] >= 75)) & _nb_top,
            ((df_top['SOXX_CCI_Proxy'] >= 1.8) & (df_top['VIX_Z'] <= -0.8) & (df_top['FearGreedIndex'] >= 75)) & _nb_top,
            ((df_top['SOXX_%B'] >= 1.02) & (df_top['SOXX_RSI7'] >= 80) & (df_top['VVIX_Pct'] <= 0.25)) & _nb_top,
            ((df_top['슬로프10일합'] >= 15.5) & (df_top['SOXX_RSI7'] >= 78) & (df_top['FearGreedIndex'] >= 72)) & _nb_top,
        ]

        df_top['top_multi_count'] = sum(cond.reindex(df_top.index).fillna(False).astype(int) for cond in top_multi_conditions_list)

        if active_period_days:
            target_date_tm = datetime.date.today() - datetime.timedelta(days=active_period_days)
            detected_tm = [i for i, d in enumerate(df_top.index) if d >= pd.to_datetime(target_date_tm)]
            initial_x_tm = [detected_tm[0], len(df_top.index) - 1] if detected_tm else None
            if detected_tm:
                soxx_1y_tm = df_top['SOXX'].iloc[detected_tm[0]:]
                soxx_yr_tm = [float(soxx_1y_tm.min()) * 0.95, float(soxx_1y_tm.max()) * 1.05]
            else:
                soxx_yr_tm = [float(df_top['SOXX'].min()) * 0.95, float(df_top['SOXX'].max()) * 1.05]
        else:
            initial_x_tm = None
            soxx_yr_tm = [float(df_top['SOXX'].min()) * 0.95, float(df_top['SOXX'].max()) * 1.05]

        max_soxx_tm = float(df_top['SOXX'].max()) * 1.2

        # 56개 지표 동시 감지 갯수 기반 정수 구간 임계값 산출 (저점 다중지표와 동일 방식, 고유 발생 빈도 보존)
        tm_r, tm_o, tm_y, tm_g, tm_s, tm_n, tm_p = get_7step_quantiles_int(df_top['top_multi_count'], min_val=1)
        _tm_arr = np.zeros(len(df_top), dtype=int)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_r, 1, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_o, 2, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_y, 3, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_g, 4, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_s, 5, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_n, 6, _tm_arr)
        _tm_arr = np.where(df_top['top_multi_count'] >= tm_p, 7, _tm_arr)
        tm_score = pd.Series(_tm_arr, index=df_top.index)
        _tm_clr = {1:'#D50000', 2:'#EF6C00', 3:'#FBC02D', 4:'#4CAF50', 5:'#81D4FA', 6:'#283593', 7:'#9C27B0'}
        _tm_bounds = {1:(tm_r, tm_o-1), 2:(tm_o, tm_y-1), 3:(tm_y, tm_g-1), 4:(tm_g, tm_s-1), 5:(tm_s, tm_n-1), 6:(tm_n, tm_p-1), 7:(tm_p, 999)}
        def _tm_range_str(st_num):
            _mn, _mx = _tm_bounds.get(st_num, (st_num, st_num))
            return f"{_mn}개 이상" if st_num == 7 else (f"{_mn}개" if _mn == _mx else f"{_mn}~{_mx}개")
        top_cond_map = [
            ((df_top['top_multi_count'] >= tm_r) & (df_top['top_multi_count'] < tm_o), 'rgba(213, 0, 0, 1.0)',   '#D50000', f"56개 고점 지표 중 {_tm_range_str(1)} 동시 감지"),  # 빨간색
            ((df_top['top_multi_count'] >= tm_o) & (df_top['top_multi_count'] < tm_y), 'rgba(239, 108, 0, 1.0)', '#EF6C00', f"56개 고점 지표 중 {_tm_range_str(2)} 동시 감지"),  # 주황색
            ((df_top['top_multi_count'] >= tm_y) & (df_top['top_multi_count'] < tm_g), 'rgba(251, 192, 45, 1.0)','#FBC02D', f"56개 고점 지표 중 {_tm_range_str(3)} 동시 감지"),  # 노란색
            ((df_top['top_multi_count'] >= tm_g) & (df_top['top_multi_count'] < tm_s), 'rgba(76, 175, 80, 1.0)', '#4CAF50', f"56개 고점 지표 중 {_tm_range_str(4)} 동시 감지"),  # 초록색
            ((df_top['top_multi_count'] >= tm_s) & (df_top['top_multi_count'] < tm_n), 'rgba(129, 212, 250, 1.0)','#81D4FA',f"56개 고점 지표 중 {_tm_range_str(5)} 동시 감지"),  # 하늘색
            ((df_top['top_multi_count'] >= tm_n) & (df_top['top_multi_count'] < tm_p), 'rgba(40, 53, 147, 1.0)', '#283593', f"56개 고점 지표 중 {_tm_range_str(6)} 동시 감지"),  # 남색
            ((df_top['top_multi_count'] >= tm_p), 'rgba(156, 39, 176, 1.0)','#9C27B0', f"56개 고점 지표 중 {_tm_range_str(7)} 동시 감지"),  # 보라색
        ]

        # 감지 신호표 (1개 이상 감지된 날 기준)
        df_sig_tm = df_top[tm_score >= 1].sort_index(ascending=False).head(100)
        if not df_sig_tm.empty:
            dates_row_tm = []
            counts_row_tm = []
            for dt, row in df_sig_tm.iterrows():
                cnt = row['top_multi_count']
                sc_tm = int(tm_score.loc[dt]) if dt in tm_score.index else 1
                bg = _tm_clr.get(sc_tm, '#D50000')
                fg = "#FFF"
                dates_row_tm.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")
                counts_row_tm.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{int(cnt)}</td>")

            dates_str_tm = "".join(dates_row_tm)
            counts_str_tm = "".join(counts_row_tm)
            _html_summary_us_high_4_multi = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 56지표 고점 감지 신호 (최근 100개, 저점일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_tm}</tr>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>갯수</th>{counts_str_tm}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_4_multi'] = _html_summary_us_high_4_multi
            st.markdown(_html_summary_us_high_4_multi, unsafe_allow_html=True)

        fig_top_multi = make_subplots(specs=[[{"secondary_y": True}]])
        hd_top_multi = [fmt_date_kor(d) for d in df_top.index]

        add_ma_lines_to_chart(fig_top_multi, df_top, 'SOXX', hd_top_multi, secondary_y=False)
        fig_top_multi.add_trace(go.Scatter(x=hd_top_multi, y=df_top['SOXX'], name=f'{target_asset} 가격', mode='lines+markers',
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'), secondary_y=False)

        # 그래프 막대: top_cond_map의 bar_color 사용 (표와 동일 계열)
        for cond, bar_color, tbl_color, label in top_cond_map:
            fig_top_multi.add_trace(go.Bar(x=hd_top_multi, y=np.where(cond, max_soxx_tm, np.nan), marker_color=bar_color, showlegend=False,  marker_line_width=0.5, marker_line_color='white'
                , hovertemplate=get_color_hover(bar_color, cond)), secondary_y=False)

        fig_top_multi.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        if initial_x_tm:
            fig_top_multi.update_xaxes(range=initial_x_tm, type='category', **crosshair_xaxis())
        else:
            fig_top_multi.update_xaxes(type='category', **crosshair_xaxis())
        fig_top_multi.update_yaxes(range=soxx_yr_tm, **crosshair_yaxis(), secondary_y=False, title_text="")
        fig_top_multi.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)

        fig_top_multi.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_top_multi.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_top_multi.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_top_multi, use_container_width=True, config=COMMON_CONFIG, key="top_tab_multi_chart_v400_soxx")

        # 다중지표 고점 검증결과 (저점 다중지표 탭과 동일하게 7단계 구간 통계)
        _tm_min_all = int(df_top.loc[tm_score >= 1, 'top_multi_count'].min()) if (tm_score >= 1).any() else 1
        _tm_min_s5 = int(df_top.loc[tm_score >= 5, 'top_multi_count'].min()) if (tm_score >= 5).any() else 5
        top_multi_verify = {
            f"**[빨강] 1단계 ({_tm_range_str(1)})**": (top_cond_map[0][0], top_cond_map[0][3]),
            f"**[주황] 2단계 ({_tm_range_str(2)})**": (top_cond_map[1][0], top_cond_map[1][3]),
            f"**[노랑] 3단계 ({_tm_range_str(3)})**": (top_cond_map[2][0], top_cond_map[2][3]),
            f"**[초록] 4단계 ({_tm_range_str(4)})**": (top_cond_map[3][0], top_cond_map[3][3]),
            f"**[하늘] 5단계 ({_tm_range_str(5)})**": (top_cond_map[4][0], top_cond_map[4][3]),
            f"**[남색] 6단계 ({_tm_range_str(6)})**": (top_cond_map[5][0], top_cond_map[5][3]),
            f"**[보라] 7단계 ({_tm_range_str(7)})**": (top_cond_map[6][0], top_cond_map[6][3]),
            f"**종합감지(1단계이상)**": (tm_score >= 1, f"56개 고점 지표 중 {_tm_min_all}개 이상 동시 감지 (1단계 이상)"),
            f"**강력돌파(5단계이상)**": (tm_score >= 5, f"56개 고점 지표 중 {_tm_min_s5}개 이상 동시 감지 (5~7단계)"),
    }
        stats_top_multi = calculate_top_stats(df_top, target_asset, top_multi_verify)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_multi, f"지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")

    # ── 소분류 5: 통합지표 고점 ──
    with top_sub_tabs[5]:
        _not_bottom_unified = ~df_soxx.get('c_or_final', pd.Series(False, index=df_soxx.index)).fillna(False)
        _nb_top2 = _not_bottom_unified.reindex(df_top.index).fillna(True) & top_ma_valid.reindex(df_top.index).fillna(False)

        # 후보1: 과열 에너지 공식 (80회 이하 최적화)
        energy_top = (df_top['FearGreedIndex']/100) * df_top['SOXX_%B'] * (df_top['SOXX_RSI7']/100)
        c_top_1 = ((energy_top >= 0.63) & (df_top['VIX_Pct'] <= 0.15)) & _nb_top2

        # 후보2: RSI 다이버전스 + Rally-Up 복합 (80회 이하 최적화)
        c_top_2 = ((df_top['RSI_Div']) & (df_top['SOXX_RU'] >= 0.50) & (df_top['SKEW'] >= 140) & (df_top['VIX_Pct'] <= 0.15)) & _nb_top2

        # 후보3: MACD 전환 + %B 과매수 + VIX 안일 (80회 이하 최적화)
        c_top_3 = ((df_top['MACD_Hist'].diff() < 0) & (df_top['MACD_Hist'] > 0) & (df_top['SOXX_%B'] >= 0.95) & (df_top['VIX_Pct'] <= 0.15)) & _nb_top2

        # 후보4: SKEW 급등 + VIX 저위 + RSI7 과매수 (80회 이하 최적화)
        c_top_4 = ((df_top['SKEW'] >= 140) & (df_top['VIX'] <= 14.5) & (df_top['SOXX_RSI7'] >= 90)) & _nb_top2

        # 후보5: 통합 (OR)
        c_top_all = c_top_1 | c_top_2 | c_top_3 | c_top_4

        # 감지 신호표
        triggered_dates_top = df_top[c_top_all].index.sort_values(ascending=False)
        recent_100_top = triggered_dates_top[:100]
        if len(recent_100_top) > 0:
            dates_row_top = ""
            for dt in recent_100_top:
                cnt = int(c_top_1.loc[dt]) + int(c_top_2.loc[dt]) + int(c_top_3.loc[dt]) + int(c_top_4.loc[dt])
                bg = '#9C27B0'
                fg = '#FFF'
                dates_row_top += f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>"

            dates_str_tu = dates_row_top
            _html_summary_us_high_5_unified = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 4대 통합 고점 감지 신호 (최근 100개, 저점일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_tu}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_5_unified'] = _html_summary_us_high_5_unified
            st.markdown(_html_summary_us_high_5_unified, unsafe_allow_html=True)
            st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)

        # 차트
        df_top_plot = df_top.copy()
        initial_x_tt = None
        soxx_yr_tt = None
        if not df_top_plot.empty:
            if active_period_days:
                target_date_tt = pd.to_datetime(datetime.date.today() - datetime.timedelta(days=active_period_days))
                detected_indices = [i for i, d in enumerate(df_top_plot.index) if d >= target_date_tt]
                if detected_indices:
                    initial_x_tt = [detected_indices[0], len(df_top_plot) - 1]
                    sub_soxx = df_top_plot['SOXX'].iloc[detected_indices[0]:]
                    soxx_yr_tt = [float(sub_soxx.min()) * 0.95, float(sub_soxx.max()) * 1.05]
            if soxx_yr_tt is None:
                soxx_yr_tt = [float(df_top_plot['SOXX'].min()) * 0.95, float(df_top_plot['SOXX'].max()) * 1.05]

            fig_top_final = make_subplots(specs=[[{"secondary_y": True}]])
            hd_top_final = [fmt_date_kor(d) for d in df_top_plot.index]

            add_ma_lines_to_chart(fig_top_final, df_top_plot, 'SOXX', hd_top_final, secondary_y=False)
            fig_top_final.add_trace(go.Scatter(
                x=hd_top_final, y=df_top_plot['SOXX'], name=f'{target_asset} 가격', mode='lines+markers',
                line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
                marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
                hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
            ), secondary_y=False)

            fig_top_final.add_trace(go.Bar(x=hd_top_final, y=np.where(c_top_all.reindex(df_top_plot.index), (soxx_yr_tt[1] if soxx_yr_tt else 600), np.nan), name='통합 고점 감지 (OR)',
                marker_color='rgba(156, 39, 176, 1.0)',
                marker_line_width=0.5, marker_line_color='white',
                hovertemplate=get_color_hover('rgba(156, 39, 176, 1.0)', (c_top_all.reindex(df_top_plot.index).astype(int).values * (soxx_yr_tt[1] if soxx_yr_tt else 600) > 0))), secondary_y=False)

            fig_top_final.update_layout(**COMMON_LAYOUT, height=480, margin=dict(l=0,r=65,t=10,b=10), showlegend=False)
            fig_top_final.update_xaxes(type='category', categoryorder='array', categoryarray=hd_top_final, **crosshair_xaxis())
            if initial_x_tt:
                fig_top_final.update_xaxes(range=initial_x_tt)
            fig_top_final.update_yaxes(title_text="", range=soxx_yr_tt, **crosshair_yaxis(), secondary_y=False)
            fig_top_final.update_yaxes(range=[0, 1.2], showticklabels=False, showgrid=False, secondary_y=True)

            fig_top_final.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_final.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_final.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_top_final, use_container_width=True, config=COMMON_CONFIG, key="top_tab_final_chart_v400_soxx")

            # 통합지표 고점 검증결과 표
            top_final_conditions = {
                "**최종 4대 통합 고점지표 (OR)**": (c_top_all, '4대 고점 조건 중 1개 이상 충족 (저점일 및 10~70MA 하회 제외)'),
                "1. 과열 에너지 공식": (c_top_1, '과열에너지((FGI/100)*%B*(RSI7/100)) >= 0.63 & VIX_Pct <= 0.15'),
                "2. RSI 다이버전스 + RU 복합": (c_top_2, '20일 신고가 RSI7 하락다이버전스 & RU >= 50% & SKEW >= 140 & VIX_Pct <= 0.15'),
                "3. MACD 데드크로스 전환 + %B 과열": (c_top_3, 'MACD_Hist 양수 하락전환 & %B >= 0.95 & VIX_Pct <= 0.15'),
                "4. SKEW 블랙스완 + VIX 안일 + RSI7 극과열": (c_top_4, 'SKEW >= 140 & VIX <= 14.5 & RSI7 >= 90'),
        }
            stats_top_final = calculate_top_stats(df_top, target_asset, top_final_conditions)
            render_top_stats_table(stats_top_final, f"통합 고점지표 검증 결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")

    # ── 소분류 3: 기울기합 고점 ──
    with top_sub_tabs[3]:
        SLOPE_TOP_CHARTS_TEST = [
            (2, 10, '테스트_슬로프10일합', 10.9),
            (3, 20, '테스트_슬로프20일합', 15.3),
            (4, 30, '테스트_슬로프30일합', 19.3),
            (5, 40, '테스트_슬로프40일합', 23.8),
            (6, 50, '테스트_슬로프50일합', 30.5),
            (7, 60, '테스트_슬로프60일합', 39.4),
            (8, 70, '테스트_슬로프70일합', 60.1),
        ]

        # 동시 감지 갯수 계산 및 저장 (저점일 및 10~70일선 하회 제외, 1~3단계 단기 과열 필터 적용)
        _not_bottom_angle = (~df_soxx.get('soxx_bottom_angle_flag', pd.Series(False, index=df_soxx.index)).fillna(False)) & top_ma_valid
        _raw_top_ang = sum(((df_soxx[sfc] >= thresh) & _not_bottom_angle).astype(int) for _, _, sfc, thresh in SLOPE_TOP_CHARTS_TEST)
        top_angle_detect_count = pd.Series(np.where(
            ((_raw_top_ang == 1) & (df_soxx['SOXX_RSI7'] >= 75.1)) |
            ((_raw_top_ang == 2) & (df_soxx['SOXX_RSI7'] >= 82.7)) |
            ((_raw_top_ang == 3) & (df_soxx['SOXX_RSI7'] >= 74.6)) |
            (_raw_top_ang >= 4), _raw_top_ang, 0), index=df_soxx.index)
        df_soxx['top_angle_detect_count'] = top_angle_detect_count

        # 상한 돌파 신호 감지표 (저점일 제외, 1~3단계 단기 과열 필터 적용)
        all_top_sl_test = []
        for _, days_t, sfc, thresh in SLOPE_TOP_CHARTS_TEST:
            _cond_sl = (df_soxx[sfc] >= thresh) & _not_bottom_angle
            all_top_sl_test.extend(df_soxx[_cond_sl].index.tolist())
        dc_top_sl_test = Counter(all_top_sl_test)
        parent_dates_sl_test = [dt for dt in sorted(list(set(all_top_sl_test)), reverse=True) if df_soxx.loc[dt, 'top_angle_detect_count'] >= 1]

        # 7단계 기울기합 동시 감지 갯수 단계 (1~7개 고정)
        sl_r, sl_o, sl_y, sl_g, sl_s, sl_n, sl_p = 1, 2, 3, 4, 5, 6, 7

        if parent_dates_sl_test:
            r100_sl_test = parent_dates_sl_test[:100]
            dates_row_sl_test = []
            counts_row_sl_test = []
            for dt in r100_sl_test:
                cnt = dc_top_sl_test.get(dt, 1)
                bg = '#9C27B0' if cnt >= sl_p else '#283593' if cnt >= sl_n else '#81D4FA' if cnt >= sl_s else '#4CAF50' if cnt >= sl_g else '#FBC02D' if cnt >= sl_y else '#EF6C00' if cnt >= sl_o else '#D50000'
                fg = "#FFF"
                dates_row_sl_test.append(f"<td style='background:{bg};color:{fg};font-weight:bold;text-align:center;border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{fmt_date_kor(dt)}</td>")

                detected_items = []
                for _, days, sc_col, th in SLOPE_TOP_CHARTS_TEST:
                    if dt in df_soxx.index and df_soxx.loc[dt, sc_col] >= th:
                        val_diff_pct = (df_soxx.loc[dt, sc_col] - th) / th
                        if 0.0 <= val_diff_pct <= 0.40:
                            color = '#4CAF50'
                        elif 0.40 < val_diff_pct <= 0.60:
                            color = '#FBC02D'
                        elif 0.60 < val_diff_pct <= 0.80:
                            color = '#D50000'
                        else:
                            color = '#595959'
                        detected_items.append(f"<span style='color:{color};font-weight:bold;'>{days}일합</span>")
                    else:
                        detected_items.append(f"<span style='visibility:hidden;font-weight:bold;'>{days}일합</span>")

                val_str = "<br>".join(detected_items)
                counts_row_sl_test.append(f"<td style='border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;'>{val_str}</td>")

            dates_str_ush3 = "".join(dates_row_sl_test)
            counts_str_ush3 = "".join(counts_row_sl_test)
            _html_ush3 = (
                f"<div style='margin-bottom:0.3rem;overflow-x:auto;'>"
                f"<span style='font-size:0.75rem;color:#aaa;font-weight:600;'>📌 고점 과열 감지 날짜 (최근 100개, 저점 감지일 제외)</span>"
                f"<table style='border-collapse:collapse;margin-top:3px;text-align:center;'>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>날짜</th>{dates_str_ush3}</tr>"
                f"<tr><th style='border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;'>감지</th>{counts_str_ush3}</tr>"
                f"</table></div>"
            )
            st.session_state['summary_us_high_3_slope_angle'] = _html_ush3
            st.markdown(_html_ush3, unsafe_allow_html=True)

        hd_df_test = [fmt_date_kor(d) for d in df_soxx.index]

        bottom_slope_options_test = ["슬로프통합", "10일합", "20일합", "30일합", "40일합", "50일합", "60일합", "70일합"]
        selected_slopes_test = ["슬로프통합"]

        if not selected_slopes_test:
            st.info("시각화할 슬로프 지표를 다중 선택창에서 선택해 주세요 (예: 슬로프통합, 10일합 등).")
        else:
            num_charts_test = len(selected_slopes_test)
            fig_top_sl_test = make_subplots(rows=num_charts_test, cols=1, shared_xaxes=True, vertical_spacing=(round(35.0 / max(480, num_charts_test * 480), 4) if num_charts_test > 1 else 0.0),
                subplot_titles=tuple(selected_slopes_test),
                specs=[[{"secondary_y": True}]]*num_charts_test)

            chart_info_map_test = {
                10: ('테스트_슬로프10일합', 10.9),
                20: ('테스트_슬로프20일합', 15.3),
                30: ('테스트_슬로프30일합', 19.3),
                40: ('테스트_슬로프40일합', 23.8),
                50: ('테스트_슬로프50일합', 30.5),
                60: ('테스트_슬로프60일합', 39.4),
                70: ('테스트_슬로프70일합', 60.1),
        }

            for idx, choice in enumerate(selected_slopes_test):
                row_i = idx + 1
                sf = (idx == 0)

                if choice == "슬로프통합":
                    add_ma_lines_to_chart(fig_top_sl_test, df_soxx, 'SOXX', hd_df_test, row=row_i, col=1, secondary_y=False)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=False,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)

                    detect_levels_test = [
                        ((df_soxx['top_angle_detect_count'] >= sl_r) & (df_soxx['top_angle_detect_count'] < sl_o) & _not_bottom_angle, 'rgba(213, 0, 0, 1.0)'),
                        ((df_soxx['top_angle_detect_count'] >= sl_o) & (df_soxx['top_angle_detect_count'] < sl_y) & _not_bottom_angle, 'rgba(239, 108, 0, 1.0)'),
                        ((df_soxx['top_angle_detect_count'] >= sl_y) & (df_soxx['top_angle_detect_count'] < sl_g) & _not_bottom_angle, 'rgba(251, 192, 45, 1.0)'),
                        ((df_soxx['top_angle_detect_count'] >= sl_g) & (df_soxx['top_angle_detect_count'] < sl_s) & _not_bottom_angle, 'rgba(76, 175, 80, 1.0)'),
                        ((df_soxx['top_angle_detect_count'] >= sl_s) & (df_soxx['top_angle_detect_count'] < sl_n) & _not_bottom_angle, 'rgba(129, 212, 250, 1.0)'),
                        ((df_soxx['top_angle_detect_count'] >= sl_n) & (df_soxx['top_angle_detect_count'] < sl_p) & _not_bottom_angle, 'rgba(40, 53, 147, 1.0)'),
                        ((df_soxx['top_angle_detect_count'] >= sl_p) & _not_bottom_angle, 'rgba(156, 39, 176, 1.0)'),
                    ]
                    for cond_bar, bar_color in detect_levels_test:
                        fig_top_sl_test.add_trace(go.Bar(x=hd_df_test, y=np.where(cond_bar, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=bar_color, showlegend=False, marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(bar_color, cond_bar)), row=row_i, col=1, secondary_y=False)

                else:
                    days = int(choice.replace("일합", ""))
                    sc, thresh = chart_info_map_test[days]

                    add_ma_lines_to_chart(fig_top_sl_test, df_soxx, 'SOXX', hd_df_test, row=row_i, col=1, secondary_y=False)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=df_soxx['SOXX'],name=f'{target_asset} 가격',mode='lines+markers',line=dict(color='rgba(0, 0, 0, 0.5)', width=3),marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),showlegend=sf,legendgroup='soxx',hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'),row=row_i,col=1,secondary_y=False)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=df_soxx[sc],name=f'테스트 슬로프 {days}일합계',line=dict(color='rgba(213, 0, 0, 0.95)', width=0.7),showlegend=False,hovertemplate=f'테스트슬로프{days}일합: %{{y:.1f}}<extra></extra>'),row=row_i,col=1,secondary_y=True)
                    fig_top_sl_test.add_trace(go.Scatter(x=hd_df_test,y=[thresh]*len(hd_df_test),name='상한선',line=dict(color='gray', width=0.7, dash='dash'),showlegend=sf,legendgroup='upper',hoverinfo='skip'),row=row_i,col=1,secondary_y=True)

                    diff_pct = (df_soxx[sc] - thresh) / abs(thresh)
                    top_cond_vals = [
                        (((diff_pct >= 0.0) & (diff_pct <= 0.40)) & _not_bottom_angle, 'rgba(76, 175, 80, 1.0)'),
                        (((diff_pct > 0.40) & (diff_pct <= 0.60)) & _not_bottom_angle, 'rgba(251, 192, 45, 1.0)'),
                        (((diff_pct > 0.60) & (diff_pct <= 0.80)) & _not_bottom_angle, 'rgba(213, 0, 0, 1.0)'),
                        ((diff_pct > 0.80) & _not_bottom_angle, 'rgba(0, 0, 0, 0.5)'),
                    ]
                    for tc, tfc in top_cond_vals:
                        fig_top_sl_test.add_trace(go.Bar(x=hd_df_test, y=np.where(tc, float(df_soxx['SOXX'].max()) * 1.2, np.nan), marker_color=tfc, showlegend=False,  marker_line_width=0.5, marker_line_color='white', hovertemplate=get_color_hover(tfc, tc), ),row=row_i,col=1,secondary_y=False)

            if active_period_days:
                target_date_tsl_test = datetime.date.today() - datetime.timedelta(days=active_period_days)
                detected_tsl_test = [i for i, d in enumerate(df_soxx.index) if d >= pd.to_datetime(target_date_tsl_test)]
                initial_x_tsl_test = [detected_tsl_test[0], len(hd_df_test) - 1] if detected_tsl_test else None
                if detected_tsl_test:
                    soxx_1y_tsl_test = df_soxx['SOXX'].iloc[detected_tsl_test[0]:]
                    qmin_tsl_test, qmax_tsl_test = float(soxx_1y_tsl_test.min()), float(soxx_1y_tsl_test.max())
                else:
                    qmin_tsl_test, qmax_tsl_test = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())
            else:
                initial_x_tsl_test = None
                qmin_tsl_test, qmax_tsl_test = float(df_soxx['SOXX'].min()), float(df_soxx['SOXX'].max())

            chart_height_test = max(480, num_charts_test * 480)
            layout_params_tsl_test = COMMON_LAYOUT.copy()
            layout_params_tsl_test.pop('shapes', None)

            shapes_test = []
            for idx in range(num_charts_test):
                y_ref = "y domain" if idx == 0 else f"y{2*idx + 1} domain"
        # rect shape removed

            fig_top_sl_test.update_layout(**layout_params_tsl_test, height=chart_height_test, margin=dict(l=0, r=65, t=45, b=10), showlegend=False, barmode='overlay', bargap=0, shapes=shapes_test)

            for idx, choice in enumerate(selected_slopes_test):
                row_i = idx + 1
                fig_top_sl_test.update_yaxes(range=[qmin_tsl_test*0.95,qmax_tsl_test*1.05],**crosshair_yaxis(),secondary_y=False,row=row_i,col=1)
                if choice == "슬로프통합":
                    fig_top_sl_test.update_yaxes(showticklabels=False, showgrid=False, secondary_y=True, row=row_i, col=1)
                else:
                    fig_top_sl_test.update_yaxes(range=[-180,250],tick0=-180,dtick=30,**crosshair_yaxis(),secondary_y=True,row=row_i,col=1)

            if initial_x_tsl_test:
                fig_top_sl_test.update_xaxes(range=initial_x_tsl_test, type='category', **crosshair_xaxis())
            else:
                fig_top_sl_test.update_xaxes(type='category', **crosshair_xaxis())
            fig_top_sl_test.update_annotations(font_size=10, yshift=8, yanchor='bottom')

            fig_top_sl_test.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl_test.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
            fig_top_sl_test.update_annotations(font_size=10, yshift=8, yanchor='bottom')
            st.plotly_chart(fig_top_sl_test, use_container_width=True, config=COMMON_CONFIG, key="top_tab_slope_test_chart_v400_soxx")

        # 슬로프합 고점 검증결과 표
        slope_top_conditions_test = {
            "**10일합 상한돌파**": ((df_soxx['테스트_슬로프10일합'] >= 10.9) & _not_bottom_angle, "테스트_슬로프10일합 ≥ 10.9"),
            "**20일합 상한돌파**": ((df_soxx['테스트_슬로프20일합'] >= 15.3) & _not_bottom_angle, "테스트_슬로프20일합 ≥ 15.3"),
            "**30일합 상한돌파**": ((df_soxx['테스트_슬로프30일합'] >= 19.3) & _not_bottom_angle, "테스트_슬로프30일합 ≥ 19.3"),
            "**40일합 상한돌파**": ((df_soxx['테스트_슬로프40일합'] >= 23.8) & _not_bottom_angle, "테스트_슬로프40일합 ≥ 23.8"),
            "**50일합 상한돌파**": ((df_soxx['테스트_슬로프50일합'] >= 30.5) & _not_bottom_angle, "테스트_슬로프50일합 ≥ 30.5"),
            "**60일합 상한돌파**": ((df_soxx['테스트_슬로프60일합'] >= 39.4) & _not_bottom_angle, "테스트_슬로프60일합 ≥ 39.4"),
            "**70일합 상한돌파**": ((df_soxx['테스트_슬로프70일합'] >= 60.1) & _not_bottom_angle, "테스트_슬로프70일합 ≥ 60.1"),
            "**슬로프합 고점 종합**": (
            ((df_soxx['테스트_슬로프10일합'] >= 10.9) | (df_soxx['테스트_슬로프20일합'] >= 15.3) | (df_soxx['테스트_슬로프30일합'] >= 19.3) | (df_soxx['테스트_슬로프40일합'] >= 23.8) | (df_soxx['테스트_슬로프50일합'] >= 30.5) | (df_soxx['테스트_슬로프60일합'] >= 39.4) | (df_soxx['테스트_슬로프70일합'] >= 60.1)) & _not_bottom_angle,
                "1개 이상 상한선 돌파 (저점일 및 10~70MA 하회 제외)"
            ),
            "**슬로프합 고점 강력**": (
                (((df_soxx['테스트_슬로프10일합'] >= 10.9).astype(int) + 
                  (df_soxx['테스트_슬로프20일합'] >= 15.3).astype(int) + 
                  (df_soxx['테스트_슬로프30일합'] >= 19.3).astype(int) + 
                  (df_soxx['테스트_슬로프40일합'] >= 23.8).astype(int) + 
                  (df_soxx['테스트_슬로프50일합'] >= 30.5).astype(int) + 
                  (df_soxx['테스트_슬로프60일합'] >= 39.4).astype(int) + 
                  (df_soxx['테스트_슬로프70일합'] >= 60.1).astype(int)) >= 4) & _not_bottom_angle,
                "4개 이상 상한선 동시 돌파 (저점일 및 10~70MA 하회 제외)"
            )
    }
        # 7단계 색깔 막대그래프 1:1 완전 연동 실시간 지표검증결과 (SOXX 고점 기울기합 기준)
        slope_multi_conditions_us_test = {
            f"**[보라] 7단계 ({sl_p}개 이상)**": ((df_soxx['top_angle_detect_count'] >= sl_p) & _not_bottom_angle, f"동시 감지 {sl_p}개 이상"),
            f"**[남색] 6단계 ({sl_n}~{sl_p-1}개)**": ((df_soxx['top_angle_detect_count'] >= sl_n) & (df_soxx['top_angle_detect_count'] < sl_p) & _not_bottom_angle, f"동시 감지 {sl_n}~{sl_p-1}개"),
            f"**[하늘] 5단계 ({sl_s}~{sl_n-1}개)**": ((df_soxx['top_angle_detect_count'] >= sl_s) & (df_soxx['top_angle_detect_count'] < sl_n) & _not_bottom_angle, f"동시 감지 {sl_s}~{sl_n-1}개"),
            f"**[초록] 4단계 ({sl_g}~{sl_s-1}개)**": ((df_soxx['top_angle_detect_count'] >= sl_g) & (df_soxx['top_angle_detect_count'] < sl_s) & _not_bottom_angle, f"동시 감지 {sl_g}~{sl_s-1}개"),
            f"**[노랑] 3단계 ({sl_y}~{sl_g-1}개)**": ((df_soxx['top_angle_detect_count'] >= sl_y) & (df_soxx['top_angle_detect_count'] < sl_g) & _not_bottom_angle, f"동시 감지 {sl_y}개 & RSI7 >= 74.6"),
            f"**[주황] 2단계 ({sl_o}~{sl_y-1}개)**": ((df_soxx['top_angle_detect_count'] >= sl_o) & (df_soxx['top_angle_detect_count'] < sl_y) & _not_bottom_angle, f"동시 감지 {sl_o}개 & RSI7 >= 82.7"),
            f"**[빨강] 1단계 ({sl_r}~{sl_o-1}개)**": ((df_soxx['top_angle_detect_count'] >= sl_r) & (df_soxx['top_angle_detect_count'] < sl_o) & _not_bottom_angle, f"동시 감지 {sl_r}개 & RSI7 >= 75.1"),
        "**종합감지(1단계이상)**": ((df_soxx['top_angle_detect_count'] >= sl_r) & _not_bottom_angle, f"동시 감지 {sl_r}개 이상"),
            f"**강력돌파(5단계이상)**": ((df_soxx['top_angle_detect_count'] >= sl_s) & _not_bottom_angle, f"동시 감지 {sl_s}개 이상 (5~7단계)")
    }
        stats_top_sl_multi_test = calculate_top_stats(df_soxx, target_asset, slope_multi_conditions_us_test)
        st.markdown("<div style='margin-top:2px;'></div>", unsafe_allow_html=True)
        render_top_stats_table(stats_top_sl_multi_test, f"고점 지표검증결과 (2018.10 ~ 현재 {target_asset} 고점 대비, 저점 감지일 제외)")
        stats_top_sl_test = calculate_top_stats(df_soxx, target_asset, slope_top_conditions_test)
        render_top_stats_table(stats_top_sl_test, f"기울기합 고점 검증결과 통계 ({target_asset} 고점 대비)")




    # ── 7대지표 탭 (SOXX 고점 7대지표, 기존 7개 탭 연동) ──
    with top_sub_tabs[0]:
        # ── SOXX 고점 7대지표 (SOXX 저점 7대지표와 100% 동일한 구조: 1번 갯수별 신호 / 2번 점수합산 49점 만점 신호) ──
        score_top_panic = np.where(top_ma_valid, df_soxx['fv5_slope_detect_count'].fillna(0).astype(int).clip(0, 7), 0)
        is_top_panic = (score_top_panic >= 1)

        score_top_slope = np.where(top_ma_valid, df_soxx['top_slope_detect_count'].fillna(0).astype(int).clip(0, 7), 0)
        is_top_slope = (score_top_slope >= 1)

        score_top_angle = np.where(top_ma_valid, df_soxx['top_angle_detect_count'].fillna(0).astype(int).clip(0, 7), 0)
        is_top_angle = (score_top_angle >= 1)

        _tmc = df_top['top_multi_count'].reindex(df_soxx.index).fillna(0).astype(int)
        _sc_tm = np.zeros(len(df_soxx), dtype=int)
        _sc_tm = np.where(_tmc >= tm_r, 1, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_o, 2, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_y, 3, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_g, 4, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_s, 5, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_n, 6, _sc_tm)
        _sc_tm = np.where(_tmc >= tm_p, 7, _sc_tm)
        score_top_multi = np.where(top_ma_valid, _sc_tm, 0)
        is_top_multi = (score_top_multi >= 1)

        is_top_unified = ((c_top_all.reindex(df_soxx.index).fillna(False).astype(bool)) if 'c_top_all' in locals() else pd.Series(False, index=df_soxx.index)) & top_ma_valid
        score_top_unified = np.where(is_top_unified, 7, 0)

        is_top_gamma_single = (df_soxx['GammaPutCall_Top_Signal'].fillna(False).astype(bool) if 'GammaPutCall_Top_Signal' in df_soxx.columns else pd.Series(False, index=df_soxx.index)) & top_ma_valid
        score_top_gamma_single = np.where(top_ma_valid, df_soxx['GammaPutCall_Top_Score'].fillna(0).astype(int), 0) if 'GammaPutCall_Top_Score' in df_soxx.columns else np.where(is_top_gamma_single, 7, 0)

        is_top_gamma_hybrid = (df_soxx['Hybrid_Top_Signal'].fillna(False).astype(bool) if 'Hybrid_Top_Signal' in df_soxx.columns else pd.Series(False, index=df_soxx.index)) & top_ma_valid
        score_top_gamma_hybrid = np.where(top_ma_valid, df_soxx['Hybrid_Top_Score'].fillna(0).astype(int), 0) if 'Hybrid_Top_Score' in df_soxx.columns else np.where(is_top_gamma_hybrid, 7, 0)

        count_u2 = (
            is_top_panic.astype(int) +
            is_top_slope.astype(int) +
            is_top_angle.astype(int) +
            is_top_multi.astype(int) +
            is_top_unified.astype(int) +
            is_top_gamma_single.astype(int) +
            is_top_gamma_hybrid.astype(int)
        ) * top_ma_valid.astype(int)
        df_soxx['top_total_detected_count'] = count_u2

        total_score_u2 = (
            score_top_panic +
            score_top_slope +
            score_top_angle +
            score_top_multi +
            score_top_unified +
            score_top_gamma_single +
            score_top_gamma_hybrid
        ) * top_ma_valid.astype(int)
        df_soxx['top_total_score_sum'] = total_score_u2

        TH_SIG_T7 = "border:1px solid #555;padding:2px 4px;text-align:center;background:#1F4E79;color:white;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"
        TD_SIG_T7 = "border:1px solid #555;padding:2px 3px;text-align:center;font-size:0.55rem;white-space:nowrap;vertical-align:middle;"

        # ══════════════════════════════════════════════════════════
        # 1. 1번 차트 : 7개 SOXX고점 지표 감지 갯수별 시각화 (빨주노초하남보)
        # ══════════════════════════════════════════════════════════
        st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 1. SOXX 고점 7대 지표 감지 갯수별 신호 (빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

        count_color_map_top = [
            (df_soxx['top_total_detected_count'] == 1, '#D50000', 'rgba(213, 0, 0, 1.0)', '1개 감지 (빨강)'),
            (df_soxx['top_total_detected_count'] == 2, '#EF6C00', 'rgba(239, 108, 0, 1.0)', '2개 감지 (주황)'),
            (df_soxx['top_total_detected_count'] == 3, '#FBC02D', 'rgba(251, 192, 45, 1.0)', '3개 감지 (노랑)'),
            (df_soxx['top_total_detected_count'] == 4, '#4CAF50', 'rgba(76, 175, 80, 1.0)', '4개 감지 (초록)'),
            (df_soxx['top_total_detected_count'] == 5, '#81D4FA', 'rgba(129, 212, 250, 1.0)', '5개 감지 (하늘)'),
            (df_soxx['top_total_detected_count'] == 6, '#283593', 'rgba(40, 53, 147, 1.0)', '6개 감지 (남색)'),
            (df_soxx['top_total_detected_count'] >= 7, '#9C27B0', 'rgba(156, 39, 176, 1.0)', '7개 감지 (보라)'),
        ]

        sig_dates_t1 = df_soxx[df_soxx['top_total_detected_count'] >= 1].index.sort_values(ascending=False)[:100]
        if len(sig_dates_t1) > 0:
            dates_row_t1 = []
            counts_row_t1 = []
            cnt_color_dict_t = {1: '#D50000', 2: '#EF6C00', 3: '#FBC02D', 4: '#4CAF50', 5: '#81D4FA', 6: '#283593', 7: '#9C27B0'}
            for dt in sig_dates_t1:
                cnt_v = int(df_soxx.loc[dt, 'top_total_detected_count'])
                bg_col = cnt_color_dict_t.get(cnt_v, '#9C27B0')
                dates_row_t1.append(f"<td style='background:{bg_col};color:white;font-weight:bold;{TD_SIG_T7}'>{fmt_date_kor(dt)}</td>")
                counts_row_t1.append(f"<td style='color:{bg_col};font-weight:bold;{TD_SIG_T7}'>{cnt_v}개</td>")

            table_html_t1 = f"""
            <div style='margin-bottom:0.2rem;'>
            <span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 7대 고점 지표 동시 감지 갯수 신호 (최근 100개)</span>
            <div style='overflow-x:auto;margin-top:3px;'>
            <table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>
            <tbody>
            <tr><th style='{TH_SIG_T7}'>날짜</th>{"".join(dates_row_t1)}</tr>
            <tr><th style='{TH_SIG_T7}'>갯수</th>{"".join(counts_row_t1)}</tr>
            </tbody>
            </table></div></div>
            """
            st.markdown(table_html_t1, unsafe_allow_html=True)

        fig_c = make_subplots(specs=[[{"secondary_y": True}]])
        add_ma_lines_to_chart(fig_c, df_test, 'SOXX', hd, secondary_y=False)
        fig_c.add_trace(go.Scatter(
            x=hd, y=df_test['SOXX'], name=target_asset, mode='lines+markers',
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
        ), secondary_y=False)

        for cond_c, hex_c, rgba_c, lbl in count_color_map_top:
            fig_c.add_trace(go.Bar(
                x=hd, y=np.where(cond_c, bg_height, np.nan),
                name=lbl, marker_color=rgba_c, showlegend=False,
                marker_line_width=0.5, marker_line_color='white',
                hovertemplate=get_color_hover(rgba_c, cond_c)
            ), secondary_y=False)

        fig_c.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        fig_c.update_xaxes(type='category', range=[start_idx, end_idx], **crosshair_xaxis())
        fig_c.update_yaxes(range=[qmin * 0.95, qmax * 1.05], **crosshair_yaxis(), secondary_y=False)
        fig_c.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
        fig_c.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_c.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_c.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_c, use_container_width=True, config=COMMON_CONFIG, key="tab_test_top_count_chart_v480_soxx")

        conds_dict_c = {
            "**[빨강] 1단계 (1개 지표 감지)**": (df_soxx['top_total_detected_count'] == 1, "7대 지표 중 1개 감지"),
            "**[주황] 2단계 (2개 동시 감지)**": (df_soxx['top_total_detected_count'] == 2, "7대 지표 중 2개 동시 감지"),
            "**[노랑] 3단계 (3개 동시 감지)**": (df_soxx['top_total_detected_count'] == 3, "7대 지표 중 3개 동시 감지"),
            "**[초록] 4단계 (4개 동시 감지)**": (df_soxx['top_total_detected_count'] == 4, "7대 지표 중 4개 동시 감지"),
            "**[하늘] 5단계 (5개 동시 감지)**": (df_soxx['top_total_detected_count'] == 5, "7대 지표 중 5개 동시 감지"),
            "**[남색] 6단계 (6개 동시 감지)**": (df_soxx['top_total_detected_count'] == 6, "7대 지표 중 6개 동시 감지"),
            "**[보라] 7단계 (7개 모두 감지)**": (df_soxx['top_total_detected_count'] >= 7, "7대 지표 7개 모두 동시 감지"),
            "**갯수 종합 감지 (1개 이상)**": (df_soxx['top_total_detected_count'] >= 1, "7대 지표 중 1개 이상 감지"),
            "**갯수 강력 감지 (5개 이상)**": (df_soxx['top_total_detected_count'] >= 5, "7대 지표 중 5개 이상 동시 감지"),
        }
        stats_df_c = calculate_top_stats(df_soxx, target_asset, conds_dict_c)
        render_stats_table(stats_df_c, f"1번 차트: 7대 고점 지표 갯수별 검증결과 ({target_asset} 고점 대비 실시간 자동 업데이트)", target_type="고점")

        st.markdown("<hr style='margin:16px 0;border:0;border-top:1px solid #ddd;'>", unsafe_allow_html=True)

        # ══════════════════════════════════════════════════════════
        # 2. 2번 차트 : 7개 지표 색깔별 점수합산 신호 (1~49점 -> 빨주노초하남보)
        # ══════════════════════════════════════════════════════════
        st.markdown("<h4 style='color:#1F4E79;margin-bottom:4px;'>📊 2. SOXX 고점 7대 지표 색깔별 점수합산 신호 (총합 49점 만점 ➔ 빨·주·노·초·하·남·보)</h4>", unsafe_allow_html=True)

        th_r, th_o, th_y, th_g, th_s, th_n, th_p = get_7step_quantiles_int(df_soxx['top_total_score_sum'], min_val=1)
        score_color_map_top = [
            ((df_soxx['top_total_score_sum'] >= th_r) & (df_soxx['top_total_score_sum'] < th_o), '#D50000', 'rgba(213, 0, 0, 1.0)', f'1단계: {th_r}~{th_o-1}점 (빨강)'),
            ((df_soxx['top_total_score_sum'] >= th_o) & (df_soxx['top_total_score_sum'] < th_y), '#EF6C00', 'rgba(239, 108, 0, 1.0)', f'2단계: {th_o}~{th_y-1}점 (주황)'),
            ((df_soxx['top_total_score_sum'] >= th_y) & (df_soxx['top_total_score_sum'] < th_g), '#FBC02D', 'rgba(251, 192, 45, 1.0)', f'3단계: {th_y}~{th_g-1}점 (노랑)'),
            ((df_soxx['top_total_score_sum'] >= th_g) & (df_soxx['top_total_score_sum'] < th_s), '#4CAF50', 'rgba(76, 175, 80, 1.0)', f'4단계: {th_g}~{th_s-1}점 (초록)'),
            ((df_soxx['top_total_score_sum'] >= th_s) & (df_soxx['top_total_score_sum'] < th_n), '#81D4FA', 'rgba(129, 212, 250, 1.0)', f'5단계: {th_s}~{th_n-1}점 (하늘)'),
            ((df_soxx['top_total_score_sum'] >= th_n) & (df_soxx['top_total_score_sum'] < th_p), '#283593', 'rgba(40, 53, 147, 1.0)', f'6단계: {th_n}~{th_p-1}점 (남색)'),
            ((df_soxx['top_total_score_sum'] >= th_p), '#9C27B0', 'rgba(156, 39, 176, 1.0)', f'7단계: {th_p}점 이상 (보라)'),
        ]

        sig_dates_t2 = df_soxx[df_soxx['top_total_score_sum'] >= th_r].index.sort_values(ascending=False)[:100]
        if len(sig_dates_t2) > 0:
            dates_row_t2 = []
            scores_row_t2 = []
            for dt in sig_dates_t2:
                sc_v = int(df_soxx.loc[dt, 'top_total_score_sum'])
                if sc_v >= th_p: bg_col = '#9C27B0'
                elif sc_v >= th_n: bg_col = '#283593'
                elif sc_v >= th_s: bg_col = '#81D4FA'
                elif sc_v >= th_g: bg_col = '#4CAF50'
                elif sc_v >= th_y: bg_col = '#FBC02D'
                elif sc_v >= th_o: bg_col = '#EF6C00'
                else: bg_col = '#D50000'
                dates_row_t2.append(f"<td style='background:{bg_col};color:white;font-weight:bold;{TD_SIG_T7}'>{fmt_date_kor(dt)}</td>")
                scores_row_t2.append(f"<td style='color:{bg_col};font-weight:bold;{TD_SIG_T7}'>{sc_v}점</td>")

            table_html_t2 = f"""
            <div style='margin-bottom:0.2rem;'>
            <span style='font-size:0.72rem;color:#aaa;font-weight:600;'>📌 7대 고점 지표 합산 점수(1~49점) 신호 (최근 100개)</span>
            <div style='overflow-x:auto;margin-top:3px;'>
            <table style='border-collapse:collapse;font-size:0.55rem;text-align:center;'>
            <tbody>
            <tr><th style='{TH_SIG_T7}'>날짜</th>{"".join(dates_row_t2)}</tr>
            <tr><th style='{TH_SIG_T7}'>점수</th>{"".join(scores_row_t2)}</tr>
            </tbody>
            </table></div></div>
            """
            st.markdown(table_html_t2, unsafe_allow_html=True)

        fig_s = make_subplots(specs=[[{"secondary_y": True}]])
        add_ma_lines_to_chart(fig_s, df_test, 'SOXX', hd, secondary_y=False)
        fig_s.add_trace(go.Scatter(
            x=hd, y=df_test['SOXX'], name=target_asset, mode='lines+markers',
            line=dict(color='rgba(0, 0, 0, 0.5)', width=3),
            marker=dict(symbol='circle', color='white', size=2.25, line=dict(color='black', width=0.375)),
            hovertemplate=f'{target_asset}: %{{y:.2f}}<extra></extra>'
        ), secondary_y=False)

        for cond_s, hex_s, rgba_s, lbl_s in score_color_map_top:
            fig_s.add_trace(go.Bar(
                x=hd, y=np.where(cond_s, bg_height, np.nan),
                name=lbl_s, marker_color=rgba_s, showlegend=False,
                marker_line_width=0.5, marker_line_color='white',
                hovertemplate=get_color_hover(rgba_s, cond_s)
            ), secondary_y=False)

        fig_s.update_layout(
            **COMMON_LAYOUT,
            height=480,
            margin=dict(l=0, r=65, t=45, b=10),
            showlegend=False,
            barmode='overlay',
            bargap=0
        )
        fig_s.update_xaxes(type='category', range=[start_idx, end_idx], **crosshair_xaxis())
        fig_s.update_yaxes(range=[qmin * 0.95, qmax * 1.05], **crosshair_yaxis(), secondary_y=False)
        fig_s.update_yaxes(**crosshair_yaxis(showticklabels=False), secondary_y=True)
        fig_s.update_xaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_s.update_yaxes(showline=True, linewidth=1, linecolor='black', mirror=True)
        fig_s.update_annotations(font_size=10, yshift=8, yanchor='bottom')
        st.plotly_chart(fig_s, use_container_width=True, config=COMMON_CONFIG, key="tab_test_top_score_chart_v480_soxx")

        conds_dict_s = {
            f"**[빨강] 1단계 ({th_r}~{th_o-1}점)**": ((df_soxx['top_total_score_sum'] >= th_r) & (df_soxx['top_total_score_sum'] < th_o), f"합산 점수 {th_r}~{th_o-1}점 (단독 감지)"),
            f"**[주황] 2단계 ({th_o}~{th_y-1}점)**": ((df_soxx['top_total_score_sum'] >= th_o) & (df_soxx['top_total_score_sum'] < th_y), f"합산 점수 {th_o}~{th_y-1}점 (단독 감지)"),
            f"**[노랑] 3단계 ({th_y}~{th_g-1}점)**": ((df_soxx['top_total_score_sum'] >= th_y) & (df_soxx['top_total_score_sum'] < th_g), f"합산 점수 {th_y}~{th_g-1}점 (단독 감지)"),
            f"**[초록] 4단계 ({th_g}~{th_s-1}점)**": ((df_soxx['top_total_score_sum'] >= th_g) & (df_soxx['top_total_score_sum'] < th_s), f"합산 점수 {th_g}~{th_s-1}점 (단독 감지)"),
            f"**[하늘] 5단계 ({th_s}~{th_n-1}점)**": ((df_soxx['top_total_score_sum'] >= th_s) & (df_soxx['top_total_score_sum'] < th_n), f"합산 점수 {th_s}~{th_n-1}점 (단독 감지)"),
            f"**[남색] 6단계 ({th_n}~{th_p-1}점)**": ((df_soxx['top_total_score_sum'] >= th_n) & (df_soxx['top_total_score_sum'] < th_p), f"합산 점수 {th_n}~{th_p-1}점 (단독 감지)"),
            f"**[보라] 7단계 ({th_p}점 이상)**": ((df_soxx['top_total_score_sum'] >= th_p), f"합산 점수 {th_p}점 이상 (단독 감지)"),
            f"**점수합 종합 감지 ({th_r}점 이상)**": ((df_soxx['top_total_score_sum'] >= th_r), f"합산 점수 {th_r}점 이상 (1단계 이상)"),
            f"**점수합 강력 감지 ({th_s}점 이상)**": ((df_soxx['top_total_score_sum'] >= th_s), f"합산 점수 {th_s}점 이상 (5~7단계)"),
        }
        stats_df_s = calculate_top_stats(df_soxx, target_asset, conds_dict_s)
        render_stats_table(stats_df_s, f"2번 차트: 7대 고점 지표 점수합 검증결과 ({target_asset} 고점 대비 실시간 자동 업데이트)", target_type="고점")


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

elif selected_country == "미국":
    main_tabs = main_ui.tabs(["QQQ 저점", "QQQ 고점", "SOXX 저점", "SOXX 고점", "감마풋콜"])
    
    # ── [미국 1] QQQ 저점 ──
    with main_tabs[0]:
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
    with main_tabs[1]:
        render_top_us()
        
    # ── [미국 3] SOXX 저점 ──
    with main_tabs[2]:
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
    with main_tabs[3]:
        render_top_soxx()
        
    # ── [미국 5] 감마풋콜 ──
    with main_tabs[4]:
        render_gamma_us()
        
    st.stop()


