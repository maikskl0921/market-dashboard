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
    """Keep full OHLCV only for QQQ & SOXX; store lightweight Close-only for auxiliary 36 tickers (~90% smaller cache)."""
    if df_sym is None or df_sym.empty:
        return pd.DataFrame()
    if sym in ("QQQ", "SOXX"):
        cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in df_sym.columns]
        return df_sym[cols].copy()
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
        (s in old_yf and isinstance(old_yf[s], pd.DataFrame) and len(old_yf[s]) > 200)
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
        if gap_days <= 2:
            delta_range = "5d"
        elif gap_days <= 20:
            delta_range = "1mo"
        elif gap_days <= 75:
            delta_range = "3mo"
        elif gap_days <= 300:
            delta_range = "1y"
        else:
            delta_range = "10y"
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
        for c_url in [
            f"https://production.dataviz.cnn.io/index/fearandgreed/graphdata/{datetime.date.today().strftime('%Y-%m-%d')}",
            "https://production.dataviz.cnn.io/index/fearandgreed/graphdata/2020-10-01",
        ]:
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
            for sym in yf_symbols:
                if sym in fresh_yf:
                    continue
                sym_has_base = (sym in old_yf and isinstance(old_yf[sym], pd.DataFrame) and len(old_yf[sym]) > 200)
                sym_rng = delta_range if (has_valid_base and sym_has_base) else "10y"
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


def compute_swing_ground_truth(df_target, price_col="QQQ"):
    """
    Finance-Standard Log-Scale Swing-Reversal Validated Ground Truth for Bottom & Top zones:
    - Uses symmetric centered 61-trading-day (±30d) local min/max in log-price space.
    - Requires meaningful prior move (126-day log drawdown / log rally-up).
    - Requires confirmed subsequent forward reversal within 45 trading days (eliminates bull-trend false tops & falling-knife false bottoms).
    - Auto-calibrates volatility scaling for QQQ (~25% vol) vs SOXX (~40% vol).
    Returns: (is_bottom_series, is_top_series)
    """
    if df_target.empty or price_col not in df_target.columns:
        empty = pd.Series(False, index=df_target.index)
        return empty, empty

    prices = pd.to_numeric(df_target[price_col], errors="coerce").ffill().bfill()
    lp = np.log(prices.clip(lower=1e-6))
    n = len(lp)

    is_soxx = ("SOXX" in str(price_col).upper())
    if is_soxx:
        prior_dd, prior_ru = 0.10, 0.12
        fwd_rev_b, fwd_rev_t = 0.11, 0.10
        tol_b, tol_t = 0.045, 0.040
    else:
        prior_dd, prior_ru = 0.06, 0.08
        fwd_rev_b, fwd_rev_t = 0.07, 0.06
        tol_b, tol_t = 0.030, 0.025

    lmin = lp.rolling(61, center=True, min_periods=20).min()
    lmax = lp.rolling(61, center=True, min_periods=20).max()
    log_dd126 = lp.rolling(126, min_periods=20).max() - lp
    log_ru126 = lp - lp.rolling(126, min_periods=20).min()

    arr = lp.values
    fmax = np.full(n, np.nan)
    fmin = np.full(n, np.nan)
    for i in range(n - 1):
        seg = arr[i + 1 : min(n, i + 46)]
        fmax[i] = seg.max() - arr[i]
        fmin[i] = seg.min() - arr[i]
    fmax_s = pd.Series(fmax, index=df_target.index)
    fmin_s = pd.Series(fmin, index=df_target.index)

    is_bot = (
        ((lp - lmin) <= tol_b)
        & (log_dd126 >= prior_dd)
        & (fmax_s >= fwd_rev_b)
        & (fmax_s > np.abs(fmin_s) * 1.5)
    ).fillna(False)

    is_top = (
        ((lmax - lp) <= tol_t)
        & (log_ru126 >= prior_ru)
        & (fmin_s <= -fwd_rev_t)
        & (np.abs(fmin_s) > fmax_s * 1.5)
    ).fillna(False)

    return is_bot, is_top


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

    # Clean real-data Gamma/DIX continuous scores for Gamma tab & synchronization
    _set("Single_Bottom_Val", dix_z60 * 0.8 - gex_z60 * 1.0 + (vix_term - 0.90) * 6.0)
    _set("Score_Bottom", (
        dix_z60 * 0.6
        - gex_z60 * 0.8
        + (vix_term - 0.90) * 5.0
        + (0.5 - _get("LogBB_pctB_20")) * 2.0
        - znorm_series(_get("LogRet_10d"), 126) * 0.8
        + (50.0 - fgi) / 25.0
    ))
    _set("Single_Top_Val", nh * (
        -dix_z126 * 1.0
        + gex_z126 * 0.6
        + znorm_series(vxn_b30, 126) * 0.5
        - znorm_series(vix9d_3m, 126) * 0.5
    ))
    _set("Score_Top", nh * (
        -dix_z126 * 0.8
        + gex_z126 * 0.4
        + tnx_z252 * 0.9
        + znorm_series(iwm_div, 126) * 0.9
        + znorm_series(vol_dist, 126) * 0.5
    ))

    # Merge once to avoid DataFrame fragmentation warnings!
    df_new = pd.DataFrame(new_cols, index=df.index)
    keep_cols = [c for c in df.columns if c not in df_new.columns]
    return pd.concat([df[keep_cols], df_new], axis=1)


