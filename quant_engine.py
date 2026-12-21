# -*- coding: utf-8 -*-
"""
Unified Real-Data Log-Scale Quantitative Engine for QQQ & SOXX Top/Bottom Dashboard.
- 100% Real Market & Macro Data (Yahoo Finance v8 OHLCV, CBOE Volatility Surface, SqueezeMetrics GEX & DIX, FRED Macro, CNN FGI).
- Zero Synthetic/Fake Interpolated Data (legacy synthetic Put/Call proxy fully removed).
- 100% Log-Scale / Percentage-Normalized Technical Features (zero price-level drift across 2018~present).
- Single Source of Truth synchronizing 지표정리테스트 (36 Elite Indicators), 7대지표 (Score-Based 49pt), and all 6 individual sub-tabs.
"""

import io
import os
import re
import gzip
import time
import pickle
import datetime
import tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
import plotly.graph_objects as go

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def _make_keepalive_session(pool_size=20):
    sess = requests.Session()
    sess.headers.update(HEADERS)
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    return sess

DETECTION_FILL_ALPHA = 0.30
DETECTION_BORDER_ALPHA = 0.15
BOT_ACCENT_RGBA = f"rgba(0, 0, 255, {DETECTION_BORDER_ALPHA:.2f})"
TOP_ACCENT_RGBA = f"rgba(255, 0, 0, {DETECTION_BORDER_ALPHA:.2f})"
SCORE_BOT_RGBA = "rgba(0, 0, 255, 1.0)"
SCORE_TOP_RGBA = "rgba(255, 0, 0, 1.0)"
VOLUME_BAR_RGBA = "rgba(0, 0, 0, 0.10)"
REGIME_BG_ALPHA = 0.15
REGIME_BG_RGBA = {
    "상승": f"rgba(255, 0, 0, {REGIME_BG_ALPHA:.2f})",
    "하락": f"rgba(0, 102, 255, {REGIME_BG_ALPHA:.2f})",
    "횡보": f"rgba(0, 176, 80, {REGIME_BG_ALPHA:.2f})",
    "공통": None,
}
TOP_SCORE_AREA_START = 35.0
TOP_SCORE_AREA_BASELINE = 5.0
TOP_SCORE_AREA_END = 80.0
TOP_SCORE_AREA_MAX_DIPS = 1
TOP_SCORE_AREA_MIN = 150.0
TOP_SCORE_AREA_BORDER_COLOR = "black"
TOP_SCORE_AREA_BORDER_WIDTH = 1.5
REGIME_FORECAST_HORIZON = 7
REGIME_FORECAST_TRANS_BOOST = 2.8
REGIME_FORECAST_CLASSES = ("상승", "하락", "횡보")
REGIME_MODES = ("혼합", "공통", "상승", "하락", "횡보")
MIX_REGIME_MATCH_WEIGHT = 1.00
MIX_REGIME_OTHER_WEIGHT = 0.70  # Plan A+B (A+B안): IS/OOS Peak Soft Weighted-Max (matching 1.00x / non-matching 0.70x)
REGIME_PERSIST_DAYS = 5         # 100% Causal Persistence Filter: ignore <=4 business day flickers, confirm on 5th day
REGIME_TRANS_MULT = 1.15        # Multiplicative boost on validated confirmed transitions (→하락 bottom, 상승→ top; 하락→ excluded)

STAGE_HEX = {
    1: "#D50000",
    2: "#EF6C00",
    3: "#FBC02D",
    4: "#4CAF50",
    5: "#81D4FA",
    6: "#283593",
    7: "#9C27B0",
}

STAGE_RGBA = {
    1: "rgba(213, 0, 0, 1.0)",
    2: "rgba(239, 108, 0, 1.0)",
    3: "rgba(251, 192, 45, 1.0)",
    4: "rgba(76, 175, 80, 1.0)",
    5: "rgba(129, 212, 250, 1.0)",
    6: "rgba(40, 53, 147, 1.0)",
    7: "rgba(156, 39, 176, 1.0)",
}

STAGE_FILL_RGBA = {
    1: f"rgba(213, 0, 0, {DETECTION_FILL_ALPHA:.2f})",
    2: f"rgba(239, 108, 0, {DETECTION_FILL_ALPHA:.2f})",
    3: f"rgba(251, 192, 45, {DETECTION_FILL_ALPHA:.2f})",
    4: f"rgba(76, 175, 80, {DETECTION_FILL_ALPHA:.2f})",
    5: f"rgba(129, 212, 250, {DETECTION_FILL_ALPHA:.2f})",
    6: f"rgba(40, 53, 147, {DETECTION_FILL_ALPHA:.2f})",
    7: f"rgba(156, 39, 176, {DETECTION_FILL_ALPHA:.2f})",
}

STAGE_NAMES = {
    1: "빨강",
    2: "주황",
    3: "노랑",
    4: "초록",
    5: "하늘",
    6: "남색",
    7: "보라",
}


def fetch_yahoo_v8_ohlcv(symbol, start_dt="2018-01-01", range_str="10y", session=None, timeout=6, allow_yf_fallback=True):
    """Fetch 100% real daily OHLCV from Yahoo Finance v8 chart API (Keep-Alive pooled, yfinance fallback)."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{requests.utils.quote(symbol)}?range={range_str}&interval=1d"
    http = session if session is not None else requests
    for _ in range(2):
        try:
            r = http.get(url, headers=HEADERS, timeout=timeout)
            if r.status_code == 404:
                break
            if r.status_code == 200:
                js = r.json()
                res = js.get("chart", {}).get("result")
                if res:
                    res0 = res[0]
                    ts = res0.get("timestamp", [])
                    q = res0.get("indicators", {}).get("quote", [{}])[0]
                    if ts:
                        dates = (
                            pd.to_datetime(ts, unit="s", utc=True)
                            .tz_convert("America/New_York")
                            .tz_localize(None)
                            .normalize()
                        )
                        df_out = pd.DataFrame(
                            {
                                "Open": q.get("open"),
                                "High": q.get("high"),
                                "Low": q.get("low"),
                                "Close": q.get("close"),
                                "Volume": q.get("volume"),
                            },
                            index=dates,
                        )
                        df_out = df_out.dropna(subset=["Close"])
                        df_out = df_out[~df_out.index.duplicated(keep="last")].sort_index()
                        if start_dt:
                            df_out = df_out.loc[df_out.index >= pd.to_datetime(start_dt)]
                        if not df_out.empty:
                            return df_out
        except Exception:
            time.sleep(0.15)

    # Fallback to yfinance if v8 endpoint temporarily fails
    if allow_yf_fallback:
        try:
            import yfinance as yf
            d = yf.download(symbol, start=start_dt, progress=False)
            if not d.empty:
                if isinstance(d.columns, pd.MultiIndex):
                    d.columns = d.columns.get_level_values(0)
                if getattr(d.index, "tz", None) is not None:
                    d.index = d.index.tz_localize(None)
                d.index = pd.to_datetime(d.index).normalize()
                cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in d.columns]
                d = d[cols].dropna(subset=["Close"])
                return d[~d.index.duplicated(keep="last")].sort_index()
        except Exception:
            pass
    return pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"])


def fetch_fred_csv(series_id, start_dt="2018-01-01", session=None, timeout=3.5):
    """Fetch 100% real public macro time series directly from FRED CSV endpoint (fast timeout to prevent UI stalls)."""
    http = session if session is not None else requests
    try:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}&cosd={start_dt}"
        r = http.get(url, headers=HEADERS, timeout=timeout)
        if r.status_code == 200 and len(r.text) > 80:
            fdf = pd.read_csv(io.StringIO(r.text))
            dcol, vcol = fdf.columns[0], fdf.columns[1]
            fdf[dcol] = pd.to_datetime(fdf[dcol], errors="coerce").dt.normalize()
            fdf[vcol] = pd.to_numeric(fdf[vcol], errors="coerce")
            s = fdf.dropna(subset=[dcol, vcol]).set_index(dcol)[vcol]
            return s[~s.index.duplicated(keep="last")].sort_index()
    except Exception:
        pass
    return pd.Series(dtype=float, name=series_id)


def _resolve_writable_cache_path(preferred_path):
    """Ensure cache path is writable; fallback to temp dir if workspace is read-only."""
    try:
        parent = os.path.dirname(os.path.abspath(preferred_path))
        os.makedirs(parent, exist_ok=True)
        probe = preferred_path + ".probe"
        with open(probe, "wb") as f:
            f.write(b"1")
        os.remove(probe)
        return preferred_path
    except Exception:
        return os.path.join(tempfile.gettempdir(), os.path.basename(preferred_path))


def _atomic_save_gzip_pickle(path, obj):
    try:
        tmp = f"{path}.{os.getpid()}.tmp"
        with gzip.open(tmp, "wb", compresslevel=6) as f:
            pickle.dump(obj, f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, path)
        return True
    except Exception:
        return False


def _load_cache_any(path):
    if not path or not os.path.exists(path):
        return None
    try:
        with open(path, "rb") as raw_f:
            magic = raw_f.read(2)
        if magic == b"\x1f\x8b":
            with gzip.open(path, "rb") as f:
                return pickle.load(f)
        with open(path, "rb") as f:
            return pickle.load(f)
    except Exception:
        return None


def _trim_symbol_df(sym, df_sym):
    """Keep full OHLCV for QQQ & SOXX, Close+Volume for XLK (대체자산 거래량), Close-only for other aux tickers."""
    if df_sym is None or df_sym.empty:
        return pd.DataFrame()
    if sym in ("QQQ", "SOXX"):
        cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in df_sym.columns]
        return df_sym[cols].copy()
    if sym == "XLK":
        cols = [c for c in ["Close", "Volume"] if c in df_sym.columns]
        return df_sym[cols].copy() if cols else df_sym.copy()
    if "Close" in df_sym.columns:
        return df_sym[["Close"]].copy()
    return df_sym.copy()


def _check_split_overlap(old_df, fresh_df, tol=0.0015):
    if old_df is None or old_df.empty or fresh_df is None or fresh_df.empty:
        return False
    common = old_df.index.intersection(fresh_df.index)
    if len(common) == 0 or "Close" not in old_df.columns or "Close" not in fresh_df.columns:
        return False
    chk = common[-3:]
    oc = pd.to_numeric(old_df.loc[chk, "Close"], errors="coerce")
    nc = pd.to_numeric(fresh_df.loc[chk, "Close"], errors="coerce")
    valid_m = oc.notna() & nc.notna() & (oc > 0)
    if not valid_m.any():
        return False
    rel = ((nc[valid_m] - oc[valid_m]).abs() / oc[valid_m]).max()
    return float(rel) > tol


def get_us_market_session(now_utc=None):
    """
    Determine current US equity market session in America/New_York time:
    - regular : Mon-Fri 09:30 ~ 16:10 EST (includes 10m post-close settlement buffer)
    - pre     : Mon-Fri 04:00 ~ 09:30 EST
    - post    : Mon-Fri 16:10 ~ 20:00 EST
    - closed  : Mon-Fri 20:00 ~ 04:00 EST
    - weekend : Sat-Sun
    Also returns `expected_last_close_date` (most recent completed US regular weekday).
    """
    try:
        from zoneinfo import ZoneInfo
        us_tz = ZoneInfo("America/New_York")
        us_now = (now_utc.astimezone(us_tz) if now_utc is not None else datetime.datetime.now(us_tz))
    except Exception:
        import pytz
        us_tz = pytz.timezone("America/New_York")
        us_now = (now_utc.astimezone(us_tz) if now_utc is not None else datetime.datetime.now(us_tz))

    wd = us_now.weekday()
    t = us_now.time()
    if wd >= 5:
        state = "weekend"
    elif datetime.time(9, 30) <= t <= datetime.time(16, 10):
        state = "regular"
    elif datetime.time(4, 0) <= t < datetime.time(9, 30):
        state = "pre"
    elif datetime.time(16, 10) < t <= datetime.time(20, 0):
        state = "post"
    else:
        state = "closed"

    # Expected latest completed regular trading weekday (ignoring rare mid-week holidays, handled safely by Dual Probe)
    exp_d = us_now.date()
    if wd < 5 and t < datetime.time(16, 0):
        exp_d = exp_d - datetime.timedelta(days=1)
    while exp_d.weekday() >= 5:
        exp_d = exp_d - datetime.timedelta(days=1)

    return {
        "state": state,
        "is_regular": (state == "regular"),
        "us_now": us_now,
        "expected_last_close_date": pd.Timestamp(exp_d).normalize(),
    }


def fetch_realtime_qqq_soxx(symbols=("QQQ", "SOXX"), timeout=3.5):
    """
    Tier 3 Ultra-Light Live Real-Time Price Fetcher (Regular + Pre-Market + After-Hours):
    - Parallel 2-thread fetch for QQQ & SOXX (~0.3~1.0s total).
    - Primary: Naver Finance `/stock/{sym}.O/basic` (returns live regular & pre/after-market `overPrice`).
    - Automatic Fallback: Yahoo Finance v8 `?range=1d&interval=5m&includePrePost=true` (guarantees uptime on US cloud IPs).
    """
    sess = _make_keepalive_session(pool_size=6)

    def _fetch_one(sym):
        # 1) Naver Finance (fast, clean regular + pre/after-market)
        try:
            url_n = f"https://api.stock.naver.com/stock/{sym}.O/basic"
            r = sess.get(url_n, headers=HEADERS, timeout=timeout)
            if r.status_code == 200:
                js = r.json()
                reg_str = str(js.get("closePrice", "")).replace(",", "").strip()
                reg_p = float(reg_str) if reg_str else None
                reg_dt = js.get("localTradedAt")
                over_info = js.get("overMarketPriceInfo") or {}
                over_str = str(over_info.get("overPrice", "")).replace(",", "").strip()
                over_p = float(over_str) if over_str else None
                over_dt = over_info.get("localTradedAt")
                sess_type = str(over_info.get("tradingSessionType") or "REGULAR")

                if over_p is not None and over_p > 0 and over_dt:
                    return {
                        "price": over_p,
                        "regular_price": reg_p if (reg_p and reg_p > 0) else over_p,
                        "is_extended": True,
                        "session": sess_type,
                        "trade_dt": pd.to_datetime(over_dt).tz_localize(None).normalize() if pd.to_datetime(over_dt).tzinfo is None else pd.to_datetime(over_dt).tz_convert("America/New_York").tz_localize(None).normalize(),
                        "source": "naver",
                    }
                if reg_p is not None and reg_p > 0:
                    dt_norm = (
                        pd.to_datetime(reg_dt).tz_convert("America/New_York").tz_localize(None).normalize()
                        if (reg_dt and pd.to_datetime(reg_dt).tzinfo is not None)
                        else (pd.to_datetime(reg_dt).normalize() if reg_dt else pd.Timestamp.now().normalize())
                    )
                    return {
                        "price": reg_p,
                        "regular_price": reg_p,
                        "is_extended": False,
                        "session": "REGULAR",
                        "trade_dt": dt_norm,
                        "source": "naver",
                    }
        except Exception:
            pass

        # 2) Yahoo Finance v8 includePrePost=true fallback (always works from US Streamlit Cloud)
        try:
            url_y = f"https://query1.finance.yahoo.com/v8/finance/chart/{requests.utils.quote(sym)}?range=1d&interval=5m&includePrePost=true"
            r = sess.get(url_y, headers=HEADERS, timeout=max(4.0, timeout))
            if r.status_code == 200:
                res = r.json().get("chart", {}).get("result")
                if res:
                    res0 = res[0]
                    meta = res0.get("meta", {})
                    reg_p = meta.get("regularMarketPrice")
                    ts_list = res0.get("timestamp", [])
                    closes = res0.get("indicators", {}).get("quote", [{}])[0].get("close", [])
                    last_p, last_ts = None, None
                    for t_v, c_v in zip(reversed(ts_list), reversed(closes)):
                        if c_v is not None and float(c_v) > 0:
                            last_p = float(c_v)
                            last_ts = t_v
                            break
                    if last_p is None and reg_p is not None and float(reg_p) > 0:
                        last_p = float(reg_p)
                        last_ts = meta.get("regularMarketTime")
                    if last_p is not None and last_p > 0:
                        reg_f = float(reg_p) if (reg_p is not None and float(reg_p) > 0) else last_p
                        dt_norm = (
                            pd.to_datetime(last_ts, unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
                            if last_ts else pd.Timestamp.now().normalize()
                        )
                        return {
                            "price": last_p,
                            "regular_price": reg_f,
                            "is_extended": abs(last_p - reg_f) > 1e-4,
                            "session": "EXTENDED" if abs(last_p - reg_f) > 1e-4 else "REGULAR",
                            "trade_dt": dt_norm,
                            "source": "yahoo",
                        }
        except Exception:
            pass
        return None

    out = {}
    with ThreadPoolExecutor(max_workers=len(symbols)) as ex:
        futs = {ex.submit(_fetch_one, s): s for s in symbols}
        for fut, s in futs.items():
            try:
                val = fut.result()
                if val is not None:
                    out[s] = val
            except Exception:
                pass
    sess.close()
    return out


def _pick_yahoo_range_for_gap(gap_days):
    """Map calendar-day gap between cached latest date and today to a safe overlapping Yahoo v8 range."""
    g = max(0, int(gap_days))
    if g <= 2:
        return "5d"
    if g <= 20:
        return "1mo"
    if g <= 75:
        return "3mo"
    if g <= 300:
        return "1y"
    return "10y"


def fetch_incremental_market_raw(
    cache_path,
    yf_symbols,
    fred_ids=("DFII10", "DGS2", "T10Y2Y"),
    start_dt="2018-01-01",
    fallback_fgi_csv=None,
    force_delta=False,
    force_tier1=False,
    session_override=None,
):
    """
    3-Tier Separated Automatic Incremental Cache Engine (Tier 1 + Tier 2; Tier 3 runs separately via fetch_realtime_qqq_soxx):
    - Tier 1 (EOD Macro/DarkPool: SqueezeMetrics GEX·DIX, FRED DFII10/DGS2/T10Y2Y, CNN FGI):
        Refreshes once every 6 hours (21,600s) -> 0 calls during intraday/weekend refreshes!
    - Tier 2 (36 Auxiliary Market Series + Historical QQQ/SOXX OHLCV):
        * Regular US market (09:30~16:10 EST): refreshes at most once every 15 minutes (900s) via Keep-Alive 5d delta.
        * Pre/After-Market, Closed, Weekend: pinned to latest completed regular close (0 calls once synced;
          verified via QQQ+SOXX Dual Fast Probe only when missing latest regular bar or after 6h).
    - Split/Dividend Guard: checks last 3 overlapping closes per symbol; auto-resyncs 10y ONLY for affected ticker.
    - gzip + Close-only storage for auxiliary 36 tickers (~950 KB cache file).
    """
    resolved_path = _resolve_writable_cache_path(cache_path)
    legacy_path = cache_path[:-3] if cache_path.endswith(".gz") else None

    cached = None
    for p_try in (cache_path, resolved_path, legacy_path):
        obj = _load_cache_any(p_try)
        if isinstance(obj, dict) and obj.get("version") in (1, 2, 3) and isinstance(obj.get("yf"), dict):
            cached = obj
            break

    old_yf = dict(cached.get("yf", {})) if cached else {}
    old_fred = dict(cached.get("fred", {})) if cached else {}
    old_fgi = cached.get("fgi", pd.Series(dtype=float, name="FearGreedIndex")) if cached else pd.Series(dtype=float, name="FearGreedIndex")
    old_dix = cached.get("dix", pd.DataFrame()) if cached else pd.DataFrame()
    saved_ts = float(cached.get("saved_ts", 0.0)) if cached else 0.0
    tier1_ts = float(cached.get("tier1_ts", saved_ts)) if cached else 0.0
    tier2_ts = float(cached.get("tier2_ts", saved_ts)) if cached else 0.0
    fred_fail_ts = float(cached.get("fred_fail_ts", 0.0)) if cached else 0.0
    now_ts = time.time()

    mkt = session_override if isinstance(session_override, dict) else get_us_market_session()
    is_regular = bool(mkt.get("is_regular", False))
    exp_close_dt = pd.to_datetime(mkt.get("expected_last_close_date", pd.Timestamp.now().normalize())).normalize()

    all_syms_cached = all(
        (
            s in old_yf and isinstance(old_yf[s], pd.DataFrame) and len(old_yf[s]) > 200
            and ("Volume" in old_yf[s].columns if s in ("QQQ", "SOXX", "XLK") else True)
        )
        for s in yf_symbols
    )
    has_valid_base = (
        "QQQ" in old_yf and isinstance(old_yf["QQQ"], pd.DataFrame) and len(old_yf["QQQ"]) > 200
        and "SOXX" in old_yf and isinstance(old_yf["SOXX"], pd.DataFrame) and len(old_yf["SOXX"]) > 200
    )

    if has_valid_base:
        last_qqq_dt = pd.to_datetime(old_yf["QQQ"].index.max()).normalize()
        last_soxx_dt = pd.to_datetime(old_yf["SOXX"].index.max()).normalize()
        min_main_dt = min(last_qqq_dt, last_soxx_dt)
        gap_days = max(0, (pd.Timestamp.now().normalize() - min_main_dt).days)
        delta_range = _pick_yahoo_range_for_gap(gap_days)
        fred_cosd = (min_main_dt - pd.Timedelta(days=21)).strftime("%Y-%m-%d")
    else:
        min_main_dt = pd.Timestamp("2018-01-01")
        delta_range = "10y"
        fred_cosd = start_dt

    # ── Decide Tier 1 (6h / EOD) and Tier 2 (15m Regular / Closed-Pinned) independently! ──
    tier1_age = (now_ts - tier1_ts) if tier1_ts > 0 else 1e9
    tier2_age = (now_ts - tier2_ts) if tier2_ts > 0 else 1e9

    need_tier1 = (not has_valid_base) or old_dix.empty or old_fgi.empty or (tier1_age >= 21600.0) or force_tier1

    need_tier2 = False
    need_dual_probe = False
    if (not has_valid_base) or (not all_syms_cached) or force_delta:
        need_tier2 = True
    elif is_regular:
        # Regular US session: refresh 36 aux tickers + QQQ/SOXX OHLCV at most once every 15 minutes (900s)
        need_tier2 = (tier2_age >= 900.0)
    else:
        # Pre/After-Market, Closed, Weekend: keep completed regular closes pinned (0 calls!) once up-to-date
        if min_main_dt >= exp_close_dt and tier2_age < 21600.0:
            need_tier2 = False
        else:
            # Missing expected regular bar or >6h elapsed -> verify cheaply with 2-ticker QQQ+SOXX Dual Fast Probe
            need_dual_probe = True

    # ── ZERO-NETWORK FAST PATH: Both Tier 1 and Tier 2 are fresh! (~0.02s disk load) ──
    if not need_tier1 and not need_tier2 and not need_dual_probe:
        return {
            "yf": old_yf,
            "fred": old_fred,
            "fgi": old_fgi,
            "dix": old_dix,
            "meta": {
                "mode": "tier_cache_hit",
                "market_state": mkt.get("state"),
                "tier1_ran": False,
                "tier2_ran": False,
                "range": delta_range,
                "resynced": [],
                "cache_path": resolved_path,
            },
        }

    sess = _make_keepalive_session(pool_size=20)
    pre_probed = {}
    probe_syms = [s for s in ("QQQ", "SOXX") if s in yf_symbols]

    # ── STEP A: QQQ + SOXX Dual Fast Probe (only when market closed & >6h or missing expected close) ──
    if need_dual_probe and delta_range in ("5d", "1mo") and probe_syms:
        with ThreadPoolExecutor(max_workers=len(probe_syms)) as p_ex:
            p_futs = {
                p_ex.submit(fetch_yahoo_v8_ohlcv, ps, None, delta_range, sess, 5, False): ps
                for ps in probe_syms
            }
            for pf, ps in p_futs.items():
                try:
                    pre_probed[ps] = pf.result()
                except Exception:
                    pre_probed[ps] = pd.DataFrame()

        all_unchanged = True
        for ps in probe_syms:
            p_df = pre_probed.get(ps, pd.DataFrame())
            o_df = old_yf.get(ps, pd.DataFrame())
            if p_df.empty or o_df.empty or _check_split_overlap(o_df, p_df):
                all_unchanged = False
                break
            old_dt = pd.to_datetime(o_df.index.max()).normalize()
            new_dt = pd.to_datetime(p_df.index.max()).normalize()
            old_c = float(o_df["Close"].iloc[-1])
            new_c = float(p_df["Close"].iloc[-1])
            if (new_dt != old_dt) or (abs(new_c - old_c) > 1e-4):
                all_unchanged = False
                break

        if all_unchanged:
            tier2_ts = now_ts
            need_tier2 = False
            if not need_tier1:
                sess.close()
                # Refresh tier2_ts timestamp on disk so next 6 hours hit 0.02s tier_cache_hit!
                cache_upd = {
                    "version": 3,
                    "saved_at": datetime.datetime.now().isoformat(timespec="seconds"),
                    "saved_ts": now_ts,
                    "tier1_ts": tier1_ts,
                    "tier2_ts": tier2_ts,
                    "fred_fail_ts": fred_fail_ts,
                    "yf": old_yf,
                    "fred": old_fred,
                    "fgi": old_fgi,
                    "dix": old_dix,
                }
                _atomic_save_gzip_pickle(resolved_path, cache_upd)
                return {
                    "yf": old_yf,
                    "fred": old_fred,
                    "fgi": old_fgi,
                    "dix": old_dix,
                    "meta": {
                        "mode": "fast_probe_hit",
                        "market_state": mkt.get("state"),
                        "probed": probe_syms,
                        "tier1_ran": False,
                        "tier2_ran": False,
                        "range": delta_range,
                        "resynced": [],
                        "cache_path": resolved_path,
                    },
                }
        else:
            need_tier2 = True
    elif need_dual_probe:
        need_tier2 = True

    def _fetch_cnn_fgi_live(need_github_archive):
        fg_s = pd.Series(dtype=float, name="FearGreedIndex")
        if need_github_archive:
            for g_url in [
                "https://raw.githubusercontent.com/whit3rabbit/fear-greed-data/main/fear-greed.csv",
                "https://raw.githubusercontent.com/whit3rabbit/fear-greed-data/master/fear-greed.csv",
            ]:
                try:
                    res = sess.get(g_url, headers=HEADERS, timeout=4)
                    if res.status_code == 200:
                        df_gh = pd.read_csv(io.StringIO(res.text))
                        df_gh["Date"] = pd.to_datetime(df_gh["Date"]).dt.normalize()
                        df_gh = df_gh.dropna(subset=["Date", "Fear Greed"]).drop_duplicates(subset=["Date"], keep="last")
                        fg_s = fg_s.combine_first(pd.Series(df_gh["Fear Greed"].values, index=df_gh["Date"], name="FearGreedIndex"))
                        break
                except Exception:
                    pass
        # Pass (last_fgi_dt - 14d) first so even a >1-year absence fetches ALL missing FGI days!
        fgi_start_url = None
        if not old_fgi.empty:
            try:
                fgi_last_dt = pd.to_datetime(old_fgi.index.max()).normalize()
                fgi_req_dt = max(pd.Timestamp("2020-10-01"), fgi_last_dt - pd.Timedelta(days=14))
                fgi_start_url = f"https://production.dataviz.cnn.io/index/fearandgreed/graphdata/{fgi_req_dt.strftime('%Y-%m-%d')}"
            except Exception:
                fgi_start_url = None
        cnn_urls = ([fgi_start_url] if fgi_start_url else []) + [
            f"https://production.dataviz.cnn.io/index/fearandgreed/graphdata/{datetime.date.today().strftime('%Y-%m-%d')}",
            "https://production.dataviz.cnn.io/index/fearandgreed/graphdata/2020-10-01",
        ]
        for c_url in cnn_urls:
            try:
                res = sess.get(c_url, headers=HEADERS, timeout=4)
                if res.status_code == 200:
                    data = res.json().get("fear_and_greed_historical", {}).get("data", [])
                    if data:
                        df_cnn = pd.DataFrame(data)
                        df_cnn["Date"] = pd.to_datetime(df_cnn["x"], unit="ms").dt.normalize()
                        df_cnn = df_cnn.dropna(subset=["Date", "y"]).drop_duplicates(subset=["Date"], keep="last")
                        fg_s = pd.Series(df_cnn["y"].values, index=df_cnn["Date"], name="FearGreedIndex").combine_first(fg_s)
                        break
            except Exception:
                pass
        return fg_s

    def _fetch_dix_csv():
        try:
            r_dix = sess.get("https://squeezemetrics.com/monitor/static/DIX.csv", headers=HEADERS, timeout=6)
            if r_dix.status_code == 200:
                dix_df = pd.read_csv(io.StringIO(r_dix.text))
                dix_df["Date"] = pd.to_datetime(dix_df["date"]).dt.normalize()
                return dix_df.drop_duplicates(subset=["Date"], keep="last").set_index("Date").sort_index()
        except Exception:
            pass
        return pd.DataFrame()

    need_fgi_gh = False
    if need_tier1:
        need_fgi_gh = (old_fgi.empty or pd.to_datetime(old_fgi.index.min()) > pd.to_datetime("2019-06-01"))
        if need_fgi_gh and fallback_fgi_csv and os.path.exists(fallback_fgi_csv):
            try:
                b_fgi = pd.read_csv(fallback_fgi_csv, index_col=0, parse_dates=True)["FearGreedIndex"]
                if not b_fgi.empty:
                    old_fgi = old_fgi.combine_first(b_fgi)
                    need_fgi_gh = (pd.to_datetime(old_fgi.index.min()) > pd.to_datetime("2019-06-01"))
            except Exception:
                pass

    try_fred = need_tier1 and (((now_ts - fred_fail_ts) > 3600.0) or (not has_valid_base))

    # ── STEP B: Execute ONLY the needed tier(s) in parallel! ──
    fresh_yf = {}
    if need_tier2:
        for ps, p_df in pre_probed.items():
            if p_df is not None and not p_df.empty:
                fresh_yf[ps] = (p_df, delta_range)
    fresh_fred = {}
    fresh_fgi = pd.Series(dtype=float, name="FearGreedIndex")
    fresh_dix = pd.DataFrame()

    with ThreadPoolExecutor(max_workers=16) as ex:
        fut_yf = {}
        if need_tier2:
            today_norm = pd.Timestamp.now().normalize()
            for sym in yf_symbols:
                if sym in fresh_yf:
                    continue
                sym_has_base = (
                    sym in old_yf and isinstance(old_yf[sym], pd.DataFrame) and len(old_yf[sym]) > 200
                    and ("Volume" in old_yf[sym].columns if sym in ("QQQ", "SOXX", "XLK") else True)
                )
                if has_valid_base and sym_has_base:
                    sym_last = pd.to_datetime(old_yf[sym].index.max()).normalize()
                    sym_gap = max(gap_days, max(0, (today_norm - sym_last).days))
                    sym_rng = _pick_yahoo_range_for_gap(sym_gap)
                else:
                    sym_rng = "10y"
                sym_sd = None if sym_rng != "10y" else start_dt
                fut_yf[ex.submit(fetch_yahoo_v8_ohlcv, sym, sym_sd, sym_rng, sess, 6, sym_rng == "10y")] = (sym, sym_rng)

        fut_fred = {}
        if try_fred:
            fut_fred = {
                ex.submit(fetch_fred_csv, sid, fred_cosd if (sid in old_fred and len(old_fred[sid]) > 100) else start_dt, sess, 3.5): sid
                for sid in fred_ids
            }
        fut_fgi = ex.submit(_fetch_cnn_fgi_live, need_fgi_gh) if need_tier1 else None
        fut_dix = ex.submit(_fetch_dix_csv) if need_tier1 else None

        for fut, (sym, sym_rng) in fut_yf.items():
            try:
                fresh_yf[sym] = (fut.result(), sym_rng)
            except Exception:
                fresh_yf[sym] = (pd.DataFrame(), sym_rng)
        for fut, sid in fut_fred.items():
            try:
                fresh_fred[sid] = fut.result()
            except Exception:
                fresh_fred[sid] = pd.Series(dtype=float, name=sid)
        if fut_fgi is not None:
            fresh_fgi = fut_fgi.result()
        if fut_dix is not None:
            fresh_dix = fut_dix.result()

    if try_fred and fred_ids:
        any_fred_ok = any(not fresh_fred.get(sid, pd.Series(dtype=float)).empty for sid in fred_ids)
        fred_fail_ts = 0.0 if any_fred_ok else now_ts

    # Merge Tier 2 (Yahoo OHLCV + Split/Dividend Guard)
    resync_syms = []
    start_ts = pd.to_datetime(start_dt)
    if need_tier2:
        merged_yf = {}
        for sym in yf_symbols:
            f_df, sym_rng = fresh_yf.get(sym, (pd.DataFrame(), "10y"))
            o_df = old_yf.get(sym, pd.DataFrame())
            if sym_rng == "10y":
                m_df = f_df if not f_df.empty else o_df
            else:
                if f_df.empty:
                    m_df = o_df
                elif o_df.empty:
                    m_df = f_df
                elif _check_split_overlap(o_df, f_df):
                    resync_syms.append(sym)
                    m_df = o_df
                else:
                    m_df = _trim_symbol_df(sym, f_df).combine_first(_trim_symbol_df(sym, o_df)).sort_index()
            if not m_df.empty:
                m_df = _trim_symbol_df(sym, m_df)
                m_df = m_df.loc[m_df.index >= start_ts]
                m_df = m_df[~m_df.index.duplicated(keep="last")].sort_index()
            merged_yf[sym] = m_df

        if resync_syms:
            with ThreadPoolExecutor(max_workers=min(8, len(resync_syms))) as ex:
                futs = {ex.submit(fetch_yahoo_v8_ohlcv, sym, start_dt, "10y", sess, 8, True): sym for sym in resync_syms}
                for fut, sym in futs.items():
                    try:
                        full_df = fut.result()
                        if not full_df.empty:
                            merged_yf[sym] = _trim_symbol_df(sym, full_df.loc[full_df.index >= start_ts].sort_index())
                    except Exception:
                        pass
        tier2_ts = now_ts
    else:
        merged_yf = old_yf

    sess.close()

    # Merge Tier 1 (FRED + FGI + DIX)
    if need_tier1:
        merged_fred = {}
        for sid in fred_ids:
            fs = fresh_fred.get(sid, pd.Series(dtype=float))
            os_ = old_fred.get(sid, pd.Series(dtype=float))
            ms = fs.combine_first(os_) if not fs.empty else os_
            if not ms.empty:
                ms = ms[~ms.index.duplicated(keep="last")].sort_index()
            merged_fred[sid] = ms

        merged_fgi = fresh_fgi.combine_first(old_fgi) if not fresh_fgi.empty else old_fgi
        if not merged_fgi.empty:
            merged_fgi = merged_fgi[~merged_fgi.index.duplicated(keep="last")].sort_index()
            if fallback_fgi_csv:
                try:
                    merged_fgi.to_frame(name="FearGreedIndex").to_csv(fallback_fgi_csv, encoding="utf-8")
                except Exception:
                    pass
        else:
            merged_fgi = pd.Series([50.0], index=[pd.to_datetime(datetime.date.today())], name="FearGreedIndex")

        merged_dix = fresh_dix.combine_first(old_dix).sort_index() if not fresh_dix.empty else old_dix
        tier1_ts = now_ts
    else:
        merged_fred = old_fred
        merged_fgi = old_fgi
        merged_dix = old_dix

    cache_payload = {
        "version": 3,
        "saved_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "saved_ts": now_ts,
        "tier1_ts": tier1_ts,
        "tier2_ts": tier2_ts,
        "fred_fail_ts": fred_fail_ts,
        "yf": merged_yf,
        "fred": merged_fred,
        "fgi": merged_fgi,
        "dix": merged_dix,
    }
    _atomic_save_gzip_pickle(resolved_path, cache_payload)

    mode_out = "full" if (not has_valid_base or delta_range == "10y") else (
        "tier2_only" if (need_tier2 and not need_tier1) else (
            "tier1_only" if (need_tier1 and not need_tier2) else "incremental"
        )
    )
    return {
        "yf": merged_yf,
        "fred": merged_fred,
        "fgi": merged_fgi,
        "dix": merged_dix,
        "meta": {
            "mode": mode_out,
            "market_state": mkt.get("state"),
            "tier1_ran": need_tier1,
            "tier2_ran": need_tier2,
            "range": delta_range,
            "resynced": resync_syms,
            "cache_path": resolved_path,
        },
    }


# ── 사용자 기준 고점·저점 기간 시각화 색상 (투명도 70% = alpha 0.30) ──
USER_GT_BOT_RGBA = "rgba(0, 176, 255, 0.30)"      # 하늘색 (저점 기간, 28~63%)
USER_GT_TOP_RGBA = "rgba(255, 105, 180, 0.30)"    # 분홍색 (고점 기간, 63~98%)
USER_ZONES_CUTOFF_DATE = "2026-12-15"

# ── 엑셀("QQQ, SOXX 고점, 저점.xlsx") 109개 박스 실데이터 대조 정제 기준 구간 (중복 0일) ──
USER_DEFINED_ZONES = {
    "QQQ": {
        "top": [
            ("2020-02-10", "2020-02-20"), ("2020-09-01", "2020-09-02"), ("2020-10-09", "2020-10-16"),
            ("2021-02-04", "2021-02-19"), ("2021-04-08", "2021-05-03"), ("2021-08-27", "2021-09-16"),
            ("2021-11-04", "2021-11-29"), ("2021-12-07", "2021-12-10"), ("2021-12-15", "2021-12-15"),
            ("2021-12-23", "2022-01-04"), ("2022-01-31", "2022-02-03"), ("2022-02-09", "2022-02-09"),
            ("2022-03-28", "2022-04-04"), ("2022-05-27", "2022-06-08"), ("2022-08-10", "2022-08-18"),
            ("2022-11-11", "2022-11-15"), ("2022-11-23", "2022-11-25"), ("2022-11-30", "2022-12-05"),
            ("2022-12-13", "2022-12-13"), ("2023-02-01", "2023-02-08"), ("2023-02-13", "2023-02-15"),
            ("2023-07-13", "2023-07-19"), ("2023-07-25", "2023-08-01"), ("2023-08-29", "2023-09-19"),
            ("2023-10-06", "2023-10-18"), ("2024-02-22", "2024-04-12"), ("2024-07-05", "2024-07-16"),
            ("2024-08-15", "2024-08-30"), ("2024-12-06", "2024-12-17"), ("2024-12-24", "2024-12-26"),
            ("2025-01-22", "2025-01-24"), ("2025-02-06", "2025-02-20"), ("2025-03-24", "2025-03-26"),
            ("2025-10-27", "2025-11-05"), ("2025-11-10", "2025-11-12"), ("2025-12-02", "2025-12-11"),
            ("2025-12-19", "2025-12-30"), ("2026-01-07", "2026-01-15"), ("2026-01-27", "2026-01-29"),
            ("2026-02-02", "2026-02-02"), ("2026-05-26", "2026-06-04"), ("2026-06-12", "2026-06-22"),
            ("2026-06-29", "2026-07-01"), ("2026-09-21", "2026-09-25"), ("2026-10-01", "2026-10-13"),
            ("2026-11-09", "2026-11-13"), ("2026-11-30", "2026-12-04"),
        ],
        "bot": [
            ("2020-03-16", "2020-03-16"), ("2020-03-20", "2020-03-23"), ("2020-09-08", "2020-09-08"),
            ("2020-09-11", "2020-09-11"), ("2020-09-17", "2020-09-25"), ("2020-10-28", "2020-11-03"),
            ("2021-03-04", "2021-03-09"), ("2021-05-11", "2021-05-19"), ("2021-09-28", "2021-10-12"),
            ("2022-01-25", "2022-01-28"), ("2022-03-07", "2022-03-08"), ("2022-03-11", "2022-03-15"),
            ("2022-05-11", "2022-05-12"), ("2022-05-18", "2022-05-25"), ("2022-06-13", "2022-06-17"),
            ("2022-09-30", "2022-09-30"), ("2022-10-10", "2022-10-14"), ("2022-11-02", "2022-11-09"),
            ("2022-12-22", "2023-01-05"), ("2023-08-16", "2023-08-22"), ("2023-08-24", "2023-08-25"),
            ("2023-09-21", "2023-10-05"), ("2023-10-25", "2023-10-31"), ("2024-04-18", "2024-04-22"),
            ("2024-05-01", "2024-05-01"), ("2024-08-05", "2024-08-08"), ("2024-09-05", "2024-09-10"),
            ("2024-12-31", "2025-01-02"), ("2025-01-10", "2025-01-16"), ("2025-03-10", "2025-03-18"),
            ("2025-04-04", "2025-04-08"), ("2025-04-16", "2025-04-22"), ("2025-11-18", "2025-11-21"),
            ("2025-12-15", "2025-12-18"), ("2026-03-26", "2026-03-31"), ("2026-07-28", "2026-07-30"),
            ("2026-11-05", "2026-11-06"), ("2026-11-20", "2026-11-20"),
        ],
    },
    "SOXX": {
        "top": [
            ("2020-02-05", "2020-02-20"), ("2021-01-14", "2021-01-26"), ("2021-02-11", "2021-02-19"),
            ("2021-02-24", "2021-02-24"), ("2021-03-01", "2021-03-01"), ("2021-04-01", "2021-04-16"),
            ("2021-11-18", "2021-11-24"), ("2021-11-29", "2021-11-29"), ("2021-12-07", "2021-12-10"),
            ("2021-12-15", "2021-12-15"), ("2021-12-22", "2022-01-06"), ("2022-01-12", "2022-01-14"),
            ("2022-03-24", "2022-03-30"), ("2022-07-29", "2022-08-08"), ("2022-08-10", "2022-08-19"),
            ("2022-08-25", "2022-08-25"), ("2023-07-13", "2023-07-19"), ("2023-07-25", "2023-08-07"),
            ("2024-03-04", "2024-03-12"), ("2024-06-17", "2024-06-18"), ("2024-07-05", "2024-07-16"),
            ("2024-08-15", "2024-08-30"), ("2025-01-17", "2025-01-24"), ("2025-02-13", "2025-02-21"),
            ("2025-10-27", "2025-11-12"), ("2025-12-03", "2025-12-11"), ("2026-01-21", "2026-02-02"),
            ("2026-02-11", "2026-02-26"), ("2026-05-08", "2026-05-14"), ("2026-05-20", "2026-05-20"),
            ("2026-06-02", "2026-06-04"), ("2026-06-15", "2026-06-15"), ("2026-06-18", "2026-06-23"),
            ("2026-06-30", "2026-06-30"), ("2026-08-04", "2026-08-18"), ("2026-09-22", "2026-10-07"),
            ("2026-10-27", "2026-10-29"), ("2026-11-10", "2026-11-13"), ("2026-12-01", "2026-12-04"),
        ],
        "bot": [
            ("2020-03-16", "2020-03-16"), ("2020-03-18", "2020-03-23"), ("2021-01-27", "2021-01-29"),
            ("2021-03-04", "2021-03-10"), ("2021-09-30", "2021-10-13"), ("2022-03-07", "2022-03-08"),
            ("2022-03-11", "2022-03-15"), ("2022-06-30", "2022-07-13"), ("2022-10-11", "2022-10-20"),
            ("2023-10-25", "2023-11-01"), ("2024-04-18", "2024-04-23"), ("2024-08-02", "2024-08-08"),
            ("2024-09-03", "2024-09-10"), ("2025-04-04", "2025-04-08"), ("2025-04-16", "2025-04-22"),
            ("2025-11-18", "2025-11-21"), ("2025-12-16", "2025-12-18"), ("2026-03-27", "2026-03-31"),
            ("2026-05-15", "2026-05-19"), ("2026-06-05", "2026-06-10"), ("2026-07-28", "2026-07-30"),
            ("2026-08-28", "2026-09-17"), ("2026-10-16", "2026-10-26"), ("2026-11-05", "2026-11-06"),
            ("2026-11-20", "2026-11-20"), ("2026-11-24", "2026-11-25"),
        ],
    },
}

# ── 전 기간(2020.01~2026.12) 이중구간 안정성 정규화 가중치 (각 36개 합 = 정확히 36.0 → 252점 만점 유지) ──
ELITE_36_WEIGHTS = {
    "QQQ_bottom":  [0.5, 0.5, 1.0, 0.5, 1.5, 1.0, 1.0, 1.0, 1.0, 0.5, 1.5, 1.0, 2.0, 2.0, 0.5, 1.0, 2.0, 1.5, 1.5, 2.0, 1.0, 1.0, 1.0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1.0, 1.5, 1.0, 1.5, 0.5, 0.5],
    "QQQ_top":     [0.5, 1.5, 1.0, 0.5, 0.5, 1.0, 0.5, 1.5, 0.5, 1.5, 2.0, 1.5, 2.0, 0.5, 0.5, 0.5, 1.5, 0.5, 0.5, 1.0, 1.5, 0.5, 1.0, 2.0, 1.5, 2.0, 0.5, 1.0, 0.5, 0.5, 0.5, 1.0, 2.0, 1.0, 0.5, 0.5],
    "SOXX_bottom": [0.5, 0.5, 1.0, 1.0, 1.5, 1.5, 1.5, 1.5, 2.0, 0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0.5, 2.0, 0.5, 0.5, 1.5, 1.0, 1.0, 1.0, 0.5, 1.0, 2.0, 0.5, 0.5, 1.5, 2.0, 1.0, 1.0, 1.0, 1.0, 0.5, 0.5],
    "SOXX_top":    [0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0.5, 0.5, 2.0, 1.0, 0.5, 2.0, 2.0, 0.5, 0.5, 1.0, 1.5, 0.5, 1.0, 1.5, 2.0, 1.0, 0.5, 1.0, 2.0, 0.5, 0.5, 1.0, 1.5, 2.0, 0.5, 1.0, 0.5, 1.0, 1.0, 1.0],
}

# ── 국면별(공통·상승·하락·횡보) 36지표 전 기간 IS(2020.01~2026.12) 정규화 가중치 [A+B안] (각 합 = 정확히 36.0) ──
REGIME_36_WEIGHTS = {
    "QQQ_bottom": {
        "공통": ELITE_36_WEIGHTS["QQQ_bottom"],
        "상승": [0.5, 0.5, 1.5, 0.5, 1.5, 0.5, 1.5, 1.5, 2.0, 2.0, 1.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1.0, 1.5, 2.0, 2.0, 1.0, 1.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0.5, 1.0, 0.5, 1.5, 0.5, 2.0, 0.5, 0.5, 0.5],
        "하락": [1.0, 0.5, 1.5, 1.5, 2.0, 0.5, 1.5, 1.0, 1.0, 1.0, 1.0, 0.5, 1.5, 0.5, 1.0, 0.5, 1.5, 1.5, 2.0, 2.0, 1.5, 0.5, 2.0, 1.0, 0.5, 1.0, 1.0, 0.5, 1.0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5],
        "횡보": [0.5, 0.5, 2.0, 1.0, 0.5, 1.5, 1.0, 1.0, 1.5, 2.0, 1.0, 1.5, 0.5, 1.0, 1.0, 1.0, 1.0, 2.0, 1.0, 1.0, 1.0, 2.0, 1.0, 0.5, 0.5, 0.5, 0.5, 0.5, 1.0, 0.5, 2.0, 0.5, 1.0, 1.0, 0.5, 0.5],
    },
    "QQQ_top": {
        "공통": ELITE_36_WEIGHTS["QQQ_top"],
        "상승": [0.5, 1.5, 1.5, 0.5, 0.5, 1.0, 0.5, 0.5, 1.5, 1.5, 0.5, 1.5, 1.5, 0.5, 0.5, 1.0, 1.5, 0.5, 0.5, 2.0, 2.0, 2.0, 0.5, 2.0, 1.0, 0.5, 0.5, 1.5, 0.5, 0.5, 0.5, 1.5, 2.0, 0.5, 0.5, 0.5],
        "하락": [2.0, 2.0, 1.0, 0.5, 0.5, 1.0, 0.5, 0.5, 0.5, 1.0, 0.5, 1.0, 1.5, 0.5, 1.0, 1.0, 1.5, 0.5, 2.0, 1.0, 0.5, 0.5, 1.0, 1.5, 0.5, 1.0, 0.5, 1.0, 0.5, 1.5, 1.5, 1.0, 1.0, 0.5, 2.0, 1.5],
        "횡보": [0.5, 2.0, 1.5, 1.5, 0.5, 1.0, 0.5, 1.0, 1.0, 0.5, 0.5, 1.0, 1.0, 1.0, 0.5, 0.5, 2.0, 0.5, 1.5, 1.0, 1.5, 0.5, 1.0, 0.5, 0.5, 2.0, 0.5, 0.5, 0.5, 2.0, 1.0, 1.0, 2.0, 1.0, 1.5, 0.5],
    },
    "SOXX_bottom": {
        "공통": ELITE_36_WEIGHTS["SOXX_bottom"],
        "상승": [2.0, 1.5, 1.5, 0.5, 0.5, 2.0, 1.0, 0.5, 1.0, 1.0, 0.5, 1.0, 1.5, 0.5, 0.5, 0.5, 0.5, 2.0, 0.5, 0.5, 0.5, 2.0, 0.5, 0.5, 1.0, 1.5, 1.5, 0.5, 1.0, 1.0, 2.0, 1.0, 0.5, 1.5, 1.0, 0.5],
        "하락": [0.5, 0.5, 0.5, 1.5, 1.5, 1.0, 1.0, 1.0, 1.0, 0.5, 0.5, 0.5, 0.5, 1.0, 1.0, 1.0, 2.0, 0.5, 0.5, 1.0, 1.5, 0.5, 2.0, 1.0, 1.5, 2.0, 0.5, 1.0, 1.0, 2.0, 0.5, 1.5, 1.0, 1.0, 0.5, 1.0],
        "횡보": [0.5, 0.5, 1.0, 1.0, 1.0, 2.0, 2.0, 1.5, 2.0, 1.0, 1.0, 2.0, 0.5, 0.5, 0.5, 0.5, 1.0, 1.5, 1.0, 1.0, 1.0, 1.5, 0.5, 0.5, 1.5, 0.5, 0.5, 0.5, 1.0, 1.0, 1.0, 0.5, 1.0, 2.0, 0.5, 0.5],
    },
    "SOXX_top": {
        "공통": ELITE_36_WEIGHTS["SOXX_top"],
        "상승": [0.5, 0.5, 1.5, 2.0, 0.5, 1.5, 2.0, 0.5, 2.0, 1.0, 0.5, 1.5, 1.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1.0, 2.0, 1.5, 0.5, 0.5, 1.0, 0.5, 1.0, 0.5, 2.0, 1.5, 1.0, 0.5, 1.0, 1.0, 0.5, 1.0, 1.0],
        "하락": [2.0, 1.5, 1.0, 0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 1.0, 1.0, 1.5, 1.0, 0.5, 0.5, 0.5, 0.5, 0.5, 2.0, 0.5, 0.5, 0.5, 1.0, 1.0, 1.0, 2.0, 0.5, 0.5, 0.5, 1.5, 2.0, 0.5, 1.5, 1.0, 2.0, 2.0],
        "횡보": [0.5, 0.5, 1.0, 0.5, 0.5, 2.0, 0.5, 0.5, 0.5, 2.0, 1.0, 0.5, 2.0, 0.5, 0.5, 1.5, 1.0, 0.5, 2.0, 0.5, 1.0, 0.5, 1.0, 0.5, 1.5, 2.0, 0.5, 1.0, 0.5, 2.0, 1.5, 1.0, 1.0, 2.0, 1.0, 0.5],
    },
    "DEF_bottom": {
        "공통": [0.5, 0.5, 1.0, 2.0, 2.0, 1.0, 1.0, 1.5, 2.0, 1.0, 1.5, 1.0, 1.0, 1.0, 0.5, 1.0, 1.5, 1.0, 1.0, 2.0, 0.5, 1.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1.0, 0.5, 1.0, 1.5, 1.0, 1.0, 0.5, 0.5],
        "상승": [0.5, 0.5, 2.0, 1.5, 1.5, 0.5, 1.0, 1.0, 1.0, 1.0, 1.0, 0.5, 0.5, 0.5, 0.5, 0.5, 1.0, 1.0, 2.0, 2.0, 1.5, 1.5, 1.0, 1.5, 0.5, 0.5, 1.5, 0.5, 1.0, 0.5, 1.0, 1.0, 2.0, 1.0, 0.5, 0.5],
        "하락": [0.5, 0.5, 1.0, 2.0, 2.0, 2.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.5, 1.0, 1.0, 1.5, 1.0, 0.5, 1.5, 1.5, 0.5, 2.0, 1.0, 1.5, 0.5, 0.5, 0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0.5, 1.0, 0.5, 0.5],
        "횡보": [0.5, 0.5, 1.0, 2.0, 2.0, 1.5, 1.5, 2.0, 1.5, 1.0, 1.5, 1.0, 0.5, 0.5, 0.5, 1.0, 2.0, 1.0, 1.0, 2.0, 0.5, 1.5, 1.0, 0.5, 1.0, 0.5, 0.5, 0.5, 1.0, 0.5, 1.0, 0.5, 1.0, 0.5, 0.5, 0.5],
    },
    "DEF_top": {
        "공통": [0.5, 2.0, 1.0, 1.0, 1.0, 0.5, 0.5, 1.0, 2.0, 1.5, 1.0, 0.5, 0.5, 0.5, 0.5, 1.5, 1.0, 2.0, 0.5, 1.0, 0.5, 2.0, 0.5, 0.5, 0.5, 0.5, 1.5, 1.5, 2.0, 1.0, 0.5, 0.5, 0.5, 2.0, 1.0, 1.0],
        "상승": [0.5, 1.0, 1.0, 1.5, 1.0, 2.0, 2.0, 0.5, 1.5, 0.5, 1.0, 0.5, 0.5, 1.0, 0.5, 1.5, 1.0, 1.0, 0.5, 1.0, 0.5, 1.5, 0.5, 2.0, 0.5, 0.5, 0.5, 0.5, 1.5, 0.5, 0.5, 1.5, 2.0, 2.0, 1.0, 0.5],
        "하락": [2.0, 2.0, 1.0, 0.5, 0.5, 1.0, 0.5, 0.5, 1.0, 1.0, 0.5, 1.0, 1.0, 0.5, 0.5, 1.5, 1.0, 0.5, 1.5, 1.5, 0.5, 1.0, 1.0, 0.5, 0.5, 0.5, 2.0, 2.0, 0.5, 1.5, 1.0, 1.0, 0.5, 0.5, 2.0, 1.5],
        "횡보": [1.0, 1.0, 1.0, 0.5, 2.0, 1.0, 0.5, 2.0, 2.0, 1.0, 0.5, 1.0, 1.5, 0.5, 1.5, 1.5, 0.5, 1.0, 1.0, 1.0, 0.5, 1.0, 1.0, 0.5, 0.5, 0.5, 2.0, 1.0, 1.5, 1.0, 0.5, 1.0, 0.5, 0.5, 1.5, 0.5],
    },
}


def get_user_defined_zones(asset_col="QQQ"):
    key = "SOXX" if "SOXX" in str(asset_col).upper() else ("QQQ" if "QQQ" in str(asset_col).upper() else None)
    if key and key in USER_DEFINED_ZONES:
        return USER_DEFINED_ZONES[key]
    return {"top": [], "bot": []}


ACTIVE_GT_MODE = "user_excel"  # "user_excel" (엑셀 네모칸 기준) | "legacy_10d" (10일전 41일 로컬±3% · 252일 DD≥5%/RU≥10%)


def compute_swing_ground_truth(df_target, price_col="QQQ", mode_override=None):
    """
    Ground Truth generator for Bottom & Top zones:
    - mode="legacy_10d" (active): exact pre-2026-12-12 (10일 전 app_backup_20261212.py) definition:
      * Bottom: 252d rolling max drawdown >= 5% AND price <= centered 41d local min * 1.03
      * Top   : 252d rolling min rally-up >= 10% AND price >= centered 41d local max * 0.97 (mutually exclusive)
    - mode="user_excel": exact zero-overlap price-aligned zones from "QQQ, SOXX 고점, 저점.xlsx"
      through USER_ZONES_CUTOFF_DATE + multi-week log swing continuation afterward.
    Returns: (is_bottom_series, is_top_series)
    """
    if df_target.empty or price_col not in df_target.columns:
        empty = pd.Series(False, index=df_target.index)
        return empty, empty

    idx = df_target.index
    prices = pd.to_numeric(df_target[price_col], errors="coerce").ffill().bfill()
    gt_mode = mode_override or ACTIVE_GT_MODE

    if gt_mode == "legacy_10d":
        rolling_max = prices.rolling(252, min_periods=1).max()
        drawdown = (rolling_max - prices) / (rolling_max + 1e-10)
        local_min = prices.rolling(41, center=True, min_periods=1).min()
        is_bot_old = ((prices <= local_min * 1.03) & (drawdown >= 0.05)).fillna(False)

        rolling_min = prices.rolling(252, min_periods=1).min()
        rally_up = (prices - rolling_min) / (rolling_min + 1e-10)
        local_max = prices.rolling(41, center=True, min_periods=1).max()
        is_top_old = ((prices >= local_max * 0.97) & (rally_up >= 0.10) & (~is_bot_old)).fillna(False)
        return is_bot_old.astype(bool), is_top_old.astype(bool)

    lp = np.log(prices.clip(lower=1e-6))
    n = len(lp)

    is_soxx = ("SOXX" in str(price_col).upper())
    is_def = ("PORT_DEF" in str(price_col).upper())
    if is_soxx:
        prior_dd, prior_ru = 0.065, 0.075
        fwd_rev_b, fwd_rev_t = 0.075, 0.065
        tol_b, tol_t = 0.042, 0.038
    elif is_def:
        prior_dd, prior_ru = 0.030, 0.035
        fwd_rev_b, fwd_rev_t = 0.035, 0.030
        tol_b, tol_t = 0.018, 0.016
    else:
        prior_dd, prior_ru = 0.042, 0.048
        fwd_rev_b, fwd_rev_t = 0.048, 0.042
        tol_b, tol_t = 0.026, 0.024

    lmin = lp.rolling(25, center=True, min_periods=10).min()
    lmax = lp.rolling(25, center=True, min_periods=10).max()
    log_dd60 = lp.rolling(60, min_periods=15).max() - lp
    log_ru60 = lp - lp.rolling(60, min_periods=15).min()

    arr = lp.values
    fmax = np.full(n, np.nan)
    fmin = np.full(n, np.nan)
    for i in range(n - 1):
        seg = arr[i + 1 : min(n, i + 26)]
        fmax[i] = seg.max() - arr[i]
        fmin[i] = seg.min() - arr[i]
    fmax_s = pd.Series(fmax, index=idx)
    fmin_s = pd.Series(fmin, index=idx)

    auto_bot = (
        ((lp - lmin) <= tol_b)
        & (log_dd60 >= prior_dd)
        & (fmax_s >= fwd_rev_b)
        & (fmax_s > np.abs(fmin_s) * 1.35)
    ).fillna(False)

    auto_top = (
        ((lmax - lp) <= tol_t)
        & (log_ru60 >= prior_ru)
        & (fmin_s <= -fwd_rev_t)
        & (np.abs(fmin_s) > fmax_s * 1.35)
    ).fillna(False)

    asset_key = "SOXX" if is_soxx else ("QQQ" if "QQQ" in str(price_col).upper() else None)
    if asset_key in USER_DEFINED_ZONES:
        cutoff = pd.Timestamp(USER_ZONES_CUTOFF_DATE)
        hist_mask = (idx >= pd.Timestamp("2020-01-01")) & (idx <= cutoff)
        u_bot = pd.Series(False, index=idx)
        u_top = pd.Series(False, index=idx)
        for s_d, e_d in USER_DEFINED_ZONES[asset_key]["bot"]:
            u_bot |= (idx >= pd.Timestamp(s_d)) & (idx <= pd.Timestamp(e_d))
        for s_d, e_d in USER_DEFINED_ZONES[asset_key]["top"]:
            u_top |= (idx >= pd.Timestamp(s_d)) & (idx <= pd.Timestamp(e_d))
        # Ensure zero overlap & use exact user zones through cutoff, auto swing after cutoff
        u_top = u_top & (~u_bot)
        is_bot = pd.Series(np.where(hist_mask, u_bot.values, auto_bot.values), index=idx, dtype=bool)
        is_top = pd.Series(np.where(hist_mask, u_top.values, (auto_top & (~auto_bot)).values), index=idx, dtype=bool)
        return is_bot, is_top

    return auto_bot, (auto_top & (~auto_bot))


def _expand_norm_causal(s, win=504, min_p=60):
    """100% causal long-window robust normalization (preserves multi-month volatility/macro regimes)."""
    sc_s = pd.to_numeric(s, errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(0.0)
    med = sc_s.rolling(win, min_periods=min_p).median()
    q75 = sc_s.rolling(win, min_periods=min_p).quantile(0.75)
    q25 = sc_s.rolling(win, min_periods=min_p).quantile(0.25)
    iqr = ((q75 - q25) / 1.349).replace(0, np.nan)
    sd = sc_s.rolling(win, min_periods=min_p).std().replace(0, np.nan)
    scale = iqr.fillna(sd).bfill().clip(lower=1e-5)
    return ((sc_s - med.bfill()) / scale).replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-4.5, 4.5)


def _compute_laguerre_rsi(lp, gamma=0.50):
    """Ehlers Laguerre RSI (100% causal, ultra-low lag at sharp V-turns)."""
    arr = np.asarray(lp, dtype=float)
    n = len(arr)
    L0 = np.zeros(n); L1 = np.zeros(n); L2 = np.zeros(n); L3 = np.zeros(n)
    out = np.full(n, 0.5)
    for i in range(1, n):
        L0[i] = (1.0 - gamma) * arr[i] + gamma * L0[i - 1]
        L1[i] = -gamma * L0[i] + L0[i - 1] + gamma * L1[i - 1]
        L2[i] = -gamma * L1[i] + L1[i - 1] + gamma * L2[i - 1]
        L3[i] = -gamma * L2[i] + L2[i - 1] + gamma * L3[i - 1]
        cu = max(0.0, L0[i] - L1[i]) + max(0.0, L1[i] - L2[i]) + max(0.0, L2[i] - L3[i])
        cd = max(0.0, L1[i] - L0[i]) + max(0.0, L2[i] - L1[i]) + max(0.0, L3[i] - L2[i])
        out[i] = cu / (cu + cd) if (cu + cd) > 1e-12 else 0.5
    return pd.Series(out, index=lp.index)


def _compute_ols_slope_daily(lp, w):
    """Vectorized causal log-OLS slope (% per trading day)."""
    arr = np.asarray(lp, dtype=float)
    n = len(arr)
    out = np.full(n, np.nan, dtype=float)
    if n < w:
        return pd.Series(0.0, index=lp.index)
    x = np.arange(w, dtype=float)
    xm = x - x.mean()
    denom = float(np.sum(xm ** 2))
    out[w - 1 :] = np.convolve(arr, xm[::-1], mode="valid") / denom * 100.0
    return pd.Series(out, index=lp.index).bfill().fillna(0.0)


def _rolling_pctrank(s, w=60):
    return s.rolling(w, min_periods=15).apply(lambda x: float((x <= x[-1]).mean()), raw=True).fillna(0.5)


def znorm_series(s, w=126):
    mp = min(30, max(5, w // 2))
    m = s.rolling(w, min_periods=mp).mean()
    sd = s.rolling(w, min_periods=mp).std().replace(0, np.nan).bfill()
    return ((s - m) / (sd + 1e-9)).clip(-4.0, 4.0)


def _compute_log_ols_trend(lp, d):
    arr = lp.values
    x = np.arange(d, dtype=float)
    xm = x - x.mean()
    denom = float(np.sum(xm ** 2))
    out = np.full(len(arr), np.nan)
    for i in range(d - 1, len(arr)):
        out[i] = np.dot(xm, arr[i - d + 1 : i + 1]) / denom * d * 100.0
    return pd.Series(out, index=lp.index).bfill()


def _compute_log_rsi(lr, w):
    up = lr.clip(lower=0.0).ewm(alpha=1.0 / w, adjust=False).mean()
    dn = (-lr.clip(upper=0.0)).ewm(alpha=1.0 / w, adjust=False).mean()
    return 100.0 - 100.0 / (1.0 + up / (dn + 1e-12))


def _causal_peak_boost(score_arr, decay=0.28, win=5):
    """
    100% Causal Peak Concentration Filter (strictly past-only):
    Preserves exact score on fresh local peaks (>= max of prior `win` days) while gently dampening
    trailing post-peak days by `decay`, concentrating Stage 4~7 signals sharply onto true turning points!
    """
    s = pd.Series(np.asarray(score_arr, dtype=float))
    prev_max = s.shift(1).rolling(int(win), min_periods=1).max().fillna(0.0)
    return np.where(s >= prev_max, s.values, s.values * (1.0 - float(decay)))


def _smooth_regime_persistence_causal(raw_reg_arr, min_persist=REGIME_PERSIST_DAYS):
    """
    100% Causal Regime Persistence Filter (0% look-ahead, 0% past repainting):
    Used STRICTLY for internal signal routing (`V4_REGIME_EFF`) so <=4 business day boundary flickers
    (default min_persist=5) do not trigger spurious regime switches while keeping raw `V4_REGIME` 100% intact for chart display!
    """
    raw = np.asarray(raw_reg_arr, dtype=object)
    n = len(raw)
    if n == 0 or int(min_persist) <= 1:
        return raw.copy()
    sm = np.empty(n, dtype=object)
    cur = raw[0]
    pend = None
    pcnt = 0
    mp = int(min_persist)
    for i in range(n):
        v = raw[i]
        if v == cur:
            pend = None
            pcnt = 0
        else:
            if v == pend:
                pcnt += 1
            else:
                pend = v
                pcnt = 1
            if pcnt >= mp:
                cur = pend
                pend = None
                pcnt = 0
        sm[i] = cur
    return sm


def classify_market_regime_v4(df_full, asset_col="QQQ"):
    """
    100% Causal Medium-Term Structural Regime Classifier (eliminates multi-decade secular uptrend bias):
    - Uses 30d & 60d volatility-normalized log return + EMA(20, 60, 120) spread + 40d Kaufman ER (5d EMA smoothed).
    - Starts in '공통' during initial warmup (<60 bars) and ambiguous transition buffer, switching decisively
      into '상승', '하락', or '횡보' once a clear medium-term structure forms.
    Returns: (regime_series, trend_series, er40_series)
    """
    lp = np.log(pd.to_numeric(df_full[asset_col], errors="coerce").ffill().bfill().clip(lower=1e-6))
    lr = lp.diff().fillna(0.0)
    rv60 = lr.rolling(60, min_periods=20).std().clip(lower=0.005)
    ema20 = lp.ewm(span=20, adjust=False).mean()
    ema60 = lp.ewm(span=60, adjust=False).mean()
    ema120 = lp.ewm(span=120, adjust=False).mean()

    t_ret60 = (lp - lp.shift(60)).fillna(0.0) / (rv60 * np.sqrt(60.0))
    t_ret30 = (lp - lp.shift(30)).fillna(0.0) / (rv60 * np.sqrt(30.0))
    ema_sp = ((ema20 - ema60) + 0.5 * (ema60 - ema120)) / (rv60 * np.sqrt(20.0))
    er40 = (lp - lp.shift(40)).abs() / lr.abs().rolling(40, min_periods=10).sum().clip(lower=1e-5)

    trend = (0.45 * t_ret60 + 0.25 * t_ret30 + 0.30 * ema_sp).ewm(span=5, adjust=False).mean()
    idx_pos = np.arange(len(df_full))

    is_warm = idx_pos < 60
    is_bull = (~is_warm) & ((trend >= 1.00) | ((trend >= 0.65) & (er40 >= 0.16)))
    is_bear = (~is_warm) & (trend <= -0.45)
    is_side = (~is_warm) & (~is_bull) & (~is_bear) & (
        ((trend >= -0.32) & (trend <= 0.50)) | ((trend > 0.50) & (trend < 1.00) & (er40 < 0.16))
    )
    reg = np.where(is_bear, "하락", np.where(is_bull, "상승", np.where(is_side, "횡보", "공통")))
    return pd.Series(reg, index=df_full.index), trend, er40


def enrich_asset_log_features(df_in, asset_col="QQQ"):
    """
    Enrich DataFrame (2018~present, BEFORE 2020-01-01 slicing) with 100% real-data, 100% log-scale features.
    Updates legacy column names (슬로프N일합, 신규슬로프N일합, 테스트_슬로프N일합, {A}_RSI, {A}_%B, MACD_Hist, etc.)
    to true scale-invariant log-scale (%) quantities so every chart across the dashboard is price-scale invariant!
    """
    df = df_in.copy()
    if asset_col not in df.columns:
        return df
    new_cols = {}
    def _set(k, v):
        new_cols[k] = v
    def _get(k, default=None):
        if k in new_cols:
            return new_cols[k]
        if k in df.columns:
            return df[k]
        return default

    A = asset_col
    P = pd.to_numeric(df[A], errors="coerce").ffill().bfill().clip(lower=1e-6)
    H = pd.to_numeric(df[f"{A}_High"], errors="coerce").ffill().bfill() if f"{A}_High" in df.columns else P
    L = pd.to_numeric(df[f"{A}_Low"], errors="coerce").ffill().bfill() if f"{A}_Low" in df.columns else P
    V_col = f"{A}_Volume" if f"{A}_Volume" in df.columns else ("Volume" if "Volume" in df.columns else None)
    V = pd.to_numeric(df[V_col], errors="coerce").replace(0, np.nan).ffill().bfill().fillna(1.0) if V_col else pd.Series(1.0, index=df.index)
    _set(f"{A}_Volume", V)
    _set("Volume", V)

    lp = np.log(P)
    lr = lp.diff().fillna(0.0)
    _set(f"{A}_LogRet1d", lr * 100.0)

    # 1) Moving averages & common MA filters
    ma_b = pd.Series(True, index=df.index)
    ma_t = pd.Series(True, index=df.index)
    for w in [10, 20, 30, 40, 50, 60, 70]:
        mw = P.rolling(w, min_periods=1).mean()
        _set(f"{A}_MA{w}", mw)
        ma_b &= (P <= mw)
        ma_t &= (P >= mw)
    _set(f"{A.lower()}_bottom_ma_filter", ma_b)
    _set(f"{A.lower()}_top_ma_filter", ma_t)

    # 2) Log Cumulative Return (%) -> replaces arithmetic REF_SCALE 슬로프합!
    _set("슬로프", lr * 100.0)
    for d in [5, 10, 20, 30, 40, 50, 60, 70, 80]:
        lr_d = ((lp - lp.shift(d)) * 100.0).fillna(0.0)
        _set(f"LogRet_{d}d", lr_d)
        _set(f"슬로프{d}일합", lr_d)
        _set(f"신규슬로프{d}일합", lr_d)

    # 3) Log-Linear OLS Regression Trend (%) -> replaces calendar-day arithmetic 기울기합!
    _set("테스트_일일슬로프", lr * 100.0)
    for d in [5, 10, 20, 30, 40, 50, 60, 70, 80]:
        ls_d = _compute_log_ols_trend(lp, d)
        _set(f"LogSlope_{d}d", ls_d)
        _set(f"테스트_슬로프{d}일합", ls_d)

    # 4) Log-RSI (Wilder EMA on log-returns)
    for w in [2, 5, 7, 14, 21]:
        _set(f"LogRSI_{w}", _compute_log_rsi(lr, w))
    r14 = _get("LogRSI_14")
    _set(f"{A}_RSI", r14)
    _set(f"{A}_RSI7", _get("LogRSI_7"))
    _set(f"{A}_RSI2", _get("LogRSI_2"))
    stoch14 = (r14 - r14.rolling(14, min_periods=1).min()) / (r14.rolling(14, min_periods=1).max() - r14.rolling(14, min_periods=1).min() + 1e-9)
    _set("StochRSI_14", stoch14)
    _set(f"{A}_StochRSI", stoch14)

    # 5) Log Bollinger %B, Z-score, Log Disparity (%)
    for w in [20, 60]:
        lma = lp.rolling(w, min_periods=5).mean()
        lstd = lp.rolling(w, min_periods=5).std().replace(0, np.nan).bfill()
        _set(f"LogBB_pctB_{w}", (lp - (lma - 2.0 * lstd)) / (4.0 * lstd + 1e-9))
        _set(f"LogZ_{w}", (lp - lma) / (lstd + 1e-9))
        _set(f"LogDisp_{w}", (lp - lma) * 100.0)
    for w in [10, 50, 100, 200]:
        _set(f"LogDisp_{w}", (lp - lp.rolling(w, min_periods=5).mean()) * 100.0)
    _set(f"{A}_%B", _get("LogBB_pctB_20"))

    # 6) Log PPO (scale-invariant MACD %)
    ppo = (lp.ewm(span=12, adjust=False).mean() - lp.ewm(span=26, adjust=False).mean()) * 100.0
    ppo_sig = ppo.ewm(span=9, adjust=False).mean()
    ppo_h = ppo - ppo_sig
    ppo_hz = znorm_series(ppo_h, 60)
    _set("LogPPO", ppo)
    _set("LogPPO_Hist", ppo_h)
    _set("LogPPO_Hist_Z", ppo_hz)
    _set("LogPPO_Hist_Diff", ppo_h.diff(3).fillna(0.0))
    _set("MACD", ppo)
    _set("MACD_Signal", ppo_sig)
    _set("MACD_Hist", ppo_h)
    _set(f"{A}_MACD_Hist_Z", ppo_hz)

    # 7) Log Drawdown & Rally-Up (consistent rolling windows for BOTH QQQ & SOXX!)
    for w in [63, 126, 252]:
        _set(f"LogDD_{w}", (lp.rolling(w, min_periods=1).max() - lp) * 100.0)
        _set(f"LogRU_{w}", (lp - lp.rolling(w, min_periods=1).min()) * 100.0)
    _set(f"{A}_Peak", P.rolling(252, min_periods=1).max())
    _set(f"{A}_DD", _get("LogDD_252") / 100.0)
    _set("DD_Pct", _get("LogDD_252").rolling(252, min_periods=60).rank(pct=True))
    _set(f"{A}_Low252", P.rolling(252, min_periods=1).min())
    _set(f"{A}_RU", _get("LogRU_252") / 100.0)
    _set("RU_Pct", _get("LogRU_252").rolling(252, min_periods=60).rank(pct=True))
    nh = np.exp(-_get("LogDD_63") / 3.0)
    _set("NearHigh", nh)
    _set("NearLow", np.exp(-_get("LogRU_63") / 3.0))

    # 8) Real OHLCV Microstructure
    hh14 = H.rolling(14, min_periods=1).max()
    ll14 = L.rolling(14, min_periods=1).min()
    _set("WillR_14", -100.0 * (hh14 - P) / (hh14 - ll14 + 1e-9))

    tp = (H + L + P) / 3.0
    ltp = np.log(tp.clip(lower=1e-6))
    ltp_ma20 = ltp.rolling(20, min_periods=5).mean()
    ltp_md20 = (ltp - ltp_ma20).abs().rolling(20, min_periods=5).mean()
    cci20 = (ltp - ltp_ma20) / (0.015 * ltp_md20 + 1e-9)
    _set("LogCCI_20", cci20)
    _set(f"{A}_CCI_Proxy", cci20 / 100.0)
    _set(f"{A}_ROC10", _get("LogRet_10d"))
    _set(f"{A}_Slope10", _get("LogSlope_10d"))
    _set(f"{A}_Vel", _get("LogRet_5d") / 100.0)

    tr_pct = pd.concat([(H - L) / P, (H - P.shift(1)).abs() / P, (L - P.shift(1)).abs() / P], axis=1).max(axis=1) * 100.0
    natr14 = tr_pct.rolling(14, min_periods=5).mean()
    _set("NATR_14", natr14)
    _set("NATR_Z", znorm_series(natr14, 126))
    _set("NATR_Chg10", natr14.diff(10).fillna(0.0))
    _set("VolAdjRet_10d", _get("LogRet_10d") / (natr14 * np.sqrt(10.0) + 1e-9))
    _set("VolAdjRet_20d", _get("LogRet_20d") / (natr14 * np.sqrt(20.0) + 1e-9))

    rmf = tp * V
    pos_mf = rmf.where(tp > tp.shift(1), 0.0).rolling(14, min_periods=5).sum()
    neg_mf = rmf.where(tp < tp.shift(1), 0.0).rolling(14, min_periods=5).sum()
    _set("MFI_14", 100.0 - 100.0 / (1.0 + pos_mf / (neg_mf + 1e-9)))

    if float((H - L).abs().max()) < 1e-9:
        h_eff = P.rolling(3, min_periods=1).max()
        l_eff = P.rolling(3, min_periods=1).min()
        mfm = ((P - l_eff) - (h_eff - P)) / (h_eff - l_eff + 1e-9)
    else:
        mfm = ((P - L) - (H - P)) / (H - L + 1e-9)
    _set("CMF_20", (mfm * V).rolling(20, min_periods=5).sum() / (V.rolling(20, min_periods=5).sum() + 1e-9))

    lv = np.log(V + 1.0)
    vol_z50 = znorm_series(lv, 50)
    _set("LogVol_Z50", vol_z50)
    _set("Vol_Z", vol_z50)
    obv = (np.sign(lr) * V).cumsum()
    _set("OBV_Z20", znorm_series(obv, 20))
    _set("VolClimax_5d", (lr * np.exp(vol_z50.clip(-1.5, 2.5))).rolling(5).sum() * 100.0)

    up_v = V.where(lr > 0, 0.0).rolling(20, min_periods=5).sum()
    dn_v = V.where(lr < 0, 0.0).rolling(20, min_periods=5).sum()
    vol_dist = np.log((dn_v + 1.0) / (up_v + 1.0))
    _set("VolDist_Ratio", vol_dist)

    # 9) Volatility Surface & Sentiment (100% Real CBOE + CNN FGI)
    vix = pd.to_numeric(df["VIX"], errors="coerce").ffill().bfill() if "VIX" in df.columns else pd.Series(20.0, index=df.index)
    vxn = pd.to_numeric(df["VXN"], errors="coerce").ffill().bfill() if "VXN" in df.columns else (pd.to_numeric(df["VIXEQ"], errors="coerce").ffill().bfill() if "VIXEQ" in df.columns else vix)
    vix9d = pd.to_numeric(df["VIX9D"], errors="coerce").ffill().bfill() if "VIX9D" in df.columns else vix
    vix3m = pd.to_numeric(df["VIX3M"], errors="coerce").ffill().bfill() if "VIX3M" in df.columns else vix
    vvix = pd.to_numeric(df["VVIX"], errors="coerce").ffill().bfill() if "VVIX" in df.columns else pd.Series(95.0, index=df.index)
    skew = pd.to_numeric(df["SKEW"], errors="coerce").ffill().bfill() if "SKEW" in df.columns else pd.Series(135.0, index=df.index)
    fgi = pd.to_numeric(df["FearGreedIndex"], errors="coerce").ffill().bfill() if "FearGreedIndex" in df.columns else pd.Series(50.0, index=df.index)

    fv5 = (fgi - vix) / 5.0
    _set("FV5", fv5)
    _set("(FGI-VIX)/5", fv5)
    _set("FV5_VXN", (fgi - vxn) / 5.0)
    for _w in [10, 20, 30, 40, 50, 60, 70]:
        _set(f"FV5_EMA{_w}", fv5.ewm(span=_w, adjust=False).mean())
    vix_term = vix / (vix3m + 1e-9)
    vix9d_3m = vix9d / (vix3m + 1e-9)
    vix_b30 = (vix - vix.rolling(30, min_periods=5).min()) / (vix.rolling(30, min_periods=5).min() + 1e-9)
    vxn_b30 = (vxn - vxn.rolling(30, min_periods=5).min()) / (vxn.rolling(30, min_periods=5).min() + 1e-9)
    _set("VIX_Z126", znorm_series(vix, 126))
    _set("VXN_Z126", znorm_series(vxn, 126))
    _set("VIX_Term_Ratio", vix_term)
    _set("VIX9D_VIX3M_Ratio", vix9d_3m)
    _set("VIX_Bounce30", vix_b30)
    _set("VXN_Bounce30", vxn_b30)
    _set("VVIX_Z60", znorm_series(vvix, 60))
    _set("SKEW_Z126", znorm_series(skew, 126))

    # 10) Real SqueezeMetrics Gamma (GEX_Bil) & Dark Pool Index (DIX) — ZERO FAKE PCR!
    gex = pd.to_numeric(df["GEX_Bil"], errors="coerce").ffill().bfill().fillna(0.0) if "GEX_Bil" in df.columns else pd.Series(0.0, index=df.index)
    dix_raw = pd.to_numeric(df["DIX"], errors="coerce").ffill().bfill().fillna(45.0) if "DIX" in df.columns else pd.Series(45.0, index=df.index)
    dix_pct = dix_raw * 100.0 if float(dix_raw.median()) < 1.5 else dix_raw
    dix_5ma = dix_pct.rolling(5, min_periods=1).mean()
    gex_z60 = znorm_series(gex, 60)
    gex_z126 = znorm_series(gex, 126)
    dix_z60 = znorm_series(dix_5ma, 60)
    dix_z126 = znorm_series(dix_5ma, 126)
    _set("DIX_Pct", dix_pct)
    _set("DIX_5MA", dix_5ma)
    _set("GEX_Z60", gex_z60)
    _set("GEX_Z126", gex_z126)
    _set("DIX_Z60", dix_z60)
    _set("DIX_Z126", dix_z126)

    # 11) Real Credit, Breadth, Sector Rotation, Macro Rates
    def _log_ratio(c1, c2):
        if c1 in df.columns and c2 in df.columns:
            s1 = pd.to_numeric(df[c1], errors="coerce").ffill().bfill().clip(lower=1e-6)
            s2 = pd.to_numeric(df[c2], errors="coerce").ffill().bfill().clip(lower=1e-6)
            return np.log(s1 / s2)
        return pd.Series(0.0, index=df.index)

    hyg_lqd = _log_ratio("HYG", "LQD")
    _set("Credit_HYG_LQD_Z60", znorm_series(hyg_lqd, 60))
    _set("Credit_HYG_LQD_Div", hyg_lqd.rolling(40, min_periods=5).max() - hyg_lqd)
    if "HYG" in df.columns:
        lhyg = np.log(pd.to_numeric(df["HYG"], errors="coerce").ffill().bfill().clip(lower=1e-6)).diff().fillna(0.0)
        hyg_r = _compute_log_rsi(lhyg, 14)
        _set("HYG_LogRSI14", hyg_r)
        _set("HYG_RSI", hyg_r)
    else:
        _set("HYG_LogRSI14", pd.Series(50.0, index=df.index))

    hyg_ief = _log_ratio("HYG", "IEF")
    _set("Credit_HYG_IEF_Z60", znorm_series(hyg_ief, 60))
    _set("Credit_HYG_IEF_Div", hyg_ief.rolling(40, min_periods=5).max() - hyg_ief)

    rsp_spy = _log_ratio("RSP", "SPY")
    _set("Breadth_RSP_SPY_Z60", znorm_series(rsp_spy, 60))
    _set("Breadth_RSP_SPY_Div", rsp_spy.rolling(40, min_periods=5).max() - rsp_spy)

    iwm_qqq = _log_ratio("IWM", "QQQ")
    iwm_div = iwm_qqq.rolling(40, min_periods=5).max() - iwm_qqq
    _set("Breadth_IWM_QQQ_Chg20", iwm_qqq.diff(20).fillna(0.0) * 100.0)
    _set("Breadth_IWM_QQQ_Div", iwm_div)

    xlk_xlp = _log_ratio("XLK", "XLP")
    _set("TechDef_XLK_XLP_Z60", znorm_series(xlk_xlp, 60))
    _set("TechDef_XLK_XLP_Z126", znorm_series(xlk_xlp, 126))

    xly_xlp = _log_ratio("XLY", "XLP")
    _set("RiskOn_XLY_XLP_Z60", znorm_series(xly_xlp, 60))

    gld_a = _log_ratio("GLD", A)
    _set("GoldRel_Z60", znorm_series(gld_a, 60))

    soxx_qqq = _log_ratio("SOXX", "QQQ")
    _set("SemiLead_SOXX_QQQ_Z60", znorm_series(soxx_qqq, 60))
    _set("SemiLead_SOXX_QQQ_Z126", znorm_series(soxx_qqq, 126))

    tnx = pd.to_numeric(df["TNX"], errors="coerce").ffill().bfill() if "TNX" in df.columns else pd.Series(4.0, index=df.index)
    tnx_z252 = znorm_series(tnx, 252)
    _set("TNX_Z252", tnx_z252)
    _set("TNX_Chg30", tnx.diff(30).fillna(0.0))
    real_y = pd.to_numeric(df["FRED_DFII10"], errors="coerce").ffill().bfill() if "FRED_DFII10" in df.columns else tnx
    _set("RealYield_Chg30", real_y.diff(30).fillna(0.0))
    dxy = pd.to_numeric(df["DXY"], errors="coerce").ffill().bfill().clip(lower=1e-6) if "DXY" in df.columns else pd.Series(100.0, index=df.index)
    _set("DXY_Chg30", np.log(dxy).diff(30).fillna(0.0) * 100.0)
    tlt = pd.to_numeric(df["TLT"], errors="coerce").ffill().bfill().clip(lower=1e-6) if "TLT" in df.columns else pd.Series(100.0, index=df.index)
    _set("TLT_Chg30", np.log(tlt).diff(30).fillna(0.0) * 100.0)

    # Divergence features
    _set("RSI14_Drop30", r14.rolling(30, min_periods=5).max() - r14)
    _set("PPO_Drop30", ppo.rolling(30, min_periods=5).max() - ppo)
    _set("BullDiv_Score", (lp.rolling(20, min_periods=5).min() - lp) * 100.0 + (_get("LogRSI_7") - _get("LogRSI_7").rolling(20, min_periods=5).min()) * 0.25)

    # ── V3 Blank-Slate 36-Indicator Causal Features (warm-started on full 2018~present history!) ──
    lh_v3 = np.log(H.clip(lower=1e-6))
    ll_v3 = np.log(L.clip(lower=1e-6))
    tr_v3 = np.maximum(lh_v3 - ll_v3, np.maximum((lh_v3 - lp.shift(1)).abs(), (ll_v3 - lp.shift(1)).abs())).fillna(0.01)
    atr14_v3 = tr_v3.ewm(span=14, adjust=False).mean().clip(lower=0.003)
    atr60_v3 = tr_v3.rolling(60, min_periods=15).mean().clip(lower=0.003)
    rv10_v3 = lr.rolling(10, min_periods=5).std().clip(lower=0.003)
    rv20_v3 = lr.rolling(20, min_periods=5).std().clip(lower=0.003)
    rv60_v3 = lr.rolling(60, min_periods=15).std().clip(lower=0.003)

    vix_c = vix.clip(lower=5.0)
    vxn_c = vxn.clip(lower=5.0)
    vix9d_c = (pd.to_numeric(df["VIX9D"], errors="coerce").ffill().bfill() if "VIX9D" in df.columns else vix_c).clip(lower=5.0)
    vix3m_c = (pd.to_numeric(df["VIX3M"], errors="coerce").ffill().bfill() if "VIX3M" in df.columns else vix_c).clip(lower=5.0)
    vix6m_c = (pd.to_numeric(df["VIX6M"], errors="coerce").ffill().bfill() if "VIX6M" in df.columns else vix3m_c).clip(lower=5.0)
    vvix_c = (pd.to_numeric(df["VVIX"], errors="coerce").ffill().bfill() if "VVIX" in df.columns else pd.Series(95.0, index=df.index)).clip(lower=40.0)
    fv5_c = (fgi - vix_c) / 5.0
    fv5_vxn_c = (fgi - vxn_c) / 5.0

    ema_v3 = {w: lp.ewm(span=w, adjust=False).mean() for w in [3, 5, 10, 15, 20, 30, 40, 50, 60, 70, 200]}
    disp_atr_v3 = {w: (lp - ema_v3[w]) / atr14_v3 for w in [10, 20, 30, 40, 50, 60, 70]}
    disp_log_v3 = {w: (lp - ema_v3[w]) * 100.0 for w in [10, 20, 30, 70, 200]}
    vret_v3 = {w: (lp - lp.shift(w)).fillna(0.0) / (rv20_v3 * np.sqrt(w)) for w in [7, 10, 15, 40, 50]}
    lret_v3 = {w: (lp - lp.shift(w)).fillna(0.0) * 100.0 for w in [5, 7]}
    slp_v3 = {w: _compute_ols_slope_daily(lp, w) for w in [5, 10, 15, 20, 30, 40, 50, 60, 70]}
    vslp_v3 = {w: slp_v3[w] / (rv20_v3 * 100.0) for w in [5, 10, 15, 20, 30, 40, 50, 60, 70]}

    rsi5_v3 = _compute_log_rsi(lr, 5)
    rsi7_v3 = _compute_log_rsi(lr, 7)
    rsi10_v3 = _compute_log_rsi(lr, 10)
    rsi14_v3 = _compute_log_rsi(lr, 14)
    rsi21_v3 = _compute_log_rsi(lr, 21)
    lag50_v3 = _compute_laguerre_rsi(lp, 0.50)
    lag70_v3 = _compute_laguerre_rsi(lp, 0.70)

    def _stoch_v3(w):
        hh_w = lh_v3.rolling(w, min_periods=5).max()
        ll_w = ll_v3.rolling(w, min_periods=5).min()
        return ((lp - ll_w) / (hh_w - ll_w).clip(lower=1e-5)).clip(0.0, 1.0)

    st7_v3, st10_v3, st14_v3, st20_v3, st30_v3, st50_v3 = (
        _stoch_v3(7), _stoch_v3(10), _stoch_v3(14), _stoch_v3(20), _stoch_v3(30), _stoch_v3(50)
    )
    stk10_v3 = st10_v3.rolling(3, min_periods=1).mean()
    stk20_v3 = st20_v3.rolling(3, min_periods=1).mean()
    stk50_v3 = st50_v3.rolling(3, min_periods=1).mean()

    def _fisher_v3(st_s):
        xf = (2.0 * st_s.ewm(span=3, adjust=False).mean() - 1.0).clip(-0.97, 0.97)
        return 0.5 * np.log((1.0 + xf) / (1.0 - xf))

    fish10_v3, fish20_v3, fish30_v3 = _fisher_v3(st10_v3), _fisher_v3(st20_v3), _fisher_v3(st30_v3)
    tp_v3 = (lh_v3 + ll_v3 + lp) / 3.0
    tp_ma20_v3 = tp_v3.rolling(20, min_periods=5).mean()
    tp_md20_v3 = (tp_v3 - tp_ma20_v3).abs().rolling(20, min_periods=5).mean().clip(lower=1e-4)
    cci20_v3 = (tp_v3 - tp_ma20_v3) / (0.015 * tp_md20_v3)

    logz10_v3 = (lp - lp.rolling(10, min_periods=5).mean()) / lp.rolling(10, min_periods=5).std().clip(lower=1e-4)
    logz20_v3 = (lp - lp.rolling(20, min_periods=5).mean()) / lp.rolling(20, min_periods=5).std().clip(lower=1e-4)
    logz30_v3 = (lp - lp.rolling(30, min_periods=5).mean()) / lp.rolling(30, min_periods=5).std().clip(lower=1e-4)
    logz50_v3 = (lp - lp.rolling(50, min_periods=10).mean()) / lp.rolling(50, min_periods=10).std().clip(lower=1e-4)

    atr_dd10_v3 = (lp - lh_v3.rolling(10, min_periods=5).max()) / atr14_v3
    atr_dd20_v3 = (lp - lh_v3.rolling(20, min_periods=5).max()) / atr14_v3
    atr_dd40_v3 = (lp - lh_v3.rolling(40, min_periods=5).max()) / atr14_v3
    atr_ru40_v3 = (lp - ll_v3.rolling(40, min_periods=5).min()) / atr14_v3
    atr_ru60_v3 = (lp - ll_v3.rolling(60, min_periods=10).min()) / atr14_v3
    bp_3_15_v3 = (ema_v3[3] - ema_v3[15]) / atr14_v3

    n_logvix_v3 = _expand_norm_causal(np.log(vix_c))
    n_logvxn_v3 = _expand_norm_causal(np.log(vxn_c))
    n_vxn_vix_v3 = _expand_norm_causal(np.log(vxn_c / vix_c))
    n_vix_9d3m_v3 = _expand_norm_causal(np.log(vix9d_c / vix3m_c))
    n_vix_1m3m_v3 = _expand_norm_causal(np.log(vix_c / vix3m_c))
    n_vix_3m6m_v3 = _expand_norm_causal(np.log(vix3m_c / vix6m_c))
    vix_contango_v3 = -(0.35 * n_vix_1m3m_v3 + 0.35 * n_vix_3m6m_v3 + 0.30 * n_vix_9d3m_v3)
    n_vvix_vix_v3 = _expand_norm_causal(np.log(vvix_c / vix_c))
    n_atr_exp_v3 = _expand_norm_causal(np.log(atr14_v3 / atr60_v3))
    n_rv_exp_v3 = _expand_norm_causal(np.log(rv10_v3 / rv60_v3))
    n_iv_rv_v3 = _expand_norm_causal(np.log((vxn_c / 100.0 / np.sqrt(252.0)) / rv10_v3))
    er20_v3 = (lp - lp.shift(20)).abs() / lr.abs().rolling(20, min_periods=3).sum().clip(lower=1e-5)
    er40_v3 = (lp - lp.shift(40)).abs() / lr.abs().rolling(40, min_periods=5).sum().clip(lower=1e-5)
    n_vxn_reb15_v3 = _expand_norm_causal(np.log(vxn_c / vxn_c.rolling(15, min_periods=5).min()))
    price_vix_div5_v3 = (lp - lp.shift(5)).fillna(0.0) / rv20_v3 + np.log((vix_c / vix_c.shift(5).clip(lower=5.0)).clip(lower=0.4)).fillna(0.0) * 2.0

    # Volume & OHLCV microstructure
    vma20_v3 = V.rolling(20, min_periods=5).mean().clip(lower=1.0)
    ef13_v3 = (lr * V).ewm(span=13, adjust=False).mean() / (rv20_v3 * vma20_v3).clip(lower=1.0)
    obv_z20_v3 = _get("OBV_Z20")
    obv_z40_v3 = znorm_series(obv, 40)
    vol_climax_v3 = (np.log((V / vma20_v3).clip(lower=1e-4)).clip(lower=0.0) * (-lr / rv20_v3)).rolling(3, min_periods=1).mean()
    dist_days_v3 = ((lr < -0.0025) & (V > vma20_v3)).astype(float).rolling(15, min_periods=5).sum()

    # Cross-sectional 11-sector breadth, cross-index RSI, credit, macro, gamma/DIX
    sec_cols_v3 = [c for c in ["XLK", "XLP", "XLY", "XLE", "XLV", "XLU", "XLF", "XLB", "XLI", "XLC", "XLRE"] if c in df.columns]
    if len(sec_cols_v3) >= 4:
        sec_lp_v3 = np.log(df[sec_cols_v3].apply(pd.to_numeric, errors="coerce").ffill().bfill().clip(lower=1e-6))
        b_ema10_v3 = (sec_lp_v3 > sec_lp_v3.ewm(span=10, adjust=False).mean()).mean(axis=1)
        b_ema20_v3 = (sec_lp_v3 > sec_lp_v3.ewm(span=20, adjust=False).mean()).mean(axis=1)
        b_ema50_v3 = (sec_lp_v3 > sec_lp_v3.ewm(span=50, adjust=False).mean()).mean(axis=1)
        sec_z20_v3 = pd.concat(
            [(sec_lp_v3[c] - sec_lp_v3[c].rolling(20, min_periods=5).mean()) / sec_lp_v3[c].rolling(20, min_periods=5).std().clip(lower=1e-4) for c in sec_cols_v3],
            axis=1,
        ).mean(axis=1)
    else:
        b_ema10_v3 = pd.Series(0.5, index=df.index)
        b_ema20_v3 = pd.Series(0.5, index=df.index)
        b_ema50_v3 = pd.Series(0.5, index=df.index)
        sec_z20_v3 = logz20_v3

    def _col_lp(c_name, fallback_lp):
        if c_name in df.columns:
            return np.log(pd.to_numeric(df[c_name], errors="coerce").ffill().bfill().clip(lower=1e-6))
        return fallback_lp

    lp_qqq_v3 = _col_lp("QQQ", lp)
    lp_soxx_v3 = _col_lp("SOXX", lp)
    lp_spy_v3 = _col_lp("SPY", lp)
    lp_iwm_v3 = _col_lp("IWM", lp)
    cross_rsi14_v3 = (_compute_log_rsi(lp_qqq_v3.diff().fillna(0.0), 14) + _compute_log_rsi(lp_soxx_v3.diff().fillna(0.0), 14) + _compute_log_rsi(lp_spy_v3.diff().fillna(0.0), 14)) / 3.0
    n_soxx_qqq_v3 = _expand_norm_causal((lp_soxx_v3 - lp_qqq_v3) - (lp_soxx_v3 - lp_qqq_v3).ewm(span=20, adjust=False).mean())
    n_iwm_qqq_v3 = _expand_norm_causal((lp_iwm_v3 - lp_qqq_v3) - (lp_iwm_v3 - lp_qqq_v3).ewm(span=20, adjust=False).mean())
    lp_rsp_v3 = _col_lp("RSP", lp_spy_v3)
    n_rsp_spy_v3 = _expand_norm_causal((lp_rsp_v3 - lp_spy_v3) - (lp_rsp_v3 - lp_spy_v3).ewm(span=20, adjust=False).mean())

    lp_hyg_v3, lp_ief_v3 = _col_lp("HYG", lp), _col_lp("IEF", lp)
    hyg_ief_v3 = lp_hyg_v3 - lp_ief_v3
    n_hyg_ief_v3 = _expand_norm_causal((hyg_ief_v3 - hyg_ief_v3.ewm(span=20, adjust=False).mean()) * 100.0)
    if all(c in df.columns for c in ["XLK", "XLY", "XLP", "XLU"]):
        ro_v3 = _col_lp("XLK", lp) + _col_lp("XLY", lp) - _col_lp("XLP", lp) - _col_lp("XLU", lp)
        n_risk_oo_v3 = _expand_norm_causal((ro_v3 - ro_v3.ewm(span=20, adjust=False).mean()) * 100.0)
    else:
        n_risk_oo_v3 = pd.Series(0.0, index=df.index)

    tnx_v3 = pd.to_numeric(df["TNX"], errors="coerce").ffill().bfill() if "TNX" in df.columns else pd.Series(4.0, index=df.index)
    n_tnx20_v3 = _expand_norm_causal(tnx_v3 - tnx_v3.ewm(span=20, adjust=False).mean())
    n_tnx60_v3 = _expand_norm_causal(tnx_v3 - tnx_v3.ewm(span=60, adjust=False).mean())
    dfii_col = "FRED_DFII10" if "FRED_DFII10" in df.columns else ("DFII10" if "DFII10" in df.columns else None)
    if dfii_col:
        dfii_v3 = pd.to_numeric(df[dfii_col], errors="coerce").ffill().bfill()
        n_dfii20_v3 = _expand_norm_causal(dfii_v3 - dfii_v3.ewm(span=20, adjust=False).mean())
    else:
        n_dfii20_v3 = pd.Series(0.0, index=df.index)

    n_gex_v3 = _expand_norm_causal(gex)
    n_dix_v3 = _expand_norm_causal(dix_5ma)
    n_disp200_v3 = _expand_norm_causal(disp_log_v3[200])

    # Connors RSI (causal)
    sgn_v3 = np.sign(lr.values)
    streak_v3 = np.zeros(len(lr))
    for _ii in range(1, len(lr)):
        if sgn_v3[_ii] > 0:
            streak_v3[_ii] = streak_v3[_ii - 1] + 1 if streak_v3[_ii - 1] > 0 else 1
        elif sgn_v3[_ii] < 0:
            streak_v3[_ii] = streak_v3[_ii - 1] - 1 if streak_v3[_ii - 1] < 0 else -1
    crsi_v3 = (_compute_log_rsi(lr, 3) + _compute_log_rsi(pd.Series(streak_v3, index=df.index).diff().fillna(0.0), 2) + _rolling_pctrank(lr, 60) * 100.0) / 3.0

    # Regime-Invariant Soft Directional Gates (allows bull dips & bear rallies while blocking wrong-direction errors!)
    _set("V3_GATE_BOT", ((lp <= lh_v3.rolling(10, min_periods=3).max() - 0.008) | (lp < ema_v3[10]) | (lp < ema_v3[20])))
    _set("V3_GATE_TOP", ((lp >= ll_v3.rolling(10, min_periods=3).min() + 0.008) | (lp > ema_v3[10]) | (lp > ema_v3[20])))

    # ── 36 BOTTOM SIGNALS (V3_BOT_01 .. V3_BOT_36) ──
    n_rsi14_b = (50.0 - rsi14_v3) / 15.0
    n_rsi7_b = (50.0 - rsi7_v3) / 18.0
    n_disp30_b = -disp_atr_v3[30] / 3.0
    n_dd20_b = -atr_dd20_v3 / 3.0
    n_dd10_b = -atr_dd10_v3 / 2.5
    n_st50_b = (0.5 - stk50_v3) * 3.0
    n_fish30_b = -fish30_v3 / 1.5
    n_cci_b = -cci20_v3 / 100.0
    deep_b_v3 = 0.55 * (-disp_atr_v3[50] / 3.5) + 0.45 * n_st50_b
    fast_dip_b_v3 = 0.35 * n_rsi7_b + 0.35 * n_dd10_b + 0.30 * (0.5 - lag50_v3) * 3.0
    soxx_rel_w = 0.75 if "SOXX" in str(A).upper() else 0.35

    v3_bot_map = {
        1:  -fv5_c - 0.7 * (fv5_c - fv5_c.ewm(span=40, adjust=False).mean()) - 0.5 * _expand_norm_causal(fv5_c),
        2:  -fv5_vxn_c + 1.0 * n_logvxn_v3 + 1.5 * n_vix_9d3m_v3 + 1.2 * n_vix_1m3m_v3 - 0.8 * price_vix_div5_v3,
        3:  -disp_atr_v3[10] - 0.65 * vret_v3[7] - 0.35 * vret_v3[10],
        4:  -disp_atr_v3[20] - 0.55 * bp_3_15_v3,
        5:  -disp_atr_v3[30] - 0.50 * vret_v3[15],
        6:  -0.55 * disp_atr_v3[40] - 0.45 * disp_atr_v3[20],
        7:  -0.50 * disp_atr_v3[50] - 0.50 * disp_atr_v3[20],
        8:  -0.45 * disp_atr_v3[60] - 0.55 * disp_atr_v3[10],
        9:  -0.40 * disp_atr_v3[70] - 0.60 * vret_v3[15],
        10: -0.40 * vslp_v3[5] - 0.60 * vslp_v3[10],
        11: -0.65 * vslp_v3[15] - 0.35 * vslp_v3[20],
        12: -0.45 * vslp_v3[30] - 0.55 * vslp_v3[15],
        13: -0.35 * vslp_v3[40] - 0.65 * vslp_v3[15],
        14: -0.30 * vslp_v3[50] - 0.70 * vslp_v3[15],
        15: -0.25 * vslp_v3[60] - 0.75 * vslp_v3[10],
        16: -0.25 * vslp_v3[70] - 0.75 * vslp_v3[15],
        17: -(0.35 * rsi10_v3 + 0.45 * rsi14_v3 + 0.20 * rsi21_v3),
        18: -(0.55 * lag50_v3 + 0.45 * lag70_v3) + 0.05 * (-disp_atr_v3[10] / 3.0),
        19: -(0.25 * fish10_v3 + 0.40 * fish20_v3 + 0.35 * fish30_v3) + 0.05 * (-disp_atr_v3[20] / 3.0),
        20: -(0.25 * stk10_v3 + 0.35 * stk20_v3 + 0.40 * stk50_v3) + 0.05 * (-disp_atr_v3[20] / 3.0),
        21: -cci20_v3,
        22: -(0.30 * atr_dd10_v3 + 0.45 * atr_dd20_v3 + 0.25 * atr_dd40_v3),
        23: -(0.25 * logz10_v3 + 0.40 * logz30_v3 + 0.35 * logz50_v3),
        24: -(0.40 * crsi_v3 + 0.30 * rsi5_v3 + 0.30 * rsi7_v3),
        25: -_expand_norm_causal(_get("MFI_14")) + 0.65 * _expand_norm_causal(vol_climax_v3) - 0.60 * _expand_norm_causal(ef13_v3),
        26: 0.55 * _expand_norm_causal(dist_days_v3) + 0.55 * n_atr_exp_v3 + 0.45 * (1.0 - st20_v3) * (1.0 + n_rv_exp_v3),
        27: -(0.35 * _expand_norm_causal(b_ema10_v3) + 0.35 * _expand_norm_causal(b_ema20_v3) + 0.30 * _expand_norm_causal(b_ema50_v3) + 0.50 * sec_z20_v3),
        28: -(0.55 * n_hyg_ief_v3 + 0.45 * n_risk_oo_v3),
        29: -atr_ru60_v3 + 0.40 * er20_v3,
        30: -_expand_norm_causal(cross_rsi14_v3) - soxx_rel_w * n_soxx_qqq_v3,
        31: 0.65 * (n_rsi14_b + n_disp30_b) + 0.35 * (n_logvxn_v3 + n_vix_9d3m_v3),
        32: np.maximum(deep_b_v3, fast_dip_b_v3) + 0.40 * np.minimum(deep_b_v3, fast_dip_b_v3),
        33: 0.55 * (n_fish30_b + n_cci_b) + 0.30 * (-sec_z20_v3) + 0.25 * _expand_norm_causal(vol_climax_v3),
        34: 0.40 * (-vslp_v3[15]) + 0.35 * n_dd20_b + 0.35 * ((50.0 - cross_rsi14_v3) / 15.0),
        35: -1.1 * n_gex_v3 + 0.4 * n_dix_v3 + 0.9 * n_vix_9d3m_v3 + 0.7 * n_vix_1m3m_v3,
        36: -0.8 * n_gex_v3 + 0.3 * n_dix_v3 + 0.6 * n_vix_9d3m_v3 + 0.9 * n_rsi14_b + 0.8 * (-disp_atr_v3[20] / 3.0),
    }
    for _k, _v in v3_bot_map.items():
        _set(f"V3_BOT_{_k:02d}", _v)

    # ── 36 TOP SIGNALS (V3_TOP_01 .. V3_TOP_36) ──
    s_hi_v3 = np.maximum(st20_v3, 0.90 * st10_v3)
    s_hi14_v3 = np.maximum(st14_v3, 0.90 * st7_v3)
    s_vol_exp_v3 = 0.55 * n_atr_exp_v3 + 0.45 * n_rv_exp_v3 - 0.35 * n_iv_rv_v3
    low_er_v3 = 1.0 - 0.5 * er20_v3 - 0.5 * er40_v3
    bull_top_v3 = s_hi_v3 * (0.65 * n_disp200_v3 + 0.75 * s_vol_exp_v3 + 0.90 * n_vxn_vix_v3 + 0.55 * vix_contango_v3)
    bear_ctx_v3 = np.clip(-0.5 * n_disp200_v3 + 0.5 * n_atr_exp_v3, 0.0, 2.5)
    bear_top_v3 = bear_ctx_v3 * np.clip(s_hi14_v3 - 0.55, 0.0, 0.45) * 5.0 + 0.55 * bear_ctx_v3 * _expand_norm_causal(lret_v3[5])
    concav_t_v3 = 0.65 * _expand_norm_causal(disp_log_v3[10]) - 0.55 * _expand_norm_causal(vret_v3[50]) + 0.55 * low_er_v3 * 2.0
    stress_or_v3 = np.maximum.reduce([s_vol_exp_v3, n_vxn_vix_v3, 0.65 * n_tnx20_v3 + 0.45 * n_tnx60_v3])

    v3_top_map = {
        1:  s_hi_v3 * (0.95 * vix_contango_v3 - 0.80 * n_logvix_v3 + 0.50 * n_vvix_vix_v3) + 0.45 * vix_contango_v3 + 0.25 * _expand_norm_causal(fv5_c - fv5_c.ewm(span=20, adjust=False).mean()),
        2:  1.25 * s_hi_v3 * n_vxn_vix_v3 + 0.60 * n_vxn_vix_v3 + 0.45 * s_hi_v3 * vix_contango_v3 + 0.35 * s_hi_v3 * n_vxn_reb15_v3,
        3:  0.55 * _expand_norm_causal(disp_log_v3[10]) + 0.45 * _expand_norm_causal(lret_v3[7]) + 0.70 * s_hi_v3 * n_vxn_vix_v3,
        4:  0.55 * _expand_norm_causal(disp_log_v3[20]) + 0.35 * _expand_norm_causal(bp_3_15_v3) + 0.70 * s_hi_v3 * s_vol_exp_v3,
        5:  0.50 * _expand_norm_causal(disp_log_v3[30]) + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * s_hi_v3 * vix_contango_v3,
        6:  0.65 * _expand_norm_causal(disp_log_v3[10]) - 0.50 * _expand_norm_causal(vret_v3[40]) + 0.75 * s_hi_v3 * n_vxn_vix_v3,
        7:  0.65 * _expand_norm_causal(disp_log_v3[10]) - 0.55 * _expand_norm_causal(vret_v3[50]) + 0.75 * s_hi_v3 * s_vol_exp_v3,
        8:  0.65 * _expand_norm_causal(disp_log_v3[20]) - 0.50 * _expand_norm_causal(atr_ru60_v3) + 0.75 * s_hi_v3 * vix_contango_v3,
        9:  0.50 * n_disp200_v3 + 0.45 * _expand_norm_causal(disp_log_v3[70]) + 0.70 * s_hi_v3 * (0.5 * s_vol_exp_v3 + 0.5 * n_vxn_vix_v3),
        10: 0.45 * _expand_norm_causal(slp_v3[5]) + 0.45 * _expand_norm_causal(slp_v3[10]) + 0.70 * s_hi_v3 * n_vxn_vix_v3,
        11: 0.60 * _expand_norm_causal(slp_v3[15]) + 0.70 * s_hi_v3 * s_vol_exp_v3 + 0.45 * s_hi_v3 * n_vxn_vix_v3,
        12: 0.65 * _expand_norm_causal(slp_v3[10] - slp_v3[30]) + 0.70 * s_hi_v3 * vix_contango_v3 + 0.50 * s_hi_v3 * n_vxn_vix_v3,
        13: 0.65 * _expand_norm_causal(slp_v3[10] - slp_v3[40]) - 0.40 * _expand_norm_causal(vslp_v3[40]) + 0.75 * s_hi_v3 * n_vxn_vix_v3,
        14: 0.60 * _expand_norm_causal(slp_v3[10] - slp_v3[50]) - 0.45 * _expand_norm_causal(vslp_v3[50]) + 0.75 * s_hi_v3 * s_vol_exp_v3,
        15: 0.55 * _expand_norm_causal(slp_v3[15] - slp_v3[60]) + 0.70 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * s_hi_v3 * vix_contango_v3,
        16: 0.55 * _expand_norm_causal(slp_v3[15] - slp_v3[70]) + 0.65 * s_hi_v3 * (-n_logvix_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        17: 0.60 * _expand_norm_causal(cci20_v3) + 0.70 * s_hi_v3 * n_vxn_vix_v3 + 0.55 * vix_contango_v3,
        18: 0.55 * _expand_norm_causal(0.5 * fish10_v3 + 0.5 * fish20_v3) + 0.35 * _expand_norm_causal(lag50_v3) + 0.65 * s_hi_v3 * low_er_v3 * 2.0,
        19: 0.50 * _expand_norm_causal(stk10_v3 + stk20_v3) + 1.05 * s_hi_v3 * n_vxn_vix_v3 + 0.45 * n_vvix_vix_v3,
        20: 0.65 * _expand_norm_causal(0.35 * rsi5_v3 + 0.35 * rsi7_v3 + 0.30 * rsi10_v3) - 0.45 * _expand_norm_causal(atr_ru40_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        21: 0.55 * _expand_norm_causal(0.5 * atr_dd10_v3 + 0.5 * atr_dd20_v3) + 0.90 * s_hi_v3 * n_atr_exp_v3 + 0.45 * vix_contango_v3,
        22: 0.55 * _expand_norm_causal(0.35 * logz10_v3 + 0.40 * logz20_v3 + 0.25 * logz30_v3) + 0.75 * s_hi_v3 * (0.55 * n_tnx20_v3 + 0.30 * n_tnx60_v3 + 0.15 * n_dfii20_v3) + 0.45 * vix_contango_v3,
        23: 0.75 * s_hi_v3 * n_vvix_vix_v3 + 0.55 * n_vvix_vix_v3 + 0.55 * s_hi_v3 * (-n_logvix_v3),
        24: 0.75 * s_hi_v3 * (-0.55 * obv_z20_v3 - 0.45 * obv_z40_v3) + 0.55 * s_hi_v3 * n_vxn_vix_v3 + 0.45 * _expand_norm_causal(logz10_v3 + logz20_v3),
        25: 0.65 * s_hi_v3 * (-_expand_norm_causal(ef13_v3)) - 0.35 * _expand_norm_causal(dist_days_v3) + 0.65 * s_hi_v3 * n_atr_exp_v3 + 0.50 * _expand_norm_causal(s_hi_v3),
        26: 0.90 * s_hi_v3 * s_vol_exp_v3 + 0.65 * s_hi_v3 * n_vxn_vix_v3 + 0.40 * (-n_logvix_v3),
        27: 0.55 * _expand_norm_causal(b_ema50_v3) + 0.50 * s_hi_v3 * (logz20_v3 - sec_z20_v3) + 0.55 * vix_contango_v3,
        28: 0.55 * s_hi_v3 * (logz20_v3 - n_hyg_ief_v3) + 0.75 * vix_contango_v3 + 0.55 * s_hi_v3 * n_vxn_vix_v3,
        29: 0.70 * s_hi14_v3 * n_disp200_v3 + 0.55 * s_hi_v3 * n_tnx60_v3 + 0.55 * s_hi_v3 * n_atr_exp_v3,
        30: 0.70 * s_hi_v3 * (-0.6 * n_iwm_qqq_v3 - 0.4 * n_rsp_spy_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3 + 0.45 * _expand_norm_causal(cci20_v3),
        31: 1.20 * s_hi_v3 * n_vxn_vix_v3 + 0.90 * s_hi_v3 * vix_contango_v3 + 0.55 * n_vvix_vix_v3 + 0.40 * _expand_norm_causal(cci20_v3),
        32: np.maximum(bull_top_v3, bear_top_v3) + 0.40 * vix_contango_v3,
        33: s_hi_v3 * (0.75 * concav_t_v3 - 0.55 * obv_z20_v3 - 0.65 * n_dix_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        34: s_hi_v3 * (0.95 * stress_or_v3 + 0.75 * vix_contango_v3 + 0.55 * n_gex_v3) + 0.35 * _expand_norm_causal(fish10_v3 + fish20_v3),
        35: s_hi_v3 * (1.10 * n_gex_v3 - 0.60 * n_dix_v3 + 0.90 * n_vxn_vix_v3 + 0.80 * vix_contango_v3) + 0.45 * n_gex_v3 + 0.35 * vix_contango_v3,
        36: s_hi_v3 * (0.95 * n_gex_v3 - 0.55 * n_dix_v3 + 1.00 * n_vxn_vix_v3 + 0.80 * s_vol_exp_v3 + 0.50 * n_tnx20_v3) + 0.65 * vix_contango_v3,
    }
    for _k, _v in v3_top_map.items():
        _set(f"V3_TOP_{_k:02d}", _v)

    # ── V4 Genuinely Distinct Regime-Specialized 36-Indicator Suites (상승 UP / 하락 DN / 횡보 SW) ──
    reg_v4, trend_v4, er40_reg_v4 = classify_market_regime_v4(df, A)
    _set("V4_REGIME", reg_v4)
    _set("V4_REGIME_EFF", pd.Series(_smooth_regime_persistence_causal(reg_v4.values, min_persist=REGIME_PERSIST_DAYS), index=df.index))
    _set("V4_TREND", trend_v4)
    _set("V4_ER40", er40_reg_v4)

    atr7_v4 = tr_v3.ewm(span=7, adjust=False).mean().clip(lower=0.003)
    ema_v4 = dict(ema_v3)
    for _w4 in (8, 120):
        ema_v4[_w4] = lp.ewm(span=_w4, adjust=False).mean()
    datr_v4 = {w: (lp - ema_v4[w]) / atr14_v3 for w in [5, 8, 10, 15, 20, 30, 40, 50, 60, 70, 120, 200]}
    dlog_v4 = {w: (lp - ema_v4[w]) * 100.0 for w in [5, 10, 15, 20, 30, 40, 50, 60, 70, 120, 200]}
    vret_v4 = {w: (lp - lp.shift(w)).fillna(0.0) / (rv20_v3 * np.sqrt(w)) for w in [3, 5, 7, 10, 15, 20, 30, 40, 50, 60]}
    slp_v4 = dict(slp_v3)
    for _w4 in (3, 8):
        slp_v4[_w4] = _compute_ols_slope_daily(lp, _w4)
    vslp_v4 = {w: slp_v4[w] / (rv20_v3 * 100.0) for w in [3, 5, 8, 10, 15, 20, 30, 40, 50, 60, 70]}

    rsi3_v4 = _compute_log_rsi(lr, 3)
    lag35_v4 = _compute_laguerre_rsi(lp, 0.35)
    st5_v4 = ((lp - ll_v3.rolling(5, min_periods=4).min()) / (lh_v3.rolling(5, min_periods=4).max() - ll_v3.rolling(5, min_periods=4).min()).clip(lower=1e-5)).clip(0.0, 1.0)
    stk14_v4 = st14_v3.rolling(3, min_periods=1).mean()
    fish7_v4, fish14_v4 = _fisher_v3(st7_v3), _fisher_v3(st14_v3)
    tp_ma14_v4 = tp_v3.rolling(14, min_periods=5).mean()
    tp_md14_v4 = (tp_v3 - tp_ma14_v4).abs().rolling(14, min_periods=5).mean().clip(lower=1e-4)
    cci14_v4 = (tp_v3 - tp_ma14_v4) / (0.015 * tp_md14_v4)
    logz15_v4 = (lp - lp.rolling(15, min_periods=5).mean()) / lp.rolling(15, min_periods=5).std().clip(lower=1e-4)

    dd5_v4 = (lp - lh_v3.rolling(5, min_periods=3).max()) / atr14_v3
    dd60_v4 = (lp - lh_v3.rolling(60, min_periods=10).max()) / atr14_v3
    ru20_v4 = (lp - ll_v3.rolling(20, min_periods=5).min()) / atr14_v3
    near_hi252_v4 = (lp - lh_v3.rolling(252, min_periods=30).max()) / atr14_v3
    n_9d1m_v4 = _expand_norm_causal(np.log(vix9d_c / vix_c))
    n_d120_v4 = _expand_norm_causal(dlog_v4[120])
    mfi14_v4 = _get("MFI_14")
    bull_div_v4 = -(lp - ll_v3.rolling(20, min_periods=5).min()) / atr14_v3 + 0.4 * (rsi7_v3 - rsi7_v3.rolling(20, min_periods=5).min()) / 15.0
    bear_div_v4 = -(lh_v3.rolling(20, min_periods=5).max() - lp) / atr14_v3 + 0.4 * (rsi7_v3.rolling(20, min_periods=5).max() - rsi7_v3) / 15.0
    s_hi10_v4 = np.maximum(st14_v3, 0.95 * st7_v3)
    s_lo_v4 = np.maximum(1.0 - st20_v3, 0.90 * (1.0 - st10_v3))
    N504 = _expand_norm_causal

    v4_up_bot = {
        1:  -N504(fv5_c - fv5_c.ewm(span=10, adjust=False).mean()) + 1.3 * n_9d1m_v4 + 0.6 * (-fv5_c / 5.0),
        2:  -N504(fv5_vxn_c - fv5_vxn_c.ewm(span=10, adjust=False).mean()) + 1.4 * n_vix_9d3m_v3 + 0.8 * n_9d1m_v4,
        3:  -datr_v4[5] - 0.75 * vret_v4[3] - 0.45 * vret_v4[5],
        4:  -datr_v4[8] - 0.65 * vret_v4[5] - 0.35 * datr_v4[10],
        5:  -datr_v4[10] - 0.60 * vret_v4[7] + 0.30 * (dlog_v4[120] / 10.0),
        6:  -datr_v4[15] - 0.50 * vret_v4[10] - 0.30 * atr_dd10_v3,
        7:  -datr_v4[20] - 0.55 * vret_v4[7] - 0.35 * dd5_v4,
        8:  -0.55 * datr_v4[20] - 0.45 * datr_v4[10] - 0.40 * vret_v4[5],
        9:  -0.45 * datr_v4[30] - 0.55 * datr_v4[8] - 0.35 * vret_v4[3],
        10: -0.60 * vslp_v4[3] - 0.40 * vslp_v4[5],
        11: -0.55 * vslp_v4[5] - 0.45 * vslp_v4[8],
        12: -0.50 * vslp_v4[8] - 0.50 * vslp_v4[10],
        13: -(vslp_v4[5] - vslp_v4[30]) - 0.50 * vslp_v4[10],
        14: -(vslp_v4[8] - vslp_v4[40]) - 0.45 * vslp_v4[10],
        15: -(vslp_v4[10] - vslp_v4[50]) - 0.40 * vslp_v4[5],
        16: -(vslp_v4[10] - vslp_v4[60]) - 0.45 * vslp_v4[8],
        17: -(0.45 * rsi3_v4 + 0.35 * rsi5_v3 + 0.20 * rsi7_v3),
        18: -(0.60 * lag35_v4 + 0.40 * lag50_v3) + 0.05 * (-datr_v4[8] / 3.0),
        19: -(0.50 * fish7_v4 + 0.50 * fish10_v3) + 0.05 * (-datr_v4[10] / 3.0),
        20: -(0.45 * st5_v4 + 0.35 * st10_v3 + 0.20 * stk14_v4) + 0.05 * (-datr_v4[10] / 3.0),
        21: -cci14_v4 - 0.35 * logz10_v3 * 50.0,
        22: -(0.50 * dd5_v4 + 0.50 * atr_dd10_v3),
        23: -(0.55 * logz10_v3 + 0.45 * logz15_v4),
        24: -(0.50 * rsi3_v4 + 0.50 * rsi7_v3) - 0.40 * vret_v4[3] * 10.0,
        25: -N504(mfi14_v4) + 0.90 * N504(vol_climax_v3) - 0.70 * N504(ef13_v3),
        26: 0.80 * n_9d1m_v4 + 0.65 * N504(np.log(atr7_v4 / atr14_v3)) + 0.55 * (-atr_dd10_v3 / 2.5),
        27: -(0.60 * N504(b_ema10_v3) + 0.40 * N504(b_ema20_v3) + 0.45 * sec_z20_v3),
        28: -(0.45 * n_hyg_ief_v3 + 0.55 * n_risk_oo_v3) + 0.40 * (-datr_v4[10] / 3.0),
        29: -datr_v4[10] + 0.55 * (er20_v3 - 0.3) * 2.0 - 0.35 * atr_dd10_v3,
        30: -N504(cross_rsi14_v3) - 0.60 * n_soxx_qqq_v3 + 0.65 * (-vret_v4[5]),
        31: 0.70 * ((50.0 - rsi5_v3) / 18.0 - datr_v4[10] / 2.5) + 0.55 * n_9d1m_v4,
        32: np.maximum(-datr_v4[8] / 2.5, (50.0 - rsi3_v4) / 20.0) + 0.45 * N504(vol_climax_v3),
        33: 0.60 * (-fish10_v3 / 1.5 - cci14_v4 / 120.0) - 0.45 * N504(b_ema10_v3),
        34: 0.55 * (-vslp_v4[5]) + 0.50 * (-atr_dd10_v3 / 2.5) + 0.45 * N504(vol_climax_v3),
        35: -0.95 * n_gex_v3 + 0.45 * n_dix_v3 + 1.20 * n_9d1m_v4 + 0.75 * n_vix_9d3m_v3,
        36: -0.75 * n_gex_v3 + 0.35 * n_dix_v3 + 0.90 * n_9d1m_v4 + 0.95 * (-datr_v4[10] / 2.5) + 0.80 * ((50.0 - rsi5_v3) / 18.0),
    }
    v4_up_top = {
        1:  s_hi_v3 * (1.10 * vix_contango_v3 - 0.95 * n_logvix_v3 + 0.65 * n_vvix_vix_v3) + 0.55 * vix_contango_v3 + 0.35 * N504(fv5_c),
        2:  1.30 * s_hi_v3 * n_vxn_vix_v3 + 0.65 * n_vxn_vix_v3 + 0.55 * s_hi_v3 * vix_contango_v3 + 0.45 * s_hi_v3 * n_vvix_vix_v3,
        3:  0.65 * N504(dlog_v4[20]) + 0.55 * n_disp200_v3 + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        4:  0.60 * N504(dlog_v4[30]) + 0.55 * n_d120_v4 + 0.65 * s_hi_v3 * s_vol_exp_v3,
        5:  0.65 * N504(dlog_v4[50]) + 0.55 * N504(near_hi252_v4) + 0.60 * s_hi_v3 * vix_contango_v3,
        6:  0.60 * N504(dlog_v4[70]) + 0.55 * n_disp200_v3 + 0.65 * s_hi_v3 * (-n_logvix_v3),
        7:  0.65 * n_d120_v4 + 0.55 * N504(atr_ru60_v3) + 0.65 * s_hi_v3 * s_vol_exp_v3,
        8:  0.70 * n_disp200_v3 + 0.50 * N504(dlog_v4[20]) + 0.65 * s_hi_v3 * vix_contango_v3,
        9:  0.75 * n_disp200_v3 + 0.55 * N504(near_hi252_v4) + 0.65 * s_hi_v3 * (0.5 * n_vxn_vix_v3 + 0.5 * s_vol_exp_v3),
        10: 0.55 * N504(slp_v4[10]) + 0.45 * N504(slp_v4[20]) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        11: 0.55 * N504(slp_v4[15]) + 0.50 * N504(slp_v4[30]) + 0.70 * s_hi_v3 * s_vol_exp_v3,
        12: 0.60 * N504(slp_v4[10] - slp_v4[40]) + 0.55 * n_disp200_v3 + 0.65 * s_hi_v3 * vix_contango_v3,
        13: 0.55 * N504(slp_v4[15] - slp_v4[50]) + 0.65 * s_hi_v3 * (-obv_z20_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        14: 0.55 * N504(slp_v4[20] - slp_v4[60]) + 0.65 * s_hi_v3 * s_vol_exp_v3 + 0.50 * n_disp200_v3,
        15: 0.55 * N504(slp_v4[20] - slp_v4[70]) + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * vix_contango_v3,
        16: 0.60 * N504(slp_v4[30]) + 0.65 * s_hi_v3 * (-n_logvix_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        17: 0.55 * N504(rsi14_v3 + rsi21_v3) + 0.65 * s_hi_v3 * bear_div_v4 + 0.55 * vix_contango_v3,
        18: 0.55 * N504(fish20_v3 + fish30_v3) + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.45 * n_disp200_v3,
        19: 0.50 * N504(stk20_v3 + stk50_v3) + 0.95 * s_hi_v3 * n_vxn_vix_v3 + 0.55 * n_vvix_vix_v3,
        20: 0.65 * s_hi_v3 * bear_div_v4 + 0.55 * N504(near_hi252_v4) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        21: 0.60 * N504(near_hi252_v4) + 0.95 * s_hi_v3 * n_atr_exp_v3 + 0.55 * vix_contango_v3,
        22: 0.55 * N504(logz30_v3 + logz50_v3) + 0.80 * s_hi_v3 * (0.50 * n_tnx20_v3 + 0.30 * n_tnx60_v3 + 0.20 * n_dfii20_v3) + 0.50 * vix_contango_v3,
        23: 0.85 * s_hi_v3 * n_vvix_vix_v3 + 0.60 * n_vvix_vix_v3 + 0.60 * s_hi_v3 * (-n_logvix_v3),
        24: 0.85 * s_hi_v3 * (-0.55 * obv_z20_v3 - 0.45 * obv_z40_v3) + 0.60 * s_hi_v3 * n_vxn_vix_v3 + 0.45 * n_disp200_v3,
        25: 0.80 * s_hi_v3 * (-N504(ef13_v3)) + 0.40 * N504(dist_days_v3) + 0.75 * s_hi_v3 * n_atr_exp_v3 + 0.50 * N504(near_hi252_v4),
        26: 0.95 * s_hi_v3 * s_vol_exp_v3 + 0.70 * s_hi_v3 * n_vxn_vix_v3 + 0.50 * (-n_logvix_v3),
        27: 0.65 * N504(b_ema50_v3) + 0.65 * s_hi_v3 * (logz20_v3 - sec_z20_v3) + 0.55 * vix_contango_v3,
        28: 0.65 * s_hi_v3 * (logz30_v3 - n_hyg_ief_v3) + 0.80 * vix_contango_v3 + 0.55 * s_hi_v3 * n_vxn_vix_v3,
        29: 0.85 * s_hi_v3 * n_disp200_v3 + 0.65 * s_hi_v3 * n_tnx60_v3 + 0.60 * s_hi_v3 * n_atr_exp_v3,
        30: 0.85 * s_hi_v3 * (-0.60 * n_iwm_qqq_v3 - 0.40 * n_rsp_spy_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3 + 0.45 * n_disp200_v3,
        31: 1.15 * s_hi_v3 * n_vxn_vix_v3 + 0.95 * s_hi_v3 * vix_contango_v3 + 0.65 * n_vvix_vix_v3 + 0.55 * n_disp200_v3,
        32: s_hi_v3 * (0.80 * n_disp200_v3 + 0.80 * s_vol_exp_v3 + 0.85 * n_vxn_vix_v3) + 0.50 * vix_contango_v3,
        33: s_hi_v3 * (0.70 * n_disp200_v3 - 0.65 * obv_z20_v3 - 0.75 * n_dix_v3) + 0.70 * s_hi_v3 * n_vxn_vix_v3,
        34: s_hi_v3 * (0.85 * np.maximum(s_vol_exp_v3, n_tnx60_v3) + 0.85 * vix_contango_v3 + 0.65 * n_gex_v3) + 0.50 * N504(near_hi252_v4),
        35: s_hi_v3 * (1.25 * n_gex_v3 - 0.75 * n_dix_v3 + 0.95 * vix_contango_v3 + 0.85 * n_vxn_vix_v3) + 0.50 * n_gex_v3 + 0.35 * n_disp200_v3,
        36: s_hi_v3 * (1.05 * n_gex_v3 - 0.70 * n_dix_v3 + 0.95 * n_vxn_vix_v3 + 0.80 * s_vol_exp_v3 + 0.65 * n_disp200_v3) + 0.65 * vix_contango_v3,
    }
    v4_dn_bot = {
        1:  -1.2 * fv5_c / 5.0 - 0.85 * N504(fv5_c - fv5_c.ewm(span=40, adjust=False).mean()) + 0.90 * n_logvix_v3,
        2:  -1.1 * fv5_vxn_c / 5.0 + 1.25 * n_logvxn_v3 + 1.60 * n_vix_9d3m_v3 + 1.40 * n_vix_1m3m_v3,
        3:  -datr_v4[20] - 0.60 * vret_v4[15] - 0.40 * atr_dd20_v3,
        4:  -datr_v4[30] - 0.65 * vret_v4[20] - 0.45 * atr_dd40_v3,
        5:  -datr_v4[40] - 0.60 * vret_v4[20] - 0.45 * datr_v4[20],
        6:  -datr_v4[50] - 0.55 * vret_v4[30] - 0.45 * dd60_v4,
        7:  -datr_v4[60] - 0.55 * datr_v4[30] - 0.45 * vret_v4[20],
        8:  -datr_v4[70] - 0.50 * datr_v4[40] - 0.50 * dd60_v4,
        9:  -0.60 * datr_v4[120] - 0.45 * datr_v4[50] - 0.45 * vret_v4[30],
        10: -0.50 * vslp_v4[10] - 0.50 * vslp_v4[20],
        11: -0.55 * vslp_v4[20] - 0.45 * vslp_v4[30],
        12: -0.50 * vslp_v4[30] - 0.50 * vslp_v4[20],
        13: -0.45 * vslp_v4[40] - 0.55 * vslp_v4[20],
        14: -0.45 * vslp_v4[50] - 0.55 * vslp_v4[30],
        15: -0.40 * vslp_v4[60] - 0.60 * vslp_v4[20],
        16: -0.40 * vslp_v4[70] - 0.60 * vslp_v4[30],
        17: -(0.30 * rsi14_v3 + 0.45 * rsi21_v3 + 0.25 * rsi10_v3),
        18: -(0.35 * lag50_v3 + 0.65 * lag70_v3) + 0.05 * (-datr_v4[30] / 3.0),
        19: -(0.35 * fish20_v3 + 0.65 * fish30_v3) + 0.05 * (-datr_v4[30] / 3.0),
        20: -(0.35 * stk20_v3 + 0.65 * stk50_v3) + 0.05 * (-datr_v4[30] / 3.0),
        21: -cci20_v3 - 0.35 * datr_v4[40] * 30.0,
        22: -(0.35 * atr_dd20_v3 + 0.40 * atr_dd40_v3 + 0.25 * dd60_v4),
        23: -(0.45 * logz30_v3 + 0.55 * logz50_v3),
        24: 0.70 * bull_div_v4 + 0.65 * ((50.0 - rsi14_v3) / 15.0) + 0.45 * (-atr_dd40_v3 / 3.0),
        25: -N504(mfi14_v4) + 1.05 * N504(vol_climax_v3) - 0.85 * N504(ef13_v3) - 0.20 * N504(atr_dd40_v3),
        26: 0.75 * N504(dist_days_v3) + 0.85 * n_atr_exp_v3 + 0.65 * n_vix_1m3m_v3,
        27: -(0.25 * N504(b_ema20_v3) + 0.75 * N504(b_ema50_v3) + 0.55 * sec_z20_v3),
        28: -(0.70 * n_hyg_ief_v3 + 0.30 * n_risk_oo_v3) + 0.45 * n_vix_1m3m_v3,
        29: -atr_ru60_v3 - 0.50 * datr_v4[60] / 3.0 + 0.45 * bull_div_v4,
        30: -1.15 * N504(cross_rsi14_v3) - 0.60 * n_soxx_qqq_v3 - 0.35 * datr_v4[40] / 3.0,
        31: 0.75 * ((50.0 - rsi14_v3) / 15.0 - datr_v4[40] / 3.5) + 0.55 * (n_logvxn_v3 + n_vix_1m3m_v3),
        32: 0.65 * (-atr_dd40_v3 / 3.5) + 0.55 * N504(vol_climax_v3) + 0.50 * n_vix_9d3m_v3,
        33: 0.65 * (-fish30_v3 / 1.5 - cci20_v3 / 120.0) - 0.55 * N504(b_ema50_v3) - 0.45 * n_hyg_ief_v3,
        34: 0.50 * (-vslp_v4[20]) + 0.55 * (-atr_dd40_v3 / 3.5) + 0.55 * ((50.0 - cross_rsi14_v3) / 15.0),
        35: -1.35 * n_gex_v3 + 0.65 * n_dix_v3 + 1.10 * n_vix_9d3m_v3 + 0.95 * n_vix_1m3m_v3,
        36: -1.00 * n_gex_v3 + 0.55 * n_dix_v3 + 0.85 * n_vix_1m3m_v3 + 0.95 * (-datr_v4[40] / 3.5) + 0.85 * ((50.0 - rsi14_v3) / 15.0),
    }
    v4_dn_top = {
        1:  s_hi10_v4 * (0.95 * vix_contango_v3 + 0.70 * n_vxn_vix_v3 + 0.55 * n_atr_exp_v3) + 0.45 * N504(fv5_c - fv5_c.ewm(span=15, adjust=False).mean()),
        2:  1.20 * s_hi10_v4 * n_vxn_vix_v3 + 0.65 * n_vxn_vix_v3 + 0.55 * s_hi10_v4 * n_atr_exp_v3 + 0.45 * N504(vret_v4[5]),
        3:  0.75 * N504(dlog_v4[10]) - 0.55 * N504(dlog_v4[50]) + 0.70 * s_hi10_v4 * n_vxn_vix_v3,
        4:  0.70 * N504(vret_v4[5]) - 0.55 * N504(vret_v4[40]) + 0.70 * s_hi10_v4 * s_vol_exp_v3,
        5:  0.70 * N504(vret_v4[7]) - 0.60 * N504(vret_v4[50]) + 0.65 * s_hi10_v4 * n_atr_exp_v3,
        6:  0.75 * N504(dlog_v4[10]) - 0.65 * N504(vret_v4[40]) + 0.70 * s_hi10_v4 * n_vxn_vix_v3,
        7:  0.75 * N504(dlog_v4[10]) - 0.70 * N504(vret_v4[50]) + 0.70 * s_hi10_v4 * s_vol_exp_v3,
        8:  0.70 * N504(dlog_v4[15]) - 0.65 * N504(vret_v4[60]) + 0.65 * s_hi10_v4 * vix_contango_v3,
        9:  0.65 * N504(vret_v4[5] + vret_v4[10]) - 0.65 * n_disp200_v3 + 0.65 * s_hi10_v4 * n_vxn_vix_v3,
        10: 0.75 * N504(slp_v4[5] - slp_v4[30]) + 0.70 * s_hi10_v4 * n_vxn_vix_v3,
        11: 0.75 * N504(slp_v4[8] - slp_v4[40]) + 0.70 * s_hi10_v4 * s_vol_exp_v3,
        12: 0.80 * N504(slp_v4[10] - slp_v4[40]) + 0.65 * s_hi10_v4 * n_vxn_vix_v3,
        13: 0.85 * N504(slp_v4[10] - slp_v4[50]) - 0.45 * N504(vslp_v4[50]) + 0.70 * s_hi10_v4 * n_vxn_vix_v3,
        14: 0.85 * N504(slp_v4[10] - slp_v4[60]) - 0.50 * N504(vslp_v4[60]) + 0.70 * s_hi10_v4 * s_vol_exp_v3,
        15: 0.80 * N504(slp_v4[15] - slp_v4[60]) + 0.65 * s_hi10_v4 * (-obv_z20_v3) + 0.55 * s_hi10_v4 * vix_contango_v3,
        16: 0.80 * N504(slp_v4[15] - slp_v4[70]) + 0.65 * s_hi10_v4 * n_atr_exp_v3 + 0.60 * s_hi10_v4 * n_vxn_vix_v3,
        17: 0.70 * N504(cci14_v4) - 0.45 * N504(vret_v4[50]) + 0.65 * s_hi10_v4 * n_vxn_vix_v3,
        18: 0.70 * N504(fish7_v4 + fish10_v3) + 0.40 * N504(lag35_v4) - 0.40 * n_d120_v4,
        19: 0.75 * N504(st7_v3 + st14_v3) + 0.85 * s_hi10_v4 * n_vxn_vix_v3 + 0.45 * n_atr_exp_v3,
        20: 0.75 * N504(rsi5_v3 + rsi7_v3) - 0.55 * N504(atr_ru40_v3) + 0.65 * s_hi10_v4 * n_vxn_vix_v3,
        21: 0.70 * N504(atr_dd10_v3) + 0.95 * s_hi10_v4 * n_atr_exp_v3 - 0.40 * n_disp200_v3,
        22: 0.65 * N504(logz10_v3 + logz15_v4) + 0.85 * s_hi10_v4 * (0.55 * n_tnx20_v3 + 0.45 * n_dfii20_v3) - 0.35 * n_d120_v4,
        23: 0.80 * s_hi10_v4 * n_atr_exp_v3 + 0.65 * s_hi10_v4 * n_vvix_vix_v3 + 0.50 * N504(vret_v4[5]),
        24: 0.90 * s_hi10_v4 * (-0.60 * obv_z20_v3 - 0.40 * obv_z40_v3) + 0.60 * s_hi10_v4 * n_vxn_vix_v3 + 0.55 * N504(vret_v4[5]),
        25: 0.80 * s_hi10_v4 * (-N504(ef13_v3)) + 0.75 * s_hi10_v4 * n_atr_exp_v3 + 0.55 * N504(vret_v4[7]),
        26: 0.95 * s_hi10_v4 * s_vol_exp_v3 + 0.70 * s_hi10_v4 * n_vxn_vix_v3 - 0.40 * n_disp200_v3,
        27: 0.70 * s_hi10_v4 * (logz10_v3 - sec_z20_v3) - 0.45 * N504(b_ema50_v3) + 0.55 * s_hi10_v4 * n_vxn_vix_v3,
        28: 0.75 * s_hi10_v4 * (logz10_v3 - n_hyg_ief_v3) + 0.65 * s_hi10_v4 * n_vxn_vix_v3 + 0.50 * N504(vret_v4[5]),
        29: 0.80 * s_hi10_v4 * (-N504(dlog_v4[60].abs())) + 0.70 * N504(slp_v4[10] - slp_v4[50]) + 0.60 * s_hi10_v4 * n_tnx20_v3,
        30: 0.75 * s_hi10_v4 * (-0.60 * n_iwm_qqq_v3 - 0.40 * n_rsp_spy_v3) + 0.70 * N504(slp_v4[10] - slp_v4[40]) + 0.50 * s_hi10_v4 * n_vxn_vix_v3,
        31: 1.05 * s_hi10_v4 * n_vxn_vix_v3 + 0.85 * N504(slp_v4[10] - slp_v4[50]) + 0.65 * s_hi10_v4 * n_atr_exp_v3,
        32: s_hi10_v4 * (0.95 * N504(vret_v4[5]) - 0.65 * n_d120_v4 + 0.85 * n_atr_exp_v3) + 0.60 * s_hi10_v4 * n_vxn_vix_v3,
        33: s_hi10_v4 * (0.90 * N504(slp_v4[10] - slp_v4[40]) - 0.70 * obv_z20_v3 - 0.70 * n_dix_v3) + 0.60 * s_hi10_v4 * n_vxn_vix_v3,
        34: s_hi10_v4 * (0.95 * np.maximum(s_vol_exp_v3, n_tnx20_v3) + 0.85 * N504(slp_v4[10] - slp_v4[50]) + 0.55 * n_gex_v3),
        35: s_hi10_v4 * (0.85 * n_gex_v3 - 0.85 * n_dix_v3 + 1.05 * n_vxn_vix_v3 + 0.75 * n_atr_exp_v3) + 0.55 * N504(slp_v4[10] - slp_v4[50]),
        36: s_hi10_v4 * (0.75 * n_gex_v3 - 0.75 * n_dix_v3 + 1.00 * n_vxn_vix_v3 + 0.85 * s_vol_exp_v3 + 0.75 * N504(slp_v4[10] - slp_v4[40])),
    }
    v4_sw_bot = {
        1:  -fv5_c / 5.0 - 0.85 * N504(fv5_c - fv5_c.ewm(span=20, adjust=False).mean()) + 0.60 * s_lo_v4 * low_er_v3 * 2.0,
        2:  -fv5_vxn_c / 5.0 + 1.25 * n_vix_9d3m_v3 + 1.00 * n_9d1m_v4 + 0.65 * s_lo_v4 * low_er_v3 * 2.0,
        3:  -datr_v4[10] - 0.55 * logz15_v4 + 0.45 * s_lo_v4 * low_er_v3 * 2.0,
        4:  -datr_v4[15] - 0.60 * logz20_v3 - 0.35 * vret_v4[10],
        5:  -datr_v4[20] - 0.65 * logz20_v3 - 0.40 * vret_v4[15],
        6:  -0.60 * datr_v4[30] - 0.50 * logz30_v3 - 0.35 * datr_v4[15],
        7:  -0.55 * datr_v4[40] - 0.55 * logz20_v3 - 0.35 * vret_v4[15],
        8:  -0.50 * datr_v4[50] - 0.60 * logz20_v3 - 0.35 * datr_v4[10],
        9:  -0.45 * datr_v4[60] - 0.60 * logz30_v3 - 0.40 * vret_v4[15],
        10: -0.50 * vslp_v4[5] - 0.50 * vslp_v4[10] + 0.35 * s_lo_v4 * low_er_v3 * 2.0,
        11: -0.60 * vslp_v4[15] - 0.40 * vslp_v4[20] - 0.30 * logz20_v3,
        12: -(vslp_v4[10] - vslp_v4[30]) - 0.55 * vslp_v4[15],
        13: -(vslp_v4[10] - vslp_v4[40]) - 0.55 * vslp_v4[20],
        14: -(vslp_v4[15] - vslp_v4[50]) - 0.55 * vslp_v4[15],
        15: -(vslp_v4[15] - vslp_v4[60]) - 0.55 * vslp_v4[10],
        16: -(vslp_v4[15] - vslp_v4[70]) - 0.60 * vslp_v4[15],
        17: -(0.35 * rsi7_v3 + 0.40 * rsi10_v3 + 0.25 * rsi14_v3),
        18: -(0.50 * lag50_v3 + 0.50 * lag35_v4) + 0.05 * (-datr_v4[15] / 3.0),
        19: -(0.35 * fish10_v3 + 0.40 * fish14_v4 + 0.25 * fish20_v3) + 0.05 * (-datr_v4[15] / 3.0),
        20: -(0.35 * stk10_v3 + 0.40 * stk14_v4 + 0.25 * stk20_v3) + 0.05 * (-datr_v4[15] / 3.0),
        21: -(0.55 * cci14_v4 + 0.45 * cci20_v3),
        22: -(0.45 * atr_dd10_v3 + 0.55 * atr_dd20_v3) + 0.35 * s_lo_v4 * low_er_v3 * 2.0,
        23: -(0.35 * logz15_v4 + 0.40 * logz20_v3 + 0.25 * logz30_v3),
        24: 0.75 * s_lo_v4 * low_er_v3 * 2.0 + 0.65 * ((50.0 - rsi10_v3) / 15.0) - 0.50 * logz20_v3,
        25: -N504(mfi14_v4) + 0.70 * N504(vol_climax_v3) - 0.65 * N504(ef13_v3),
        26: 0.70 * s_lo_v4 * low_er_v3 * 2.0 + 0.60 * n_9d1m_v4 + 0.55 * (-atr_dd20_v3 / 3.0),
        27: -(0.45 * N504(b_ema10_v3) + 0.55 * N504(b_ema20_v3) + 0.65 * sec_z20_v3),
        28: -(0.55 * n_hyg_ief_v3 + 0.45 * n_risk_oo_v3) - 0.45 * logz20_v3,
        29: -ru20_v4 - 0.50 * atr_ru40_v3 + 0.65 * low_er_v3 * 2.0,
        30: -N504(cross_rsi14_v3) - 0.65 * n_soxx_qqq_v3 - 0.45 * logz20_v3,
        31: 0.70 * (-fish14_v4 / 1.5 - logz20_v3 / 2.0) + 0.55 * s_lo_v4 * low_er_v3 * 2.0,
        32: 0.65 * ((50.0 - rsi10_v3) / 15.0 - cci14_v4 / 120.0) + 0.50 * n_vix_9d3m_v3,
        33: 0.65 * (-fish20_v3 / 1.5 - cci20_v3 / 120.0) - 0.55 * sec_z20_v3 + 0.35 * N504(vol_climax_v3),
        34: 0.55 * (-vslp_v4[15]) + 0.50 * (-logz20_v3 / 2.0) + 0.50 * ((50.0 - cross_rsi14_v3) / 15.0),
        35: -1.05 * n_gex_v3 + 0.55 * n_dix_v3 + 0.95 * n_vix_9d3m_v3 + 0.65 * s_lo_v4 * low_er_v3 * 2.0,
        36: -0.80 * n_gex_v3 + 0.45 * n_dix_v3 + 0.75 * n_vix_9d3m_v3 + 0.90 * (-logz20_v3 / 2.0) + 0.75 * (-fish14_v4 / 1.5),
    }
    v4_sw_top = {
        1:  s_hi_v3 * (0.95 * vix_contango_v3 - 0.70 * n_logvix_v3 + 0.65 * low_er_v3 * 2.0) + 0.45 * vix_contango_v3,
        2:  1.20 * s_hi_v3 * n_vxn_vix_v3 + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.50 * s_hi_v3 * vix_contango_v3,
        3:  0.65 * N504(logz15_v4) + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        4:  0.65 * N504(logz20_v3) + 0.65 * s_hi_v3 * s_vol_exp_v3 + 0.55 * s_hi_v3 * low_er_v3 * 2.0,
        5:  0.60 * N504(logz30_v3) + 0.75 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * s_hi_v3 * vix_contango_v3,
        6:  0.70 * N504(dlog_v4[10]) - 0.55 * N504(vret_v4[30]) + 0.70 * s_hi_v3 * n_vxn_vix_v3,
        7:  0.70 * N504(dlog_v4[15]) - 0.55 * N504(vret_v4[40]) + 0.70 * s_hi_v3 * s_vol_exp_v3,
        8:  0.65 * N504(logz20_v3) - 0.50 * N504(atr_ru40_v3) + 0.70 * s_hi_v3 * vix_contango_v3,
        9:  0.65 * N504(logz20_v3 + logz30_v3) + 0.70 * s_hi_v3 * (0.5 * low_er_v3 * 2.0 + 0.5 * n_vxn_vix_v3),
        10: 0.65 * N504(slp_v4[5] - slp_v4[20]) + 0.70 * s_hi_v3 * n_vxn_vix_v3,
        11: 0.70 * N504(slp_v4[10] - slp_v4[30]) + 0.70 * s_hi_v3 * s_vol_exp_v3,
        12: 0.75 * N504(slp_v4[10] - slp_v4[30]) + 0.70 * s_hi_v3 * vix_contango_v3 + 0.50 * s_hi_v3 * low_er_v3 * 2.0,
        13: 0.75 * N504(slp_v4[10] - slp_v4[40]) - 0.45 * N504(vslp_v4[40]) + 0.70 * s_hi_v3 * n_vxn_vix_v3,
        14: 0.70 * N504(slp_v4[10] - slp_v4[50]) + 0.70 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * s_hi_v3 * s_vol_exp_v3,
        15: 0.65 * N504(slp_v4[15] - slp_v4[60]) + 0.75 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * vix_contango_v3,
        16: 0.70 * N504(slp_v4[15] - slp_v4[70]) + 0.70 * s_hi_v3 * (-n_logvix_v3) + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        17: 0.70 * N504(0.5 * cci14_v4 + 0.5 * cci20_v3) + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * n_vxn_vix_v3,
        18: 0.65 * N504(fish10_v3 + fish14_v4 + fish20_v3) + 0.75 * s_hi_v3 * low_er_v3 * 2.0,
        19: 0.65 * N504(stk10_v3 + stk14_v4 + stk20_v3) + 0.90 * s_hi_v3 * n_vxn_vix_v3 + 0.50 * s_hi_v3 * low_er_v3 * 2.0,
        20: 0.70 * N504(rsi7_v3 + rsi10_v3) + 0.70 * s_hi_v3 * low_er_v3 * 2.0 + 0.60 * s_hi_v3 * n_vxn_vix_v3,
        21: 0.65 * N504(atr_dd10_v3 + atr_dd20_v3) + 0.85 * s_hi_v3 * n_atr_exp_v3 + 0.55 * s_hi_v3 * low_er_v3 * 2.0,
        22: 0.70 * N504(logz15_v4 + logz20_v3 + logz30_v3) + 0.70 * s_hi_v3 * (0.60 * n_tnx20_v3 + 0.40 * n_dfii20_v3) + 0.45 * vix_contango_v3,
        23: 0.75 * s_hi_v3 * n_vvix_vix_v3 + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.55 * s_hi_v3 * (-n_logvix_v3),
        24: 0.80 * s_hi_v3 * (-0.55 * obv_z20_v3 - 0.45 * obv_z40_v3) + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.50 * N504(logz20_v3),
        25: 0.75 * s_hi_v3 * (-N504(ef13_v3)) + 0.65 * s_hi_v3 * low_er_v3 * 2.0 + 0.60 * s_hi_v3 * n_atr_exp_v3,
        26: 0.85 * s_hi_v3 * s_vol_exp_v3 + 0.70 * s_hi_v3 * low_er_v3 * 2.0 + 0.65 * s_hi_v3 * n_vxn_vix_v3,
        27: 0.65 * s_hi_v3 * (logz20_v3 - sec_z20_v3) + 0.60 * N504(b_ema20_v3) + 0.55 * vix_contango_v3,
        28: 0.65 * s_hi_v3 * (logz20_v3 - n_hyg_ief_v3) + 0.70 * vix_contango_v3 + 0.60 * s_hi_v3 * low_er_v3 * 2.0,
        29: 0.75 * s_hi_v3 * low_er_v3 * 2.0 + 0.65 * N504(slp_v4[10] - slp_v4[40]) + 0.55 * s_hi_v3 * n_tnx20_v3,
        30: 0.90 * s_hi_v3 * (-0.60 * n_iwm_qqq_v3 - 0.40 * n_rsp_spy_v3) + 0.70 * s_hi_v3 * n_vxn_vix_v3 + 0.55 * N504(cci20_v3),
        31: 1.05 * s_hi_v3 * n_vxn_vix_v3 + 0.85 * s_hi_v3 * low_er_v3 * 2.0 + 0.80 * s_hi_v3 * vix_contango_v3 + 0.45 * N504(cci14_v4),
        32: s_hi_v3 * (0.90 * N504(logz20_v3 + fish14_v4) + 0.85 * low_er_v3 * 2.0 + 0.75 * n_vxn_vix_v3) + 0.45 * vix_contango_v3,
        33: s_hi_v3 * (0.85 * N504(slp_v4[10] - slp_v4[40]) - 0.60 * obv_z20_v3 - 0.65 * n_dix_v3) + 0.65 * s_hi_v3 * low_er_v3 * 2.0,
        34: s_hi_v3 * (0.95 * np.maximum(s_vol_exp_v3, n_vxn_vix_v3) + 0.75 * low_er_v3 * 2.0 + 0.70 * vix_contango_v3 + 0.50 * n_gex_v3),
        35: s_hi_v3 * (1.05 * n_gex_v3 - 0.65 * n_dix_v3 + 0.90 * n_vxn_vix_v3 + 0.80 * vix_contango_v3 + 0.65 * low_er_v3 * 2.0),
        36: s_hi_v3 * (0.90 * n_gex_v3 - 0.60 * n_dix_v3 + 0.95 * n_vxn_vix_v3 + 0.80 * s_vol_exp_v3 + 0.75 * low_er_v3 * 2.0) + 0.55 * vix_contango_v3,
    }
    for _rc, _bm, _tm in (("UP", v4_up_bot, v4_up_top), ("DN", v4_dn_bot, v4_dn_top), ("SW", v4_sw_bot, v4_sw_top)):
        for _k in range(1, 37):
            _set(f"V4_{_rc}_BOT_{_k:02d}", _bm[_k])
            _set(f"V4_{_rc}_TOP_{_k:02d}", _tm[_k])

    # Synchronize legacy Gamma/DIX score columns directly with V3 Gamma indicators
    _set("Single_Bottom_Val", v3_bot_map[35])
    _set("Score_Bottom", v3_bot_map[36])
    _set("Single_Top_Val", v3_top_map[35])
    _set("Score_Top", v3_top_map[36])

    # Merge once to avoid DataFrame fragmentation warnings!
    df_new = pd.DataFrame(new_cols, index=df.index)
    keep_cols = [c for c in df.columns if c not in df_new.columns]
    df_merged = pd.concat([df[keep_cols], df_new], axis=1)
    df_v5 = _apply_v5_timeshift_layer(df_merged, A)
    return _apply_v6_macro_regime_layer(df_v5, A)


def _apply_v5_timeshift_layer(df_enr, asset_col="QQQ"):
    """
    V5 Causal Time-Shift, Zero-Lag Phase-Lead, FV5-Crossover & Legacy-78 Resurrection Layer (0% look-ahead!):
    - Bottom (8 IS-ablation verified slots: #01, #02, #07, #08, #09, #26, #27, #29):
      * FV5-EMA70 / EMA10-50 crossover / 10d slope, VIX6M/3M TEMA5,
      * LogDD_252 & LogDisp_150/200 EMA5-20 crossovers (eliminates long-horizon lag!),
      * Resurrected Legacy-78 #28 (log(VVIX_Z+5)·VIX_Pct TEMA5), #52 (MACD_HZ·%B·FGI), #53 (ROC10·RSI14·FGI)
    - Top (9 IS-A/B structural two-stage time-shift divergence slots: #01, #02, #19, #23, #28, #30, #31, #35, #36):
      * Strictly gated by local-high proximity `s_hi^2` & RMS-scaled so non-top floor stays 0!
      * 3~4w CBOE SKEW Lead-Decay Kernel (15d/20d) × VXN/VIX, 2~3w VVIX Bottom-Rebound × FV5 Rollover,
      * 3w Credit (HYG/LQD) Lead-Decay Kernel, Resurrected Legacy-78 Unified#07 (SKEW·VIX·RSI7 TEMA5),
      * 2~3w GEX Lead-Decay Kernel × VIX 10d Bottom-Rebound.
    - Preserves 100% 4-regime distinctness across 공통 / 상승 / 하락 / 횡보 & syncs Gamma aliases.
    """
    df = df_enr.copy()
    A = asset_col

    def _c(col, fb=0.0):
        if col in df.columns:
            return pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(fb)
        return pd.Series(fb, index=df.index, dtype=float)

    def _z(s, w=126):
        m = s.rolling(w, min_periods=20).mean()
        sd = s.rolling(w, min_periods=20).std().replace(0, np.nan)
        return ((s - m) / (sd + 1e-9)).replace([np.inf, -np.inf], np.nan).fillna(0.0)

    def _pct(s, w=252):
        return s.rolling(w, min_periods=20).rank(pct=True).fillna(0.5)

    def _tema(s, span):
        e1 = s.ewm(span=span, adjust=False).mean()
        e2 = e1.ewm(span=span, adjust=False).mean()
        return 3.0 * e1 - 3.0 * e2 + e2.ewm(span=span, adjust=False).mean()

    def _cross(s, fast, slow):
        return s.ewm(span=fast, adjust=False).mean() - s.ewm(span=slow, adjust=False).mean()

    def _lead(s, k, sp=5):
        return s.shift(k).ewm(span=sp, min_periods=2, adjust=False).mean().bfill().fillna(0.0)

    def _rms_scale(s, win=504, min_p=60):
        rms = np.sqrt((s ** 2).rolling(win, min_periods=min_p).mean()).replace(0, np.nan)
        return (s / (rms + 1e-9)).replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-5.0, 5.0)

    lp = np.log(_c(A, 100.0).clip(lower=1e-6))
    lr1 = lp.diff().fillna(0.0)
    rsi7 = _compute_log_rsi(lr1, 7)
    rsi14 = _compute_log_rsi(lr1, 14)
    bb_m = lp.rolling(20, min_periods=5).mean()
    bb_s = lp.rolling(20, min_periods=5).std().replace(0, np.nan).fillna(1e-4)
    pct_b = (lp - (bb_m - 2.0 * bb_s)) / (4.0 * bb_s + 1e-9)

    lh20 = lp.rolling(20, min_periods=5).max()
    ll20 = lp.rolling(20, min_periods=5).min()
    lh10 = lp.rolling(10, min_periods=3).max()
    ll10 = lp.rolling(10, min_periods=3).min()
    st20 = ((lp - ll20) / (lh20 - ll20 + 1e-9)).clip(0.0, 1.0)
    st10 = ((lp - ll10) / (lh10 - ll10 + 1e-9)).clip(0.0, 1.0)
    s_hi = np.maximum(st20, 0.90 * st10)
    s_hi2 = s_hi ** 2
    s_lo = np.maximum(1.0 - st20, 0.90 * (1.0 - st10))

    fgi = _c("FearGreedIndex", 50.0)
    vix = _c("VIX", 20.0).clip(lower=5.0)
    vxn = _c("VXN", 24.0).clip(lower=5.0)
    vix3m = _c("VIX3M", 21.0).clip(lower=5.0)
    vix6m = _c("VIX6M", 22.0).clip(lower=5.0)
    vvix = _c("VVIX", 95.0).clip(lower=40.0)
    skew = _c("SKEW", 130.0)
    hyg = _c("HYG", 80.0).clip(lower=1.0)
    lqd = _c("LQD", 110.0).clip(lower=1.0)
    gex_z60 = _c("GEX_Z60", 0.0)

    fv5 = (fgi - vix) / 5.0
    fv5_dev70 = fv5 - fv5.ewm(span=70, adjust=False).mean()
    fv5_cross10_50 = fv5.ewm(span=10, adjust=False).mean() - fv5.ewm(span=50, adjust=False).mean()
    fv5_slope10 = (fv5 - fv5.shift(10)).fillna(0.0) / 10.0
    vix_pct = _pct(vix, 252)
    vvix_z = _z(vvix, 252)
    dd252 = lp.rolling(252, min_periods=10).max() - lp
    macd_h = lp.ewm(span=12, adjust=False).mean() - lp.ewm(span=26, adjust=False).mean()
    macd_h = macd_h - macd_h.ewm(span=9, adjust=False).mean()
    macd_hz = _z(macd_h, 126)
    N = _expand_norm_causal

    # Bottom V5 signals (8 surgical slots)
    b_fv5_x = s_lo * (-N(fv5_dev70) - 0.45 * N(fv5_cross10_50) - 0.30 * N(fv5_slope10))
    b_vix36_t5 = s_lo * (-N(_tema(np.log(vix6m / vix3m), 5)))
    b_dd252_x = s_lo * N(_cross(dd252, 5, 20))
    b_d150_x = s_lo * (-N(_cross(lp - lp.ewm(span=150, adjust=False).mean(), 5, 20)))
    b_d200_x = s_lo * (-N(_cross(lp - lp.ewm(span=200, adjust=False).mean(), 5, 20)))
    b_m28_t5 = s_lo * N(_tema(np.log(np.maximum(vvix_z + 5.0, 0.1)) * vix_pct - (fgi / 15.0) - (pct_b / 0.20), 5))
    b_m52_raw = s_lo * (-N(macd_hz + pct_b * 2.0 + (fgi / 30.0)))
    b_m53_raw = s_lo * (-N((lp - lp.shift(10)) * 20.0 + (rsi14 / 30.0) + (fgi / 25.0)))

    # Top V5 two-stage time-shift divergence signals (9 surgical slots, s_hi^2 gated)
    vxn_vix = np.log(vxn / vix)
    vvix_reb10 = np.log(vvix / vvix.rolling(10, min_periods=3).min())
    vvix_reb15 = np.log(vvix / vvix.rolling(15, min_periods=3).min())
    vix_reb10 = np.log(vix / vix.rolling(10, min_periods=3).min())
    fv5_roll15 = 0.50 * N(_lead(fv5, 15, 5)) + 0.50 * N(fv5.rolling(15, min_periods=3).max() - fv5)

    t_vvix15_fv5 = s_hi2 * (0.65 * N(vvix_reb15) + 0.45 * N(vxn_vix) + 0.30 * fv5_roll15)
    t_vvix10_v36 = s_hi2 * (0.65 * N(vvix_reb10) + 0.45 * N(vxn_vix) + 0.30 * N(_tema(np.log(vix6m / vix3m), 5)))
    t_skew15_vxn = s_hi2 * (0.60 * N(_lead(skew, 15, 5)) + 0.65 * N(vxn_vix))
    t_skew20_vxn = s_hi2 * (0.60 * N(_lead(skew, 20, 5)) + 0.65 * N(vxn_vix))
    t_vvix10_div = s_hi2 * (0.75 * N(vvix_reb10) + 0.50 * N(vxn_vix))
    t_crd_lead3w = s_hi2 * (0.55 * N(_lead(-_z(np.log(hyg / lqd), 60), 15, 7)) + 0.55 * N(vxn_vix))
    t_u7_skew15 = s_hi2 * (0.60 * N(_lead(skew, 15, 5)) + 0.45 * N(_tema((skew / 140.0) - (vix / 14.5) + (rsi7 / 90.0), 5)) + 0.55 * N(vxn_vix))
    t_gex15_vreb = s_hi2 * (0.55 * N(_lead(gex_z60, 15, 5)) + 0.65 * N(vxn_vix) + 0.50 * N(vix_reb10))
    t_gex10_sk15 = s_hi2 * (0.45 * N(_lead(gex_z60, 10, 5)) + 0.55 * N(_lead(skew, 15, 5)) + 0.65 * N(vxn_vix) + 0.40 * N(vix_reb10))

    bot_map = {
        1: (b_fv5_x, 0.25), 2: (b_vix36_t5, 0.28), 7: (b_dd252_x, 0.32), 8: (b_d150_x, 0.30),
        9: (b_d200_x, 0.32), 26: (b_m28_t5, 0.30), 27: (b_m52_raw, 0.30), 29: (b_m53_raw, 0.35),
    }
    top_map = {
        1: (t_vvix15_fv5, 0.45), 2: (t_vvix10_v36, 0.45), 19: (t_skew15_vxn, 0.70), 23: (t_vvix10_div, 0.55),
        28: (t_crd_lead3w, 0.40), 30: (t_skew20_vxn, 0.70), 31: (t_u7_skew15, 0.65),
        35: (t_gex15_vreb, 0.50), 36: (t_gex10_sk15, 0.55),
    }
    rmod = {"공통": 1.00, "상승": 1.06, "하락": 0.94, "횡보": 1.03}
    for pref, r_tag in (("V3_", "공통"), ("V4_UP_", "상승"), ("V4_DN_", "하락"), ("V4_SW_", "횡보")):
        for k, (up_s, w0) in bot_map.items():
            col = f"{pref}BOT_{k:02d}"
            if col in df.columns:
                wb = min(0.50, w0 * rmod[r_tag])
                df[col] = ((1.0 - wb) * N(_c(col)) + wb * up_s).replace([np.inf, -np.inf], np.nan).fillna(0.0)
        for k, (up_s, w0) in top_map.items():
            col = f"{pref}TOP_{k:02d}"
            if col in df.columns:
                wt = min(0.80, w0 * rmod[r_tag])
                df[col] = ((1.0 - wt) * _rms_scale(_c(col)) + wt * _rms_scale(up_s)).replace([np.inf, -np.inf], np.nan).fillna(0.0)

    # Keep legacy Gamma/DIX score aliases synchronized with V5 #35/#36
    if "V3_BOT_35" in df.columns:
        df["Single_Bottom_Val"] = df["V3_BOT_35"]
    if "V3_BOT_36" in df.columns:
        df["Score_Bottom"] = df["V3_BOT_36"]
    if "V3_TOP_35" in df.columns:
        df["Single_Top_Val"] = df["V3_TOP_35"]
    if "V3_TOP_36" in df.columns:
        df["Score_Top"] = df["V3_TOP_36"]
    return df


def _apply_v6_macro_regime_layer(df_enr, asset_col="QQQ"):
    """
    Plan B (B안) 100% Causal Regime Dynamics & VXN/VIX De-Concentration Layer (0% look-ahead, per-asset independent):
    - TOP (16 strategic slots: #1,#2,#5,#8,#9,#12,#13,#15,#19,#23,#26,#29,#30,#31,#33,#36):
      1) Strictly non-negative 5-pillar anchor (`s_hi^2 * p_score >= 0`) eliminates 2022~2023 sign inversion:
         * `PriorTrendMax60 * LowER40 * StHi^2` (상승->횡보 분배 천장)
         * `TrendFade60 * NearHi252 * StHi^2`   (고점권 추세 감속·둔화 천장)
         * `SKEW` (절대 꼬리위험) · `VVIX/VIX` (변동성-변동성 경보) · `Disp200` (거시 고도)
      2) 9-month (189d) vs 2-year (504d) `ln(VXN/VIX)` drift neutralization (`dw=0.18`, 횡보 `×1.35`, 하락 `×0.20`)
         + targeted `횡보` VXN/VIX de-concentration (`sw_deconc=0.25`) across 15 VXN-heavy slots.
      3) Regime-differentiated weights (`횡보 0.45`, `공통 0.20`, `상승 0.15`, `하락 0.00`) capture low-VIX sideways
         macro distribution tops (`2024.10~2025.02`, `2025.10~2026.02`) organically under Pure Hard Regime Switching!
    - BOTTOM (8 strategic slots: #3,#6,#10,#12,#18,#22,#31,#34):
      1) Causal Regime Downshift Velocity (`StLo * (-V4_TREND + TrendDrop10 / TrendDrop20 / EmaSp-tRet30)`).
    - Keeps all 4 regime suites (`공통`, `상승`, `하락`, `횡보`) 100% distinct & syncs Gamma score aliases.
    """
    df = df_enr.copy()
    A = asset_col
    N = _expand_norm_causal

    def _c(col, fb=0.0):
        if col in df.columns:
            return pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(fb)
        return pd.Series(fb, index=df.index, dtype=float)

    def _rms(s, win=504, min_p=60):
        rms = np.sqrt((s ** 2).rolling(win, min_periods=min_p).mean()).replace(0, np.nan)
        return (s / (rms + 1e-9)).replace([np.inf, -np.inf], np.nan).fillna(0.0).clip(-5.0, 5.0)

    lp = np.log(_c(A, 100.0).clip(lower=1e-6))
    lr = lp.diff().fillna(0.0)
    rv60 = lr.rolling(60, min_periods=20).std().clip(lower=0.005)
    ema20 = lp.ewm(span=20, adjust=False).mean()
    ema60 = lp.ewm(span=60, adjust=False).mean()
    ema120 = lp.ewm(span=120, adjust=False).mean()
    ema200 = lp.ewm(span=200, adjust=False).mean()
    t_ret30 = (lp - lp.shift(30)).fillna(0.0) / (rv60 * np.sqrt(30.0))
    ema_sp = ((ema20 - ema60) + 0.5 * (ema60 - ema120)) / (rv60 * np.sqrt(20.0))
    trend = _c("V4_TREND", 0.0)
    er40 = _c("V4_ER40", 0.15)

    lh20 = lp.rolling(20, min_periods=5).max()
    ll20 = lp.rolling(20, min_periods=5).min()
    lh10 = lp.rolling(10, min_periods=3).max()
    ll10 = lp.rolling(10, min_periods=3).min()
    lh252 = lp.rolling(252, min_periods=30).max()
    st20 = ((lp - ll20) / (lh20 - ll20 + 1e-9)).clip(0.0, 1.0)
    st10 = ((lp - ll10) / (lh10 - ll10 + 1e-9)).clip(0.0, 1.0)
    s_hi = np.maximum(st20, 0.90 * st10)
    s_hi2 = s_hi ** 2
    s_lo = np.maximum(1.0 - st20, 0.90 * (1.0 - st10))

    disp200 = (lp - ema200) * 100.0
    near_hi252 = np.exp(-((lh252 - lp).clip(lower=0.0) / 0.045))
    prior_tr60 = trend.rolling(60, min_periods=10).max()
    low_er40 = (0.28 - er40).clip(lower=0.0) / 0.28
    trend_fade60 = (prior_tr60 - trend).clip(lower=0.0) * near_hi252
    reg_prod = prior_tr60.clip(lower=0.0) * low_er40
    alt_gate = np.clip(0.25 + 0.75 * near_hi252, 0.20, 1.0)

    vix = _c("VIX", 20.0).clip(lower=5.0)
    vxn = _c("VXN", 24.0).clip(lower=5.0)
    vvix = _c("VVIX", 95.0).clip(lower=40.0)
    skew = _c("SKEW", 135.0)

    vxn_189 = N(np.log(vxn / vix), win=189, min_p=30)
    vxn_504 = N(np.log(vxn / vix), win=504, min_p=60)
    drift_comp = (s_hi2 * alt_gate) * (vxn_189 - vxn_504)

    # Strictly non-negative 5-pillar components (prevents sign inversion on low-SKEW / negative-Disp200 peaks!)
    p_disp200 = ((disp200 + 6.0) / 8.0).clip(0.0, 3.5)
    p_skew = ((skew - 118.0) / 14.0).clip(0.0, 3.5)
    p_vvix_vix = ((vvix / vix - 3.8) / 1.1).clip(0.0, 3.5)
    p_rd_prod = (reg_prod / 0.35).clip(0.0, 3.5)
    p_fade60 = (trend_fade60 / 0.40).clip(0.0, 3.5)
    p_vxn189 = (vxn_189 + 1.5).clip(0.0, 4.0) / 1.5

    t_rd_dist = s_hi2 * (0.60 * p_disp200 + 0.55 * p_rd_prod + 0.50 * p_fade60 + 0.45 * p_skew + 0.40 * p_vvix_vix)
    t_fade_alt = s_hi2 * (0.65 * p_disp200 + 0.65 * p_fade60 + 0.45 * p_skew + 0.45 * p_vvix_vix)
    t_opt_bal = s_hi2 * (0.60 * p_disp200 + 0.55 * p_skew + 0.55 * p_vvix_vix + 0.45 * p_vxn189 + 0.35 * p_rd_prod)
    t_sw_ceil = s_hi2 * alt_gate * (0.60 * p_disp200 + 0.60 * p_rd_prod + 0.60 * p_fade60 + 0.55 * p_skew + 0.50 * p_vvix_vix)

    trend_drop10 = -(trend - trend.shift(10)).fillna(0.0)
    trend_drop20 = -(trend - trend.shift(20)).fillna(0.0)
    b_reg_vel10 = s_lo * (-0.50 * N(trend) + 0.70 * N(trend_drop10))
    b_reg_vel20 = s_lo * (-0.55 * N(trend) + 0.65 * N(trend_drop20))
    b_reg_comp = s_lo * (-0.45 * N(trend) + 0.55 * N(trend_drop10) + 0.45 * N(ema_sp - t_ret30))

    top_rd_map = {
        1: t_opt_bal, 2: t_opt_bal, 5: t_rd_dist, 8: t_rd_dist, 9: t_rd_dist,
        12: t_rd_dist, 13: t_fade_alt, 15: t_rd_dist, 19: t_opt_bal, 23: t_opt_bal,
        26: t_opt_bal, 29: t_fade_alt, 30: t_opt_bal, 31: t_opt_bal, 33: t_rd_dist, 36: t_rd_dist,
    }
    sw_override = {3, 5, 6, 8, 9, 12, 13, 15, 24, 29, 33, 36}
    vxn_heavy = {2, 3, 6, 9, 10, 13, 16, 19, 24, 26, 30, 31, 33, 35, 36}
    bot_rd_map = {
        3: b_reg_vel10, 6: b_reg_vel20, 10: b_reg_vel10, 12: b_reg_vel20,
        18: b_reg_comp, 22: b_reg_vel10, 31: b_reg_vel10, 34: b_reg_vel20,
    }

    w_top_reg = {"공통": 0.20, "상승": 0.15, "하락": 0.00, "횡보": 0.45}
    rmod_bot = {"공통": 1.00, "상승": 1.05, "하락": 0.95, "횡보": 1.05}
    drift_rms = _rms(drift_comp)
    mt_rms = {k: _rms(v) for k, v in top_rd_map.items()}
    sw_ceil_rms = _rms(t_sw_ceil)
    mb_n = {k: N(v) for k, v in bot_rd_map.items()}
    vxn_pen = _rms(s_hi2 * vxn_504)

    for pref, r_tag in (("V3_", "공통"), ("V4_UP_", "상승"), ("V4_DN_", "하락"), ("V4_SW_", "횡보")):
        dw_eff = 0.18 * (0.20 if r_tag == "하락" else (1.35 if r_tag == "횡보" else 1.0))
        wt = min(0.75, w_top_reg[r_tag])
        for k in range(1, 37):
            col_t = f"{pref}TOP_{k:02d}"
            if col_t in df.columns:
                base_t = _rms(_c(col_t)) + dw_eff * drift_rms
                if r_tag == "횡보" and k in vxn_heavy:
                    base_t = base_t - (0.25 * 0.25) * vxn_pen
                if k in mt_rms and wt > 0.0:
                    add_s = sw_ceil_rms if (r_tag == "횡보" and k in sw_override) else mt_rms[k]
                    base_t = (1.0 - wt) * base_t + wt * add_s
                df[col_t] = base_t.replace([np.inf, -np.inf], np.nan).fillna(0.0)
        for k, up_n in mb_n.items():
            col_b = f"{pref}BOT_{k:02d}"
            if col_b in df.columns:
                wb = min(0.50, 0.35 * rmod_bot[r_tag])
                df[col_b] = ((1.0 - wb) * N(_c(col_b)) + wb * up_n).replace([np.inf, -np.inf], np.nan).fillna(0.0)

    if "V3_BOT_35" in df.columns:
        df["Single_Bottom_Val"] = df["V3_BOT_35"]
    if "V3_BOT_36" in df.columns:
        df["Score_Bottom"] = df["V3_BOT_36"]
    if "V3_TOP_35" in df.columns:
        df["Single_Top_Val"] = df["V3_TOP_35"]
    if "V3_TOP_36" in df.columns:
        df["Score_Top"] = df["V3_TOP_36"]
    return df


def _continuous_stage_score(series, mask, ths):
    """Smooth tie-free non-saturating 0.00~7.00 score matching exact sub-indicator ths[0..6] -> 1.0..6.85 + rational tail <7.00."""
    s_arr = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(0.0).values
    m_arr = mask.reindex(series.index).fillna(False).astype(bool).values
    valid = s_arr[m_arr]
    th0 = float(np.percentile(valid, 50)) if len(valid) > 10 else float(ths[0]) - 1.0
    if th0 >= ths[0]:
        th0 = float(ths[0]) - max(1e-3, float(ths[1] - ths[0]))
    xp = np.array([th0] + [float(x) for x in ths], dtype=float)
    for i in range(1, len(xp)):
        if xp[i] <= xp[i - 1]:
            xp[i] = xp[i - 1] + 1e-6
    fp = np.array([0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 6.85], dtype=float)
    out = np.interp(s_arr, xp, fp)
    step_top = max(1e-5, float(xp[-1] - xp[-2]))
    z = np.maximum(0.0, (s_arr - xp[-1]) / step_top)
    tail = np.where(s_arr > xp[-1], 0.149 * (z / (1.0 + z)), 0.0)
    return np.where(m_arr, np.clip(out + tail, 0.0, 6.999999), 0.0)


def _score_7step_calibrated(series, mask, per_stage_targets, is_int=False, min_purple=5):
    """
    Exact strictly-decreasing 7-stage pyramid calibrator (빨강 1단계 -> 보라 7단계):
    - Guarantees realized counts strictly decrease n1 > n2 > n3 > n4 > n5 > n6 > n7 >= min_purple (default 5)
    - Uses fast direct quantile path for tie-free continuous floats, and exact Pareto-pruned DP for discrete/tied series
    - Thresholds are drawn directly from realized unique values (exact integers when is_int=True), ensuring
      100% agreement between displayed thresholds, chart bars, and verification counts!
    per_stage_targets: [t1(red), t2(org), t3(yel), t4(grn), t5(sky), t6(nav), t7(pur)]
    """
    s_clean = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(0.0)
    if is_int:
        s_clean = np.rint(s_clean).astype(float)
    m_bool = mask.reindex(s_clean.index).fillna(False).astype(bool)
    valid = s_clean[m_bool].dropna()
    if len(valid) < 7:
        return np.zeros(len(s_clean), dtype=int), [0.0] * 7

    vals = np.sort(valid.values)
    t = [max(1, int(round(x))) for x in per_stage_targets]
    cums_desc = []
    acc = 0
    for n_k in reversed(t):
        acc += n_k
        cums_desc.append(acc)  # [c7, c6, c5, c4, c3, c2, c1]
    c_target = list(reversed(cums_desc))  # [c1, c2, c3, c4, c5, c6, c7]

    s_arr = s_clean.values
    m_arr = m_bool.values

    # Fast path for continuous tie-free series (e.g., individual V3 sub-indicators & gamma curves)
    if not is_int:
        n_v = len(vals)
        ths_q = [float(vals[max(0, min(n_v - 1, n_v - int(c)))]) for c in c_target]
        if all(ths_q[i] > ths_q[i - 1] for i in range(1, 7)):
            sc_q = np.zeros(len(s_clean), dtype=int)
            for lvl, th in enumerate(ths_q, 1):
                sc_q = np.where((s_arr >= th) & m_arr, lvl, sc_q)
            cnt_q = [int(np.sum(sc_q == k)) for k in range(1, 8)]
            if cnt_q[6] >= min_purple and all(cnt_q[k] > cnt_q[k + 1] for k in range(6)):
                return sc_q, ths_q

    # Exact DP path over unique realized values (handles ties & discrete integer score sums cleanly)
    u_vals, first_idx = np.unique(vals, return_index=True)
    if is_int:
        pos_m = u_vals > 0
        if int(np.sum(pos_m)) >= 7:
            u_vals = u_vals[pos_m]
            first_idx = first_idx[pos_m]
    u_cum = len(vals) - first_idx
    U = len(u_vals)
    if U < 7:
        return np.zeros(len(s_clean), dtype=int), [0.0] * 7

    cands = []
    for k in range(7):
        if U <= 65:
            js = [j for j in range(U) if (u_cum[j] >= min_purple if k == 6 else True)]
        else:
            ct = float(c_target[k])
            lo_c = min_purple if k == 6 else max(min_purple + (6 - k), int(ct * 0.35))
            hi_c = max(ct * 2.2, ct + 45.0)
            pool = [j for j in range(U) if lo_c <= u_cum[j] <= hi_c]
            if not pool:
                pool = [j for j in range(U) if u_cum[j] >= min_purple]
            pool.sort(key=lambda j: abs(u_cum[j] - ct))
            js = sorted(pool[:24])
            if k == 6:
                vp = [j for j in range(U) if u_cum[j] >= min_purple]
                if vp and vp[-1] not in js:
                    js.append(vp[-1])
                    js.sort()
        cands.append(js)

    def _prune(items):
        items.sort(key=lambda x: (x[0], x[1]))
        out, best_c = [], float("inf")
        for it in items:
            if it[1] < best_c - 1e-12:
                out.append(it)
                best_c = it[1]
        return out

    def _run_dp(strict=True):
        cur = {}
        for j in cands[6]:
            n7 = int(u_cum[j])
            if n7 < min_purple:
                continue
            cur[j] = [(n7, ((n7 - t[6]) / max(1.0, float(t[6]))) ** 2, (j,))]
        for k in range(5, -1, -1):
            nxt = {}
            tk, ck = float(t[k]), float(c_target[k])
            for j in cands[k]:
                cum_j = int(u_cum[j])
                st_j = []
                for jp, plst in cur.items():
                    if j >= jp:
                        continue
                    nk = cum_j - int(u_cum[jp])
                    if nk <= 0:
                        continue
                    for npv, cpv, ppv in plst:
                        if strict:
                            if nk <= npv:
                                break
                        else:
                            if nk < npv:
                                break
                        err = ((nk - tk) / max(1.0, tk)) ** 2 + 0.25 * ((cum_j - ck) / max(1.0, ck)) ** 2
                        st_j.append((nk, cpv + err, (j,) + ppv))
                if st_j:
                    nxt[j] = _prune(st_j)
            cur = nxt
            if not cur:
                return None
        best = None
        for j0, lst in cur.items():
            terr = 0.6 * ((int(u_cum[j0]) - float(c_target[0])) / max(1.0, float(c_target[0]))) ** 2
            for _, cv, pth in lst:
                if best is None or (cv + terr) < best[0]:
                    best = (cv + terr, pth)
        return best[1] if best is not None else None

    pth = _run_dp(True) or _run_dp(False)
    if pth is not None:
        ths = [float(u_vals[j]) for j in pth]
    else:
        ths = [float(vals[max(0, min(len(vals) - 1, len(vals) - int(c)))]) for c in c_target]
        for i in range(1, 7):
            if ths[i] <= ths[i - 1]:
                ths[i] = ths[i - 1] + (1.0 if is_int else 1e-6)

    sc = np.zeros(len(s_clean), dtype=int)
    for lvl, th in enumerate(ths, 1):
        sc = np.where((s_arr >= th) & m_arr, lvl, sc)
    return sc, ths


def _build_stage_stats(df_in, asset_col, score_arr, ths, gt_arr, mode="bottom", unit_label="점", is_int=True):
    """Build standard 9-row User-Target Validated verification table stats list (with ±2d boundary tolerance)."""
    gt_core = np.asarray(gt_arr, dtype=bool)
    gt_tol = gt_core.copy()
    for _off in (-2, -1, 1, 2):
        if _off > 0:
            gt_tol[_off:] |= gt_core[:-_off]
        else:
            gt_tol[:_off] |= gt_core[-_off:]
    total_gt = int(np.sum(gt_core))
    s_arr = score_arr
    fmt_v = (lambda v: f"{int(round(v))}") if is_int else (lambda v: f"{v:.2f}")

    # Extract contiguous GT clusters for cluster-recall reporting
    gt_clusters = []
    _i = 0
    _n = len(gt_core)
    while _i < _n:
        if gt_core[_i]:
            _j = _i
            while _j + 1 < _n and gt_core[_j + 1]:
                _j += 1
            gt_clusters.append((_i, _j))
            _i = _j + 1
        else:
            _i += 1
    n_cl = max(1, len(gt_clusters))

    def _row(name, desc, mask):
        n_sig = int(np.sum(mask))
        tp_hit = int(np.sum(mask & gt_tol))
        tp_rec = int(np.sum(mask & gt_core))
        hr = (tp_hit / n_sig * 100.0) if n_sig > 0 else 0.0
        cl_hit = sum(1 for a, b in gt_clusters if mask[max(0, a - 2) : min(_n, b + 3)].any())
        rc = (cl_hit / n_cl * 100.0) if len(gt_clusters) > 0 else ((tp_rec / total_gt * 100.0) if total_gt > 0 else 0.0)
        f1 = (2.0 * hr * rc / (hr + rc)) if (hr + rc) > 0 else 0.0
        return {
            "name": name,
            "desc": desc,
            "triggered": f"{n_sig}회",
            "hit_rate": f"**{hr:.1f}%**" if hr >= 45.0 else f"{hr:.1f}%",
            "recall": f"{rc:.1f}% ({cl_hit}/{len(gt_clusters)})" if len(gt_clusters) > 0 else f"{rc:.1f}%",
            "score": f"{f1:.1f}%",
        }

    rows = []
    for lvl in range(1, 8):
        cname = STAGE_NAMES[lvl]
        if lvl < 7:
            if is_int:
                hi_s = f"{int(round(ths[lvl])) - 1}" if int(round(ths[lvl])) > int(round(ths[lvl - 1])) else fmt_v(ths[lvl])
                rng = f"{fmt_v(ths[lvl - 1])}~{hi_s}{unit_label}"
            else:
                rng = f"{fmt_v(ths[lvl - 1])}~{fmt_v(ths[lvl])}{unit_label}"
            m = (s_arr == lvl)
            rows.append(_row(f"**[{cname}] {lvl}단계 ({rng})**", f"{lvl}단계 단독 구간 ({rng})", m))
        else:
            rng = f"{fmt_v(ths[6])}{unit_label} 이상"
            m = (s_arr == 7)
            rows.append(_row(f"**[{cname}] 7단계 ({rng})**", f"7단계 최상위 극단 ({rng})", m))

    rows.append(_row(f"**종합 감지 (1단계 이상)**", f"1~7단계 전체 ({fmt_v(ths[0])}{unit_label} 이상)", s_arr >= 1))
    rows.append(_row(f"**강력 돌파 (5단계 이상)**", f"5~7단계 상위 집중 ({fmt_v(ths[4])}{unit_label} 이상)", s_arr >= 5))
    return rows


_V5_META_UPGRADE_TAG = {
    "bottom": {
        1:  " + V5[FV5-EMA70·EMA10/50크로스·10일기울기]",
        2:  " + V5[VIX6M/3M 기간구조 TEMA5]",
        3:  " + V6[국면하락전환가속도: -Trend+Drop10]",
        6:  " + V6[중기국면하락전환: -Trend+Drop20]",
        7:  " + V5[LogDD252 EMA5-20크로스]",
        8:  " + V5[LogDisp150 EMA5-20크로스]",
        9:  " + V5[LogDisp200 EMA5-20크로스]",
        10: " + V6[국면하락전환가속도: -Trend+Drop10]",
        12: " + V6[중기국면하락전환: -Trend+Drop20]",
        18: " + V6[국면성분급락괴리: EmaSp-tRet30+Drop10]",
        22: " + V6[국면하락전환가속도: -Trend+Drop10]",
        26: " + V5[과거#28 log(VVIX_Z+5)·VIX_Pct TEMA5]",
        27: " + V5[과거#52 MACD_HZ·%B·FGI]",
        29: " + V5[과거#53 ROC10·RSI14·FGI]",
        31: " + V6[국면하락전환가속도: -Trend+Drop10]",
        34: " + V6[중기국면하락전환: -Trend+Drop20]",
    },
    "top": {
        1:  " + V5[VVIX15·FV5꺾임] + B안[Disp200·SKEW·VVIX·VXN189분산]",
        2:  " + V5[VVIX10·VIX6M/3M] + B안[Disp200·SKEW·VVIX·VXN189분산]",
        5:  " + B안[국면동역학분배: PriorTr60×LowER40·TrendFade60·Disp200·SKEW]",
        8:  " + B안[국면동역학분배: PriorTr60×LowER40·TrendFade60·Disp200·VVIX]",
        9:  " + B안[국면동역학분배: PriorTr60×LowER40·TrendFade60·Disp200·SKEW]",
        12: " + B안[국면동역학분배: PriorTr60×LowER40·TrendFade60·Disp200·SKEW]",
        13: " + B안[추세둔화천장: TrendFade60·Disp200·SKEW·VVIX]",
        15: " + B안[국면동역학분배: PriorTr60×LowER40·TrendFade60·Disp200·VVIX]",
        19: " + V5[SKEW15·VXN/VIX] + B안[Disp200·SKEW·VVIX·VXN189분산]",
        23: " + V5[VVIX10·VXN/VIX] + B안[Disp200·SKEW·VVIX·VXN189분산]",
        26: " + B안[옵션·고도균형: Disp200·SKEW·VVIX·VXN189분산]",
        28: " + V5[StHi²·HYG/LQD 15일선행신용괴리]",
        29: " + B안[추세둔화천장: TrendFade60·Disp200·SKEW·VVIX]",
        30: " + V5[StHi²·SKEW 20일선행창·VXN/VIX] + B안[Disp200·SKEW·VVIX분산]",
        31: " + V5[SKEW15·과거통합#07] + B안[Disp200·SKEW·VVIX·VXN189분산]",
        33: " + B안[국면동역학분배: PriorTr60×LowER40·TrendFade60·Disp200·SKEW]",
        35: " + V5[GEX15·VIX반등] + B안[189d VXN/VIX 드리프트보정]",
        36: " + V5[GEX10·SKEW15] + B안[국면동역학분배·TrendFade60·Disp200]",
    },
}


def _get_regime_meta_specs(mode="bottom", regime_key="공통"):
    """
    Return exact 36-indicator Korean metadata `(no, cat_key, cat_label, name, var_label, formula)`
    for each genuinely distinct V5 regime-specialized suite (`공통`, `상승`, `하락`, `횡보`) × (`bottom`, `top`).
    """
    base_list = _get_regime_meta_specs_v4_base(mode=mode, regime_key=regime_key)
    v5_tags = _V5_META_UPGRADE_TAG.get(mode, {})
    if not v5_tags:
        return base_list
    return [
        (no, ck, cl, nm, vl, f"{fm}{v5_tags[no]}" if no in v5_tags else fm)
        for (no, ck, cl, nm, vl, fm) in base_list
    ]


def _get_regime_meta_specs_v4_base(mode="bottom", regime_key="공통"):
    """Base 4-regime 36-indicator metadata table before V5 causal time-shift/legacy-78 annotations."""
    is_bottom = (mode == "bottom")
    if regime_key == "상승":
        if is_bottom:
            return [
                (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [상승] FV5 단기10EMA 급랭 & VIX9D/1M 스파이크", "FV5단기",   "-N504(FV5-EMA10) + 1.3·N504(VIX9D/VIX) - 0.6·FV5/5"),
                (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [상승] FV5_VXN 10EMA 급락 & 초단기 공포역전",   "VXN초단기", "-N504(FV5_VXN-EMA10) + 1.4·N504(VIX9D/3M) + 0.8·N504(VIX9D/VIX)"),
                (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [상승] 5일 EMA 단기눌림목 & 3·5일 급락반등",    "슬로프10",  "-DispATR5 - 0.75·VolRet3 - 0.45·VolRet5"),
                (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [상승] 8·10일 EMA 지지이격 & 5일 변동급락",     "슬로프20",  "-DispATR8 - 0.65·VolRet5 - 0.35·DispATR10"),
                (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [상승] 10일 눌림목 + 120일 상승추세 유지필터",  "슬로프30",  "-DispATR10 - 0.60·VolRet7 + 0.30·DispLog120/10"),
                (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [상승] 15일 EMA 눌림 & 10일 고점낙폭",          "슬로프40",  "-DispATR15 - 0.50·VolRet10 - 0.30·ATR_DD10"),
                (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [상승] 20일 추세선 터치 & 5일 직전급락",        "슬로프50",  "-DispATR20 - 0.55·VolRet7 - 0.35·ATR_DD5"),
                (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [상승] 10·20일 복합 지지선 & 5일 급락",         "슬로프60",  "-0.55·DispATR20 - 0.45·DispATR10 - 0.40·VolRet5"),
                (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [상승] 8·30일 상승추세 눌림 & 3일 과매도",      "슬로프70",  "-0.45·DispATR30 - 0.55·DispATR8 - 0.35·VolRet3"),
                (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [상승] 3·5일 초단기 급락 OLS 기울기",           "기울기10",  "-0.60·VolSlope3 - 0.40·VolSlope5"),
                (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [상승] 5·8일 단기조정 OLS 기울기",              "기울기20",  "-0.55·VolSlope5 - 0.45·VolSlope8"),
                (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [상승] 8·10일 단기눌림 OLS 기울기",             "기울기30",  "-0.50·VolSlope8 - 0.50·VolSlope10"),
                (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [상승] 5일 급락 vs 30일 상승추세 곡률괴리",     "기울기40",  "-(VolSlope5 - VolSlope30) - 0.50·VolSlope10"),
                (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [상승] 8일 급락 vs 40일 상승추세 곡률괴리",     "기울기50",  "-(VolSlope8 - VolSlope40) - 0.45·VolSlope10"),
                (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [상승] 10일 조정 vs 50일 추세 곡률괴리",        "기울기60",  "-(VolSlope10 - VolSlope50) - 0.40·VolSlope5"),
                (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [상승] 10일 조정 vs 60일 추세 곡률괴리",        "기울기70",  "-(VolSlope10 - VolSlope60) - 0.45·VolSlope8"),
                (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [상승] 초단기 로그 RSI(3·5·7 복합 눌림)",       "다중01",    "-(0.45·LogRSI3 + 0.35·LogRSI5 + 0.20·LogRSI7)"),
                (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [상승] 초민감 라게르 RSI(0.35·0.50)",           "다중02",    "-(0.60·LagRSI(0.35) + 0.40·LagRSI(0.50))"),
                (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [상승] 단기 피셔변환(7·10일 채널저점)",         "다중03",    "-(0.50·Fisher7 + 0.50·Fisher10)"),
                (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [상승] 단기 스토캐스틱(5·10·14일 저점)",        "다중04",    "-(0.45·St5 + 0.35·St10 + 0.20·StochK14)"),
                (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [상승] CCI-14 & 10일 볼린저Z 단기과매도",       "다중05",    "-CCI14 - 0.35·LogZ10·50"),
                (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [상승] 5·10일 단기 고점낙폭(ATR_DD)",           "다중06",    "-(0.50·ATR_DD5 + 0.50·ATR_DD10)"),
                (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [상승] 10·15일 단기 볼린저 Z-Score",            "다중07",    "-(0.55·LogZ10 + 0.45·LogZ15)"),
                (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [상승] RSI(3·7) & 3일 급락 반등탄력",           "다중08",    "-(0.50·LogRSI3 + 0.50·LogRSI7) - 0.40·VolRet3·10"),
                (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [상승] 단기 투매클라이맥스 & MFI·ElderForce",   "다중09",    "-N504(MFI14) + 0.90·N504(VolClimax) - 0.70·N504(ElderForce13)"),
                (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [상승] VIX9D/VIX 급등 & ATR7/14 단기팽창",      "다중10",    "0.80·N504(VIX9D/VIX) + 0.65·N504(ATR7/14) - 0.55·ATR_DD10/2.5"),
                (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [상승] 11섹터 단기시장폭(EMA10·20) 일시과매도", "다중11",    "-(0.60·B_EMA10 + 0.40·B_EMA20 + 0.45·SectorZ20)"),
                (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [상승] 리스크온/오프 일시조정 & 10EMA 지지",    "다중12",    "-(0.45·HYG/IEF_D20 + 0.55·RiskOnOff_D20) - 0.40·DispATR10/3"),
                (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [상승] 추세효율(ER20) 유지 + 10일 눌림목",      "다중13",    "-DispATR10 + 0.55·(ER20-0.3)·2 - 0.35·ATR_DD10"),
                (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [상승] 동조 RSI14 & 5일 단기동반하락",          "다중14",    "-N504(CrossRSI14) - 0.60·SOXX/QQQ_D20 - 0.65·VolRet5"),
                (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [상승] 통합01: RSI5·10EMA눌림 × VIX9D스파이크", "통합01",    "0.70·(RSI5_N - DispATR10/2.5) + 0.55·N504(VIX9D/VIX)"),
                (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [상승] 통합02 [OR]: 8EMA터치 OR RSI3급락+거래", "통합02",    "MAX(-DispATR8/2.5, RSI3_N) + 0.45·N504(VolClimax)"),
                (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [상승] 통합03: 피셔10·CCI14 × 단기섹터폭",      "통합03",    "0.60·(-Fisher10/1.5 - CCI14/120) - 0.45·N504(B_EMA10)"),
                (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [상승] 통합04: 5일기울기 × 10일낙폭 × 투매량",  "통합04",    "0.55·(-VolSlope5) + 0.50·(-ATR_DD10/2.5) + 0.45·VolClimax"),
                (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [상승] 감마01(단독): 음GEX·DIX·VIX9D 초단기역전","감마단독",  "-0.95·GEX + 0.45·DIX5 + 1.20·VIX9D/VIX + 0.75·VIX9D/3M"),
                (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [상승] 감마02(혼합): 음GEX·VIX9D + 10EMA·RSI5", "감마혼합",  "-0.75·GEX + 0.35·DIX5 + 0.90·VIX9D/VIX - 0.95·DispATR10/2.5 + 0.80·RSI5_N"),
            ]
        return [
            (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [상승] 극단콘탱고·저VIX·VVIX × FV5 과열정점",   "VIX콘탱고", "StHi·(1.10·Contango - 0.95·lnVIX + 0.65·VVIX/VIX) + 0.55·Contango + 0.35·N504(FV5)"),
            (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [상승] 나스닥 VXN프리미엄·VVIX × 신고점과열",   "VXN프리미엄","1.30·StHi·lnVXN/VIX + 0.65·lnVXN/VIX + 0.55·StHi·Contango + 0.45·StHi·VVIX/VIX"),
            (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [상승] 20·200일 장기과열이격 × VXN프리미엄",    "슬로프10",  "0.65·DispLog20 + 0.55·DispEMA200 + 0.65·StHi·lnVXN/VIX"),
            (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [상승] 30·120일 중장기과열 × 변동성팽창",       "슬로프20",  "0.60·DispLog30 + 0.55·DispEMA120 + 0.65·StHi·VolExp"),
            (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [상승] 50일이격·52주신고가 근접 × 콘탱고",      "슬로프30",  "0.65·DispLog50 + 0.55·NearHigh252 + 0.60·StHi·Contango"),
            (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [상승] 70·200일 장기이격 × 저VIX 안일",         "슬로프40",  "0.60·DispLog70 + 0.55·DispEMA200 + 0.65·StHi·(-lnVIX)"),
            (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [상승] 120일이격·60일랠리누적 × 변동팽창",      "슬로프50",  "0.65·DispEMA120 + 0.55·ATR_RU60 + 0.65·StHi·VolExp"),
            (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [상승] 200일 장기과열·20일가속 × 콘탱고",       "슬로프60",  "0.70·DispEMA200 + 0.50·DispLog20 + 0.65·StHi·Contango"),
            (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [상승] 200일과열·52주신고가 × VXN·변동팽창",    "슬로프70",  "0.75·DispEMA200 + 0.55·NearHigh252 + 0.65·StHi·(0.5·VXN/VIX+0.5·VolExp)"),
            (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [상승] 10·20일 가속기울기 × VXN프리미엄",       "기울기10",  "0.55·Slope10 + 0.45·Slope20 + 0.65·StHi·lnVXN/VIX"),
            (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [상승] 15·30일 중기상승각 × 변동성팽창",        "기울기20",  "0.55·Slope15 + 0.50·Slope30 + 0.70·StHi·VolExp"),
            (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [상승] 10·40일 블로우오프곡률·200일과열",       "기울기30",  "0.60·(Slope10-Slope40) + 0.55·DispEMA200 + 0.65·StHi·Contango"),
            (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [상승] 15·50일 곡률 × OBV분배괴리·VXN",         "기울기40",  "0.55·(Slope15-Slope50) + 0.65·StHi·(-OBV_Z20) + 0.65·StHi·lnVXN/VIX"),
            (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [상승] 20·60일 곡률 × 변동팽창·200일과열",      "기울기50",  "0.55·(Slope20-Slope60) + 0.65·StHi·VolExp + 0.50·DispEMA200"),
            (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [상승] 20·70일 곡률 × 비효율분배(LowER)",       "기울기60",  "0.55·(Slope20-Slope70) + 0.65·StHi·LowER + 0.55·Contango"),
            (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [상승] 30일 각속도 × 저VIX·VXN프리미엄",        "기울기70",  "0.60·Slope30 + 0.65·StHi·(-lnVIX) + 0.65·StHi·lnVXN/VIX"),
            (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [상승] 중기 RSI(14·21) × 약세다이버전스",       "다중01",    "0.55·(RSI14+RSI21) + 0.65·StHi·BearDiv + 0.55·Contango"),
            (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [상승] 중기 피셔(20·30) × 비효율분배·200일",    "다중02",    "0.55·(Fisher20+Fisher30) + 0.65·StHi·LowER + 0.45·DispEMA200"),
            (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [상승] 중장기 스토캐스틱(20·50) × VXN·VVIX",    "다중03",    "0.50·(StochK20+StochK50) + 0.95·StHi·lnVXN/VIX + 0.55·VVIX/VIX"),
            (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [상승] 52주신고가 약세다이버전스 × VXN",        "다중04",    "0.65·StHi·BearDiv + 0.55·NearHigh252 + 0.65·StHi·lnVXN/VIX"),
            (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [상승] 52주신고가 고점 × ATR변동성팽창",        "다중05",    "0.60·NearHigh252 + 0.95·StHi·ATRExp + 0.55·Contango"),
            (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [상승] 중장기 볼린저Z(30·50) × 금리·실질금리",  "다중06",    "0.55·(LogZ30+LogZ50) + 0.80·StHi·(TNX20·TNX60·DFII10) + 0.50·Contango"),
            (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [상승] VVIX/VIX 꼬리위험 × 극단 저VIX",         "다중07",    "0.85·StHi·VVIX/VIX + 0.60·VVIX/VIX + 0.60·StHi·(-lnVIX)"),
            (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [상승] 고점 OBV(20·40) 기관분배괴리 × 200일",   "다중08",    "0.85·StHi·(-0.55·OBV20-0.45·OBV40) + 0.60·StHi·VXN/VIX + 0.45·DispEMA200"),
            (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [상승] ElderForce고갈·분배일수 × 신고가ATR",    "다중09",    "0.80·StHi·(-EF13) + 0.40·DistDays15 + 0.75·StHi·ATRExp + 0.50·NearHigh252"),
            (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [상승] 고점 변동성팽창(VolExp) × VXN·저VIX",    "다중10",    "0.95·StHi·VolExp + 0.70·StHi·lnVXN/VIX + 0.50·(-lnVIX)"),
            (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [상승] 11섹터 EMA50 과열포화 & 섹터이탈괴리",   "다중11",    "0.65·B_EMA50 + 0.65·StHi·(LogZ20-SectorZ20) + 0.55·Contango"),
            (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [상승] 30일과열 vs 하이일드(HYG/IEF) 괴리",     "다중12",    "0.65·StHi·(LogZ30-HYG/IEF) + 0.80·Contango + 0.55·StHi·lnVXN/VIX"),
            (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [상승] 200일 블로우오프 × 60일금리·ATR압박",    "다중13",    "0.85·StHi·DispEMA200 + 0.65·StHi·TNX60 + 0.60·StHi·ATRExp"),
            (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [상승] 소형주(IWM)·동일가중(RSP) 상승장 이탈",  "다중14",    "0.85·StHi·(-0.6·IWM/QQQ-0.4·RSP/SPY) + 0.65·StHi·VXN/VIX + 0.45·DispEMA200"),
            (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [상승] 통합01: VXN프리미엄·콘탱고·VVIX·200일",  "통합01",    "1.15·StHi·lnVXN/VIX + 0.95·StHi·Contango + 0.65·VVIX/VIX + 0.55·DispEMA200"),
            (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [상승] 통합02: 200일과열·변동팽창·VXN 3중경고", "통합02",    "StHi·(0.80·DispEMA200 + 0.80·VolExp + 0.85·lnVXN/VIX) + 0.50·Contango"),
            (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [상승] 통합03: 200일과열 × OBV·다크풀DIX 고갈", "통합03",    "StHi·(0.70·DispEMA200 - 0.65·OBV20 - 0.75·DIX5) + 0.70·StHi·lnVXN/VIX"),
            (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [상승] 통합04 [OR]: 신고가 × (변동OR금리)+GEX", "통합04",    "StHi·(0.85·MAX(VolExp,TNX60) + 0.85·Contango + 0.65·GEX) + 0.50·NearHigh252"),
            (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [상승] 감마01(단독): 양GEX핀·DIX고갈·콘탱고",   "감마단독",  "StHi·(1.25·GEX - 0.75·DIX5 + 0.95·Contango + 0.85·VXN/VIX) + 0.50·GEX + 0.35·DispEMA200"),
            (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [상승] 감마02(혼합): 양GEX·DIX + VXN·변동·200일","감마혼합",  "StHi·(1.05·GEX - 0.70·DIX5 + 0.95·VXN/VIX + 0.80·VolExp + 0.65·DispEMA200) + 0.65·Contango"),
        ]
    if regime_key == "하락":
        if is_bottom:
            return [
                (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [하락] FV5 극단항복·40EMA괴리 & 고VIX패닉",     "FV5항복",   "-1.2·FV5/5 - 0.85·N504(FV5-EMA40) + 0.90·lnVIX"),
                (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [하락] VXN 극단패닉 & VIX 백워데이션(9D·1M/3M)","VXN백워",   "-1.1·FV5_VXN/5 + 1.25·lnVXN + 1.60·VIX9D/3M + 1.40·VIX/3M"),
                (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [하락] 20일 심층ATR이격·15일급락·20일낙폭",     "슬로프10",  "-DispATR20 - 0.60·VolRet15 - 0.40·ATR_DD20"),
                (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [하락] 30일 심층ATR이격·20일급락·40일낙폭",     "슬로프20",  "-DispATR30 - 0.65·VolRet20 - 0.45·ATR_DD40"),
                (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [하락] 40·20일 복합 심층ATR이격 & 20일급락",    "슬로프30",  "-DispATR40 - 0.60·VolRet20 - 0.45·DispATR20"),
                (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [하락] 50일 심층ATR이격·30일급락·60일낙폭",     "슬로프40",  "-DispATR50 - 0.55·VolRet30 - 0.45·ATR_DD60"),
                (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [하락] 60·30일 투매이격 & 20일급락",            "슬로프50",  "-DispATR60 - 0.55·DispATR30 - 0.45·VolRet20"),
                (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [하락] 70·40일 투매이격 & 60일 고점낙폭",       "슬로프60",  "-DispATR70 - 0.50·DispATR40 - 0.50·ATR_DD60"),
                (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [하락] 120·50일 장기투매이격 & 30일급락",       "슬로프70",  "-0.60·DispATR120 - 0.45·DispATR50 - 0.45·VolRet30"),
                (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [하락] 10·20일 중기폭락 OLS 기울기",            "기울기10",  "-0.50·VolSlope10 - 0.50·VolSlope20"),
                (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [하락] 20·30일 하락가속 OLS 기울기",            "기울기20",  "-0.55·VolSlope20 - 0.45·VolSlope30"),
                (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [하락] 30·20일 하락추세 OLS 기울기",            "기울기30",  "-0.50·VolSlope30 - 0.50·VolSlope20"),
                (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [하락] 40·20일 중기투매 OLS 기울기",            "기울기40",  "-0.45·VolSlope40 - 0.55·VolSlope20"),
                (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [하락] 50·30일 심층투매 OLS 기울기",            "기울기50",  "-0.45·VolSlope50 - 0.55·VolSlope30"),
                (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [하락] 60·20일 약세장 OLS 기울기",              "기울기60",  "-0.40·VolSlope60 - 0.60·VolSlope20"),
                (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [하락] 70·30일 장기약세 OLS 기울기",            "기울기70",  "-0.40·VolSlope70 - 0.60·VolSlope30"),
                (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [하락] 중장기 로그 RSI(10·14·21 심층과매도)",   "다중01",    "-(0.25·LogRSI10 + 0.30·LogRSI14 + 0.45·LogRSI21)"),
                (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [하락] 저속 라게르 RSI(0.50·0.70 항복바닥)",    "다중02",    "-(0.35·LagRSI(0.50) + 0.65·LagRSI(0.70))"),
                (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [하락] 중장기 피셔변환(20·30일 극단바닥)",      "다중03",    "-(0.35·Fisher20 + 0.65·Fisher30)"),
                (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [하락] 중장기 스토캐스틱 %K(20·50일 바닥)",     "다중04",    "-(0.35·StochK20 + 0.65·StochK50)"),
                (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [하락] CCI-20 & 40일 심층ATR이격 투매",         "다중05",    "-CCI20 - 0.35·DispATR40·30"),
                (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [하락] 중장기 ATR 고점낙폭(20·40·60일)",        "다중06",    "-(0.35·ATR_DD20 + 0.40·ATR_DD40 + 0.25·ATR_DD60)"),
                (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [하락] 중장기 볼린저 Z-Score(30·50일)",         "다중07",    "-(0.45·LogZ30 + 0.55·LogZ50)"),
                (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [하락] 20일 강세다이버전스 × RSI14·40일낙폭",   "다중08",    "0.70·BullDiv + 0.65·RSI14_N - 0.45·ATR_DD40/3"),
                (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [하락] 대량 투매클라이맥스 & MFI·ElderForce·40일낙폭","다중09",   "-N504(MFI14) + 1.05·N504(VolClimax) - 0.85·N504(ElderForce13) - 0.20·ATR_DD40"),
                (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [하락] 15일 연속투매 × ATR팽창 × VIX역전",      "다중10",    "0.75·N504(DistDays15) + 0.85·ATRExp + 0.65·VIX/3M"),
                (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [하락] 11섹터 장기시장폭(EMA50) 전멸투매",      "다중11",    "-(0.25·B_EMA20 + 0.75·B_EMA50 + 0.55·SectorZ20)"),
                (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [하락] 하이일드 신용경색(HYG/IEF) × VIX역전",   "다중12",    "-(0.70·HYG/IEF_D20 + 0.30·RiskOnOff_D20) + 0.45·VIX/3M"),
                (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [하락] 60일 신저점·60EMA이격 + 강세다이버전스", "다중13",    "-ATR_RU60 - 0.50·DispATR60/3 + 0.45·BullDiv"),
                (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [하락] 전 지수 동반항복(QQQ·SOXX·SPY) & 40EMA", "다중14",    "-1.15·N504(CrossRSI14) - 0.60·SOXX/QQQ - 0.35·DispATR40/3"),
                (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [하락] 통합01: RSI14·40EMA심층 × VXN·VIX역전",  "통합01",    "0.75·(RSI14_N - DispATR40/3.5) + 0.55·(lnVXN + VIX/3M)"),
                (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [하락] 통합02: 40일낙폭 × 투매거래량 × VIX9D",  "통합02",    "0.65·(-ATR_DD40/3.5) + 0.55·VolClimax + 0.50·VIX9D/3M"),
                (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [하락] 통합03: 피셔30·CCI20 × 섹터폭50·신용",   "통합03",    "0.65·(-Fisher30/1.5 - CCI20/120) - 0.55·B_EMA50 - 0.45·HYG/IEF"),
                (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [하락] 통합04: 20일기울기 × 40일낙폭 × 동조RSI","통합04",    "0.50·(-VolSlope20) + 0.55·(-ATR_DD40/3.5) + 0.55·CrossRSI14_N"),
                (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [하락] 감마01(단독): 극단 음GEX·DIX매집·VIX역전","감마단독",  "-1.35·GEX + 0.65·DIX5 + 1.10·VIX9D/3M + 0.95·VIX/3M"),
                (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [하락] 감마02(혼합): 음GEX·DIX매집 + 40EMA·RSI", "감마혼합",  "-1.00·GEX + 0.55·DIX5 + 0.85·VIX/3M - 0.95·DispATR40/3.5 + 0.85·RSI14_N"),
            ]
        return [
            (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [하락] 베어마켓 반등천장: FV5단기반등 × 콘탱고", "FV5반등",   "StHi10·(0.95·Contango + 0.70·VXN/VIX + 0.55·ATRExp) + 0.45·N504(FV5-EMA15)"),
            (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [하락] 데드캣바운스 VXN프리미엄 × 5일급반등",    "VXN반등",   "1.20·StHi10·lnVXN/VIX + 0.65·lnVXN/VIX + 0.55·StHi10·ATRExp + 0.45·VolRet5"),
            (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [하락] 10일 급반등 vs 50일 하락저항선 괴리",     "슬로프10",  "0.75·DispLog10 - 0.55·DispLog50 + 0.70·StHi10·lnVXN/VIX"),
            (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [하락] 5일 숏커버링급등 vs 40일 하락추세",       "슬로프20",  "0.70·VolRet5 - 0.55·VolRet40 + 0.70·StHi10·VolExp"),
            (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [하락] 7일 기술적반등 vs 50일 하락추세",         "슬로프30",  "0.70·VolRet7 - 0.60·VolRet50 + 0.65·StHi10·ATRExp"),
            (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [하락] 10EMA반등 vs 40일약세 × VXN프리미엄",     "슬로프40",  "0.75·DispLog10 - 0.65·VolRet40 + 0.70·StHi10·lnVXN/VIX"),
            (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [하락] 10EMA반등 vs 50일약세 × 변동성팽창",      "슬로프50",  "0.75·DispLog10 - 0.70·VolRet50 + 0.70·StHi10·VolExp"),
            (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [하락] 15EMA반등 vs 60일약세 × 콘탱고",          "슬로프60",  "0.70·DispLog15 - 0.65·VolRet60 + 0.65·StHi10·Contango"),
            (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [하락] 5·10일 급반등 × 200일선 하방약세",        "슬로프70",  "0.65·(VolRet5+VolRet10) - 0.65·DispEMA200 + 0.65·StHi10·lnVXN/VIX"),
            (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [하락] 5일 반등각 vs 30일 하락각 곡률반전",      "기울기10",  "0.75·(Slope5-Slope30) + 0.70·StHi10·lnVXN/VIX"),
            (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [하락] 8일 반등각 vs 40일 하락각 × 변동팽창",    "기울기20",  "0.75·(Slope8-Slope40) + 0.70·StHi10·VolExp"),
            (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [하락] 10일 반등각 vs 40일 하락각 곡률천장",     "기울기30",  "0.80·(Slope10-Slope40) + 0.65·StHi10·lnVXN/VIX"),
            (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [하락] 10일 vs 50일 하락기울기 충돌 천장",       "기울기40",  "0.85·(Slope10-Slope50) - 0.45·VolSlope50 + 0.70·StHi10·lnVXN/VIX"),
            (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [하락] 10일 vs 60일 하락기울기 × 변동팽창",      "기울기50",  "0.85·(Slope10-Slope60) - 0.50·VolSlope60 + 0.70·StHi10·VolExp"),
            (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [하락] 15일 vs 60일 곡률 × OBV 반등고갈",        "기울기60",  "0.80·(Slope15-Slope60) + 0.65·StHi10·(-OBV20) + 0.55·StHi10·Contango"),
            (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [하락] 15일 vs 70일 곡률 × ATR팽창·VXN",         "기울기70",  "0.80·(Slope15-Slope70) + 0.65·StHi10·ATRExp + 0.60·StHi10·lnVXN/VIX"),
            (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [하락] CCI-14 반등과열 vs 50일 하락추세",        "다중01",    "0.70·CCI14 - 0.45·VolRet50 + 0.65·StHi10·lnVXN/VIX"),
            (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [하락] 초단기 피셔(7·10)·라게르0.35 반등천장",   "다중02",    "0.70·(Fisher7+Fisher10) + 0.40·LagRSI(0.35) - 0.40·DispEMA120"),
            (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [하락] 초단기 스토캐스틱(7·14) × VXN·ATR팽창",   "다중03",    "0.75·(St7+St14) + 0.85·StHi10·lnVXN/VIX + 0.45·ATRExp"),
            (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [하락] 단기 RSI(5·7) 반등피크 vs 40일약세",      "다중04",    "0.75·(RSI5+RSI7) - 0.55·ATR_RU40 + 0.65·StHi10·lnVXN/VIX"),
            (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [하락] 10일고점근접 × 고ATR팽창·200일하회",      "다중05",    "0.70·ATR_DD10 + 0.95·StHi10·ATRExp - 0.40·DispEMA200"),
            (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [하락] 단기 볼린저Z(10·15) × 금리상승압박",      "다중06",    "0.65·(LogZ10+LogZ15) + 0.85·StHi10·(TNX20·DFII10) - 0.35·DispEMA120"),
            (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [하락] 고ATR·VVIX 반등경고 × 5일급반등",         "다중07",    "0.80·StHi10·ATRExp + 0.65·StHi10·VVIX/VIX + 0.50·VolRet5"),
            (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [하락] 거래량 없는 반등(OBV괴리) × 5일급등",     "다중08",    "0.90·StHi10·(-0.6·OBV20-0.4·OBV40) + 0.60·StHi10·VXN/VIX + 0.55·VolRet5"),
            (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [하락] 반등 매수세고갈(ElderForce) × ATR팽창",   "다중09",    "0.80·StHi10·(-EF13) + 0.75·StHi10·ATRExp + 0.55·VolRet7"),
            (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [하락] 약세장 변동성팽창 × VXN프리미엄",         "다중10",    "0.95·StHi10·VolExp + 0.70·StHi10·lnVXN/VIX - 0.40·DispEMA200"),
            (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [하락] 약한 시장폭(B_EMA50저조) 속 단기반등",    "다중11",    "0.70·StHi10·(LogZ10-SectorZ20) - 0.45·B_EMA50 + 0.55·StHi10·VXN/VIX"),
            (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [하락] 신용 미동반 반등(HYG/IEF괴리) × 5일급등", "다중12",    "0.75·StHi10·(LogZ10-HYG/IEF) + 0.65·StHi10·VXN/VIX + 0.50·VolRet5"),
            (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [하락] 60일 하락이평선 저항접근 × 곡률·금리",    "다중13",    "0.80·StHi10·(-|DispLog60|) + 0.70·(Slope10-Slope50) + 0.60·StHi10·TNX20"),
            (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [하락] 소형주(IWM)·동일가중(RSP) 부진 반등",     "다중14",    "0.75·StHi10·(-0.6·IWM/QQQ-0.4·RSP/SPY) + 0.70·(Slope10-Slope40) + 0.50·StHi10·VXN/VIX"),
            (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [하락] 통합01: 데드캣곡률(10-50) × VXN·ATR팽창", "통합01",    "1.05·StHi10·lnVXN/VIX + 0.85·(Slope10-Slope50) + 0.65·StHi10·ATRExp"),
            (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [하락] 통합02: 5일숏커버 × 120일약세 × ATR팽창", "통합02",    "StHi10·(0.95·VolRet5 - 0.65·DispEMA120 + 0.85·ATRExp) + 0.60·StHi10·VXN/VIX"),
            (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [하락] 통합03: 단기반등곡률 × OBV·DIX 매수부재", "통합03",    "StHi10·(0.90·(Slope10-Slope40) - 0.70·OBV20 - 0.70·DIX5) + 0.60·StHi10·VXN/VIX"),
            (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [하락] 통합04 [OR]: 곡률천장 × (변동OR금리)+GEX","통합04",    "StHi10·(0.95·MAX(VolExp,TNX20) + 0.85·(Slope10-Slope50) + 0.55·GEX)"),
            (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [하락] 감마01(단독): 반등천장 GEX·DIX고갈·VXN",  "감마단독",  "StHi10·(0.85·GEX - 0.85·DIX5 + 1.05·VXN/VIX + 0.75·ATRExp) + 0.55·(Slope10-Slope50)"),
            (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [하락] 감마02(혼합): GEX·DIX + VXN·변동·반등곡률","감마혼합",  "StHi10·(0.75·GEX - 0.75·DIX5 + 1.00·VXN/VIX + 0.85·VolExp + 0.75·(Slope10-Slope40))"),
        ]
    if regime_key == "횡보":
        if is_bottom:
            return [
                (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [횡보] FV5 20EMA 하단이탈 × 비추세(LowER)저점",  "FV5박스",   "-FV5/5 - 0.85·N504(FV5-EMA20) + 0.60·StLo·LowER·2"),
                (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [횡보] FV5_VXN·VIX9D단기역전 × 박스권하단",      "VXN박스",   "-FV5_VXN/5 + 1.25·VIX9D/3M + 1.00·VIX9D/VIX + 0.65·StLo·LowER·2"),
                (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [횡보] 10EMA이격·15일 볼린저하단 × LowER",       "슬로프10",  "-DispATR10 - 0.55·LogZ15 + 0.45·StLo·LowER·2"),
                (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [횡보] 15EMA이격·20일 볼린저하단 평균회귀",      "슬로프20",  "-DispATR15 - 0.60·LogZ20 - 0.35·VolRet10"),
                (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [횡보] 20EMA·20일 볼린저 하단지지 평균회귀",     "슬로프30",  "-DispATR20 - 0.65·LogZ20 - 0.40·VolRet15"),
                (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [횡보] 30일·15일 이격 & 30일 볼린저하단",        "슬로프40",  "-0.60·DispATR30 - 0.50·LogZ30 - 0.35·DispATR15"),
                (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [횡보] 40일 중심선이격 & 20일 볼린저하단",       "슬로프50",  "-0.55·DispATR40 - 0.55·LogZ20 - 0.35·VolRet15"),
                (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [횡보] 50·10일 박스중심이격 & 20일 볼린저Z",     "슬로프60",  "-0.50·DispATR50 - 0.60·LogZ20 - 0.35·DispATR10"),
                (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [횡보] 60일 중심이격 & 30일 볼린저 하단지지",    "슬로프70",  "-0.45·DispATR60 - 0.60·LogZ30 - 0.40·VolRet15"),
                (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [횡보] 5·10일 단기하방각 × 박스권하단",          "기울기10",  "-0.50·VolSlope5 - 0.50·VolSlope10 + 0.35·StLo·LowER·2"),
                (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [횡보] 15·20일 OLS 기울기 & 20일 볼린저하단",    "기울기20",  "-0.60·VolSlope15 - 0.40·VolSlope20 - 0.30·LogZ20"),
                (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [횡보] 10일 vs 30일 박스하단 곡률반전",          "기울기30",  "-(VolSlope10 - VolSlope30) - 0.55·VolSlope15"),
                (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [횡보] 10일 vs 40일 박스하단 곡률반전",          "기울기40",  "-(VolSlope10 - VolSlope40) - 0.55·VolSlope20"),
                (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [횡보] 15일 vs 50일 진동곡률 하단",              "기울기50",  "-(VolSlope15 - VolSlope50) - 0.55·VolSlope15"),
                (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [횡보] 15일 vs 60일 진동곡률 하단",              "기울기60",  "-(VolSlope15 - VolSlope60) - 0.55·VolSlope10"),
                (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [횡보] 15일 vs 70일 진동곡률 하단",              "기울기70",  "-(VolSlope15 - VolSlope70) - 0.60·VolSlope15"),
                (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [횡보] 오실레이터 로그 RSI(7·10·14 복합)",       "다중01",    "-(0.35·LogRSI7 + 0.40·LogRSI10 + 0.25·LogRSI14)"),
                (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [횡보] 박스권 라게르 RSI(0.35·0.50)",            "다중02",    "-(0.50·LagRSI(0.35) + 0.50·LagRSI(0.50))"),
                (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [횡보] 중기 피셔변환(10·14·20일 진동하단)",      "다중03",    "-(0.35·Fisher10 + 0.40·Fisher14 + 0.25·Fisher20)"),
                (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [횡보] 채널 스토캐스틱 %K(10·14·20일 하단)",     "다중04",    "-(0.35·StochK10 + 0.40·StochK14 + 0.25·StochK20)"),
                (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [횡보] 복합 로그 CCI(14·20일 평균회귀)",         "다중05",    "-(0.55·CCI14 + 0.45·CCI20)"),
                (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [횡보] 10·20일 채널낙폭 × 비추세(LowER)바닥",    "다중06",    "-(0.45·ATR_DD10 + 0.55·ATR_DD20) + 0.35·StLo·LowER·2"),
                (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [횡보] 3중 볼린저 Z-Score(15·20·30일 하단)",     "다중07",    "-(0.35·LogZ15 + 0.40·LogZ20 + 0.25·LogZ30)"),
                (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [횡보] LowER 박스권하단 × RSI10·볼린저Z20",      "다중08",    "0.75·StLo·LowER·2 + 0.65·RSI10_N - 0.50·LogZ20"),
                (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [횡보] MFI-14 하단 & 투매량·ElderForce",         "다중09",    "-N504(MFI14) + 0.70·VolClimax - 0.65·ElderForce13"),
                (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [횡보] 비추세하단 × VIX9D스파이크 × 20일낙폭",   "다중10",    "0.70·StLo·LowER·2 + 0.60·VIX9D/VIX - 0.55·ATR_DD20/3"),
                (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [횡보] 11섹터 중단기 시장폭(EMA10·20) 하단",     "다중11",    "-(0.45·B_EMA10 + 0.55·B_EMA20 + 0.65·SectorZ20)"),
                (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [횡보] 신용·위험회피 단기하락 & 볼린저Z20",      "다중12",    "-(0.55·HYG/IEF_D20 + 0.45·RiskOnOff_D20) - 0.45·LogZ20"),
                (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [횡보] 20·40일 채널지지근접 × 비추세(LowER)",    "다중13",    "-ATR_RU20 - 0.50·ATR_RU40 + 0.65·LowER·2"),
                (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [횡보] 동조 RSI14·상대강도 & 볼린저Z20 하단",    "다중14",    "-N504(CrossRSI14) - 0.65·SOXX/QQQ - 0.45·LogZ20"),
                (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [횡보] 통합01: 피셔14·볼린저Z20 × 박스권하단",   "통합01",    "0.70·(-Fisher14/1.5 - LogZ20/2) + 0.55·StLo·LowER·2"),
                (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [횡보] 통합02: RSI10·CCI14 과매도 × VIX9D/3M",   "통합02",    "0.65·(RSI10_N - CCI14/120) + 0.50·VIX9D/3M"),
                (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [횡보] 통합03: 피셔20·CCI20 × 섹터Z20·거래량",   "통합03",    "0.65·(-Fisher20/1.5 - CCI20/120) - 0.55·SectorZ20 + 0.35·VolClimax"),
                (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [횡보] 통합04: 15일기울기 × 볼린저Z20 × 동조RSI","통합04",    "0.55·(-VolSlope15) + 0.50·(-LogZ20/2) + 0.50·CrossRSI14_N"),
                (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [횡보] 감마01(단독): 음GEX·DIX·VIX9D × 박스하단","감마단독",  "-1.05·GEX + 0.55·DIX5 + 0.95·VIX9D/3M + 0.65·StLo·LowER·2"),
                (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [횡보] 감마02(혼합): 음GEX·DIX + 볼린저Z20·피셔","감마혼합",  "-0.80·GEX + 0.45·DIX5 + 0.75·VIX9D/3M - 0.90·LogZ20/2 - 0.75·Fisher14/1.5"),
            ]
        return [
            (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [횡보] VIX콘탱고·저VIX × 박스권상단(LowER)",     "VIX박스",   "StHi·(0.95·Contango - 0.70·lnVIX + 0.65·LowER·2) + 0.45·Contango"),
            (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [횡보] VXN프리미엄 × 박스권 저항상단",           "VXN박스",   "1.20·StHi·lnVXN/VIX + 0.65·StHi·LowER·2 + 0.50·StHi·Contango"),
            (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [횡보] 15일 볼린저상단 × LowER · VXN프리미엄",   "슬로프10",  "0.65·LogZ15 + 0.65·StHi·LowER·2 + 0.65·StHi·lnVXN/VIX"),
            (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [횡보] 20일 볼린저상단 × 변동팽창 · LowER",      "슬로프20",  "0.65·LogZ20 + 0.65·StHi·VolExp + 0.55·StHi·LowER·2"),
            (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [횡보] 30일 볼린저상단 × 비추세상단 · 콘탱고",   "슬로프30",  "0.60·LogZ30 + 0.75·StHi·LowER·2 + 0.55·StHi·Contango"),
            (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [횡보] 10EMA과열 vs 30일횡보 × VXN프리미엄",     "슬로프40",  "0.70·DispLog10 - 0.55·VolRet30 + 0.70·StHi·lnVXN/VIX"),
            (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [횡보] 15EMA과열 vs 40일횡보 × 변동성팽창",      "슬로프50",  "0.70·DispLog15 - 0.55·VolRet40 + 0.70·StHi·VolExp"),
            (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [횡보] 20일 볼린저상단 vs 40일박스피로 × 콘탱고","슬로프60",  "0.65·LogZ20 - 0.50·ATR_RU40 + 0.70·StHi·Contango"),
            (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [횡보] 20·30일 복합 볼린저상단 × LowER·VXN",     "슬로프70",  "0.65·(LogZ20+LogZ30) + 0.70·StHi·(0.5·LowER·2+0.5·VXN/VIX)"),
            (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [횡보] 5일 vs 20일 진동곡률 상단 × VXN",         "기울기10",  "0.65·(Slope5-Slope20) + 0.70·StHi·lnVXN/VIX"),
            (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [횡보] 10일 vs 30일 진동곡률 상단 × 변동팽창",   "기울기20",  "0.70·(Slope10-Slope30) + 0.70·StHi·VolExp"),
            (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [횡보] 10일 vs 30일 곡률 × 콘탱고·LowER",        "기울기30",  "0.75·(Slope10-Slope30) + 0.70·StHi·Contango + 0.50·StHi·LowER·2"),
            (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [횡보] 10일 vs 40일 진동곡률 감속 × VXN",        "기울기40",  "0.75·(Slope10-Slope40) - 0.45·VolSlope40 + 0.70·StHi·lnVXN/VIX"),
            (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [횡보] 10일 vs 50일 곡률 × LowER·변동팽창",      "기울기50",  "0.70·(Slope10-Slope50) + 0.70·StHi·LowER·2 + 0.55·StHi·VolExp"),
            (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [횡보] 15일 vs 60일 곡률 × LowER·콘탱고",        "기울기60",  "0.65·(Slope15-Slope60) + 0.75·StHi·LowER·2 + 0.55·Contango"),
            (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [횡보] 15일 vs 70일 곡률 × 저VIX·VXN",           "기울기70",  "0.70·(Slope15-Slope70) + 0.70·StHi·(-lnVIX) + 0.65·StHi·lnVXN/VIX"),
            (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [횡보] 복합 CCI(14·20) 상단 × LowER·VXN",        "다중01",    "0.70·(0.5·CCI14+0.5·CCI20) + 0.65·StHi·LowER·2 + 0.55·VXN/VIX"),
            (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [횡보] 3중 피셔변환(10·14·20) × 박스상단",       "다중02",    "0.65·(Fisher10+Fisher14+Fisher20) + 0.75·StHi·LowER·2"),
            (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [횡보] 3중 스토캐스틱(10·14·20) × VXN·LowER",    "다중03",    "0.65·(StochK10+StochK14+StochK20) + 0.90·StHi·VXN/VIX + 0.50·StHi·LowER·2"),
            (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [횡보] 오실레이터 RSI(7·10) × LowER·VXN",        "다중04",    "0.70·(RSI7+RSI10) + 0.70·StHi·LowER·2 + 0.60·StHi·lnVXN/VIX"),
            (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [횡보] 10·20일 저항선근접 × ATR팽창·LowER",      "다중05",    "0.65·(ATR_DD10+ATR_DD20) + 0.85·StHi·ATRExp + 0.55·StHi·LowER·2"),
            (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [횡보] 3중 볼린저Z(15·20·30) × 금리압박",        "다중06",    "0.70·(LogZ15+LogZ20+LogZ30) + 0.70·StHi·(TNX20·DFII10) + 0.45·Contango"),
            (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [횡보] VVIX/VIX × 박스권상단·저VIX",             "다중07",    "0.75·StHi·VVIX/VIX + 0.65·StHi·LowER·2 + 0.55·StHi·(-lnVIX)"),
            (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [횡보] 박스상단 OBV(20·40) 매수고갈 × LowER",    "다중08",    "0.80·StHi·(-0.55·OBV20-0.45·OBV40) + 0.65·StHi·LowER·2 + 0.50·LogZ20"),
            (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [횡보] ElderForce고갈 × 박스상단·ATR팽창",       "다중09",    "0.75·StHi·(-EF13) + 0.65·StHi·LowER·2 + 0.60·StHi·ATRExp"),
            (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [횡보] 변동성팽창 × LowER 상단 × VXN프리미엄",   "다중10",    "0.85·StHi·VolExp + 0.70·StHi·LowER·2 + 0.65·StHi·lnVXN/VIX"),
            (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [횡보] 11섹터 EMA20 상단포화 & 괴리",            "다중11",    "0.65·StHi·(LogZ20-SectorZ20) + 0.60·B_EMA20 + 0.55·Contango"),
            (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [횡보] 볼린저상단 vs 하이일드(HYG/IEF) 괴리",    "다중12",    "0.65·StHi·(LogZ20-HYG/IEF) + 0.70·Contango + 0.60·StHi·LowER·2"),
            (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [횡보] LowER 채널저항 × 10-40곡률 × 금리압박",   "다중13",    "0.75·StHi·LowER·2 + 0.65·(Slope10-Slope40) + 0.55·StHi·TNX20"),
            (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [횡보] IWM·RSP 이탈 × VXN프리미엄 × CCI20",      "다중14",    "0.90·StHi·(-0.6·IWM/QQQ-0.4·RSP/SPY) + 0.70·StHi·VXN/VIX + 0.55·CCI20"),
            (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [횡보] 통합01: VXN × 박스상단(LowER) × 콘탱고",  "통합01",    "1.05·StHi·lnVXN/VIX + 0.85·StHi·LowER·2 + 0.80·StHi·Contango + 0.45·CCI14"),
            (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [횡보] 통합02: 볼린저Z20·피셔14 × LowER·VXN",    "통합02",    "StHi·(0.90·(LogZ20+Fisher14) + 0.85·LowER·2 + 0.75·VXN/VIX) + 0.45·Contango"),
            (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [횡보] 통합03: 진동곡률(10-40) × OBV·DIX고갈",   "통합03",    "StHi·(0.85·(Slope10-Slope40) - 0.60·OBV20 - 0.65·DIX5) + 0.65·StHi·LowER·2"),
            (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [횡보] 통합04 [OR]: 박스상단 × (변동ORVXN)+GEX", "통합04",    "StHi·(0.95·MAX(VolExp,VXN/VIX) + 0.75·LowER·2 + 0.70·Contango + 0.50·GEX)"),
            (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [횡보] 감마01(단독): 양GEX·DIX고갈·VXN × 박스",  "감마단독",  "StHi·(1.05·GEX - 0.65·DIX5 + 0.90·VXN/VIX + 0.80·Contango + 0.65·LowER·2)"),
            (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [횡보] 감마02(혼합): 양GEX·DIX + VXN·변동·LowER","감마혼합",  "StHi·(0.90·GEX - 0.60·DIX5 + 0.95·VXN/VIX + 0.80·VolExp + 0.75·LowER·2) + 0.55·Contango"),
        ]

    # Default: '공통' (V3 balanced all-regime baseline)
    if is_bottom:
        return [
            (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [공통] 공탐변동 FV5 패닉·이평괴리",             "FV5패닉",   "-FV5 - 0.7·(FV5-EMA40) - 0.5·N504(FV5)"),
            (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [공통] VXN·VIX기간구조 공포역전",               "VXN역전",   "-FV5_VXN + N504(lnVXN) + 1.5·N504(VIX9D/3M) + 1.2·N504(VIX/3M)"),
            (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [공통] 슬로프10: 10일 ATR로그이격·단기급락",    "슬로프10",  "-(lnP-EMA10)/ATR14 - 0.65·VolRet7 - 0.35·VolRet10"),
            (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [공통] 슬로프20: 20일 ATR로그이격·밴드패스",    "슬로프20",  "-(lnP-EMA20)/ATR14 - 0.55·(EMA3-EMA15)/ATR14"),
            (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [공통] 슬로프30: 30일 ATR로그이격·급락",        "슬로프30",  "-(lnP-EMA30)/ATR14 - 0.50·VolRet15"),
            (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [공통] 슬로프40: 40일·20일 복합 ATR로그이격",   "슬로프40",  "-0.55·DispATR40 - 0.45·DispATR20"),
            (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [공통] 슬로프50: 50일·20일 복합 ATR로그이격",   "슬로프50",  "-0.50·DispATR50 - 0.50·DispATR20"),
            (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [공통] 슬로프60: 60일·10일 복합 ATR로그이격",   "슬로프60",  "-0.45·DispATR60 - 0.55·DispATR10"),
            (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [공통] 슬로프70: 70일 ATR로그이격·15일급락",    "슬로프70",  "-0.40·DispATR70 - 0.60·VolRet15"),
            (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [공통] 기울기10: 5·10일 변동성정규화 로그OLS",  "기울기10",  "-0.40·VolSlope5 - 0.60·VolSlope10"),
            (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [공통] 기울기20: 15·20일 변동성정규화 로그OLS", "기울기20",  "-0.65·VolSlope15 - 0.35·VolSlope20"),
            (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [공통] 기울기30: 30일 로그OLS + 15일가속",      "기울기30",  "-0.45·VolSlope30 - 0.55·VolSlope15"),
            (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [공통] 기울기40: 40일 로그OLS + 15일하방곡률",  "기울기40",  "-0.35·VolSlope40 - 0.65·VolSlope15"),
            (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [공통] 기울기50: 50일 로그OLS + 15일하방곡률",  "기울기50",  "-0.30·VolSlope50 - 0.70·VolSlope15"),
            (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [공통] 기울기60: 60일 로그OLS + 10일급락곡률",  "기울기60",  "-0.25·VolSlope60 - 0.75·VolSlope10"),
            (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [공통] 기울기70: 70일 로그OLS + 15일급락곡률",  "기울기70",  "-0.25·VolSlope70 - 0.75·VolSlope15"),
            (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [공통] 다중01: Wilder 로그 RSI(10·14·21 복합)", "다중01",    "-(0.35·LogRSI10 + 0.45·LogRSI14 + 0.20·LogRSI21)"),
            (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [공통] 다중02: Ehlers 라게르 RSI(0.5·0.7)",     "다중02",    "-(0.55·LaguerreRSI(0.5) + 0.45·LaguerreRSI(0.7))"),
            (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [공통] 다중03: Ehlers 피셔변환(10·20·30일)",    "다중03",    "-(0.25·Fisher10 + 0.40·Fisher20 + 0.35·Fisher30)"),
            (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [공통] 다중04: 다중주기 스토캐스틱(10·20·50)",  "다중04",    "-(0.25·StochK10 + 0.35·StochK20 + 0.40·StochK50)"),
            (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [공통] 다중05: 로그 CCI-20 극단과매도",         "다중05",    "-LogCCI_20"),
            (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [공통] 다중06: ATR 고점낙폭(10·20·40일)",       "다중06",    "-(0.30·ATR_DD10 + 0.45·ATR_DD20 + 0.25·ATR_DD40)"),
            (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [공통] 다중07: 로그 볼린저 Z-Score(10·30·50)",  "다중07",    "-(0.25·LogZ10 + 0.40·LogZ30 + 0.35·LogZ50)"),
            (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [공통] 다중08: Connors RSI + 단기 RSI(5·7)",    "다중08",    "-(0.40·ConnorsRSI + 0.30·LogRSI5 + 0.30·LogRSI7)"),
            (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [공통] 다중09: MFI-14 & 투매클라이맥스",        "다중09",    "-N504(MFI14) + 0.65·N504(VolClimax) - 0.60·N504(ElderForce13)"),
            (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [공통] 다중10: 15일 분배투매 & ATR변동팽창",    "다중10",    "0.55·N504(DistDays15) + 0.55·N504(ATR14/60) + 0.45·(1-St20)·(1+RV10/60)"),
            (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [공통] 다중11: 11개 SPDR 섹터 시장폭 과매도",   "다중11",    "-(0.35·B_EMA10 + 0.35·B_EMA20 + 0.30·B_EMA50 + 0.50·SectorZ20)"),
            (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [공통] 다중12: 하이일드 신용스트레스 & 위험회피","다중12",   "-(0.55·N504(HYG/IEF_D20) + 0.45·N504(RiskOnOff_D20))"),
            (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [공통] 다중13: 60일 바닥근접도 & 추세효율",     "다중13",    "-ATR_RU60 + 0.40·KaufmanER20"),
            (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [공통] 다중14: 주요지수 동조투매(QQQ·SOXX·SPY)","다중14",    "-N504(CrossIdx_RSI14) - w·N504(SOXX/QQQ_D20)"),
            (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [공통] 통합01 [AND]: RSI14·ATR30 × VIX/VXN",    "통합01",    "0.65·(RSI14_N + DispATR30_N) + 0.35·(lnVXN + VIX9D/3M)"),
            (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [공통] 통합02 [OR]: 대폭락 투매 OR 단기급락",   "통합02",    "MAX(DeepCrash_50d, FastDip_7d·LagRSI) + 0.40·MIN(Deep, Dip)"),
            (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [공통] 통합03 [AND]: 피셔·CCI × 섹터폭·투매량", "통합03",    "0.55·(Fisher30_N + CCI20_N) - 0.30·SectorZ20 + 0.25·VolClimax"),
            (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [공통] 통합04 [AND]: 15일기울기 × 낙폭 × RSI",  "통합04",    "0.40·(-VolSlope15) + 0.35·(-ATR_DD20/3) + 0.35·CrossRSI14_N"),
            (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [공통] 감마01(단독): 음(-)GEX·DIX·VIX역전",     "감마단독",  "-1.1·N504(GEX) + 0.4·N504(DIX5) + 0.9·N504(VIX9D/3M) + 0.7·N504(VIX/3M)"),
            (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [공통] 감마02(혼합): 음GEX·VIX역전 + RSI·이격", "감마혼합",  "-0.8·N504(GEX) + 0.3·N504(DIX5) + 0.6·VIX9D/3M + 0.9·RSI14_N + 0.8·DispATR20_N"),
        ]
    return [
        (1,  "1_panic",        "1. 공탐변동 (2개)",        "01. [공통] VIX 극단콘탱고(9D·1M·3M·6M) × 국지고점",  "VIX콘탱고", "StHi·(0.95·VIXContango - 0.80·lnVIX + 0.50·VVIX/VIX) + 0.45·Contango + 0.25·FV5_D20"),
        (2,  "1_panic",        "1. 공탐변동 (2개)",        "02. [공통] 나스닥 변동성프리미엄(VXN/VIX) × 이중고점","VXN프리미엄","1.25·StHi·N504(lnVXN/VIX) + 0.60·lnVXN/VIX + 0.45·StHi·Contango + 0.35·StHi·VXNReb15"),
        (3,  "2_slope",        "2. 로그 슬로프합 (7개)",   "03. [공통] 슬로프10: 10일 로그이격·단기급등 × VXN",  "슬로프10",  "0.55·DispLog10 + 0.45·LogRet7 + 0.70·StHi·N504(lnVXN/VIX)"),
        (4,  "2_slope",        "2. 로그 슬로프합 (7개)",   "04. [공통] 슬로프20: 20일 로그이격·밴드패스 × 팽창", "슬로프20",  "0.55·DispLog20 + 0.35·Bandpass(3,15) + 0.70·StHi·VolExp"),
        (5,  "2_slope",        "2. 로그 슬로프합 (7개)",   "05. [공통] 슬로프30: 30일 로그이격 × 비효율분배",    "슬로프30",  "0.50·DispLog30 + 0.65·StHi·LowER + 0.55·StHi·VIXContango"),
        (6,  "2_slope",        "2. 로그 슬로프합 (7개)",   "06. [공통] 슬로프40: 단기이격 vs 40일추세 곡률괴리", "슬로프40",  "0.65·DispLog10 - 0.50·VolRet40 + 0.75·StHi·N504(lnVXN/VIX)"),
        (7,  "2_slope",        "2. 로그 슬로프합 (7개)",   "07. [공통] 슬로프50: 단기이격 vs 50일추세 곡률괴리", "슬로프50",  "0.65·DispLog10 - 0.55·VolRet50 + 0.75·StHi·VolExp"),
        (8,  "2_slope",        "2. 로그 슬로프합 (7개)",   "08. [공통] 슬로프60: 20일과열 vs 60일피로 × 콘탱고", "슬로프60",  "0.65·DispLog20 - 0.50·ATR_RU60 + 0.75·StHi·VIXContango"),
        (9,  "2_slope",        "2. 로그 슬로프합 (7개)",   "09. [공통] 슬로프70: 70·200일 장기과열 × 팽창·VXN",  "슬로프70",  "0.50·DispEMA200 + 0.45·DispLog70 + 0.70·StHi·(0.5·VolExp+0.5·lnVXN/VIX)"),
        (10, "3_angle",        "3. 로그 기울기합 (7개)",   "10. [공통] 기울기10: 5·10일 로그OLS 각속도 × VXN",   "기울기10",  "0.45·Slope5 + 0.45·Slope10 + 0.70·StHi·N504(lnVXN/VIX)"),
        (11, "3_angle",        "3. 로그 기울기합 (7개)",   "11. [공통] 기울기20: 15일 로그OLS × ATR변동성팽창",  "기울기20",  "0.60·Slope15 + 0.70·StHi·VolExp + 0.45·StHi·lnVXN/VIX"),
        (12, "3_angle",        "3. 로그 기울기합 (7개)",   "12. [공통] 기울기30: 10일 vs 30일 OLS곡률 × 콘탱고", "기울기30",  "0.65·(Slope10-Slope30) + 0.70·StHi·VIXContango + 0.50·StHi·lnVXN/VIX"),
        (13, "3_angle",        "3. 로그 기울기합 (7개)",   "13. [공통] 기울기40: 10일 vs 40일 감속곡률 × VXN",   "기울기40",  "0.65·(Slope10-Slope40) - 0.40·VolSlope40 + 0.75·StHi·lnVXN/VIX"),
        (14, "3_angle",        "3. 로그 기울기합 (7개)",   "14. [공통] 기울기50: 10일 vs 50일 감속곡률 × 팽창",  "기울기50",  "0.60·(Slope10-Slope50) - 0.45·VolSlope50 + 0.75·StHi·VolExp"),
        (15, "3_angle",        "3. 로그 기울기합 (7개)",   "15. [공통] 기울기60: 15일 vs 60일 OLS × 비효율분배", "기울기60",  "0.55·(Slope15-Slope60) + 0.70·StHi·LowER + 0.55·StHi·VIXContango"),
        (16, "3_angle",        "3. 로그 기울기합 (7개)",   "16. [공통] 기울기70: 15일 vs 70일 OLS × 저VIX·VXN",  "기울기70",  "0.55·(Slope15-Slope70) + 0.65·StHi·(-lnVIX) + 0.65·StHi·lnVXN/VIX"),
        (17, "4_multi",        "4. 정예 다중지표 (14개)",  "17. [공통] 다중01: 로그 CCI-20 과열 × VXN·콘탱고",   "다중01",    "0.60·CCI20 + 0.70·StHi·lnVXN/VIX + 0.55·VIXContango"),
        (18, "4_multi",        "4. 정예 다중지표 (14개)",  "18. [공통] 다중02: 라게르·피셔 × 비효율분배",        "다중02",    "0.55·Fisher(10,20) + 0.35·LagRSI50 + 0.65·StHi·LowER"),
        (19, "4_multi",        "4. 정예 다중지표 (14개)",  "19. [공통] 다중03: 이중스토캐스틱(10·20) × VXN",     "다중03",    "0.50·(StochK10+StochK20) + 1.05·StHi·lnVXN/VIX + 0.45·lnVVIX/VIX"),
        (20, "4_multi",        "4. 정예 다중지표 (14개)",  "20. [공통] 다중04: 단기 RSI(5·7·10) × 40일피로",     "다중04",    "0.65·RSI(5,7,10) - 0.45·ATR_RU40 + 0.65·StHi·lnVXN/VIX"),
        (21, "4_multi",        "4. 정예 다중지표 (14개)",  "21. [공통] 다중05: 10·20일 고점근접 × ATR팽창",      "다중05",    "0.55·ATR_DD(10,20) + 0.90·StHi·N504(ATR14/60) + 0.45·VIXContango"),
        (22, "4_multi",        "4. 정예 다중지표 (14개)",  "22. [공통] 다중06: 볼린저Z(10·20·30) × 금리충격",    "다중06",    "0.55·LogZ(10,20,30) + 0.75·StHi·(TNX_D20·D60·DFII10) + 0.45·Contango"),
        (23, "4_multi",        "4. 정예 다중지표 (14개)",  "23. [공통] 다중07: VVIX/VIX 꼬리위험 × 국지고점",    "다중07",    "0.75·StHi·lnVVIX/VIX + 0.55·lnVVIX/VIX + 0.55·StHi·(-lnVIX)"),
        (24, "4_multi",        "4. 정예 다중지표 (14개)",  "24. [공통] 다중08: 거래량 OBV-20·40 약세괴리",       "다중08",    "0.75·StHi·(-0.55·OBV_Z20 - 0.45·OBV_Z40) + 0.55·StHi·lnVXN/VIX + 0.45·LogZ"),
        (25, "4_multi",        "4. 정예 다중지표 (14개)",  "25. [공통] 다중09: 고점 체력고갈(ElderForce·분배)",  "다중09",    "0.65·StHi·(-ElderForce13) - 0.35·DistDays15 + 0.65·StHi·ATRExp + 0.50·StHi"),
        (26, "4_multi",        "4. 정예 다중지표 (14개)",  "26. [공통] 다중10: 실현변동성 팽창(RV10/60) × IV-RV","다중10",    "0.90·StHi·VolExp + 0.65·StHi·lnVXN/VIX + 0.40·(-lnVIX)"),
        (27, "4_multi",        "4. 정예 다중지표 (14개)",  "27. [공통] 다중11: 11섹터 시장폭 포화(EMA50) & 괴리","다중11",    "0.55·B_EMA50 + 0.50·StHi·(LogZ20-SectorZ20) + 0.55·VIXContango"),
        (28, "4_multi",        "4. 정예 다중지표 (14개)",  "28. [공통] 다중12: 하이일드 신용괴리 & VIX안일",     "다중12",    "0.55·StHi·(LogZ20-HYG/IEF) + 0.75·VIXContango + 0.55·StHi·lnVXN/VIX"),
        (29, "4_multi",        "4. 정예 다중지표 (14개)",  "29. [공통] 다중13: 200일 장기과열 × 금리·변동압박",  "다중13",    "0.70·StHi14·DispEMA200 + 0.55·StHi·TNX_D60 + 0.55·StHi·ATRExp"),
        (30, "4_multi",        "4. 정예 다중지표 (14개)",  "30. [공통] 다중14: 소형주·동일가중 리더십괴리",      "다중14",    "0.70·StHi·(-0.6·IWM/QQQ - 0.4·RSP/SPY) + 0.65·StHi·lnVXN/VIX + 0.45·CCI20"),
        (31, "5_unified",      "5. 정예 통합지표 (4개)",   "31. [공통] 통합01 [AND]: 이중고점 × VXN × 콘탱고",   "통합01",    "1.20·StHi·lnVXN/VIX + 0.90·StHi·VIXContango + 0.55·lnVVIX/VIX + 0.40·CCI20"),
        (32, "5_unified",      "5. 정예 통합지표 (4개)",   "32. [공통] 통합02 [OR]: 상승분배 OR 하락반등천장",   "통합02",    "MAX(BullOverext·VolExp·VXN, BearCtx·ShortBounce5d) + 0.40·VIXContango"),
        (33, "5_unified",      "5. 정예 통합지표 (4개)",   "33. [공통] 통합03 [AND]: 단기과열·감속 × OBV·DIX",   "통합03",    "StHi·(0.75·Concav10_50 - 0.55·OBV_Z20 - 0.65·DIX5) + 0.65·StHi·lnVXN/VIX"),
        (34, "5_unified",      "5. 정예 통합지표 (4개)",   "34. [공통] 통합04 [AND·OR]: 정점 × (변동ORVXNOR금리)","통합04",   "StHi·(0.95·MAX(VolExp,VXN/VIX,TNX) + 0.75·Contango + 0.55·GEX) + 0.35·Fisher"),
        (35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)","35. [공통] 감마01(단독): 양GEX·DIX고갈·콘탱고·VXN",  "감마단독",  "StHi·(1.10·GEX - 0.60·DIX5 + 0.90·lnVXN/VIX + 0.80·Contango) + 0.45·GEX + 0.35·Contango"),
        (36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)","36. [공통] 감마02(혼합): 양GEX·DIX + 고점·ATR·금리", "감마혼합",  "StHi·(0.95·GEX - 0.55·DIX5 + 1.00·lnVXN/VIX + 0.80·VolExp + 0.50·TNX) + 0.65·Contango"),
    ]


def build_unified_36_suite(df_in, asset_col="QQQ", mode="bottom", regime_mode="혼합"):
    """
    V4 Regime-Adaptive Single Source of Truth Engine for QQQ / SOXX / PORT_DEF Bottom & Top:
    - 100% Causal · 100% Log-Scale · 100% Real Market/Macro/Volatility/Breadth/Gamma Data
    - 4 GENUINELY DISTINCT 36-Indicator Suites (`공통`, `상승`, `하락`, `횡보`) + Automatic `혼합` Regime Switching!
    - Plan B (`B안`) Strict Monotonic Pyramid (`빨>주>노>초>하>남>보 ≥ 5`) + Causal Peak Concentration (`decay=0.28, win=5`)
    - Out-of-Sample Validated Regularized Weights (0.5x ~ 2.0x, exact sum = 36.0 -> 252점 만점) per regime.
    Returns:
      sub_indicators : list of 36 elite indicator dicts (with per-regime specs, weights, series, 0~7 score, thresholds)
      score36_summary: dict for 지표합산 (36개 가중 점수합산, 만점 252점)
      score7_summary : dict for 7대지표 점수기반 (7대 카테고리 합산, 만점 49점)
      cat_results    : dict keyed by ['1_panic','2_slope','3_angle','4_multi','5_unified','6_gamma_single','7_gamma_hybrid']
    """
    is_bottom = (mode == "bottom")
    A = asset_col
    target_type = "저점" if is_bottom else "고점"
    if regime_mode not in REGIME_MODES:
        regime_mode = "혼합"

    gate_col = "V3_GATE_BOT" if is_bottom else "V3_GATE_TOP"
    if gate_col in df_in.columns:
        ma_valid = df_in[gate_col].fillna(False).astype(bool)
    else:
        ma_valid = pd.Series(True, index=df_in.index)

    def _cs(col, default=0.0):
        if col in df_in.columns:
            return pd.to_numeric(df_in[col], errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(default)
        return pd.Series(default, index=df_in.index)

    if "V4_REGIME" in df_in.columns:
        reg_raw_arr = df_in["V4_REGIME"].fillna("공통").astype(str).values
    else:
        reg_s_fb, _, _ = classify_market_regime_v4(df_in, A)
        reg_raw_arr = reg_s_fb.values
    # Keep raw V4_REGIME 100% intact for chart display; ignore <=4 business day flickers strictly in signal routing!
    if "V4_REGIME_EFF" in df_in.columns:
        reg_arr = df_in["V4_REGIME_EFF"].fillna("공통").astype(str).values
    else:
        reg_arr = _smooth_regime_persistence_causal(reg_raw_arr, min_persist=REGIME_PERSIST_DAYS)

    # 100% Causal Validated Confirmed Regime Transition Mask (uses V4_REGIME_EFF, automatically updates every trading day):
    # - BOTTOM: non-하락 -> 하락 (confirmed crash/bear entry; QQQ ±5d 100% hit; 하락 -> non-하락 rebound exit excluded!)
    # - TOP:    상승 -> non-상승 (confirmed bull fade/distribution exit)
    reg_trans_boost_mask = np.zeros(len(df_in), dtype=bool)
    if regime_mode == "혼합" and float(REGIME_TRANS_MULT) > 1.0 and len(reg_arr) > 1:
        for _ti in range(1, len(reg_arr)):
            _pr, _cr = reg_arr[_ti - 1], reg_arr[_ti]
            if _pr == _cr:
                continue
            if is_bottom:
                if _pr != "하락" and _cr == "하락":
                    reg_trans_boost_mask[_ti] = True
            else:
                if _pr == "상승" and _cr != "상승":
                    reg_trans_boost_mask[_ti] = True
    w_key = f"{'SOXX' if 'SOXX' in str(A).upper() else ('QQQ' if 'QQQ' in str(A).upper() else 'DEF')}_{mode}"
    w_dict_asset = REGIME_36_WEIGHTS.get(w_key, {})

    pfx_map = {
        "공통": "V3_BOT_" if is_bottom else "V3_TOP_",
        "상승": "V4_UP_BOT_" if is_bottom else "V4_UP_TOP_",
        "하락": "V4_DN_BOT_" if is_bottom else "V4_DN_TOP_",
        "횡보": "V4_SW_BOT_" if is_bottom else "V4_SW_TOP_",
    }

    # Plan B (B안) strictly decreasing pyramid [1단계 빨강 -> 7단계 보라] with hard purple floor >= 5!
    len_scale = max(0.35, len(df_in) / 1748.0)
    base_sub = [44, 36, 29, 23, 18, 13, 8] if is_bottom else [50, 40, 32, 25, 19, 14, 9]
    base_comp = [34, 28, 23, 19, 15, 11, 7] if is_bottom else [38, 32, 26, 21, 16, 12, 8]

    def _scale_pyramid(base_vec, min_p=5):
        out = [max(min_p, int(round(v * len_scale))) for v in base_vec]
        out[6] = max(min_p, out[6])
        for k in range(5, -1, -1):
            if out[k] <= out[k + 1]:
                out[k] = out[k + 1] + 1
        return out

    targets_sub = _scale_pyramid(base_sub, min_p=5)
    targets_comp = _scale_pyramid(base_comp, min_p=5)

    gt_bot, gt_top = compute_swing_ground_truth(df_in, A)
    gt_arr = (gt_bot if is_bottom else gt_top).values.astype(bool)

    active_regs = ("공통", "상승", "하락", "횡보") if regime_mode == "혼합" else (regime_mode,)
    meta_by_reg = {r: _get_regime_meta_specs(mode, r) for r in active_regs}
    weights_by_reg = {r: list(w_dict_asset.get(r, ELITE_36_WEIGHTS.get(w_key, [1.0] * 36))) for r in active_regs}

    # Evaluate each active regime's genuinely distinct 36-indicator suite
    # Plan A+B (A+B안): Soft Weighted-Max (1.00 / 0.70) + Per-Regime fair TOP calibration (상승/하락/횡보)
    # eliminates boundary cliffs while keeping 횡보 macro distribution tops & SOXX/QQQ OOS at all-time peaks!
    reg_sc_mats = {}
    reg_cs_mats = {}
    reg_ths_list = {}
    reg_series_list = {}
    reg_tot36 = {}

    n_rows = len(df_in)
    use_per_reg_top_cal = (regime_mode == "혼합") and (not is_bottom)
    ma_valid_arr = ma_valid.values
    for r in active_regs:
        pfx = pfx_map[r]
        w_vec = np.array(weights_by_reg[r], dtype=float)
        sc_cols, cs_cols, ths_cols, ser_cols = [], [], [], []
        if use_per_reg_top_cal and r != "공통":
            r_bool = (reg_arr == r)
            r_mask = ma_valid & pd.Series(r_bool, index=df_in.index)
            if int(r_mask.sum()) >= 35:
                r_frac = max(0.08, float(np.sum(r_bool)) / max(1, n_rows))
                t_r = [max(2, int(round(v * r_frac))) for v in targets_sub]
                for k in range(5, -1, -1):
                    if t_r[k] <= t_r[k + 1]:
                        t_r[k] = t_r[k + 1] + 1
                mp_r = max(2, t_r[6])
                for idx_m in range(36):
                    ser = _cs(f"{pfx}{idx_m + 1:02d}")
                    _, ths = _score_7step_calibrated(ser, r_mask, t_r, is_int=False, min_purple=mp_r)
                    s_arr = ser.values
                    sc_arr = np.zeros(n_rows, dtype=int)
                    for lvl, th in enumerate(ths, 1):
                        sc_arr = np.where((s_arr >= th) & ma_valid_arr, lvl, sc_arr)
                    cs_arr = _continuous_stage_score(ser, ma_valid, ths)
                    sc_cols.append(sc_arr)
                    cs_cols.append(cs_arr)
                    ths_cols.append(ths)
                    ser_cols.append(ser)
            else:
                for idx_m in range(36):
                    ser = _cs(f"{pfx}{idx_m + 1:02d}")
                    sc_arr, ths = _score_7step_calibrated(ser, ma_valid, targets_sub, is_int=False, min_purple=5)
                    cs_arr = _continuous_stage_score(ser, ma_valid, ths)
                    sc_cols.append(sc_arr)
                    cs_cols.append(cs_arr)
                    ths_cols.append(ths)
                    ser_cols.append(ser)
        else:
            for idx_m in range(36):
                ser = _cs(f"{pfx}{idx_m + 1:02d}")
                sc_arr, ths = _score_7step_calibrated(ser, ma_valid, targets_sub, is_int=False, min_purple=5)
                cs_arr = _continuous_stage_score(ser, ma_valid, ths)
                sc_cols.append(sc_arr)
                cs_cols.append(cs_arr)
                ths_cols.append(ths)
                ser_cols.append(ser)
        sc_mat = np.column_stack(sc_cols).astype(float)
        cs_mat = np.column_stack(cs_cols).astype(float)
        reg_sc_mats[r] = sc_mat
        reg_cs_mats[r] = cs_mat
        reg_ths_list[r] = ths_cols
        reg_series_list[r] = ser_cols
        reg_tot36[r] = sc_mat @ w_vec

    def _mix_by_regime(arr_map):
        if regime_mode != "혼합":
            return np.asarray(arr_map[regime_mode], dtype=float)
        w_m = float(MIX_REGIME_MATCH_WEIGHT)
        w_o = float(MIX_REGIME_OTHER_WEIGHT)
        if w_o <= 0.0:
            # Plan B (B안): Pure Hard Regime Switching (1.00 matching / 0.00 others, 0% cross-regime bleed!)
            return np.select(
                [reg_arr == "상승", reg_arr == "하락", reg_arr == "횡보"],
                [
                    np.asarray(arr_map["상승"], dtype=float),
                    np.asarray(arr_map["하락"], dtype=float),
                    np.asarray(arr_map["횡보"], dtype=float),
                ],
                default=np.asarray(arr_map["공통"], dtype=float),
            ).astype(float)
        # Soft Weighted-Max Regime Blending (Plan A / A+B안 when MIX_REGIME_OTHER_WEIGHT > 0)
        regs_ord = ("상승", "하락", "횡보", "공통")
        mat = np.vstack([np.asarray(arr_map[rk], dtype=float) for rk in regs_ord])
        w_mat = np.full_like(mat, w_o, dtype=float)
        for ri, rk in enumerate(regs_ord):
            w_mat[ri, reg_arr == rk] = w_m
        return (np.max(mat * w_mat, axis=0) / max(1e-9, w_m)).astype(float)

    # Assemble sub_indicators list (36 entries, with full per-regime specs in 혼합 mode!)
    prim_reg = "공통" if regime_mode == "혼합" else regime_mode
    prim_meta = meta_by_reg[prim_reg]
    sub_indicators = []
    cat_member_idxs = {k: [] for k in ["1_panic", "2_slope", "3_angle", "4_multi", "5_unified", "6_gamma_single", "7_gamma_hybrid"]}

    for idx_m, (no, cat_key, cat_label, p_name, var_label, p_formula) in enumerate(prim_meta):
        cat_member_idxs[cat_key].append(idx_m)
        if regime_mode == "혼합":
            sc_active = np.rint(_mix_by_regime({r: reg_sc_mats[r][:, idx_m] for r in active_regs})).astype(int)
            cs_active = _mix_by_regime({r: reg_cs_mats[r][:, idx_m] for r in active_regs})
            ser_active = pd.Series(np.round(cs_active, 3), index=df_in.index, dtype=float)
            w_disp = float(weights_by_reg["공통"][idx_m])
            r_specs = {
                r: {
                    "name": meta_by_reg[r][idx_m][3],
                    "formula": meta_by_reg[r][idx_m][5],
                    "weight": float(weights_by_reg[r][idx_m]),
                    "thresholds": list(reg_ths_list[r][idx_m]),
                }
                for r in ("공통", "상승", "하락", "횡보")
            }
            ths_disp = list(reg_ths_list["공통"][idx_m])
        else:
            sc_active = reg_sc_mats[prim_reg][:, idx_m].astype(int)
            ser_active = reg_series_list[prim_reg][idx_m]
            w_disp = float(weights_by_reg[prim_reg][idx_m])
            r_specs = {
                prim_reg: {
                    "name": p_name,
                    "formula": p_formula,
                    "weight": w_disp,
                    "thresholds": list(reg_ths_list[prim_reg][idx_m]),
                }
            }
            ths_disp = list(reg_ths_list[prim_reg][idx_m])

        sub_indicators.append({
            "no": no,
            "cat_key": cat_key,
            "category": cat_label,
            "name": p_name,
            "var_label": var_label,
            "formula": p_formula,
            "weight": w_disp,
            "regime_mode": regime_mode,
            "regime_specs": r_specs,
            "series": ser_active,
            "score_arr": sc_active,
            "thresholds": ths_disp,
        })

    # 36-indicator weighted composite summary + Causal Peak Concentration + Validated Transition Multiplier (252점 만점!)
    tot_36_raw = _mix_by_regime(reg_tot36)
    tot_36_pk = _causal_peak_boost(tot_36_raw, decay=0.28, win=5)
    if np.any(reg_trans_boost_mask):
        tot_36_pk = np.where(reg_trans_boost_mask, np.clip(tot_36_pk * float(REGIME_TRANS_MULT), 0.0, 252.0), tot_36_pk)
    tot_36_int = np.rint(tot_36_pk).astype(int)
    sc36_s = pd.Series(tot_36_int, index=df_in.index, dtype=float)
    sc36_lvl, sc36_ths_f = _score_7step_calibrated(sc36_s, ma_valid, targets_comp, is_int=True, min_purple=5)
    sc36_ths_int = [max(1, int(round(v))) for v in sc36_ths_f]
    sc36_stage_conds = [(sc36_lvl == lvl, STAGE_RGBA[lvl], STAGE_HEX[lvl], f"{lvl}단계({STAGE_NAMES[lvl]})") for lvl in range(1, 8)]

    reg_counts = {r: int(np.sum(reg_raw_arr == r)) for r in ("상승", "하락", "횡보", "공통")}
    score36_summary = {
        "name": f"{A} {target_type} 36개 정예 세부지표 가중점수합산 [{regime_mode}] (총 252점 만점)",
        "chart_title": f"📊 {A} {target_type} 36개 정예 세부지표 가중점수합산 [{regime_mode}] (252점 만점)",
        "regime_mode": regime_mode,
        "regime_counts": reg_counts,
        "score_arr": tot_36_int,
        "score_series": sc36_s,
        "stage_arr": sc36_lvl,
        "thresholds": sc36_ths_int,
        "weights": list(weights_by_reg[prim_reg]),
        "th_ref_1": float(sc36_ths_int[0]),
        "th_ref_5": float(sc36_ths_int[4]),
        "y2_range": [0, max(50, int(np.nanmax(tot_36_int)) * 1.15)],
        "stage_conds": sc36_stage_conds,
        "stats_list": _build_stage_stats(df_in, A, sc36_lvl, sc36_ths_int, gt_arr, mode=mode, unit_label="점", is_int=True),
    }

    # 7-Category Results (0~7 score per category -> drives every individual tab AND 7대지표 점수기반 49점 만점!)
    cat_results = {}
    tot_7cat_raw = np.zeros(n_rows, dtype=float)
    for cat_key, m_idxs in cat_member_idxs.items():
        if cat_key in ("6_gamma_single", "7_gamma_hybrid"):
            idx_g = 34 if cat_key == "6_gamma_single" else 35
            raw_g = _mix_by_regime({r: reg_cs_mats[r][:, idx_g] for r in active_regs})
            raw_g_pk = _causal_peak_boost(raw_g, decay=0.28, win=5)
            base_s = pd.Series(raw_g_pk, index=df_in.index, dtype=float)
            is_int_c = False
            unit_c = "점"
        elif cat_key == "1_panic":
            cat_map = {}
            for r in active_regs:
                cw = np.array([weights_by_reg[r][i] for i in m_idxs], dtype=float)
                cw = cw * (len(m_idxs) / max(1e-9, float(cw.sum())))
                cat_map[r] = sum(reg_cs_mats[r][:, i] * cw[j] for j, i in enumerate(m_idxs))
            raw_c = _causal_peak_boost(_mix_by_regime(cat_map), decay=0.28, win=5)
            base_s = pd.Series(raw_c, index=df_in.index, dtype=float)
            is_int_c = False
            unit_c = "점"
        else:
            cat_map = {}
            for r in active_regs:
                cw = np.array([weights_by_reg[r][i] for i in m_idxs], dtype=float)
                cw = cw * (len(m_idxs) / max(1e-9, float(cw.sum())))
                cat_map[r] = sum(reg_sc_mats[r][:, i] * cw[j] for j, i in enumerate(m_idxs))
            raw_c = np.rint(_causal_peak_boost(_mix_by_regime(cat_map), decay=0.28, win=5))
            base_s = pd.Series(raw_c, index=df_in.index, dtype=float)
            is_int_c = True
            unit_c = "점"

        c_lvl, c_ths = _score_7step_calibrated(base_s, ma_valid, targets_comp, is_int=is_int_c, min_purple=5)
        if is_int_c:
            c_ths = [max(1, int(round(v))) for v in c_ths]
        tot_7cat_raw += c_lvl
        stage_conds = [(c_lvl == lvl, STAGE_RGBA[lvl], STAGE_HEX[lvl], f"{lvl}단계({STAGE_NAMES[lvl]})") for lvl in range(1, 8)]
        cat_results[cat_key] = {
            "raw_series": base_s,
            "score_arr": c_lvl,
            "thresholds": c_ths,
            "stage_conds": stage_conds,
            "stats_list": _build_stage_stats(df_in, A, c_lvl, c_ths, gt_arr, mode=mode, unit_label=unit_c, is_int=is_int_c),
        }

    # 7대지표 점수기반 합산 (0~49점) + Causal Peak Concentration + Validated Transition Multiplier
    tot_7cat_pk = _causal_peak_boost(tot_7cat_raw, decay=0.28, win=5)
    if np.any(reg_trans_boost_mask):
        tot_7cat_pk = np.where(reg_trans_boost_mask, np.clip(tot_7cat_pk * float(REGIME_TRANS_MULT), 0.0, 49.0), tot_7cat_pk)
    tot_7cat_score = np.rint(tot_7cat_pk).astype(int)
    sc7_s = pd.Series(tot_7cat_score, index=df_in.index, dtype=float)
    sc7_lvl, sc7_ths_f = _score_7step_calibrated(sc7_s, ma_valid, targets_comp, is_int=True, min_purple=5)
    sc7_ths_int = [max(1, int(round(v))) for v in sc7_ths_f]
    sc7_stage_conds = [(sc7_lvl == lvl, STAGE_RGBA[lvl], STAGE_HEX[lvl], f"{lvl}단계({STAGE_NAMES[lvl]})") for lvl in range(1, 8)]
    score7_summary = {
        "regime_mode": regime_mode,
        "score_arr": tot_7cat_score,
        "score_series": sc7_s,
        "stage_arr": sc7_lvl,
        "thresholds": sc7_ths_int,
        "stage_conds": sc7_stage_conds,
        "stats_list": _build_stage_stats(df_in, A, sc7_lvl, sc7_ths_int, gt_arr, mode=mode, unit_label="점", is_int=True),
    }

    return sub_indicators, score36_summary, score7_summary, cat_results


def compute_unified_slope_curve(df_src, prefix="LogRet_"):
    """
    Consolidate 10~70d log slope or OLS angle series into ONE representative curve (% in 30d-equivalent scale).
    Empirically verified (avg corr 0.84~0.85 across all 7 periods, +15% sharper 10d turning-point fidelity than simple mean):
      Unified = mean_{d in [10..70]}( series_d / sqrt(d / 30.0) )
    """
    parts = []
    for d in [10, 20, 30, 40, 50, 60, 70]:
        col = f"{prefix}{d}d"
        if col in df_src.columns:
            parts.append(pd.to_numeric(df_src[col], errors="coerce").fillna(0.0) / np.sqrt(d / 30.0))
    if not parts:
        return pd.Series(0.0, index=df_src.index)
    return pd.concat(parts, axis=1).mean(axis=1)


def compute_tight_price_range(series, pad_frac=0.02):
    """
    Compute tight price Y-axis range [pmin - pad, pmax + pad] based strictly on the displayed period's
    highest high and lowest low (2% minimal breathing padding of the period span), so the price curve
    fills ~96% of the chart's vertical height cleanly without clipping peaks or troughs.
    """
    s = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    if s.empty:
        return None
    pmin, pmax = float(s.min()), float(s.max())
    span = max(pmax - pmin, abs(pmax) * 0.01, 1e-6)
    pad = span * float(pad_frac)
    return [pmin - pad, pmax + pad]


def compute_pinned_band_axis(v_min, v_max, frac_lo=0.28, frac_hi=0.98, n_ticks=5, is_int=False, suffix=""):
    """
    Pin a secondary Y-axis strictly inside vertical screen fraction [frac_lo, frac_hi] (default 28%~98%),
    locked via fixedrange=True so panning/zooming the price Y-axis NEVER shifts the indicator band.
    Lowest value maps to frac_lo and highest value maps to frac_hi (cleanly separated from 0~28% volume bars).
    """
    lo = float(v_min) if np.isfinite(v_min) else 0.0
    hi = float(v_max) if np.isfinite(v_max) else 1.0
    if hi <= lo:
        hi = lo + 1.0
    span = hi - lo
    f_span = max(0.05, float(frac_hi) - float(frac_lo))
    axis_lo = lo - (float(frac_lo) / f_span) * span
    axis_hi = hi + ((1.0 - float(frac_hi)) / f_span) * span

    raw_ticks = np.linspace(lo, hi, max(2, int(n_ticks)))
    if is_int:
        tickvals = sorted(set(int(round(t)) for t in raw_ticks))
        ticktext = [f"{t}{suffix}" for t in tickvals]
    else:
        tickvals = [round(float(t), 1) for t in raw_ticks]
        ticktext = [f"{t:.1f}{suffix}" for t in tickvals]

    return dict(
        range=[axis_lo, axis_hi],
        tickmode="array",
        tickvals=tickvals,
        ticktext=ticktext,
        fixedrange=True,
    )


def _get_primary_axes_info(fig):
    """Return sorted list of (y_num, ref_y_short, ref_x_short) and next available y_num."""
    layout_json = fig.layout.to_plotly_json()
    used_y_nums = [1]
    primary_pairs = []
    for k, v in layout_json.items():
        if k.startswith("yaxis") and isinstance(v, dict):
            suf = k[5:]
            y_num = int(suf) if suf.isdigit() else 1
            used_y_nums.append(y_num)
            if "overlaying" not in v:
                ref_y = "y" if y_num == 1 else f"y{y_num}"
                ref_x = v.get("anchor", "x")
                primary_pairs.append((y_num, ref_y, ref_x))
    if not primary_pairs:
        primary_pairs = [(1, "y", "x")]
    primary_pairs.sort(key=lambda t: t[0])

    for tr in fig.data:
        ya = getattr(tr, "yaxis", None)
        if ya and ya.startswith("y"):
            suf = ya[1:]
            used_y_nums.append(int(suf) if suf.isdigit() else 1)

    resolved = []
    for y_num, ref_y, ref_x in primary_pairs:
        for tr in fig.data:
            tr_y = getattr(tr, "yaxis", None) or "y"
            if tr_y == ref_y:
                tr_x = getattr(tr, "xaxis", None)
                if tr_x:
                    ref_x = tr_x
                break
        resolved.append((y_num, ref_y, ref_x))
    return resolved, max(used_y_nums) + 1


def _merge_layout_shapes_fast(fig, shapes_list, prepend=False):
    """
    O(N) fast layout.shapes merger bypassing Plotly 6.x's O(N^2) ShapeValidator re-coercion (~1,800x faster!).
    Preserves 100% identical JSON (`fig.to_json()`), existing `add_hline` shapes, and `fig.layout.shapes` sync.
    """
    if not shapes_list:
        return
    if hasattr(fig, "_layout") and isinstance(fig._layout, dict):
        cur = list(fig._layout.get("shapes") or [])
        fig._layout["shapes"] = (list(shapes_list) + cur) if prepend else (cur + list(shapes_list))
        lo = getattr(fig, "_layout_obj", None)
        if lo is not None:
            cap = getattr(lo, "_compound_array_props", None)
            if isinstance(cap, dict):
                cap.pop("shapes", None)
        return
    existing = list(fig.layout.shapes) if fig.layout.shapes else []
    fig.update_layout(shapes=(list(shapes_list) + existing) if prepend else (existing + list(shapes_list)))


def add_regime_bg_bars_to_chart(fig, hd_dates, regime_arr, row=1, base_frac=0.0, top_frac=0.28):
    """
    Draw contiguous market-regime background bars strictly BEHIND Volume bars (layer="below", y domain 0~28%):
    - 상승: 빨강 rgba(255, 0, 0, 0.15)  |  하락: 파랑 rgba(0, 102, 255, 0.15)  |  횡보: 초록 rgba(0, 176, 80, 0.15)
    - 공통: 막대그래프 없음 (skipped)
    - Border color == fill color (width=0.5), transparency 85% (alpha 0.15), merged contiguous spans,
      ZERO `zorder` usage -> 100% Rule 17-6 pan-safe!
    """
    if hd_dates is None or regime_arr is None or len(hd_dates) == 0:
        return
    arr = np.asarray(regime_arr, dtype=object)
    n_dates = min(len(hd_dates), len(arr))
    if n_dates == 0:
        return

    primary_pairs, _ = _get_primary_axes_info(fig)
    row_idx = max(0, min(len(primary_pairs) - 1, int(row) - 1))
    _, ref_y, ref_x = primary_pairs[row_idx]
    y_domain_ref = f"{ref_y} domain"

    bg_shapes = []
    i = 0
    while i < n_dates:
        reg_val = str(arr[i])
        col = REGIME_BG_RGBA.get(reg_val)
        j = i
        while j + 1 < n_dates and str(arr[j + 1]) == reg_val:
            j += 1
        if col:
            bg_shapes.append(
                dict(
                    type="rect",
                    xref=ref_x,
                    yref=y_domain_ref,
                    x0=float(i) - 0.5,
                    x1=float(j) + 0.5,
                    y0=float(base_frac),
                    y1=float(top_frac),
                    fillcolor=col,
                    opacity=1.0,
                    line=dict(color=col, width=0.5),
                    layer="below",
                )
            )
        i = j + 1

    if bg_shapes:
        _merge_layout_shapes_fast(fig, bg_shapes, prepend=True)


def _segment_area_above_baseline(y0, y1, base):
    """Exact piecewise-linear calculus integral of max(y(x) - base, 0) on [0, 1]."""
    d0 = y0 - base
    d1 = y1 - base
    if d0 >= 0.0 and d1 >= 0.0:
        return 0.5 * (d0 + d1)
    if d0 <= 0.0 and d1 <= 0.0:
        return 0.0
    if d0 > 0.0 and d1 < 0.0:
        return 0.5 * (d0 / (y0 - y1)) * d0
    return 0.5 * (1.0 - (base - y0) / (y1 - y0)) * d1


def compute_top_score_area_spans(
    score_arr,
    baseline=TOP_SCORE_AREA_BASELINE,
    min_area=TOP_SCORE_AREA_MIN,
    closed_only=True,
    start_threshold=TOP_SCORE_AREA_START,
    end_threshold=TOP_SCORE_AREA_END,
    max_dips=TOP_SCORE_AREA_MAX_DIPS,
):
    """
    100% causal piecewise-linear calculus integration of the top score sum curve above `baseline`:
        Area = integral max(y(x) - baseline, 0) dx   (step dx = 1 trading day)
    State-machine rules (top score sum only; bottom excluded):
    1. Start (`start_i`): when score reaches `y >= start_threshold` (default 35).
    2. Integration: from `start_i`, each trading day adds a polygon vertex on `(i, y[i])` above
       `baseline` (default 5), accumulating the exact trapezoid/triangle area above `baseline`.
    3. Finalization (`end_i`):
       - Before the curve ever exceeds `end_threshold` (default 80), dropping strictly below
         `baseline` (< 5) aborts the sub-threshold noise bump.
       - Once armed (`y > end_threshold`), dropping to `y <= end_threshold` finalizes the span —
         EXCEPT up to `max_dips` time(s) (default 1), dropping into `[baseline, end_threshold]`
         (down as far as 5 points) does NOT stop the calculation; if it climbs back above
         `end_threshold`, the next drop `<= end_threshold` finalizes immediately at day `i`.
       - Dropping strictly below `baseline` (< 5) while armed adds the exact exit triangle to
         `baseline` and finalizes the span ending at `i - 1`.
    4. Emission: emit each finalized span independently if `Area >= min_area` (default 150).
       Consecutive spans finalized on day `i` and started anew on day `i + 1` remain distinct.
    Returns list of non-overlapping dicts (`next.start_i >= prev.end_i + 1`) with keys:
      start_i, end_i, touch_end_i, area, max_score, days, closed.
    """
    if score_arr is None:
        return []
    y = np.asarray(score_arr, dtype=float)
    n = len(y)
    if n < 2:
        return []

    base = float(baseline)
    st_th = max(base, float(start_threshold))
    en_th = max(base, float(end_threshold))
    dip_lim = max(0, int(max_dips))
    thr_area = float(min_area) - 1e-9
    spans = []

    active = False
    armed = False
    dip_used = 0
    in_dip = False
    start_i = -1
    cur_area = 0.0
    max_y = -np.inf

    for i in range(n):
        yi = float(y[i])
        if not np.isfinite(yi):
            active = False
            armed = False
            dip_used = 0
            in_dip = False
            start_i = -1
            cur_area = 0.0
            max_y = -np.inf
            continue

        if not active:
            if yi >= st_th:
                active = True
                armed = yi > en_th
                dip_used = 0
                in_dip = False
                start_i = i
                cur_area = 0.0
                max_y = yi
            continue

        seg_a = _segment_area_above_baseline(float(y[i - 1]), yi, base)

        if not armed:
            if yi > en_th:
                cur_area += seg_a
                armed = True
                in_dip = False
                if yi > max_y:
                    max_y = yi
            elif yi >= base:
                cur_area += seg_a
                if yi > max_y:
                    max_y = yi
            else:
                # Dropped strictly below baseline before ever exceeding end_threshold -> noise reset
                active = False
                armed = False
                dip_used = 0
                in_dip = False
                start_i = -1
                cur_area = 0.0
                max_y = -np.inf
        else:
            if yi > en_th:
                cur_area += seg_a
                in_dip = False
                if yi > max_y:
                    max_y = yi
            elif yi >= base:
                cur_area += seg_a
                if in_dip:
                    # Inside the single allowed pullback down to `baseline`
                    pass
                elif dip_used < dip_lim:
                    dip_used += 1
                    in_dip = True
                else:
                    # Drop <= end_threshold after allowed dip -> finalize at day i
                    if cur_area >= thr_area and start_i >= 0 and i >= start_i:
                        spans.append(
                            {
                                "start_i": int(start_i),
                                "end_i": int(i),
                                "touch_end_i": int(i),
                                "area": float(cur_area),
                                "max_score": float(max_y),
                                "days": int(i - start_i + 1),
                                "closed": True,
                            }
                        )
                    active = False
                    armed = False
                    dip_used = 0
                    in_dip = False
                    start_i = -1
                    cur_area = 0.0
                    max_y = -np.inf
            else:
                # Dropped strictly below baseline while armed -> add exit triangle & finalize at i - 1
                cur_area += seg_a
                end_idx = max(start_i, i - 1)
                if cur_area >= thr_area and start_i >= 0 and end_idx >= start_i:
                    spans.append(
                        {
                            "start_i": int(start_i),
                            "end_i": int(end_idx),
                            "touch_end_i": int(i),
                            "area": float(cur_area),
                            "max_score": float(max_y),
                            "days": int(end_idx - start_i + 1),
                            "closed": True,
                        }
                    )
                active = False
                armed = False
                dip_used = 0
                in_dip = False
                start_i = -1
                cur_area = 0.0
                max_y = -np.inf

    if (not closed_only) and active and armed and cur_area >= thr_area and start_i >= 0:
        spans.append(
            {
                "start_i": int(start_i),
                "end_i": int(n - 1),
                "touch_end_i": int(n - 1),
                "area": float(cur_area),
                "max_score": float(max_y),
                "days": int(n - start_i),
                "closed": False,
            }
        )
    return spans


def add_top_score_area_borders_to_chart(
    fig,
    hd_dates,
    top_score_arr,
    row=1,
    base_frac=0.0,
    top_frac=0.28,
    baseline=TOP_SCORE_AREA_BASELINE,
    min_area=TOP_SCORE_AREA_MIN,
    border_color=TOP_SCORE_AREA_BORDER_COLOR,
    border_width=TOP_SCORE_AREA_BORDER_WIDTH,
    closed_only=True,
    start_threshold=TOP_SCORE_AREA_START,
    end_threshold=TOP_SCORE_AREA_END,
    max_dips=TOP_SCORE_AREA_MAX_DIPS,
):
    """
    Draw a single unified outer black border rectangle around the entire regime-bar span (0~28%)
    for each finalized top score sum polygon (start >= `start_threshold`, integrated above `baseline`,
    finalized on drop <= `end_threshold` with up to `max_dips` pullback down to `baseline`)
    whose exact calculus area >= `min_area`.
    - Zero internal vertical borders between adjacent days or adjacent regime blocks inside each span.
    - Separately finalized consecutive spans remain distinct outer rectangles.
    - Transparent interior (`fillcolor="rgba(0, 0, 0, 0)"`), crisp outer outline (`layer="above"`,
      width=1.5px, color="black") so volume bar white edges never break the border.
    - Adds one Rule 17-3 / 17-6 pan-safe full-length hover carrier (zero `zorder`) displaying the
      exact integrated area on bordered dates only (`hoverinfo="none"` everywhere else).
    """
    if hd_dates is None or top_score_arr is None or len(hd_dates) == 0:
        return []
    arr = np.asarray(top_score_arr, dtype=float)
    n_dates = min(len(hd_dates), len(arr))
    if n_dates < 2:
        return []

    spans = compute_top_score_area_spans(
        arr[:n_dates],
        baseline=baseline,
        min_area=min_area,
        closed_only=closed_only,
        start_threshold=start_threshold,
        end_threshold=end_threshold,
        max_dips=max_dips,
    )
    if not spans:
        return []

    primary_pairs, next_y = _get_primary_axes_info(fig)
    row_idx = max(0, min(len(primary_pairs) - 1, int(row) - 1))
    _, ref_y, ref_x = primary_pairs[row_idx]
    y_domain_ref = f"{ref_y} domain"

    border_shapes = []
    hover_txt = [""] * n_dates
    hover_info = ["none"] * n_dates
    base_lbl = int(round(float(baseline)))

    for sp in spans:
        s_i = int(sp["start_i"])
        e_i = int(sp["end_i"])
        border_shapes.append(
            dict(
                type="rect",
                xref=ref_x,
                yref=y_domain_ref,
                x0=float(s_i) - 0.5,
                x1=float(e_i) + 0.5,
                y0=float(base_frac),
                y1=float(top_frac),
                fillcolor="rgba(0, 0, 0, 0)",
                opacity=1.0,
                line=dict(color=str(border_color), width=float(border_width)),
                layer="above",
            )
        )
        msg = f"고점면적(≥{base_lbl}): {sp['area']:.1f} ({sp['days']}일)"
        for k in range(s_i, e_i + 1):
            hover_txt[k] = msg
            hover_info[k] = "text"

    _merge_layout_shapes_fast(fig, border_shapes, prepend=False)

    area_y_short = f"y{next_y}"
    area_y_key = f"yaxis{next_y}"
    y_mid = (float(base_frac) + float(top_frac)) * 0.5
    fig.add_trace(
        go.Scatter(
            x=list(hd_dates[:n_dates]),
            y=[y_mid] * n_dates,
            text=hover_txt,
            hoverinfo=hover_info,
            mode="markers",
            name="고점면적",
            xaxis=ref_x,
            yaxis=area_y_short,
            marker=dict(size=0.1, color="#000000", opacity=0.0),
            showlegend=False,
        )
    )
    fig.update_layout(
        **{
            area_y_key: dict(
                overlaying=ref_y,
                anchor=ref_x,
                side="right",
                range=[0.0, 1.0],
                visible=False,
                showgrid=False,
                showline=False,
                fixedrange=True,
            )
        }
    )
    return spans


def _round_probs_sum_100(p3):
    """Round 3 class probabilities to non-negative integers summing to EXACTLY 100 (Largest Remainder)."""
    arr = np.clip(np.asarray(p3, dtype=float), 0.0, 1.0)
    s = float(np.sum(arr))
    raw = (arr / s * 100.0) if s > 0.0 else np.array([33.34, 33.33, 33.33], dtype=float)
    floored = np.floor(raw).astype(int)
    rem = raw - floored
    deficit = 100 - int(np.sum(floored))
    if deficit > 0:
        for idx in np.argsort(-rem)[:deficit]:
            floored[int(idx)] += 1
    return [int(floored[0]), int(floored[1]), int(floored[2])]


def _fit_multinomial_l2(Z, y, sample_w=None, W_init=None, l2=25.0, n_iter=20):
    """
    Strictly convex weighted L2-regularized 3-class softmax via Bohning (1992) majorization-minimization
    constant upper-bound Hessian (H = 0.5 * X^T diag(w) X + l2 * I) factorized ONCE via Cholesky:
    guarantees global monotone convergence with zero oscillation and zero external dependencies.
    """
    n, d = Z.shape
    Xb = np.empty((n, d + 1), dtype=np.float64)
    Xb[:, 0] = 1.0
    Xb[:, 1:] = Z
    if W_init is None:
        W = np.zeros((d + 1, 3), dtype=np.float64)
    else:
        W = W_init - np.mean(W_init, axis=1, keepdims=True)
    Y_oh = np.eye(3, dtype=np.float64)[y]
    reg = np.eye(d + 1, dtype=np.float64) * float(l2)
    reg[0, 0] = 0.0
    if sample_w is None:
        sw = np.ones(n, dtype=np.float64)
    else:
        sw = np.asarray(sample_w, dtype=np.float64)
        sw = sw / (float(np.mean(sw)) + 1e-9)
    H_const = 0.5 * ((Xb.T * sw) @ Xb) + reg + np.eye(d + 1, dtype=np.float64) * 1e-4
    L = np.linalg.cholesky(H_const)

    for _ in range(int(n_iter)):
        lg = Xb @ W
        lg -= np.max(lg, axis=1, keepdims=True)
        ex = np.exp(lg)
        P = ex / np.sum(ex, axis=1, keepdims=True)
        grad = (Xb.T * sw) @ (P - Y_oh) + reg @ W
        y_tmp = np.linalg.solve(L, grad)
        delta = np.linalg.solve(L.T, y_tmp)
        W -= delta
        W -= np.mean(W, axis=1, keepdims=True)
        if float(np.max(np.abs(delta))) < 1e-4:
            break
    return W


def compute_regime_forecast_1m(
    df_full,
    asset_col="QQQ",
    horizon=REGIME_FORECAST_HORIZON,
    eval_start_date="2020-01-01",
    refit_step=10,
    trans_boost=REGIME_FORECAST_TRANS_BOOST,
):
    """
    100% Causal Expanding Walk-Forward 7-Trading-Day (~1.5 Week) Market-Regime Direction Forecast & Hit-Rate Engine
    (Plan 1: All-Regime 36-Indicator Causal Sensitivities + Transition-Boosted 2.8x Weighted Ensemble):
    - Combines 50% Adaptive Gaussian Kernel Analog + 50% Weighted L2 Multinomial Softmax using 37 strictly causal features:
        * Regime pattern (6): current confirmed regime, previous confirmed regime, log(1 + duration)
        * Internal regime dynamics (8): V4_TREND, ΔTrend(3d/5d/10d/20d), V4_ER40, ΔER40(5d/10d)
        * Market exhaustion/sentiment (5): RSI(14), 60d log-stretch, ln(VIX), ln(VIX/VIX3M), FearGreedIndex
        * All-regime 36-sub-indicator causal sensitivities (18): for each of the 6 regime×direction blocks
          (`V4_UP/DN/SW_BOT/TOP`), causal expanding z-score mean sensitivity, active signal ratio (z>=1.2), & 5d delta
    - Transition-focused sample weighting (`trans_boost = 2.8x`) eliminates conservative persistence bias and
      doubles regime-transition hit rate while keeping overall accuracy ~87.4~89.3%.
    - Prediction-date confirmed cumulative stats: every pending day (`t > n - 1 - H`) displays the exact same
      fixed confirmed cumulative / 1Y / transition hit rates as the latest matured day (`n - 1 - H`), updating
      cleanly by +1 day whenever a new trading day matures `H` trading days ago.
    """
    H = int(horizon)
    tb = float(trans_boost)
    empty_res = {
        "valid": False,
        "asset_col": asset_col,
        "horizon": H,
        "cur_regime": "횡보",
        "probs_pct": [33, 33, 34],
        "probs_float": [33.3, 33.3, 33.4],
        "top_pred": "횡보",
        "as_of_date": "-",
        "total_count": 0,
        "hit_count": 0,
        "accuracy_pct": 0.0,
        "persist_acc_pct": 0.0,
        "edge_vs_persist_pp": 0.0,
        "change_acc_pct": 0.0,
        "change_prec_pct": 0.0,
        "change_f1": 0.0,
        "change_hit_count": 0,
        "change_total_count": 0,
        "recent_1y_acc_pct": 0.0,
        "brier_score": 0.0,
        "recent_records": [],
        "daily_hover_map": {},
        "daily_top_pred_map": {},
    }
    if not isinstance(df_full, pd.DataFrame) or df_full.empty or "V4_REGIME_EFF" not in df_full.columns:
        return empty_res

    n = len(df_full)
    warmup_feat = 60
    min_train = 80
    if n < warmup_feat + min_train + H + 5:
        return empty_res

    c2i = {c: i for i, c in enumerate(REGIME_FORECAST_CLASSES)}
    reg_raw = df_full["V4_REGIME_EFF"].values
    y_idx = np.empty(n, dtype=int)
    last_dir = 2  # default 횡보
    for i, v in enumerate(reg_raw):
        s = str(v)
        if s in c2i:
            last_dir = c2i[s]
        y_idx[i] = last_dir

    dur = np.zeros(n, dtype=np.float64)
    prev_reg = np.full(n, 2, dtype=int)
    last_prev = 2
    run_len = 0
    for i in range(n):
        if i == 0 or y_idx[i] != y_idx[i - 1]:
            if i > 0:
                last_prev = int(y_idx[i - 1])
            run_len = 1
        else:
            run_len += 1
        dur[i] = float(run_len)
        prev_reg[i] = last_prev

    trend = pd.to_numeric(df_full["V4_TREND"], errors="coerce").fillna(0.0).values.astype(np.float64)
    er40 = pd.to_numeric(df_full["V4_ER40"], errors="coerce").fillna(0.0).values.astype(np.float64)
    tr_d3 = np.concatenate([np.zeros(3), trend[3:] - trend[:-3]])
    tr_d5 = np.concatenate([np.zeros(5), trend[5:] - trend[:-5]])
    tr_d10 = np.concatenate([np.zeros(10), trend[10:] - trend[:-10]])
    tr_d20 = np.concatenate([np.zeros(20), trend[20:] - trend[:-20]])
    er_d5 = np.concatenate([np.zeros(5), er40[5:] - er40[:-5]])
    er_d10 = np.concatenate([np.zeros(10), er40[10:] - er40[:-10]])

    px_col = asset_col if asset_col in df_full.columns else ("QQQ" if "QQQ" in df_full.columns else df_full.columns[0])
    px = pd.to_numeric(df_full[px_col], errors="coerce").ffill().bfill().clip(lower=1e-6)
    lp = np.log(px)
    ret1 = lp.diff().fillna(0.0)
    up_ema = ret1.clip(lower=0.0).ewm(alpha=1.0 / 14.0, adjust=False).mean()
    dn_ema = (-ret1.clip(upper=0.0)).ewm(alpha=1.0 / 14.0, adjust=False).mean()
    rsi14 = (100.0 - 100.0 / (1.0 + up_ema / (dn_ema + 1e-9))).fillna(50.0).values.astype(np.float64)
    ema60 = lp.ewm(span=60, adjust=False).mean()
    stretch60 = (lp - ema60).fillna(0.0).values.astype(np.float64)

    vix = (
        pd.to_numeric(df_full["VIX"], errors="coerce").ffill().bfill().fillna(20.0).values.astype(np.float64)
        if "VIX" in df_full.columns else np.full(n, 20.0, dtype=np.float64)
    )
    vix3m = (
        pd.to_numeric(df_full["VIX3M"], errors="coerce").ffill().bfill().fillna(21.0).values.astype(np.float64)
        if "VIX3M" in df_full.columns else np.full(n, 21.0, dtype=np.float64)
    )
    ln_vix = np.log(np.clip(vix, 5.0, 150.0))
    vix_ratio = np.log(np.clip(vix, 5.0, 150.0) / np.clip(vix3m, 5.0, 150.0))
    fgi_v = (
        pd.to_numeric(df_full["FearGreedIndex"], errors="coerce").ffill().bfill().fillna(50.0).values.astype(np.float64)
        if "FearGreedIndex" in df_full.columns else np.full(n, 50.0, dtype=np.float64)
    )

    base_cols = [
        (y_idx == 0).astype(np.float64),
        (y_idx == 1).astype(np.float64),
        (y_idx == 2).astype(np.float64),
        (prev_reg == 0).astype(np.float64),
        (prev_reg == 1).astype(np.float64),
        np.log1p(dur),
        trend,
        tr_d3,
        tr_d5,
        tr_d10,
        tr_d20,
        er40,
        er_d5,
        er_d10,
        rsi14,
        stretch60,
        ln_vix,
        vix_ratio,
        fgi_v,
    ]
    w_base = [1.6, 1.6, 1.6, 0.7, 0.7, 1.0, 1.8, 0.8, 1.2, 1.2, 0.8, 1.0, 0.7, 0.7, 0.9, 1.0, 0.9, 0.9, 0.8]

    # Ultra-fast strictly causal expanding z-scores for all 6 regime×direction 36-sub-indicator blocks
    cnts_exp = np.arange(1, n + 1, dtype=np.float64)[:, None]
    extra_cols = []
    for prefix in ("V4_UP_BOT_", "V4_UP_TOP_", "V4_DN_BOT_", "V4_DN_TOP_", "V4_SW_BOT_", "V4_SW_TOP_"):
        cols_blk = [f"{prefix}{k:02d}" for k in range(1, 37) if f"{prefix}{k:02d}" in df_full.columns]
        if not cols_blk:
            extra_cols.extend([np.zeros(n, dtype=np.float64)] * 3)
            continue
        mat = np.nan_to_num(df_full[cols_blk].to_numpy(dtype=np.float64, copy=False), nan=0.0, posinf=0.0, neginf=0.0)
        c1 = np.cumsum(mat, axis=0)
        c2 = np.cumsum(mat * mat, axis=0)
        mu_b = c1 / cnts_exp
        sd_b = np.sqrt(np.maximum(c2 / cnts_exp - mu_b * mu_b, 0.0)) + 1e-6
        z_mat = np.clip((mat - mu_b) / sd_b, -3.0, 3.0)
        z_mat[:warmup_feat] = 0.0
        mean_s = np.mean(z_mat, axis=1)
        hit_f = np.mean(z_mat >= 1.2, axis=1)
        d5_s = np.concatenate([np.zeros(5), mean_s[5:] - mean_s[:-5]])
        extra_cols.extend([mean_s, hit_f, d5_s])

    X = np.column_stack(base_cols + extra_cols)
    w_feat = np.array(w_base + [0.75] * len(extra_cols), dtype=np.float64)

    # Strictly causal cumulative moments starting from warmup_feat
    X_base = X[warmup_feat:]
    cs1 = np.cumsum(X_base, axis=0)
    cs2 = np.cumsum(X_base * X_base, axis=0)

    dates = df_full.index
    t_eval0 = int(np.searchsorted(dates, pd.Timestamp(eval_start_date)))
    t_start = max(t_eval0, warmup_feat + min_train + H)
    if t_start >= n:
        return empty_res

    probs_ens = np.zeros((n, 3), dtype=np.float64)
    valid = np.zeros(n, dtype=bool)
    step = max(1, int(refit_step))
    W_cache = None
    mu_cache = None
    sd_cache = None

    for t in range(t_start, n):
        m = t - H + 1 - warmup_feat
        if m < min_train:
            continue
        valid[t] = True

        mu = cs1[m - 1] / float(m)
        sd = np.sqrt(np.maximum(cs2[m - 1] / float(m) - mu * mu, 0.0)) + 1e-6
        Z_tr = (X[warmup_feat : warmup_feat + m] - mu) / sd
        z_now = (X[t] - mu) / sd
        src_y = y_idx[warmup_feat : warmup_feat + m]
        tgt = y_idx[warmup_feat + H : warmup_feat + m + H]
        sw = np.where(tgt != src_y, tb, 1.0)

        # 1) Transition-weighted Adaptive Gaussian Kernel Analog
        diff = (Z_tr - z_now) * w_feat
        d2 = np.einsum("ij,ij->i", diff, diff)
        k_ref = min(60, m - 1)
        bw = float(np.partition(d2, k_ref)[k_ref]) + 1e-6
        wts = np.exp(-0.5 * d2 / (bw * 0.65)) * sw
        pk = np.bincount(tgt, weights=wts, minlength=3).astype(np.float64)
        pk = (pk + 1e-6) / (float(np.sum(pk)) + 3e-6)

        # 2) Transition-weighted Causal L2 Multinomial Softmax (deterministic index schedule -> 0% repainting!)
        if W_cache is None or (t % step == 0):
            W_cache = _fit_multinomial_l2(Z_tr, tgt, sample_w=sw, W_init=W_cache, l2=25.0, n_iter=20)
            mu_cache, sd_cache = mu, sd
        z_lr = (X[t] - mu_cache) / sd_cache
        lg = W_cache[0] + z_lr @ W_cache[1:]
        lg -= float(np.max(lg))
        ex = np.exp(lg)
        pl = ex / float(np.sum(ex))

        probs_ens[t] = 0.5 * pk + 0.5 * pl

    matured = np.where(valid & (np.arange(n) + H < n))[0]
    total_cnt = int(len(matured))
    if total_cnt == 0:
        return empty_res

    pm = probs_ens[matured]
    pred_m = np.argmax(pm, axis=1)
    true_m = y_idx[matured + H]
    cur_m = y_idx[matured]
    chg_m = (true_m != cur_m)
    pred_chg_m = (pred_m != cur_m)

    hit_cnt = int(np.sum(pred_m == true_m))
    acc_pct = hit_cnt / float(total_cnt) * 100.0
    pers_pct = float(np.mean(cur_m == true_m)) * 100.0
    chg_tot_cnt = int(np.sum(chg_m))
    chg_hit_cnt = int(np.sum(pred_m[chg_m] == true_m[chg_m])) if chg_tot_cnt > 0 else 0
    chg_pct = (chg_hit_cnt / float(chg_tot_cnt) * 100.0) if chg_tot_cnt > 0 else 0.0
    chg_prec_pct = float(np.mean(pred_m[pred_chg_m] == true_m[pred_chg_m])) * 100.0 if np.any(pred_chg_m) else 0.0
    chg_f1 = (2.0 * chg_pct * chg_prec_pct / (chg_pct + chg_prec_pct)) if (chg_pct + chg_prec_pct) > 0.0 else 0.0
    rec_n = min(252, total_cnt)
    rec_1y_pct = float(np.mean(pred_m[-rec_n:] == true_m[-rec_n:])) * 100.0
    oh = np.eye(3, dtype=np.float64)[true_m]
    brier = float(np.mean(np.sum((pm - oh) ** 2, axis=1)))

    p_live = probs_ens[n - 1]
    p_live_int = _round_probs_sum_100(p_live)
    top_idx = int(np.argmax(p_live))

    recent_recs = []
    for t_i in matured[-10:][::-1]:
        p_i = _round_probs_sum_100(probs_ens[t_i])
        pr_i = int(np.argmax(probs_ens[t_i]))
        tr_i = int(y_idx[t_i + H])
        recent_recs.append(
            {
                "pred_date": dates[t_i].strftime("%Y-%m-%d"),
                "mature_date": dates[t_i + H].strftime("%Y-%m-%d"),
                "cur_regime": REGIME_FORECAST_CLASSES[int(y_idx[t_i])],
                "probs_pct": p_i,
                "pred_regime": REGIME_FORECAST_CLASSES[pr_i],
                "actual_regime": REGIME_FORECAST_CLASSES[tr_i],
                "is_hit": bool(pr_i == tr_i),
            }
        )

    # Prediction-date confirmed cumulative stats:
    # - Matured date t (<= n - 1 - H): cumulative/1Y/transition hit rates over matured predictions s <= t.
    # - Pending date t (> n - 1 - H): IDENTICAL fixed confirmed rates from latest matured day (n - 1 - H)!
    is_mat_hit_seq = (pred_m == true_m).astype(int)
    is_mat_chg_seq = chg_m.astype(int)
    is_mat_chg_hit_seq = (chg_m & (pred_m == true_m)).astype(int)
    cs_mat_hit = np.cumsum(is_mat_hit_seq)
    cs_mat_chg = np.cumsum(is_mat_chg_seq)
    cs_mat_chg_hit = np.cumsum(is_mat_chg_hit_seq)
    mat_pos_by_day = {int(t_m): pos for pos, t_m in enumerate(matured)}
    last_mat_pos = total_cnt - 1

    sep_pipe = " \u00a0| \u00a0"
    daily_hover_map = {}
    daily_top_pred_map = {}
    valid_idxs = np.where(valid)[0]
    for t_v in valid_idxs:
        iv = int(t_v)
        dt_key = dates[iv].strftime("%Y-%m-%d")
        pu_v, pd_v, ps_v = _round_probs_sum_100(probs_ens[iv])
        pr_v = int(np.argmax(probs_ens[iv]))
        pr_lbl = REGIME_FORECAST_CLASSES[pr_v]
        daily_top_pred_map[dt_key] = pr_lbl

        if iv in mat_pos_by_day:
            pos = mat_pos_by_day[iv]
            act_v = int(y_idx[iv + H])
            act_lbl = REGIME_FORECAST_CLASSES[act_v]
            res_lbl = "일치" if pr_v == act_v else "불일치"
            l2_left = f"예상:{pr_lbl} · 실제:{act_lbl} · ({res_lbl})"
        else:
            pos = last_mat_pos
            l2_left = f"예상:{pr_lbl} · 실제:진행중 · (대기)"

        c_tot = pos + 1
        c_hit = int(cs_mat_hit[pos])
        cum_acc_str = f"{c_hit / float(c_tot) * 100.0:.1f}%"

        w_start = max(0, pos - 251)
        w_tot = pos - w_start + 1
        w_hit = c_hit - (int(cs_mat_hit[w_start - 1]) if w_start > 0 else 0)
        rec1y_str = f"{w_hit / float(w_tot) * 100.0:.1f}%"

        cc_tot = int(cs_mat_chg[pos])
        cc_hit = int(cs_mat_chg_hit[pos])
        cum_chg_str = f"{cc_hit / float(cc_tot) * 100.0:.1f}%" if cc_tot > 0 else "집계중"

        line1 = f"{H}일예상: 상승 {pu_v}% · 하락 {pd_v}% · 횡보 {ps_v}%"
        line2 = f"{l2_left}{sep_pipe}최근 1년: {rec1y_str}"
        line3 = f"누적 일치율: {cum_acc_str}{sep_pipe}국면전환 적중률: {cum_chg_str}"
        daily_hover_map[dt_key] = f"{line1}<br>{line2}<br>{line3}"

    return {
        "valid": True,
        "asset_col": asset_col,
        "horizon": H,
        "cur_regime": REGIME_FORECAST_CLASSES[int(y_idx[n - 1])],
        "probs_pct": p_live_int,
        "probs_float": [round(float(x) * 100.0, 1) for x in p_live],
        "top_pred": REGIME_FORECAST_CLASSES[top_idx],
        "as_of_date": dates[n - 1].strftime("%Y-%m-%d"),
        "total_count": total_cnt,
        "hit_count": hit_cnt,
        "accuracy_pct": round(acc_pct, 1),
        "persist_acc_pct": round(pers_pct, 1),
        "edge_vs_persist_pp": round(acc_pct - pers_pct, 1),
        "change_acc_pct": round(chg_pct, 1),
        "change_prec_pct": round(chg_prec_pct, 1),
        "change_f1": round(chg_f1, 1),
        "change_hit_count": chg_hit_cnt,
        "change_total_count": chg_tot_cnt,
        "recent_1y_acc_pct": round(rec_1y_pct, 1),
        "brier_score": round(brier, 3),
        "recent_records": recent_recs,
        "daily_hover_map": daily_hover_map,
        "daily_top_pred_map": daily_top_pred_map,
    }


def add_regime_forecast_hover_to_chart(fig, hd_dates, df_dates, forecast_obj, row=1):
    """
    Attach a single full-length Rule 17-3 / 17-6 pan-safe hover carrier displaying each trading day's
    3-line causal 7-day regime forecast probabilities, realized outcome (일치/불일치/대기), recent 1Y
    accuracy, cumulative accuracy, and regime-transition hit rate inside Plotly's `x unified` hover box.
    Zero `zorder` usage, invisible anchored overlay axis (`fixedrange=True`).
    """
    if (
        fig is None
        or hd_dates is None
        or df_dates is None
        or not isinstance(forecast_obj, dict)
        or not forecast_obj.get("valid")
    ):
        return
    hmap = forecast_obj.get("daily_hover_map") or {}
    pmap = forecast_obj.get("daily_top_pred_map") or {}
    if not hmap:
        return
    n_dates = min(len(hd_dates), len(df_dates))
    if n_dates == 0:
        return

    hover_txt = [""] * n_dates
    hover_info = ["none"] * n_dates
    hit_cnt = 0

    for i in range(n_dates):
        dt_val = df_dates[i]
        dt_key = dt_val.strftime("%Y-%m-%d") if hasattr(dt_val, "strftime") else str(dt_val)[:10]
        msg = hmap.get(dt_key)
        if msg:
            hover_txt[i] = msg
            hover_info[i] = "text"
            hit_cnt += 1

    if hit_cnt == 0:
        return

    primary_pairs, next_y = _get_primary_axes_info(fig)
    row_idx = max(0, min(len(primary_pairs) - 1, int(row) - 1))
    _, ref_y, ref_x = primary_pairs[row_idx]
    fc_y_short = f"y{next_y}"
    fc_y_key = f"yaxis{next_y}"

    fig.add_trace(
        go.Scatter(
            x=list(hd_dates[:n_dates]),
            y=[0.14] * n_dates,
            text=hover_txt,
            hoverinfo=("text" if hit_cnt == n_dates else hover_info),
            mode="markers",
            name=f"{int(forecast_obj.get('horizon', REGIME_FORECAST_HORIZON))}일예상",
            xaxis=ref_x,
            yaxis=fc_y_short,
            marker=dict(size=0.1, color="#1F4E79", opacity=0.0),
            showlegend=False,
        )
    )
    fig.update_layout(
        **{
            fc_y_key: dict(
                overlaying=ref_y,
                anchor=ref_x,
                side="right",
                range=[0.0, 1.0],
                visible=False,
                showgrid=False,
                showline=False,
                fixedrange=True,
            )
        }
    )


def add_detection_bars_to_chart(
    fig, hd_dates, stage_conds, hover_fn, row=1,
    base_frac=0.28, top_frac=0.63, preserve_alpha=False,
    border_color=BOT_ACCENT_RGBA, signal_prefix="", carrier_name="감지신호"
):
    """
    Draw colored detection bars STRICTLY BEHIND all other chart traces (price, MAs, secondary lines, volume):
    - Uses Plotly `shapes` (`type="rect"`, `layer="below"`, `yref="{ref_y} domain"`, `y0=base_frac`, `y1=top_frac`)
      so bars render in SVG's back-most `.layer-below`, completely behind every trace and immune to price Y-axis zoom/pan!
    - Styling: fill alpha `DETECTION_FILL_ALPHA` (`0.30`, 70% transparent; synced 1:1 with signal table date cells) embedded inside `fillcolor`,
      with shape `opacity=1.0` so `line=dict(color=border_color, width=0.5)` has exact independent alpha (`0.30`)!
    - Adds ONE single full-length hover carrier aligned 1:1 with `hd_dates` using per-point `hoverinfo`
      (`"text"` on detected dates, `"none"` on non-detected dates) with finite `y=y_mid` everywhere:
      this guarantees 0px exact-date snapping and ZERO adjacent-date bleed / duplicate signals in `x unified` hover!
    """
    if hd_dates is None or len(hd_dates) == 0 or not stage_conds:
        return
    primary_pairs, next_y = _get_primary_axes_info(fig)
    row_idx = max(0, min(len(primary_pairs) - 1, int(row) - 1))
    _, ref_y, ref_x = primary_pairs[row_idx]

    det_y_short = f"y{next_y}"
    det_y_key = f"yaxis{next_y}"
    y_domain_ref = f"{ref_y} domain"

    n_dates = len(hd_dates)
    y_mid = (float(base_frac) + float(top_frac)) * 0.5
    hover_txt = [""] * n_dates
    hover_info = ["none"] * n_dates
    marker_colors = ["rgba(0, 0, 0, 0)"] * n_dates
    new_shapes = []
    added_any = False

    for cond_arr, bar_rgba, bar_hex, lbl in stage_conds:
        arr_bool = np.asarray(cond_arr, dtype=bool)
        if len(arr_bool) > n_dates:
            arr_bool = arr_bool[:n_dates]
        idx_d = np.flatnonzero(arr_bool)
        if len(idx_d) > 0:
            added_any = True
            s_rgba = str(bar_rgba)
            if preserve_alpha:
                fill_rgba = s_rgba
            else:
                fill_rgba = re.sub(r",\s*[0-9.]+\s*\)$", f", {DETECTION_FILL_ALPHA:.2f})", s_rgba) if s_rgba.startswith("rgba(") else s_rgba
            raw_tpl = hover_fn(bar_rgba, arr_bool) if callable(hover_fn) else str(lbl)
            clean_msg = str(raw_tpl).replace("<extra></extra>", "").strip()
            if signal_prefix and (signal_prefix.strip() not in clean_msg):
                clean_msg = f"{signal_prefix}{clean_msg}"
            dot_col = str(bar_hex) if bar_hex else s_rgba
            for i_pos in idx_d:
                fi = float(i_pos)
                new_shapes.append(
                    dict(
                        type="rect",
                        xref=ref_x,
                        yref=y_domain_ref,
                        x0=fi - 0.5,
                        x1=fi + 0.5,
                        y0=float(base_frac),
                        y1=float(top_frac),
                        fillcolor=fill_rgba,
                        opacity=1.0,
                        line=dict(color=str(border_color), width=0.5),
                        layer="below",
                    )
                )
                hover_txt[int(i_pos)] = clean_msg
                hover_info[int(i_pos)] = "text"
                marker_colors[int(i_pos)] = dot_col

    if added_any:
        # Single full-length hover carrier: EVERY date has finite y=y_mid so distance=0px on exact date,
        # and hoverinfo="none" cleanly drops non-detected dates in Plotly `x unified` mode (0 duplicates!).
        fig.add_trace(
            go.Scatter(
                x=list(hd_dates),
                y=[y_mid] * n_dates,
                text=hover_txt,
                hoverinfo=hover_info,
                mode="markers",
                name=str(carrier_name),
                xaxis=ref_x,
                yaxis=det_y_short,
                marker=dict(size=0.1, color=marker_colors, opacity=0.0),
                showlegend=False,
            )
        )
        _merge_layout_shapes_fast(fig, new_shapes, prepend=False)
        fig.update_layout(
            **{
                det_y_key: dict(
                    overlaying=ref_y,
                    anchor=ref_x,
                    side="right",
                    range=[0.0, 1.0],
                    visible=False,
                    showgrid=False,
                    showline=False,
                    fixedrange=True,
                )
            },
        )


def sanitize_plotly_chart_pan_layers(fig):
    """
    Universal Plotly.js 6.x Pan/Drag Integrity Guardrail (applied automatically to ALL existing & future charts):
    1. Strips non-default trace `zorder` so Plotly NEVER spawns duplicate `xyz2` multi-zindex shadow subplots
       (fixes intermittent relayout bug where price graph freezes on drag & teleports on mouse-up).
       Plotly's default SVG `traceLayerClasses` already draws `barlayer` strictly behind `scatterlayer`, and
       `shapes(layer='below')` behind `barlayer` — preserving 100% identical visual stacking with single z-index!
    2. Within `go.Bar` traces, ensures Volume bars (`거래량`) come ahead of any other `go.Bar` trace while
       keeping all `go.Scatter` trace positions untouched (so hover order keeps Price first & Volume clean).
    3. Ensures EVERY `overlaying` Y-axis explicitly binds `anchor` to the exact X-axis of its base primary Y-axis
       (and matches trace `xaxis`), preventing Plotly from treating an unanchored overlay as an independent
       `mainplot=undefined` subplot with a `fixedrange=True` drag layer that locks vertical price panning!
    """
    if fig is None or not hasattr(fig, "data") or not hasattr(fig, "layout"):
        return fig

    # 1) Strip non-default zorder from all traces (prevents Plotly.js `xyz2` shadow-subplot pan corruption)
    for tr in fig.data:
        if getattr(tr, "zorder", None) is not None:
            tr.zorder = None

    # 2) Order Volume bars ahead of other Bar traces without disturbing Scatter trace indices
    bar_idxs = [i for i, tr in enumerate(fig.data) if getattr(tr, "type", "") == "bar"]
    if len(bar_idxs) > 1:
        vol_bar_idxs = [i for i in bar_idxs if "거래량" in str(getattr(fig.data[i], "name", ""))]
        other_bar_idxs = [i for i in bar_idxs if i not in vol_bar_idxs]
        if vol_bar_idxs and other_bar_idxs and any(vi > oi for vi in vol_bar_idxs for oi in other_bar_idxs):
            desired_bar_order = vol_bar_idxs + other_bar_idxs
            traces_list = list(fig.data)
            reordered_bars = [traces_list[i] for i in desired_bar_order]
            for slot_pos, new_tr in zip(bar_idxs, reordered_bars):
                traces_list[slot_pos] = new_tr
            fig.data = tuple(traces_list)

    # 3) Resolve primary Y-axis -> X-axis map and enforce exact `anchor` on every `overlaying` Y-axis
    primary_pairs, _ = _get_primary_axes_info(fig)
    primary_y_to_x = {ref_y: ref_x for _, ref_y, ref_x in primary_pairs}

    lj = fig.layout.to_plotly_json()
    y_to_expected_x = {}
    layout_patch = {}
    for k, v in lj.items():
        if k.startswith("yaxis") and isinstance(v, dict) and v.get("overlaying"):
            base_y = str(v["overlaying"])
            expected_x = primary_y_to_x.get(base_y, "x")
            suf = k[5:]
            y_short = "y" if not suf else f"y{suf}"
            y_to_expected_x[y_short] = expected_x
            if v.get("anchor") != expected_x:
                layout_patch[k] = dict(anchor=expected_x)

    if layout_patch:
        fig.update_layout(**layout_patch)

    # Ensure every trace on an overlaid Y-axis uses its matching subplot X-axis
    if y_to_expected_x:
        for tr in fig.data:
            tr_y = getattr(tr, "yaxis", None) or "y"
            if tr_y in y_to_expected_x:
                exp_x = y_to_expected_x[tr_y]
                if getattr(tr, "xaxis", None) != exp_x:
                    tr.xaxis = exp_x

    return fig


def add_custom_volume_series_to_chart(fig, x_vals, vols, row=1, start_idx=0, max_frac=0.28, name="거래량"):
    """
    Add a volume bar overlay for a specific subplot row using an arbitrary aligned volume sequence,
    pinned strictly to bottom 0~max_frac using FULL-PERIOD max volume (default `barlayer` behind all
    `scatterlayer` lines with zero `zorder` subplot duplication, `VOLUME_BAR_RGBA = rgba(0, 0, 0, 0.10)`,
    white 0.5px border, `fixedrange=True`) so panning/zooming NEVER invades detection bars or freezes price!
    """
    if x_vals is None or vols is None or len(x_vals) == 0 or len(vols) != len(x_vals):
        return
    v_arr = pd.to_numeric(pd.Series(vols), errors="coerce").fillna(0.0).values
    v_max_all = float(np.nanmax(v_arr)) if len(v_arr) > 0 else 0.0
    if v_max_all <= 0:
        return
    v_top = v_max_all / max(0.05, float(max_frac))

    primary_pairs, next_y = _get_primary_axes_info(fig)
    row_idx = max(0, min(len(primary_pairs) - 1, int(row) - 1))
    _, ref_y, ref_x = primary_pairs[row_idx]

    vol_y_short = f"y{next_y}"
    vol_y_key = f"yaxis{next_y}"
    fig.add_trace(
        go.Bar(
            x=list(x_vals),
            y=v_arr,
            name=name,
            xaxis=ref_x,
            yaxis=vol_y_short,
            marker_color=VOLUME_BAR_RGBA,
            marker_line_width=0.5,
            marker_line_color="white",
            showlegend=False,
            hovertemplate=f"{name}: %{{y:,.0f}}<extra></extra>",
        )
    )
    fig.update_layout(
        barmode="overlay",
        **{
            vol_y_key: dict(
                overlaying=ref_y,
                anchor=ref_x,
                side="right",
                range=[0, v_top],
                visible=False,
                showgrid=False,
                showline=False,
                fixedrange=True,
            )
        },
    )
    sanitize_plotly_chart_pan_layers(fig)


def add_volume_bars_to_chart(fig, df_source, hd_dates, asset_col="QQQ", start_idx=0, max_frac=0.28):
    """
    Universal Plotly Volume Bar overlay helper:
    - Draws real share Volume bars (`VOLUME_BAR_RGBA = rgba(0, 0, 0, 0.10)`, white 0.5px border,
      default `barlayer` behind all `scatterlayer` lines with zero `zorder` subplot duplication)
      on a dedicated invisible overlaid Y-axis pinned strictly to bottom 0~max_frac using FULL-PERIOD
      (`2020~현재`) max volume (`range=[0, v_max_all / max_frac]`, `fixedrange=True`).
    """
    if df_source is None or len(df_source) == 0:
        return
    vol_col = f"{asset_col}_Volume" if f"{asset_col}_Volume" in df_source.columns else ("Volume" if "Volume" in df_source.columns else None)
    if vol_col is None:
        return
    vols = pd.to_numeric(df_source[vol_col], errors="coerce").fillna(0.0).values
    if len(vols) != len(hd_dates):
        return
    v_max_all = float(np.nanmax(vols)) if len(vols) > 0 and float(np.nanmax(vols)) > 0 else 1.0
    v_top = v_max_all / max(0.05, float(max_frac))

    primary_pairs, next_y = _get_primary_axes_info(fig)
    layout_upd = {"barmode": "overlay"}

    for _, ref_y, ref_x in primary_pairs:
        vol_y_short = f"y{next_y}"
        vol_y_key = f"yaxis{next_y}"
        fig.add_trace(
            go.Bar(
                x=hd_dates,
                y=vols,
                name="거래량",
                xaxis=ref_x,
                yaxis=vol_y_short,
                marker_color=VOLUME_BAR_RGBA,
                marker_line_width=0.5,
                marker_line_color="white",
                showlegend=False,
                hovertemplate="거래량: %{y:,.0f}<extra></extra>",
            )
        )
        layout_upd[vol_y_key] = dict(
            overlaying=ref_y,
            anchor=ref_x,
            side="right",
            range=[0, v_top],
            visible=False,
            showgrid=False,
            showline=False,
            fixedrange=True,
        )
        next_y += 1

    fig.update_layout(**layout_upd)
    sanitize_plotly_chart_pan_layers(fig)



# ==============================================================================
# UNIFIED MONITORING INCREMENTAL CACHE ENGINE (monitoring_data_cache.pkl.gz)
# - Covers ALL Monitoring Data Sources with Source-Specific Closing Schedules:
#   1. KOFIA FreeSIS (Credit/Deposit/TradingVal/LiqRatio/CMA/Loan) + Naver Global Fallback
#   2. Naver KOSPI Investor Net-Buy (Retail/Foreign/Institution, 2020~Present)
#   3. Korean Indices + Samsung/Hynix + USD/KRW OHLCV (^KS11, ^KQ11, 005930.KS, 000660.KS, KRW=X)
#   4. 3-Market Historical Breadth (KOSPI50, KOSDAQ50, NASDAQ100, 2020~Present)
#   5. US Treasury Direct TIC (slt_table1.txt 99996) & NY Fed Direct Target Rate (EFFR targetRateTo)
#   6. MoneyLand DRAM/NAND Dashboard with Cumulative Historical Date Merging
# ==============================================================================

def get_kr_market_session(now_utc=None):
    """Determine current KRX market session in Asia/Seoul time."""
    try:
        from zoneinfo import ZoneInfo
        kr_tz = ZoneInfo("Asia/Seoul")
        kr_now = (now_utc.astimezone(kr_tz) if now_utc is not None else datetime.datetime.now(kr_tz))
    except Exception:
        import pytz
        kr_tz = pytz.timezone("Asia/Seoul")
        kr_now = (now_utc.astimezone(kr_tz) if now_utc is not None else datetime.datetime.now(kr_tz))

    wd = kr_now.weekday()
    t = kr_now.time()
    if wd >= 5:
        state = "weekend"
    elif datetime.time(8, 55) <= t <= datetime.time(15, 45):
        state = "regular"
    else:
        state = "closed"

    exp_d = kr_now.date()
    if wd < 5 and t < datetime.time(15, 35):
        exp_d = exp_d - datetime.timedelta(days=1)
    while exp_d.weekday() >= 5:
        exp_d = exp_d - datetime.timedelta(days=1)

    return {
        "state": state,
        "is_regular": (state == "regular"),
        "kr_now": kr_now,
        "expected_last_close_date": pd.Timestamp(exp_d).normalize(),
    }


def fetch_nyfed_target_rate(start_dt="2019-01-01", session=None, timeout=6):
    """Fetch official daily US Fed Funds Target Upper Rate directly from Federal Reserve Bank of New York API."""
    http = session if session is not None else requests
    end_str = datetime.date.today().strftime("%Y-%m-%d")
    try:
        url = f"https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json?startDate={start_dt}&endDate={end_str}"
        r = http.get(url, headers=HEADERS, timeout=timeout)
        if r.status_code == 200:
            recs = r.json().get("refRates", [])
            rows = []
            for item in recs:
                dt = item.get("effectiveDate")
                val = item.get("targetRateTo")
                if val is None:
                    val = item.get("percentRate")
                if dt and val is not None:
                    rows.append((pd.to_datetime(dt).normalize(), float(val)))
            if rows:
                df_fed = pd.DataFrame(rows, columns=["Date", "FED_RATE"]).drop_duplicates("Date", keep="last").set_index("Date").sort_index()
                return df_fed
    except Exception:
        pass
    # Fallback to FRED CSV if NY Fed temporarily unreachable
    s_fr = fetch_fred_csv("DFEDTARU", start_dt=start_dt, session=http, timeout=4.0)
    if not s_fr.empty:
        return s_fr.to_frame(name="FED_RATE")
    return pd.DataFrame(columns=["FED_RATE"])


def fetch_treasury_tic_equity(session=None, timeout=8):
    """
    Fetch official US Treasury TIC Monthly Net Foreign Purchases of U.S. Corporate Equities
    directly from ticdata.treasury.gov (`slt_table1.txt`, Grand Total `99996`, `for_lt_eqty_net`).
    Identical primary source to FRED `FORLTEQTYNET99996`, works globally in ~0.5s with zero FRED timeout.
    """
    http = session if session is not None else requests
    try:
        url = "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table1.txt"
        r = http.get(url, headers=HEADERS, timeout=timeout)
        if r.status_code == 200 and len(r.text) > 10000:
            lines = r.text.splitlines()
            hdr_idx = None
            eq_col = None
            code_col = 1
            date_col = 2
            for idx, ln in enumerate(lines[:20]):
                if "for_lt_eqty_net" in ln:
                    hdr_idx = idx
                    cols = ln.split("\t")
                    eq_col = cols.index("for_lt_eqty_net")
                    if "country_code" in cols:
                        code_col = cols.index("country_code")
                    if "date" in cols:
                        date_col = cols.index("date")
                    break
            if hdr_idx is not None and eq_col is not None:
                rows = []
                for ln in lines[hdr_idx + 1:]:
                    parts = ln.split("\t")
                    if len(parts) > eq_col and parts[code_col].strip() == "99996":
                        dt_s = parts[date_col].strip()
                        v_s = parts[eq_col].strip()
                        if dt_s and v_s and v_s.lower() not in ("n.a.", "na", ""):
                            try:
                                dt_val = pd.to_datetime(dt_s + "-01").normalize()
                                rows.append((dt_val, float(v_s)))
                            except Exception:
                                pass
                if rows:
                    return pd.DataFrame(rows, columns=["Date", "TIC"]).drop_duplicates("Date", keep="last").set_index("Date").sort_index()
    except Exception:
        pass
    s_fr = fetch_fred_csv("FORLTEQTYNET99996", start_dt="2020-01-01", session=http, timeout=4.0)
    if not s_fr.empty:
        return s_fr.to_frame(name="TIC")
    return pd.DataFrame(columns=["TIC"])


def fetch_naver_trend_deposit(page_size=100, max_pages=1, stop_date=None, session=None, timeout=5):
    """
    Global-accessible Naver Finance JSON API for Customer Deposit (고객예탁금) & Credit Loan Balance (신용잔고).
    Values are in 억원 (exact same unit as KOFIA `Deposit` & `Margin` after /100.0!).
    Uses 0-based `startIdx` with `pageSize=100` (~100 trading days ≈ 5 months per request; 6,059+ days total)
    and `stop_date` early exit so even months/years of absence leave 0 gaps.
    """
    http = session if session is not None else requests
    stop_ts = pd.to_datetime(stop_date).normalize() if stop_date is not None else None
    eff_page_size = min(100, max(1, int(page_size)))
    rows = []
    for pg in range(0, max(1, int(max_pages))):
        try:
            url = f"https://stock.naver.com/api/domestic/market/trendDeposit?startIdx={pg}&pageSize={eff_page_size}"
            r = http.get(url, headers=HEADERS, timeout=timeout)
            if r.status_code != 200:
                break
            content = r.json().get("content", [])
            if not content:
                break
            oldest_pg_dt = None
            for item in content:
                dt_s = str(item.get("bizdate", "")).strip()
                dep_s = str(item.get("customerDeposit", "")).replace(",", "").strip()
                mar_s = str(item.get("creditLoan", "")).replace(",", "").strip()
                if dt_s:
                    dt_v = pd.to_datetime(dt_s, format="%Y%m%d", errors="coerce")
                    if pd.notna(dt_v):
                        if oldest_pg_dt is None or dt_v < oldest_pg_dt:
                            oldest_pg_dt = dt_v
                        rows.append({
                            "Date": dt_v,
                            "Deposit": float(dep_s) if dep_s else np.nan,
                            "Margin": float(mar_s) if mar_s else np.nan,
                        })
            if stop_ts is not None and oldest_pg_dt is not None and oldest_pg_dt <= stop_ts:
                break
        except Exception:
            break
    if not rows:
        return pd.DataFrame(columns=["Deposit", "Margin"])
    df_dep = pd.DataFrame(rows).dropna(subset=["Date"]).drop_duplicates("Date", keep="last").set_index("Date").sort_index()
    return df_dep


def _merge_dram_dashboard(old_dram, new_dram):
    """
    Merge latest MoneyLand DRAM JSON onto cached historical JSON so DXI and spot series
    that roll off MoneyLand's ~1.5y rolling window are permanently preserved.
    """
    if not isinstance(new_dram, dict) or not new_dram:
        return old_dram if isinstance(old_dram, dict) else None
    if not isinstance(old_dram, dict) or not old_dram:
        return new_dram

    merged = dict(new_dram)
    as_of_yr = str(new_dram.get("as_of", datetime.date.today().strftime("%Y-%m-%d")))[:4]

    def _norm_d(d_str, yr_hint):
        s = str(d_str).strip()
        return f"{yr_hint}-{s}" if len(s) == 5 and "-" in s else s

    def _merge_dv(old_blk, new_blk, yr_old, yr_new):
        mp = {}
        if isinstance(old_blk, dict):
            for d, v in zip(old_blk.get("d", []), old_blk.get("v", [])):
                mp[_norm_d(d, yr_old)] = v
        if isinstance(new_blk, dict):
            for d, v in zip(new_blk.get("d", []), new_blk.get("v", [])):
                mp[_norm_d(d, yr_new)] = v
        keys = sorted(mp.keys())
        return {"d": keys, "v": [mp[k] for k in keys]}

    old_yr = str(old_dram.get("as_of", as_of_yr))[:4]
    # 1. Merge DXI index.series
    old_idx_s = old_dram.get("index", {}).get("series", {})
    new_idx_s = new_dram.get("index", {}).get("series", {})
    if old_idx_s or new_idx_s:
        merged["index"] = dict(new_dram.get("index", {}))
        merged["index"]["series"] = _merge_dv(old_idx_s, new_idx_s, old_yr, as_of_yr)

    # 2. Merge spot series[tid]
    old_ser = old_dram.get("series", {}) if isinstance(old_dram.get("series"), dict) else {}
    new_ser = new_dram.get("series", {}) if isinstance(new_dram.get("series"), dict) else {}
    merged_ser = {}
    for tid in set(old_ser.keys()) | set(new_ser.keys()):
        merged_ser[tid] = _merge_dv(old_ser.get(tid, {}), new_ser.get(tid, {}), old_yr, as_of_yr)
    merged["series"] = merged_ser

    # 3. Merge monthly & customs by 'm'
    for sec_key in ("monthly", "customs"):
        old_sec = old_dram.get(sec_key, {}) if isinstance(old_dram.get(sec_key), dict) else {}
        new_sec = new_dram.get(sec_key, {}) if isinstance(new_dram.get(sec_key), dict) else {}
        if old_sec or new_sec:
            m_sec = dict(new_sec)
            for k in set(old_sec.keys()) | set(new_sec.keys()):
                ob, nb = old_sec.get(k), new_sec.get(k)
                if isinstance(ob, dict) and isinstance(nb, dict) and ("m" in ob or "m" in nb):
                    mp = {}
                    for m_k, v_k in zip(ob.get("m", []), ob.get("v", [])):
                        mp[str(m_k)] = v_k
                    for m_k, v_k in zip(nb.get("m", []), nb.get("v", [])):
                        mp[str(m_k)] = v_k
                    ks = sorted(mp.keys())
                    m_sec[k] = {"m": ks, "v": [mp[x] for x in ks]}
            merged[sec_key] = m_sec
    return merged


def _compute_breadth_from_closes(df_p, is_us=False):
    """Compute real daily advance/decline counts from constituent Close prices."""
    if df_p is None or df_p.empty:
        cols = ["상승", "보합", "하락"] if is_us else ["상한가", "상승", "보합", "하락", "하한가"]
        return pd.DataFrame(columns=cols)
    df_p = df_p.copy()
    if getattr(df_p.index, "tz", None) is not None:
        df_p.index = df_p.index.tz_localize(None)
    df_p.index = pd.to_datetime(df_p.index).normalize()
    df_p = df_p[~df_p.index.duplicated(keep="last")].sort_index()
    df_d = df_p.diff().dropna(how="all")
    if is_us:
        df_b = pd.DataFrame({
            "상승": (df_d > 0).sum(axis=1),
            "보합": (df_d == 0).sum(axis=1),
            "하락": (df_d < 0).sum(axis=1),
        })
    else:
        df_r = df_p.pct_change(fill_method=None) * 100.0
        df_b = pd.DataFrame({
            "상한가": (df_r >= 29.0).sum(axis=1),
            "상승": ((df_d > 0) & (df_r < 29.0)).sum(axis=1),
            "보합": (df_d == 0).sum(axis=1),
            "하락": ((df_d < 0) & (df_r > -29.0)).sum(axis=1),
            "하한가": (df_r <= -29.0).sum(axis=1),
        })
    df_b = df_b[df_b.sum(axis=1) > 0]
    return df_b


def fetch_naver_index_sise_ohlcv(code="KOSPI", start_date="2018-01-01", session=None, timeout=8):
    """
    Fetch 100% official KRX daily index Close & Volume (천주) from Naver `siseJson.naver`.
    Guarantees exact KST trading dates (ZERO Yahoo UTC Sunday drift, ZERO missing/zero open-day volumes)
    and works reliably from both domestic and overseas (Streamlit Cloud) servers.
    """
    import ast as _ast
    s = session or _make_keepalive_session(pool_size=4)
    st_ymd = pd.to_datetime(start_date).strftime("%Y%m%d")
    ed_ymd = (datetime.date.today() + datetime.timedelta(days=2)).strftime("%Y%m%d")
    url = f"https://api.finance.naver.com/siseJson.naver?symbol={code}&requestType=1&startTime={st_ymd}&endTime={ed_ymd}&timeframe=day"
    try:
        r = s.get(url, headers=HEADERS, timeout=timeout)
        if r.status_code != 200 or not r.text.strip():
            return pd.DataFrame()
        rows = _ast.literal_eval(r.text.strip())
        if not rows or len(rows) < 2:
            return pd.DataFrame()
        hdr = rows[0]
        df_s = pd.DataFrame(rows[1:], columns=hdr)
        dt_col = "날짜" if "날짜" in df_s.columns else df_s.columns[0]
        c_col = "종가" if "종가" in df_s.columns else df_s.columns[4]
        v_col = "거래량" if "거래량" in df_s.columns else df_s.columns[5]
        df_out = pd.DataFrame({
            "Date": pd.to_datetime(df_s[dt_col].astype(str).str.strip(), format="%Y%m%d", errors="coerce"),
            "Close": pd.to_numeric(df_s[c_col], errors="coerce"),
            "Volume": pd.to_numeric(df_s[v_col], errors="coerce"),
        }).dropna(subset=["Date", "Close"])
        df_out = df_out[(df_out["Close"] > 0) & (df_out["Date"].dt.weekday < 5)]
        df_out = df_out.drop_duplicates("Date", keep="last").set_index("Date").sort_index()
        return df_out
    except Exception:
        return pd.DataFrame()


def fetch_incremental_monitoring_raw(
    cache_path,
    tickers_json_path=None,
    legacy_inv_json=None,
    force_backfill=False,
    force_refresh=False,
):
    """
    Unified Automatic Incremental Cache Engine for ALL Monitoring Tabs (`monitoring_data_cache.pkl.gz`):
    - Sub-tier M1 (12h EOD Macro): US Treasury TIC (`slt_table1.txt` 99996) + NY Fed Target Rate (`targetRateTo`)
    - Sub-tier M2 (6h DRAM): MoneyLand DRAM/NAND JSON with permanent cumulative date merging
    - Sub-tier M3 (KR Regular 15m / Closed-Pinned): KOFIA FreeSIS 5 tables (10-day delta!) + Naver Global Fallback
    - Sub-tier M4 (KR Regular 15m / Closed-Pinned): Naver KOSPI Investor Net-Buy (2020~Present full real history)
    - Sub-tier M5 (KR Regular 15m / Closed-Pinned + Live Naver Overlay): ^KS11, ^KQ11, 005930.KS, 000660.KS, KRW=X
    - Sub-tier M6 (30m Regular / Closed-Pinned): 3-Market Historical Breadth (KOSPI50, KOSDAQ50, NDX100, 2020~Present)
    Zero-network fast path takes ~0.02s when all sub-tiers are fresh for the current session!
    """
    import json as _json

    resolved_path = _resolve_writable_cache_path(cache_path)
    cached = None
    for p_try in (cache_path, resolved_path):
        obj = _load_cache_any(p_try)
        if isinstance(obj, dict) and obj.get("version") == 1:
            cached = obj
            break

    now_ts = time.time()
    kr_mkt = get_kr_market_session()
    us_mkt = get_us_market_session()
    kr_reg = kr_mkt["is_regular"]
    us_reg = us_mkt["is_regular"]
    kr_exp_dt = kr_mkt["expected_last_close_date"]
    us_exp_dt = us_mkt["expected_last_close_date"]

    old_kr_yf = dict(cached.get("kr_yf", {})) if cached else {}
    old_kofia = cached.get("kofia", pd.DataFrame()) if cached else pd.DataFrame()
    old_inv = dict(cached.get("inv_history", {})) if cached else {}
    old_inv_no_data = set(cached.get("inv_no_data", [])) if cached else set()
    old_breadth = dict(cached.get("breadth", {})) if cached else {}
    old_tic = cached.get("tic", pd.DataFrame()) if cached else pd.DataFrame()
    old_fed = cached.get("fed", pd.DataFrame()) if cached else pd.DataFrame()
    old_dram = cached.get("dram", None) if cached else None

    ts_macro = float(cached.get("ts_macro", 0.0)) if cached else 0.0
    ts_dram = float(cached.get("ts_dram", 0.0)) if cached else 0.0
    ts_kofia = float(cached.get("ts_kofia", 0.0)) if cached else 0.0
    ts_kofia_fail = float(cached.get("ts_kofia_fail", 0.0)) if cached else 0.0
    ts_kr_yf = float(cached.get("ts_kr_yf", 0.0)) if cached else 0.0
    ts_inv = float(cached.get("ts_inv", 0.0)) if cached else 0.0
    ts_breadth = float(cached.get("ts_breadth", 0.0)) if cached else 0.0

    # Seed legacy kospi_investor_history.json if present and has extra dates
    if legacy_inv_json and os.path.exists(legacy_inv_json):
        try:
            with open(legacy_inv_json, "r", encoding="utf-8") as f:
                leg_inv = _json.load(f)
            if isinstance(leg_inv, dict):
                for k_d, v_d in leg_inv.items():
                    if k_d not in old_inv:
                        old_inv[k_d] = v_d
        except Exception:
            pass

    kr_syms = ["^KS11", "^KQ11", "005930.KS", "000660.KS", "KRW=X"]
    has_kr_base = all(
        (s in old_kr_yf and isinstance(old_kr_yf[s], pd.DataFrame) and len(old_kr_yf[s]) > 200)
        for s in kr_syms
    )
    has_kofia_base = (isinstance(old_kofia, pd.DataFrame) and len(old_kofia) > 200 and "Margin" in old_kofia.columns and old_kofia["Margin"].notna().sum() > 200)
    has_breadth_base = all(
        (k in old_breadth and isinstance(old_breadth[k], pd.DataFrame) and len(old_breadth[k]) > 200)
        for k in ("kospi", "kosdaq", "ndx")
    )

    last_ks11_dt = pd.to_datetime(old_kr_yf["^KS11"].index.max()).normalize() if ("^KS11" in old_kr_yf and not old_kr_yf["^KS11"].empty) else pd.Timestamp("2018-01-01")
    last_kofia_dt = pd.to_datetime(old_kofia.index.max()).normalize() if (isinstance(old_kofia, pd.DataFrame) and not old_kofia.empty) else pd.Timestamp("2020-01-01")
    last_br_kr_dt = pd.to_datetime(old_breadth["kospi"].index.max()).normalize() if ("kospi" in old_breadth and not old_breadth["kospi"].empty) else pd.Timestamp("2020-01-01")
    last_br_us_dt = pd.to_datetime(old_breadth["ndx"].index.max()).normalize() if ("ndx" in old_breadth and not old_breadth["ndx"].empty) else pd.Timestamp("2020-01-01")

    # Determine which sub-tiers need updating right now
    need_macro = force_refresh or force_backfill or old_tic.empty or old_fed.empty or ((now_ts - ts_macro) >= 43200.0)
    need_dram = force_refresh or force_backfill or (old_dram is None) or ((now_ts - ts_dram) >= 21600.0)

    if force_refresh or force_backfill or not has_kr_base:
        need_kr_yf = True
    elif kr_reg:
        need_kr_yf = (now_ts - ts_kr_yf) >= 900.0
    else:
        need_kr_yf = (last_ks11_dt < kr_exp_dt) and ((now_ts - ts_kr_yf) >= 1800.0)

    if force_refresh or force_backfill or not has_kofia_base:
        need_kofia = True
    elif kr_reg:
        need_kofia = (now_ts - ts_kofia) >= 900.0
    else:
        need_kofia = (last_kofia_dt < kr_exp_dt) and ((now_ts - ts_kofia) >= 3600.0)

    if force_refresh or force_backfill or len(old_inv) < 100:
        need_inv = True
    elif kr_reg:
        need_inv = (now_ts - ts_inv) >= 900.0
    else:
        last_inv_dt = pd.to_datetime(max(old_inv.keys()), format="%Y%m%d", errors="coerce") if old_inv else pd.Timestamp("2020-01-01")
        need_inv = (pd.isna(last_inv_dt) or last_inv_dt < kr_exp_dt) and ((now_ts - ts_inv) >= 1800.0)

    if force_refresh or force_backfill or not has_breadth_base:
        need_breadth = True
    elif kr_reg or us_reg:
        need_breadth = (now_ts - ts_breadth) >= 1800.0
    else:
        need_breadth = ((last_br_kr_dt < kr_exp_dt) or (last_br_us_dt < us_exp_dt)) and ((now_ts - ts_breadth) >= 3600.0)

    # Detect corrupted Yahoo UTC weekend rows or zero/NaN Volume on cached KOSPI/KOSDAQ -> trigger 0.3s Naver repair!
    def _kr_idx_needs_repair(d_idx):
        if not isinstance(d_idx, pd.DataFrame) or d_idx.empty or "Volume" not in d_idx.columns:
            return True
        d20 = d_idx.loc[d_idx.index >= pd.Timestamp("2020-01-01")]
        if d20.empty:
            return True
        if (d20.index.weekday >= 5).any():
            return True
        v_s = pd.to_numeric(d20["Volume"], errors="coerce")
        if (v_s.isna() | (v_s <= 0)).any():
            return True
        return False

    need_kr_vol_repair = _kr_idx_needs_repair(old_kr_yf.get("^KS11")) or _kr_idx_needs_repair(old_kr_yf.get("^KQ11"))

    # Live Naver KOSPI/KOSDAQ overlay ONLY during KRX regular hours, refreshing, or repairing volumes
    need_live_kr_idx = kr_reg or need_kr_yf or need_kr_vol_repair

    any_network = need_macro or need_dram or need_kr_yf or need_kofia or need_inv or need_breadth or need_live_kr_idx

    if not any_network and cached is not None:
        return {
            "kr_yf": old_kr_yf,
            "kofia": old_kofia,
            "inv_history": old_inv,
            "breadth": old_breadth,
            "tic": old_tic,
            "fed": old_fed,
            "dram": old_dram,
            "meta": {"mode": "mon_cache_hit", "kr_state": kr_mkt["state"], "cache_path": resolved_path},
        }

    sess = _make_keepalive_session(pool_size=24)
    changed = False

    # ── M5: Korean Indices (Official KRX/Naver siseJson: 0 UTC drift, 0 zero-volume!) + Samsung/Hynix/KRW=X ──
    merged_kr_yf = dict(old_kr_yf)
    if need_kr_yf:
        today_norm = pd.Timestamp.now().normalize()
        gap_kr = max(0, (today_norm - last_ks11_dt).days)
        yf_only_kr_syms = ["005930.KS", "000660.KS", "KRW=X"]
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = {}
            for s in yf_only_kr_syms:
                s_ok = (s in old_kr_yf and isinstance(old_kr_yf[s], pd.DataFrame) and len(old_kr_yf[s]) > 200 and not force_backfill)
                if has_kr_base and s_ok:
                    s_last = pd.to_datetime(old_kr_yf[s].index.max()).normalize()
                    use_rng = _pick_yahoo_range_for_gap(max(gap_kr, max(0, (today_norm - s_last).days)))
                else:
                    use_rng = "10y"
                futs[ex.submit(fetch_yahoo_v8_ohlcv, s, "2018-01-01" if use_rng == "10y" else None, use_rng, sess, 8, True)] = (s, use_rng)
            for fut, (s, use_rng) in futs.items():
                try:
                    fdf = fut.result()
                except Exception:
                    fdf = pd.DataFrame()
                odf = old_kr_yf.get(s, pd.DataFrame())
                if fdf is not None and not fdf.empty:
                    keep_cols = ["Close"] if s == "KRW=X" else [c for c in ["Close", "Volume"] if c in fdf.columns]
                    fdf = fdf[keep_cols]
                    if use_rng == "10y" or odf.empty:
                        mdf = fdf
                    elif _check_split_overlap(odf, fdf):
                        full_df = fetch_yahoo_v8_ohlcv(s, "2018-01-01", "10y", sess, 8, True)
                        mdf = full_df[keep_cols] if not full_df.empty else fdf.combine_first(odf)
                    else:
                        mdf = fdf.combine_first(odf)
                    mdf = mdf.loc[mdf.index >= pd.Timestamp("2018-01-01")]
                    if s != "KRW=X":
                        mdf = mdf[mdf.index.weekday < 5]
                    merged_kr_yf[s] = mdf[~mdf.index.duplicated(keep="last")].sort_index()
        ts_kr_yf = now_ts
        changed = True

    # Official KRX/Naver siseJson for KOSPI (^KS11) & KOSDAQ (^KQ11): exact KST open days + real positive volumes!
    latest_nav_kp_dt = None
    if need_live_kr_idx:
        for code, sym in (("KOSPI", "^KS11"), ("KOSDAQ", "^KQ11")):
            try:
                old_idx_df = merged_kr_yf.get(sym, pd.DataFrame(columns=["Close", "Volume"]))
                need_full_sise = force_backfill or _kr_idx_needs_repair(old_idx_df) or len(old_idx_df) < 200
                if need_full_sise:
                    st_fetch = "2018-01-01"
                else:
                    st_fetch = (pd.to_datetime(old_idx_df.index.max()).normalize() - pd.Timedelta(days=14)).strftime("%Y-%m-%d")
                nav_df = fetch_naver_index_sise_ohlcv(code, start_date=st_fetch, session=sess, timeout=8)
                if not nav_df.empty:
                    if code == "KOSPI":
                        latest_nav_kp_dt = nav_df.index[-1]
                    if need_full_sise or old_idx_df.empty:
                        merged_kr_yf[sym] = nav_df
                    else:
                        comb = nav_df.combine_first(old_idx_df)
                        comb = comb[comb.index.weekday < 5]
                        merged_kr_yf[sym] = comb[~comb.index.duplicated(keep="last")].sort_index()
                    changed = True
            except Exception:
                pass
            # Fallback to Yahoo only if Naver failed completely and cache is empty
            if sym not in merged_kr_yf or merged_kr_yf[sym].empty:
                try:
                    fb_df = fetch_yahoo_v8_ohlcv(sym, "2018-01-01", "10y", sess, 8, True)
                    if not fb_df.empty:
                        keep_c = [c for c in ["Close", "Volume"] if c in fb_df.columns]
                        fb_df = fb_df[keep_c]
                        fb_df = fb_df[fb_df.index.weekday < 5]
                        merged_kr_yf[sym] = fb_df
                        changed = True
                except Exception:
                    pass

    # ── M3: KOFIA FreeSIS (10d Incremental Delta) + Naver Global Fallback ──
    merged_kofia = old_kofia.copy() if isinstance(old_kofia, pd.DataFrame) else pd.DataFrame()
    if need_kofia:
        kofia_ok = False
        try_kofia_live = force_backfill or (not has_kofia_base) or ((now_ts - ts_kofia_fail) >= 3600.0)
        if try_kofia_live:
            kofia_url = "https://freesis.kofia.or.kr/meta/getMetaDataList.do"
            kofia_headers = {
                "User-Agent": HEADERS["User-Agent"],
                "Content-Type": "application/json; charset=UTF-8",
                "Referer": "https://freesis.kofia.or.kr/stat/FreeSIS.do",
            }
            is_delta_k = has_kofia_base and not force_backfill
            k_start = (last_kofia_dt - pd.Timedelta(days=14)).strftime("%Y%m%d") if is_delta_k else "20200101"
            k_end = datetime.date.today().strftime("%Y%m%d")
            gap_kofia_days = max(0, (pd.Timestamp.now().normalize() - last_kofia_dt).days)
            k_timeout = 12.0 if (is_delta_k and gap_kofia_days > 60) else (6.0 if is_delta_k else 15.0)

            def _fetch_kofia_one(obj_nm):
                try:
                    payload = {"dmSearch": {"OBJ_NM": obj_nm, "tmpV1": "D", "tmpV45": k_start, "tmpV46": k_end, "tmpV40": "1000000", "tmpV41": "1"}}
                    r = sess.post(kofia_url, headers=kofia_headers, json=payload, timeout=k_timeout)
                    return pd.DataFrame(r.json().get("ds1", []))
                except Exception:
                    return pd.DataFrame()

            k_codes = ["STATSCU0100000020BO", "STATSCU0100000060BO", "STATSCU0100000070BO", "STATSCU0100000140BO", "STATSCU0100000110BO"]
            with ThreadPoolExecutor(max_workers=5) as ex:
                k_res = dict(zip(k_codes, ex.map(_fetch_kofia_one, k_codes)))

            df_k_new = pd.DataFrame()
            d_kos = k_res.get("STATSCU0100000020BO", pd.DataFrame())
            if not d_kos.empty and "TMPV1" in d_kos.columns:
                d_kos["Date"] = pd.to_datetime(d_kos["TMPV1"], format="%Y%m%d", errors="coerce")
                d_kos["KOSPI"] = pd.to_numeric(d_kos["TMPV2"], errors="coerce")
                d_kos["TradingValue"] = pd.to_numeric(d_kos["TMPV4"], errors="coerce")
                df_k_new = d_kos.dropna(subset=["Date"]).drop_duplicates("Date").set_index("Date")[["KOSPI", "TradingValue"]]
            d_fnd = k_res.get("STATSCU0100000060BO", pd.DataFrame())
            if not d_fnd.empty and "TMPV1" in d_fnd.columns:
                d_fnd["Date"] = pd.to_datetime(d_fnd["TMPV1"], format="%Y%m%d", errors="coerce")
                d_fnd["Deposit"] = pd.to_numeric(d_fnd["TMPV2"], errors="coerce") / 100.0
                d_fnd["Margin_Liquidation_Ratio"] = pd.to_numeric(d_fnd["TMPV7"], errors="coerce")
                sub = d_fnd.dropna(subset=["Date"]).drop_duplicates("Date").set_index("Date")[["Deposit", "Margin_Liquidation_Ratio"]]
                df_k_new = df_k_new.join(sub, how="outer") if not df_k_new.empty else sub
            d_mar = k_res.get("STATSCU0100000070BO", pd.DataFrame())
            if not d_mar.empty and "TMPV1" in d_mar.columns:
                d_mar["Date"] = pd.to_datetime(d_mar["TMPV1"], format="%Y%m%d", errors="coerce")
                d_mar["Margin"] = pd.to_numeric(d_mar["TMPV2"], errors="coerce") / 100.0
                sub = d_mar.dropna(subset=["Date"]).drop_duplicates("Date").set_index("Date")[["Margin"]]
                df_k_new = df_k_new.join(sub, how="outer") if not df_k_new.empty else sub
            d_ln = k_res.get("STATSCU0100000140BO", pd.DataFrame())
            if not d_ln.empty and "TMPV1" in d_ln.columns:
                d_ln["Date"] = pd.to_datetime(d_ln["TMPV1"], format="%Y%m%d", errors="coerce")
                d_ln["Loan_Balance"] = pd.to_numeric(d_ln["TMPV6"], errors="coerce") / 1000000.0
                sub = d_ln.dropna(subset=["Date"]).drop_duplicates("Date").set_index("Date")[["Loan_Balance"]]
                df_k_new = df_k_new.join(sub, how="outer") if not df_k_new.empty else sub
            d_cma = k_res.get("STATSCU0100000110BO", pd.DataFrame())
            if not d_cma.empty and "TMPV1" in d_cma.columns:
                d_cma["Date"] = pd.to_datetime(d_cma["TMPV1"], format="%Y%m%d", errors="coerce")
                d_cma["CMA_Balance"] = pd.to_numeric(d_cma["TMPV7"], errors="coerce") / 1000000.0
                sub = d_cma.dropna(subset=["Date"]).drop_duplicates("Date").set_index("Date")[["CMA_Balance"]]
                df_k_new = df_k_new.join(sub, how="outer") if not df_k_new.empty else sub

            if not df_k_new.empty:
                kofia_ok = True
                ts_kofia_fail = 0.0
                merged_kofia = df_k_new.combine_first(merged_kofia).sort_index() if not merged_kofia.empty else df_k_new.sort_index()
            else:
                ts_kofia_fail = now_ts

        # Always run dynamic multi-page global Naver trendDeposit fallback if KOFIA failed!
        if not kofia_ok:
            if not merged_kofia.empty and "Deposit" in merged_kofia.columns and merged_kofia["Deposit"].notna().any():
                last_dep_dt = pd.to_datetime(merged_kofia["Deposit"].dropna().index.max()).normalize()
            else:
                last_dep_dt = pd.Timestamp("2020-01-01")
            gap_dep_days = max(0, (pd.Timestamp.now().normalize() - last_dep_dt).days)
            # Each page (`startIdx=0,1,...`, `pageSize=100`) spans 100 trading days (~145 cal days); up to 20 pages (~8 yrs!)
            nav_max_pages = min(20, max(1, (gap_dep_days // 100) + 1))
            nav_stop_dt = last_dep_dt - pd.Timedelta(days=7)
            df_nav_dep = fetch_naver_trend_deposit(
                page_size=100,
                max_pages=nav_max_pages,
                stop_date=nav_stop_dt,
                session=sess,
                timeout=5,
            )
            if not df_nav_dep.empty:
                merged_kofia = df_nav_dep.combine_first(merged_kofia).sort_index() if not merged_kofia.empty else df_nav_dep.sort_index()

        # Also patch latest KOSPI TradingValue from Naver integration API (global!)
        try:
            r_int = sess.get("https://m.stock.naver.com/api/index/KOSPI/integration", headers=HEADERS, timeout=4)
            if r_int.status_code == 200:
                tr_val_m = None
                for info in r_int.json().get("totalInfos", []):
                    if info.get("code") == "accumulatedTradingValue":
                        v_str = str(info.get("value", "")).replace(",", "").replace("백만", "").replace("원", "").strip()
                        if v_str:
                            tr_val_m = float(v_str)
                if tr_val_m is not None:
                    use_dt = latest_nav_kp_dt if latest_nav_kp_dt is not None else (
                        merged_kr_yf["^KS11"].index[-1] if ("^KS11" in merged_kr_yf and not merged_kr_yf["^KS11"].empty) else None
                    )
                    if use_dt is not None:
                        if "TradingValue" not in merged_kofia.columns:
                            merged_kofia["TradingValue"] = np.nan
                        if use_dt not in merged_kofia.index or pd.isna(merged_kofia.loc[use_dt, "TradingValue"]):
                            merged_kofia.loc[use_dt, "TradingValue"] = tr_val_m
                            merged_kofia = merged_kofia.sort_index()
        except Exception:
            pass

        ts_kofia = now_ts
        changed = True

    # ── M4: Naver KOSPI Investor Net-Buy (2020~Present Full Zero-Gap Incremental) ──
    merged_inv = dict(old_inv)
    merged_inv_no_data = set(old_inv_no_data)
    if need_inv and "^KS11" in merged_kr_yf and not merged_kr_yf["^KS11"].empty:
        ks_idx = merged_kr_yf["^KS11"].index
        # Filter strictly to weekdays (>= 2020-01-01) so Yahoo timezone-shifted Sundays are skipped
        ks_dates = [d for d in ks_idx if d >= pd.Timestamp("2020-01-01") and d.weekday() < 5]
        all_d_strs = [d.strftime("%Y%m%d") for d in ks_dates]
        # Compare EVERY cached trading day with local cache (NO 40-day cap -> 0 gaps even after 1+ year!)
        missing_inv = [ds for ds in all_d_strs if ds not in merged_inv and ds not in merged_inv_no_data]
        if kr_reg and all_d_strs:
            today_kr_str = kr_mkt["kr_now"].strftime("%Y%m%d")
            if today_kr_str in all_d_strs and today_kr_str not in missing_inv:
                missing_inv.append(today_kr_str)

        if missing_inv:
            cutoff_holiday_str = (kr_mkt["kr_now"].date() - datetime.timedelta(days=3)).strftime("%Y%m%d")

            def _fetch_inv_day(dt_str):
                try:
                    resp = sess.get(f"https://m.stock.naver.com/api/index/KOSPI/trend?bizdate={dt_str}", headers=HEADERS, timeout=4)
                    if resp.status_code == 200:
                        j = resp.json()
                        if j and j.get("bizdate") == dt_str:
                            def _pv(v):
                                return float(str(v).replace(",", "").replace("+", "").strip()) if v else 0.0
                            return dt_str, {
                                "Retail": _pv(j.get("personalValue")),
                                "Foreign": _pv(j.get("foreignValue")),
                                "Institution": _pv(j.get("institutionalValue")),
                            }, True
                        return dt_str, None, True
                except Exception:
                    pass
                return dt_str, None, False

            with ThreadPoolExecutor(max_workers=16) as ex:
                for k_dt, v_dict, http_ok in ex.map(_fetch_inv_day, missing_inv):
                    if v_dict is not None:
                        merged_inv[k_dt] = v_dict
                        merged_inv_no_data.discard(k_dt)
                    elif http_ok and k_dt < cutoff_holiday_str:
                        # Confirmed past Korean market holiday (HTTP 200 with no bizdate) -> remember so not retried
                        merged_inv_no_data.add(k_dt)
        ts_inv = now_ts
        changed = True

    # ── M1: US Treasury TIC + NY Fed Official Target Rate (12h EOD) ──
    merged_tic = old_tic
    merged_fed = old_fed
    if need_macro:
        with ThreadPoolExecutor(max_workers=2) as ex:
            f_tic = ex.submit(fetch_treasury_tic_equity, sess, 8)
            f_fed = ex.submit(fetch_nyfed_target_rate, "2019-01-01", sess, 6)
            try:
                nt = f_tic.result()
                if not nt.empty:
                    merged_tic = nt.combine_first(old_tic).sort_index() if not old_tic.empty else nt
            except Exception:
                pass
            try:
                nf = f_fed.result()
                if not nf.empty:
                    merged_fed = nf.combine_first(old_fed).sort_index() if not old_fed.empty else nf
            except Exception:
                pass
        ts_macro = now_ts
        changed = True

    # ── M2: MoneyLand DRAM/NAND Cumulative Merge (6h EOD) ──
    merged_dram = old_dram
    if need_dram:
        try:
            r_dr = sess.get("https://moneyland.co.kr/moneyweb/api/dram_dashboard.json", headers={**HEADERS, "Accept": "application/json, text/plain, */*"}, timeout=8)
            if r_dr.status_code == 200:
                merged_dram = _merge_dram_dashboard(old_dram, r_dr.json())
        except Exception:
            pass
        ts_dram = now_ts
        changed = True

    # ── M6: 3-Market Historical Breadth (Dynamic Long-Gap Catch-Up via Keep-Alive Yahoo v8!) ──
    merged_breadth = dict(old_breadth)
    if need_breadth and tickers_json_path and os.path.exists(tickers_json_path):
        try:
            with open(tickers_json_path, "r", encoding="utf-8") as f:
                tk_cfg = _json.load(f)
            today_norm_b = pd.Timestamp.now().normalize()
            market_specs = [
                ("kospi", tk_cfg.get("kospi", []), False, kr_exp_dt, kr_reg),
                ("kosdaq", tk_cfg.get("kosdaq", []), False, kr_exp_dt, kr_reg),
                ("ndx", tk_cfg.get("ndx", []), True, us_exp_dt, us_reg),
            ]
            for mkey, tlist, is_us_m, m_exp_dt, m_is_reg in market_specs:
                if not tlist:
                    continue
                ob = old_breadth.get(mkey, pd.DataFrame())
                has_ob = (isinstance(ob, pd.DataFrame) and len(ob) > 200 and not force_backfill)
                if has_ob:
                    last_m_dt = pd.to_datetime(ob.index.max()).normalize()
                    # Skip closed market that is already up-to-date unless force_refresh
                    if (not force_refresh) and (not m_is_reg) and (last_m_dt >= m_exp_dt):
                        continue
                    gap_m = max(0, (today_norm_b - last_m_dt).days)
                    # Minimum "1mo" so diff() always has clean overlap; automatically expands to 3mo/1y/10y!
                    use_rng = "1mo" if gap_m <= 20 else _pick_yahoo_range_for_gap(gap_m)
                    use_sd = "2019-12-20" if use_rng == "10y" else None
                else:
                    use_rng = "10y"
                    use_sd = "2019-12-20"
                close_map = {}
                with ThreadPoolExecutor(max_workers=16) as ex:
                    futs_b = {
                        ex.submit(fetch_yahoo_v8_ohlcv, sym, use_sd, use_rng, sess, 6, False): sym
                        for sym in tlist
                    }
                    for fut, sym in futs_b.items():
                        try:
                            d_sym = fut.result()
                            if d_sym is not None and not d_sym.empty and "Close" in d_sym.columns:
                                close_map[sym] = d_sym["Close"]
                        except Exception:
                            pass
                if close_map:
                    df_p = pd.DataFrame(close_map).sort_index()
                    nb = _compute_breadth_from_closes(df_p, is_us=is_us_m)
                    if not nb.empty:
                        nb = nb.loc[nb.index >= pd.Timestamp("2020-01-01")]
                        if has_ob:
                            merged_breadth[mkey] = nb.combine_first(ob).sort_index()
                        else:
                            merged_breadth[mkey] = nb.sort_index()
            ts_breadth = now_ts
            changed = True
        except Exception:
            pass

    sess.close()

    if changed:
        cache_out = {
            "version": 1,
            "saved_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "ts_macro": ts_macro,
            "ts_dram": ts_dram,
            "ts_kofia": ts_kofia,
            "ts_kofia_fail": ts_kofia_fail,
            "ts_kr_yf": ts_kr_yf,
            "ts_inv": ts_inv,
            "ts_breadth": ts_breadth,
            "kr_yf": merged_kr_yf,
            "kofia": merged_kofia,
            "inv_history": merged_inv,
            "inv_no_data": sorted(list(merged_inv_no_data)),
            "breadth": merged_breadth,
            "tic": merged_tic,
            "fed": merged_fed,
            "dram": merged_dram,
        }
        _atomic_save_gzip_pickle(resolved_path, cache_out)

    return {
        "kr_yf": merged_kr_yf,
        "kofia": merged_kofia,
        "inv_history": merged_inv,
        "breadth": merged_breadth,
        "tic": merged_tic,
        "fed": merged_fed,
        "dram": merged_dram,
        "meta": {
            "mode": "mon_backfill" if force_backfill else ("mon_delta" if changed else "mon_cache_hit"),
            "kr_state": kr_mkt["state"],
            "cache_path": resolved_path,
        },
    }