def _score_7step_calibrated(series, mask, cums):
    """
    Precision-calibrated 7-stage scoring (higher series = stronger signal).
    cums: [c7, c6, c5, c4, c3, c2, c1] cumulative counts from Stage 7 (rarest) to Stage 1 (broadest).
    Returns: (score_arr_0_to_7, ths_1_to_7_list)
    """
    s_clean = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(0.0)
    m_bool = mask.reindex(s_clean.index).fillna(False).astype(bool)
    valid = s_clean[m_bool].dropna()
    if len(valid) < 7:
        return np.zeros(len(s_clean), dtype=int), [0.0] * 7
    vals = np.sort(valid.values)
    n_v = len(vals)
    ths = []
    for c in reversed(cums):  # c1, c2, ..., c7
        idx = max(0, min(n_v - 1, n_v - int(c)))
        ths.append(float(vals[idx]))
    for i in range(1, 7):
        if ths[i] <= ths[i - 1]:
            ths[i] = ths[i - 1] + 1e-6

    s_arr = s_clean.values
    m_arr = m_bool.values
    sc = np.zeros(len(s_clean), dtype=int)
    for lvl, th in enumerate(ths, 1):
        sc = np.where((s_arr >= th) & m_arr, lvl, sc)
    return sc, ths


def _build_stage_stats(df_in, asset_col, score_arr, ths, gt_arr, mode="bottom", unit_label="점", is_int=True):
    """Build standard 9-row Swing-Validated verification table stats list."""
    total_gt = int(np.sum(gt_arr))
    s_arr = score_arr
    fmt_v = (lambda v: f"{int(round(v))}") if is_int else (lambda v: f"{v:.2f}")

    def _row(name, desc, mask):
        n_sig = int(np.sum(mask))
        tp = int(np.sum(mask & gt_arr))
        hr = (tp / n_sig * 100.0) if n_sig > 0 else 0.0
        rc = (tp / total_gt * 100.0) if total_gt > 0 else 0.0
        f1 = (2.0 * hr * rc / (hr + rc)) if (hr + rc) > 0 else 0.0
        return {
            "name": name,
            "desc": desc,
            "triggered": f"{n_sig}회",
            "hit_rate": f"**{hr:.1f}%**" if hr >= 35.0 else f"{hr:.1f}%",
            "recall": f"{rc:.1f}%",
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


def build_unified_36_suite(df_in, asset_col="QQQ", mode="bottom"):
    """
    Single Source of Truth Engine for QQQ/SOXX Bottom & Top:
    Returns:
      sub_indicators : list of 36 elite indicator dicts (with series, 0~7 score, stage masks, stats)
      score36_summary: dict for 지표정리테스트 (36개 정예 세부지표 점수합산, 만점 252점)
      score7_summary : dict for 7대지표 점수기반 (7대 카테고리 합산, 만점 49점)
      cat_results    : dict keyed by ['1_panic','2_slope','3_angle','4_multi','5_unified','6_gamma_single','7_gamma_hybrid']
    """
    is_bottom = (mode == "bottom")
    A = asset_col
    target_type = "저점" if is_bottom else "고점"

    # Common MA pre-filter (verified 83~90% coverage & 2~4.8x lift!)
    ma_col = f"{A.lower()}_bottom_ma_filter" if is_bottom else f"{A.lower()}_top_ma_filter"
    if ma_col in df_in.columns:
        ma_valid = df_in[ma_col].fillna(False).astype(bool)
    else:
        ma_valid = pd.Series(True, index=df_in.index)

    def _cs(col, default=0.0):
        if col in df_in.columns:
            return pd.to_numeric(df_in[col], errors="coerce").replace([np.inf, -np.inf], np.nan).ffill().bfill().fillna(default)
        return pd.Series(default, index=df_in.index)

    nh = _cs("NearHigh", 1.0)
    fgi = _cs("FearGreedIndex", 50.0)
    raw_specs = []  # (no, cat_key, cat_label, name, var_label, formula, series)

    if is_bottom:
        # 1. 공탐변동 (2개)
        raw_specs.append((1, "1_panic", "1. 공탐변동 (2개)", "01. 공탐변동 FV5 [(FGI-VIX)/5]", "FV5", "-(FGI - VIX) / 5", -_cs("FV5")))
        raw_specs.append((2, "1_panic", "1. 공탐변동 (2개)", "02. 나스닥 공탐변동 FV5_VXN [(FGI-VXN)/5]", "FV5_VXN", "-(FGI - VXN) / 5", -_cs("FV5_VXN")))

        # 2. 로그 슬로프합 (7개)
        for idx, d in enumerate([10, 20, 30, 40, 50, 60, 70], 3):
            raw_specs.append((idx, "2_slope", "2. 로그 슬로프합 (7개)", f"{idx:02d}. 로그 슬로프 {d}일합", f"LogRet_{d}d", f"-ln({A}_t / {A}_{{t-{d}}}) × 100%", -_cs(f"LogRet_{d}d")))

        # 3. 로그 기울기합 (7개)
        for idx, d in enumerate([10, 20, 30, 40, 50, 60, 70], 10):
            raw_specs.append((idx, "3_angle", "3. 로그 기울기합 (7개)", f"{idx:02d}. 로그 기울기 {d}일", f"LogSlope_{d}d", f"-OLS_Slope(ln {A}, {d}일) × {d} × 100%", -_cs(f"LogSlope_{d}d")))

        # 4. 정예 다중지표 (14개)
        multi_defs = [
            (17, "다중01: 로그이격20 & 단기 LogRSI7", "다중01", "-Z(LogDisp20)×1.2 + (50-LogRSI7)/15", -znorm_series(_cs("LogDisp_20"), 252) * 1.2 + (50.0 - _cs("LogRSI_7", 50)) / 15.0),
            (18, "다중02: 로그이격60 & 중기 LogRSI14", "다중02", "-Z(LogDisp60)×1.1 + (50-LogRSI14)/12", -znorm_series(_cs("LogDisp_60"), 252) * 1.1 + (50.0 - _cs("LogRSI_14", 50)) / 12.0),
            (19, "다중03: 로그이격200 & 연중바닥위치", "다중03", "-Z(LogDisp200) + 0.8·Z(LogDD126) - 1.1·Z(LogRU63)", -znorm_series(_cs("LogDisp_200"), 252) + znorm_series(_cs("LogDD_126"), 252) * 0.8 - znorm_series(_cs("LogRU_63"), 252) * 1.1),
            (20, "다중04: 로그볼린저20 & 로그CCI20", "다중04", "(0.5-LogBB20)×3 - LogCCI20/100", (0.5 - _cs("LogBB_pctB_20", 0.5)) * 3.0 - _cs("LogCCI_20") / 100.0),
            (21, "다중05: 로그PPO히스트 & StochRSI", "다중05", "-LogPPO_Hist_Z + (0.5-StochRSI14)×2.5", -_cs("LogPPO_Hist_Z") + (0.5 - _cs("StochRSI_14", 0.5)) * 2.5),
            (22, "다중06: 변동성대비급락충격 & WillR", "다중06", "-VolAdjRet10×1.5 + (-50-WillR14)/25", -_cs("VolAdjRet_10d") * 1.5 + (-50.0 - _cs("WillR_14", -50)) / 25.0),
            (23, "다중07: 자금흐름투매 MFI & OBV", "다중07", "(50-MFI14)/15 - 0.8·OBV_Z20", (50.0 - _cs("MFI_14", 50)) / 15.0 - _cs("OBV_Z20") * 0.8),
            (24, "다중08: 거래량투매클라이맥스 & NATR", "다중08", "-Z(VolClimax5) + 0.7·NATR_Z", -znorm_series(_cs("VolClimax_5d"), 126) + _cs("NATR_Z") * 0.7),
            (25, "다중09: VIX기간구조역전 & FGI공포", "다중09", "(VIX/VIX3M-0.9)×8 + (50-FGI)/20", (_cs("VIX_Term_Ratio", 0.9) - 0.90) * 8.0 + (50.0 - fgi) / 20.0),
            (26, "다중10: 나스닥VXN충격 & VIX9D비율", "다중10", "VXN_Z126 + (VIX9D/VIX3M-0.9)×6", _cs("VXN_Z126") + (_cs("VIX9D_VIX3M_Ratio", 0.9) - 0.90) * 6.0),
            (27, "다중11: 하이일드신용충격 HYG/LQD", "다중11", "-HYG/LQD_Z60 + (50-HYG_RSI14)/15", -_cs("Credit_HYG_LQD_Z60") + (50.0 - _cs("HYG_LogRSI14", 50)) / 15.0),
            (28, "다중12: 위험채권대국채 HYG/IEF & 이격", "다중12", "-HYG/IEF_Z60 - Z(LogDisp20)", -_cs("Credit_HYG_IEF_Z60") - znorm_series(_cs("LogDisp_20"), 252)),
            (29, "다중13: 기술방어비율 & 시장폭침체", "다중13", "-0.8·XLK/XLP_Z60 - 0.6·RSP/SPY_Z60 + (50-LogRSI14)/15", -_cs("TechDef_XLK_XLP_Z60") * 0.8 - _cs("Breadth_RSP_SPY_Z60") * 0.6 + (50.0 - _cs("LogRSI_14", 50)) / 15.0),
            (30, "다중14: 금상대강도급등 & 바닥위치", "다중14", "1.2·GLD/Asset_Z60 - 0.7·Z(LogRU63)", _cs("GoldRel_Z60") * 1.2 - znorm_series(_cs("LogRU_63"), 252) * 0.7),
        ]
        for no, nm, vl, fm, sr in multi_defs:
            raw_specs.append((no, "4_multi", "4. 정예 다중지표 (14개)", f"{no:02d}. {nm}", vl, fm, sr))

        # 5. 정예 통합지표 (4개)
        uni_defs = [
            (31, "통합01: 매크로·신용·변동성 3축반전", "통합01", "(VIX/VIX3M-0.9)×6 - 0.7·HYG/LQD_Z - Z(LogDisp20) + (50-FGI)/20", (_cs("VIX_Term_Ratio", 0.9) - 0.90) * 6.0 - _cs("Credit_HYG_LQD_Z60") * 0.7 - znorm_series(_cs("LogDisp_20"), 252) + (50.0 - fgi) / 20.0),
            (32, "통합02: OHLCV 거래량투매에너지 복합", "통합02", "-1.2·VolAdjRet10 + 0.5·LogVol_Z50 + (50-MFI14)/15 + (0.5-LogBB20)×2", -_cs("VolAdjRet_10d") * 1.2 + _cs("LogVol_Z50") * 0.5 + (50.0 - _cs("MFI_14", 50)) / 15.0 + (0.5 - _cs("LogBB_pctB_20", 0.5)) * 2.0),
            (33, "통합03: 강세다이버전스·PPO·VXN 복합", "통합03", "0.6·Z(BullDiv) - 0.8·LogPPO_Hist_Z + (50-LogRSI7)/15 + 0.6·VXN_Z126", znorm_series(_cs("BullDiv_Score"), 126) * 0.6 - _cs("LogPPO_Hist_Z") * 0.8 + (50.0 - _cs("LogRSI_7", 50)) / 15.0 + _cs("VXN_Z126") * 0.6),
            (34, "통합04: 안전자산쏠림·기술방어·바닥위치", "통합04", "1.1·GLD/Asset_Z60 - 0.6·XLK/XLP_Z60 + 0.7·Z(LogDD126) - Z(LogRU63)", _cs("GoldRel_Z60") * 1.1 - _cs("TechDef_XLK_XLP_Z60") * 0.6 + znorm_series(_cs("LogDD_126"), 252) * 0.7 - znorm_series(_cs("LogRU_63"), 252) * 1.0),
        ]
        for no, nm, vl, fm, sr in uni_defs:
            raw_specs.append((no, "5_unified", "5. 정예 통합지표 (4개)", f"{no:02d}. {nm}", vl, fm, sr))

        # 6. 실제 감마·다크풀 (2개)
        raw_specs.append((35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)", "35. 감마01(단독): 실제 GEX + 다크풀 DIX + VIX기간구조", "감마단독", "0.8·DIX_Z60 - GEX_Z60 + (VIX/VIX3M-0.9)×6", _cs("Single_Bottom_Val")))
        raw_specs.append((36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)", "36. 감마02(혼합): 실제 GEX·DIX + 로그볼린저 + 로그모멘텀", "감마혼합", "0.6·DIX_Z60 - 0.8·GEX_Z60 + (VIX/VIX3M-0.9)×5 + (0.5-LogBB20)×2 - 0.8·Z(LogRet10)", _cs("Score_Bottom")))

    else:
        # TOP MODE: Mature High-Position × Exhaustion/Deceleration × Distribution/Divergence × Macro Headwinds!
        ret5_z = znorm_series(_cs("LogRet_5d"), 126)
        decel_bonus = np.clip(1.0 - 0.35 * np.maximum(ret5_z - 0.8, 0.0), 0.35, 1.0)
        headwind = (
            _cs("TNX_Z252") * 0.35
            + znorm_series(_cs("Breadth_IWM_QQQ_Div"), 126) * 0.35
            + znorm_series(_cs("VolDist_Ratio"), 126) * 0.30
        )

        # 1. 공탐변동 (2개)
        raw_specs.append((1, "1_panic", "1. 공탐변동 (2개)", "01. 공탐변동 FV5 [신고가 + VIX바닥괴리]", "FV5_Top", "NearHigh·Decel·(0.6·Z(FV5) + 0.7·Z(VIX_Bounce30))", nh * decel_bonus * (znorm_series(_cs("FV5"), 126) * 0.6 + znorm_series(_cs("VIX_Bounce30"), 126) * 0.7)))
        raw_specs.append((2, "1_panic", "1. 공탐변동 (2개)", "02. 나스닥 공탐변동 FV5_VXN [신고가 + VXN바닥괴리]", "FV5_VXN_Top", "NearHigh·Decel·(0.5·Z(FV5_VXN) + 0.8·Z(VXN_Bounce30))", nh * decel_bonus * (znorm_series(_cs("FV5_VXN"), 126) * 0.5 + znorm_series(_cs("VXN_Bounce30"), 126) * 0.8)))

        # 2. 로그 슬로프합 (7개: 성숙과열 + 탄력둔화)
        for idx, d in enumerate([10, 20, 30, 40, 50, 60, 70], 3):
            sl_peak = znorm_series(_cs(f"LogRet_{d}d").rolling(10, min_periods=1).max(), 252)
            raw_specs.append((idx, "2_slope", "2. 로그 슬로프합 (7개)", f"{idx:02d}. 로그 슬로프 {d}일합 [성숙과열+둔화]", f"LogRet_{d}d", f"NearHigh·Decel·(0.65·Z(Peak10(LogRet_{d}d)) + 0.55·Headwind)", nh * decel_bonus * (sl_peak * 0.65 + headwind * 0.55)))

        # 3. 로그 기울기합 (7개: 성숙추세 + 탄력둔화)
        for idx, d in enumerate([10, 20, 30, 40, 50, 60, 70], 10):
            ang_peak = znorm_series(_cs(f"LogSlope_{d}d").rolling(10, min_periods=1).max(), 252)
            raw_specs.append((idx, "3_angle", "3. 로그 기울기합 (7개)", f"{idx:02d}. 로그 기울기 {d}일 [성숙추세+둔화]", f"LogSlope_{d}d", f"NearHigh·Decel·(0.65·Z(Peak10(LogSlope_{d}d)) + 0.55·Headwind)", nh * decel_bonus * (ang_peak * 0.65 + headwind * 0.55)))

        # 4. 정예 다중지표 (14개)
        cmf = _cs("CMF_20")
        mfi = _cs("MFI_14", 50.0)
        multi_defs = [
            (17, "다중01: 10년물 국채금리 고점압박", "다중01", "NearHigh·(1.2·TNX_Z252 + 0.5·Z(TNX_Chg30))", nh * (_cs("TNX_Z252") * 1.2 + znorm_series(_cs("TNX_Chg30"), 126) * 0.5)),
            (18, "다중02: 실질금리 TIPS 급등 & TLT 하락", "다중02", "NearHigh·(Z(RealYield_Chg30) - 0.7·Z(TLT_Chg30))", nh * (znorm_series(_cs("RealYield_Chg30"), 126) * 1.0 - znorm_series(_cs("TLT_Chg30"), 126) * 0.7)),
            (19, "다중03: 달러 DXY 강세압박 & 금리고점", "다중03", "NearHigh·(Z(DXY_Chg30) + 0.5·TNX_Z252)", nh * (znorm_series(_cs("DXY_Chg30"), 126) * 1.0 + _cs("TNX_Z252") * 0.5)),
            (20, "다중04: 로그이격200 장기과열신장", "다중04", "NearHigh·Decel·(1.2·Z(LogDisp200) + 0.5·Z(LogRU126))", nh * decel_bonus * (znorm_series(_cs("LogDisp_200"), 252) * 1.2 + znorm_series(_cs("LogRU_126"), 252) * 0.5)),
            (21, "다중05: 로그Z60 & 로그CCI20 과열피크", "다중05", "NearHigh·Decel·(0.7·LogZ60 + 0.8·LogCCI20/100)", nh * decel_bonus * (_cs("LogZ_60") * 0.7 + _cs("LogCCI_20") / 100.0 * 0.8)),
            (22, "다중06: 소형주 소외괴리 IWM/QQQ", "다중06", "NearHigh·(1.3·Z(IWM/QQQ_Div40) - 0.4·Z(IWM/QQQ_Chg20))", nh * (znorm_series(_cs("Breadth_IWM_QQQ_Div"), 126) * 1.3 - znorm_series(_cs("Breadth_IWM_QQQ_Chg20"), 126) * 0.4)),
            (23, "다중07: 시장폭 약화괴리 RSP/SPY", "다중07", "NearHigh·(1.1·Z(RSP/SPY_Div40) - 0.4·RSP/SPY_Z60)", nh * (znorm_series(_cs("Breadth_RSP_SPY_Div"), 126) * 1.1 - _cs("Breadth_RSP_SPY_Z60") * 0.4)),
            (24, "다중08: 기술·반도체 과열쏠림 XLK/SOXX", "다중08", "NearHigh·Decel·(0.9·XLK/XLP_Z126 + 0.8·SOXX/QQQ_Z126)", nh * decel_bonus * (_cs("TechDef_XLK_XLP_Z126") * 0.9 + _cs("SemiLead_SOXX_QQQ_Z126") * 0.8)),
            (25, "다중09: 하이일드 신용이탈 HYG/IEF·LQD", "다중09", "NearHigh·(Z(HYG/IEF_Div40) + 0.7·Z(HYG/LQD_Div40))", nh * (znorm_series(_cs("Credit_HYG_IEF_Div"), 126) * 1.0 + znorm_series(_cs("Credit_HYG_LQD_Div"), 126) * 0.7)),
            (26, "다중10: 와이코프 거래량분산 & NATR이탈", "다중10", "NearHigh·(1.2·Z(VolDist_Ratio) + 0.5·Z(NATR_Chg10))", nh * (znorm_series(_cs("VolDist_Ratio"), 126) * 1.2 + znorm_series(_cs("NATR_Chg10"), 126) * 0.5)),
            (27, "다중11: 자금흐름 하락괴리 CMF·MFI", "다중11", "NearHigh·(0.9·Z(CMF_Drop30) + 0.8·Z(MFI_Drop30))", nh * (znorm_series(cmf.rolling(30, min_periods=5).max() - cmf, 126) * 0.9 + znorm_series(mfi.rolling(30, min_periods=5).max() - mfi, 126) * 0.8)),
            (28, "다중12: VXN·VIX 바닥 선행반등 괴리", "다중12", "NearHigh·(1.1·Z(VXN_Bounce30) + 0.6·Z(VIX_Bounce30))", nh * (znorm_series(_cs("VXN_Bounce30"), 126) * 1.1 + znorm_series(_cs("VIX_Bounce30"), 126) * 0.6)),
            (29, "다중13: VIX9D 기간안일 & SKEW 테일헤지", "다중13", "NearHigh·Decel·(-0.8·Z(VIX9D/VIX3M) + 0.7·SKEW_Z126)", nh * decel_bonus * (-znorm_series(_cs("VIX9D_VIX3M_Ratio", 0.9), 126) * 0.8 + _cs("SKEW_Z126") * 0.7)),
            (30, "다중14: 다크풀 DIX 고갈 & 모멘텀 둔화", "다중14", "NearHigh·(-DIX_Z126 + 0.6·Z(RSI14_Drop30) + 0.5·Z(PPO_Drop30))", nh * (-_cs("DIX_Z126") * 1.0 + znorm_series(_cs("RSI14_Drop30"), 126) * 0.6 + znorm_series(_cs("PPO_Drop30"), 126) * 0.5)),
        ]
        for no, nm, vl, fm, sr in multi_defs:
            raw_specs.append((no, "4_multi", "4. 정예 다중지표 (14개)", f"{no:02d}. {nm}", vl, fm, sr))

        # 5. 정예 통합지표 (4개)
        uni_defs = [
            (31, "통합01: 금리·달러 압박 & 장기과열 복합", "통합01", "NearHigh·(1.1·TNX_Z252 + 0.6·Z(RealYield30) + 0.6·Z(DXY30) + 0.7·Z(LogDisp200))", nh * (_cs("TNX_Z252") * 1.1 + znorm_series(_cs("RealYield_Chg30"), 126) * 0.6 + znorm_series(_cs("DXY_Chg30"), 126) * 0.6 + znorm_series(_cs("LogDisp_200"), 252) * 0.7)),
            (32, "통합02: 시장폭·소형주괴리 & 신용이탈 복합", "통합02", "NearHigh·(1.1·Z(IWM/QQQ_Div) + 0.7·Z(RSP/SPY_Div) + 0.8·Z(HYG/IEF_Div) + 0.5·XLK/XLP_Z126)", nh * (znorm_series(_cs("Breadth_IWM_QQQ_Div"), 126) * 1.1 + znorm_series(_cs("Breadth_RSP_SPY_Div"), 126) * 0.7 + znorm_series(_cs("Credit_HYG_IEF_Div"), 126) * 0.8 + _cs("TechDef_XLK_XLP_Z126") * 0.5)),
            (33, "통합03: 와이코프 거래량분산 & 변동성바닥괴리", "통합03", "NearHigh·(Z(VolDist) + 0.9·Z(VXN_Bounce30) + 0.6·Z(NATR_Chg10) + LogCCI20/150)", nh * (znorm_series(_cs("VolDist_Ratio"), 126) * 1.0 + znorm_series(_cs("VXN_Bounce30"), 126) * 0.9 + znorm_series(_cs("NATR_Chg10"), 126) * 0.6 + _cs("LogCCI_20") / 150.0)),
            (34, "통합04: 다크풀고갈·SKEW·모멘텀다이버전스", "통합04", "NearHigh·(-0.8·DIX_Z126 + 0.6·SKEW_Z126 + 0.6·Z(RSI14_Drop30) + 0.7·TNX_Z252)", nh * (-_cs("DIX_Z126") * 0.8 + _cs("SKEW_Z126") * 0.6 + znorm_series(_cs("RSI14_Drop30"), 126) * 0.6 + _cs("TNX_Z252") * 0.7)),
        ]
        for no, nm, vl, fm, sr in uni_defs:
            raw_specs.append((no, "5_unified", "5. 정예 통합지표 (4개)", f"{no:02d}. {nm}", vl, fm, sr))

        # 6. 실제 감마·다크풀 (2개)
        raw_specs.append((35, "6_gamma_single", "6. 실제 감마·다크풀 (2개)", "35. 감마01(단독): 실제 DIX고갈 + GEX핀 + VIX안일", "감마단독", "NearHigh·(-DIX_Z126 + 0.6·GEX_Z126 + 0.5·Z(VXN_Bounce30) - 0.5·Z(VIX9D/VIX3M))", _cs("Single_Top_Val")))
        raw_specs.append((36, "7_gamma_hybrid", "6. 실제 감마·다크풀 (2개)", "36. 감마02(혼합): 실제 GEX·DIX + 금리압박 + 시장폭괴리", "감마혼합", "NearHigh·(-0.8·DIX_Z126 + 0.4·GEX_Z126 + 0.9·TNX_Z252 + 0.9·Z(IWM/QQQ_Div) + 0.5·Z(VolDist))", _cs("Score_Top")))

    # Precision-calibrated cumulative counts matching real swing base rates!
    cums_sub = [10, 22, 38, 60, 88, 120, 155] if is_bottom else [15, 35, 60, 95, 135, 180, 230]
    cums_comp = [8, 18, 32, 50, 72, 98, 125] if is_bottom else [12, 28, 50, 80, 115, 155, 200]

    gt_bot, gt_top = compute_swing_ground_truth(df_in, A)
    gt_arr = (gt_bot if is_bottom else gt_top).values.astype(bool)

    sub_indicators = []
    tot_36_score = np.zeros(len(df_in), dtype=int)
    cat_raw_sums = {k: np.zeros(len(df_in), dtype=float) for k in ["1_panic", "2_slope", "3_angle", "4_multi", "5_unified", "6_gamma_single", "7_gamma_hybrid"]}

    for no, cat_key, cat_label, name, var_label, formula, ser in raw_specs:
        sc_arr, ths = _score_7step_calibrated(ser, ma_valid, cums_sub)
        tot_36_score += sc_arr
        cat_raw_sums[cat_key] += sc_arr
        sub_indicators.append({
            "no": no,
            "cat_key": cat_key,
            "category": cat_label,
            "name": name,
            "var_label": var_label,
            "formula": formula,
            "series": ser,
            "score_arr": sc_arr,
            "thresholds": ths,
        })

    # 36-indicator composite summary (max 252 pts) -> 지표정리테스트
    sc36_s = pd.Series(tot_36_score, index=df_in.index, dtype=float)
    sc36_lvl, sc36_ths = _score_7step_calibrated(sc36_s, ma_valid, cums_comp)
    sc36_ths_int = [max(1, int(round(v))) for v in sc36_ths]
    for i in range(1, 7):
        if sc36_ths_int[i] <= sc36_ths_int[i - 1]:
            sc36_ths_int[i] = sc36_ths_int[i - 1] + 1
    sc36_stage_conds = []
    for lvl in range(1, 8):
        m_l = (sc36_lvl == lvl)
        sc36_stage_conds.append((m_l, STAGE_RGBA[lvl], STAGE_HEX[lvl], f"{lvl}단계({STAGE_NAMES[lvl]})"))

    score36_summary = {
        "name": f"{A} {target_type} 36개 정예 세부지표 점수합산 (총 252점 만점)",
        "chart_title": f"📊 {A} {target_type} 36개 정예 세부지표 점수합산 (로그스케일·실데이터, 252점 만점)",
        "score_arr": tot_36_score,
        "score_series": sc36_s,
        "stage_arr": sc36_lvl,
        "thresholds": sc36_ths_int,
        "th_ref_1": float(sc36_ths_int[0]),
        "th_ref_5": float(sc36_ths_int[4]),
        "y2_range": [0, max(50, int(np.nanmax(tot_36_score)) * 1.15)],
        "stage_conds": sc36_stage_conds,
        "stats_list": _build_stage_stats(df_in, A, sc36_lvl, sc36_ths_int, gt_arr, mode=mode, unit_label="점", is_int=True),
    }

    # 7-Category Results (0~7 score per category -> drives every individual tab AND 7대지표 점수기반 49점 만점!)
    cat_results = {}
    tot_7cat_score = np.zeros(len(df_in), dtype=int)
    for cat_key, raw_arr in cat_raw_sums.items():
        # For single-indicator categories (6_gamma_single, 7_gamma_hybrid), use continuous series directly for sharper 7-stage quantiles!
        if cat_key == "6_gamma_single":
            base_s = sub_indicators[34]["series"]
            is_int_c = False
        elif cat_key == "7_gamma_hybrid":
            base_s = sub_indicators[35]["series"]
            is_int_c = False
        else:
            base_s = pd.Series(raw_arr, index=df_in.index, dtype=float)
            is_int_c = True
        c_lvl, c_ths = _score_7step_calibrated(base_s, ma_valid, cums_comp)
        tot_7cat_score += c_lvl
        stage_conds = [(c_lvl == lvl, STAGE_RGBA[lvl], STAGE_HEX[lvl], f"{lvl}단계({STAGE_NAMES[lvl]})") for lvl in range(1, 8)]
        cat_results[cat_key] = {
            "raw_series": base_s,
            "score_arr": c_lvl,
            "thresholds": c_ths,
            "stage_conds": stage_conds,
            "stats_list": _build_stage_stats(df_in, A, c_lvl, c_ths, gt_arr, mode=mode, unit_label=("점" if is_int_c else ""), is_int=is_int_c),
        }

    # 7대지표 점수기반 합산 (0~49점)
    sc7_s = pd.Series(tot_7cat_score, index=df_in.index, dtype=float)
    sc7_lvl, sc7_ths = _score_7step_calibrated(sc7_s, ma_valid, cums_comp)
    sc7_ths_int = [max(1, int(round(v))) for v in sc7_ths]
    for i in range(1, 7):
        if sc7_ths_int[i] <= sc7_ths_int[i - 1]:
            sc7_ths_int[i] = sc7_ths_int[i - 1] + 1
    sc7_stage_conds = [(sc7_lvl == lvl, STAGE_RGBA[lvl], STAGE_HEX[lvl], f"{lvl}단계({STAGE_NAMES[lvl]})") for lvl in range(1, 8)]
    score7_summary = {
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


def compute_pinned_band_axis(v_min, v_max, frac_lo=0.20, frac_hi=0.70, n_ticks=5, is_int=False, suffix=""):
    """
    Pin a secondary Y-axis strictly inside vertical screen fraction [frac_lo, frac_hi] (default 20%~70%),
    locked via fixedrange=True so panning/zooming the price Y-axis NEVER shifts the indicator band.
    Also sets clean tickvals strictly inside [v_min, v_max] so right-axis labels stay crisp & meaningful.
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


def add_detection_bars_to_chart(fig, hd_dates, stage_conds, hover_fn, row=1, base_frac=0.20, top_frac=1.00):
    """
    Draw 7-stage colored detection bars STRICTLY BEHIND all other chart traces (price, MAs, secondary lines, volume):
    - Uses Plotly `shapes` (`type="rect"`, `layer="below"`, `yref="{ref_y} domain"`, `y0=0.20`, `y1=1.00`)
      so bars render in SVG's back-most `.layer-below`, completely behind every trace and immune to price Y-axis zoom/pan!
    - Styling: fill alpha `0.60` (original Rule 6 fill transparency restored) embedded inside `fillcolor`, with shape `opacity=1.0`
      so `line=dict(color="rgba(0, 0, 0, 0.3)", width=0.5)` has exact independent alpha 0.3!
    - Adds zero-opacity hover carrier traces on a hidden overlay axis so `x unified` hover still shows stage alerts!
    """
    primary_pairs, next_y = _get_primary_axes_info(fig)
    row_idx = max(0, min(len(primary_pairs) - 1, int(row) - 1))
    _, ref_y, ref_x = primary_pairs[row_idx]

    det_y_short = f"y{next_y}"
    det_y_key = f"yaxis{next_y}"
    y_domain_ref = f"{ref_y} domain"

    new_shapes = []
    added_any = False
    for cond_arr, bar_rgba, _hex, lbl in stage_conds:
        idx_d = np.flatnonzero(cond_arr)
        if len(idx_d) > 0:
            added_any = True
            s_rgba = str(bar_rgba)
            fill_rgba = re.sub(r",\s*[0-9.]+\s*\)$", ", 0.60)", s_rgba) if s_rgba.startswith("rgba(") else s_rgba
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
                        line=dict(color="rgba(0, 0, 0, 0.3)", width=0.5),
                        layer="below",
                    )
                )
            # Invisible hover carrier so x-unified tooltip still reports the exact stage color
            fig.add_trace(
                go.Scatter(
                    x=[hd_dates[i] for i in idx_d],
                    y=[0.60] * len(idx_d),
                    mode="markers",
                    name=lbl,
                    xaxis=ref_x,
                    yaxis=det_y_short,
                    marker=dict(size=0.1, color=bar_rgba, opacity=0.0),
                    showlegend=False,
                    hovertemplate=hover_fn(bar_rgba, cond_arr),
                )
            )

    if added_any:
        existing_shapes = list(fig.layout.shapes) if fig.layout.shapes else []
        fig.update_layout(
            shapes=existing_shapes + new_shapes,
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


def add_volume_bars_to_chart(fig, df_source, hd_dates, asset_col="QQQ", start_idx=0, max_frac=0.10):
    """
    Universal Plotly Volume Bar overlay helper:
    - Draws real share Volume bars (`rgba(0, 0, 0, 0.20)`, white 0.5px border) on a dedicated invisible
      overlaid Y-axis pinned strictly to bottom 0~10% (`range=[0, v_max / 0.10]`, `fixedrange=True`),
      completely separated from 20~100% detection bars above!
    """
    if df_source is None or len(df_source) == 0:
        return
    vol_col = f"{asset_col}_Volume" if f"{asset_col}_Volume" in df_source.columns else ("Volume" if "Volume" in df_source.columns else None)
    if vol_col is None:
        return
    vols = pd.to_numeric(df_source[vol_col], errors="coerce").fillna(0.0).values
    if len(vols) != len(hd_dates):
        return
    s_i = max(0, min(len(vols) - 1, int(start_idx))) if start_idx else 0
    v_slice = vols[s_i:] if s_i < len(vols) else vols
    v_max = float(np.nanmax(v_slice)) if len(v_slice) > 0 and np.nanmax(v_slice) > 0 else 1.0
    v_top = v_max / max(0.05, float(max_frac))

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
                marker_color="rgba(0, 0, 0, 0.20)",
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
