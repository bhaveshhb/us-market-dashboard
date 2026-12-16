import json
import os
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import yfinance as yf

# Broad liquid US equities across all 11 GICS sectors (expandable to full Russell 3000 CSV)
UNIVERSE_BY_SECTOR = {
    "Technology": ["AAPL","MSFT","NVDA","AVGO","ORCL","CRM","AMD","ADBE","QCOM","TXN","INTU","AMAT","MU","LRCX","KLAC","ADI","PANW","SNPS","CDNS","CRWD","FTNT","MRVL","NXPI","ON","MPWR","ANET","PLTR","SNOW","DDOG","NET","ZS","MDB","TEAM","HUBS","OKTA","TWLO","DOCU","PSTG","SMCI","DELL","HPE","HPQ","NTAP","WDC","STX","FSLR","ENPH","SEDG","CSCO","IBM"],
    "Financials": ["JPM","BAC","WFC","GS","MS","BLK","SCHW","C","AXP","SPGI","PGR","CB","MMC","AON","ICE","CME","MCO","COF","USB","PNC","TFC","BK","STT","AMP","MET","PRU","AFL","ALL","TRV","HIG","ACGL","FITB","HBAN","RF","KEY","CFG","MTB","NTRS","SYF","DFS","ALLY","SOFI","HOOD","COIN","IBKR","LPLA","RJF","SF","JEF","EVR"],
    "Healthcare": ["LLY","UNH","JNJ","ABBV","MRK","TMO","ABT","DHR","PFE","AMGN","ISRG","SYK","BSX","VRTX","REGN","GILD","MDT","CI","ELV","HUM","CNC","MOH","CVS","MCK","COR","CAH","ZTS","IDXX","DXCM","EW","BDX","RMD","MTD","IQV","A","ILMN","BIIB","MRNA","BNTX","ALNY","BMRN","EXAS","PODD","TNDM","HOLX","BAX","ZBH","STE","TECH","BIO"],
    "Consumer Discretionary": ["AMZN","TSLA","HD","MCD","LOW","BKNG","TJX","NKE","SBUX","CMG","MAR","HLT","ORLY","AZO","ROST","DHI","LEN","PHM","NVR","TOL","GM","F","RIVN","LCID","LULU","DECK","ULTA","DPZ","YUM","DRI","EXPE","ABNB","RCL","CCL","NCLH","MGM","WYNN","LVS","CZR","ETSY","EBAY","W","CHWY","BBY","TSCO","KMX","AN","LAD","GPC","POOL"],
    "Industrials": ["GE","CAT","RTX","HON","UNP","ETN","UPS","BA","DE","LMT","ADP","TT","PH","TDG","GD","NOC","WM","RSG","CSX","NSC","FDX","EMR","ITW","CMI","PCAR","URI","PWR","FAST","GWW","ODFL","JBHT","DAL","UAL","AAL","LUV","CARR","OTIS","JCI","IR","ROK","AME","DOV","XYL","FTV","IEX","NDSN","SNA","SWK","TXT","HII"],
    "Communication Services": ["GOOGL","META","NFLX","DIS","CMCSA","TMUS","VZ","T","CHTR","EA","TTWO","RBLX","SPOT","PINS","SNAP","MTCH","ROKU","WBD","PARA","FOX","FOXA","NWSA","NYT","OMC","IPG","LYV","FWONK","SIRI","LUMN","CABO"],
    "Consumer Staples": ["WMT","PG","COST","KO","PEP","PM","MO","MDLZ","CL","EL","KMB","GIS","K","HSY","SJM","CAG","CPB","MKC","CHD","CLX","STZ","BF-B","TAP","MNST","KDP","KR","SYY","TGT","DG","DLTR","BJ","WBA","KVUE","HRL","TSN","LW","BG","ADM","INGR","CELH"],
    "Energy": ["XOM","CVX","COP","SLB","EOG","MPC","PSX","VLO","OXY","HES","DVN","FANG","HAL","BKR","TRGP","OKE","WMB","KMI","LNG","EQT","CTRA","APA","MRO","OVV","PR","MTDR","CHRD","SM","CIVI","RRC","AR","SWN","CHK","BTU","ARCH","AMR","HCC","CEIX","DINO","PBF"],
    "Utilities": ["NEE","SO","DUK","CEG","SRE","AEP","D","PEG","EXC","XEL","ED","EIX","WEC","AWK","DTE","ETR","ES","FE","PPL","AEE","CMS","CNP","ATO","NI","LNT","EVRG","PNW","OGE","NWE","AVA"],
    "Real Estate": ["PLD","AMT","EQIX","WELL","SPG","DLR","O","PSA","CCI","VICI","EXR","AVB","EQR","CBRE","WY","SBAC","INVH","ESS","MAA","UDR","CPT","ARE","BXP","VTR","DOC","HST","REG","KIM","FRT","CUBE"],
    "Materials": ["LIN","SHW","APD","FCX","ECL","NEM","NUE","DOW","DD","PPG","VMC","MLM","CTVA","ALB","CE","EMN","LYB","CF","MOS","FMC","IFF","BALL","PKG","IP","WRK","AVY","SEE","CCK","STLD","RS"]
}

def main():
    os.makedirs("data", exist_ok=True)
    ticker_to_sector = {}
    all_tickers = []
    for sec, tlist in UNIVERSE_BY_SECTOR.items():
        for t in tlist:
            if t not in ticker_to_sector:
                ticker_to_sector[t] = sec
                all_tickers.append(t)

    print(f"Downloading 2 years of daily OHLCV for {len(all_tickers)} US equities...")
    raw = yf.download(
        tickers=all_tickers,
        period="2y",
        interval="1d",
        group_by="ticker",
        auto_adjust=True,
        threads=True,
        progress=False
    )

    # Extract aligned Close, High, Low, Open, Volume matrices
    closes, highs, lows, opens, vols = {}, {}, {}, {}, {}
    for t in all_tickers:
        try:
            df = raw[t].dropna(subset=["Close", "Volume"])
            if len(df) >= 60:
                closes[t] = df["Close"]
                highs[t] = df["High"]
                lows[t] = df["Low"]
                opens[t] = df["Open"]
                vols[t] = df["Volume"]
        except Exception:
            continue

    close_df = pd.DataFrame(closes).sort_index()
    high_df = pd.DataFrame(highs).reindex(close_df.index)
    low_df = pd.DataFrame(lows).reindex(close_df.index)
    open_df = pd.DataFrame(opens).reindex(close_df.index)
    vol_df = pd.DataFrame(vols).reindex(close_df.index)

    prev_close = close_df.shift(1)
    ret_df = (close_df - prev_close) / prev_close
    sma20 = close_df.rolling(20).mean()
    sma50 = close_df.rolling(50).mean()
    sma200 = close_df.rolling(200).mean()
    vol20 = vol_df.rolling(20).mean()
    rvol_df = vol_df / vol20
    high_252 = high_df.rolling(252, min_periods=200).max()
    low_252 = low_df.rolling(252, min_periods=200).min()

    # CLV = ((Close - Low) - (High - Close)) / (High - Low)
    hl_range = (high_df - low_df).replace(0, np.nan)
    clv_df = ((close_df - low_df) - (high_df - close_df)) / hl_range

    history = []
    cum_ad = 0
    valid_dates = close_df.index[50:]  # start once 50-SMA is warm

    for dt in valid_dates:
        c = close_df.loc[dt]
        pc = prev_close.loc[dt]
        h = high_df.loc[dt]
        l = low_df.loc[dt]
        r = ret_df.loc[dt]
        rv = rvol_df.loc[dt]
        clv = clv_df.loc[dt]

        valid_mask = c.notna() & pc.notna()
        total = int(valid_mask.sum())
        if total == 0:
            continue

        adv = int((c[valid_mask] > pc[valid_mask]).sum())
        dec = int((c[valid_mask] < pc[valid_mask]).sum())
        cum_ad += (adv - dec)

        pct_20 = float(((c > sma20.loc[dt]) & valid_mask).sum() / total * 100)
        pct_50 = float(((c > sma50.loc[dt]) & valid_mask).sum() / total * 100)
        s200_valid = valid_mask & sma200.loc[dt].notna()
        pct_200 = float(((c > sma200.loc[dt]) & s200_valid).sum() / max(int(s200_valid.sum()), 1) * 100)

        up_thrust = int(((r >= 0.01) & (rv >= 1.5)).sum())
        dn_thrust = max(int(((r <= -0.01) & (rv <= 0.5)).sum()), 1)
        vol_ratio = round(up_thrust / dn_thrust, 4)

        bo_4 = int((((h - pc) / pc >= 0.04) & (c > pc)).sum())
        bd_4 = int((((pc - l) / pc >= 0.04) & (c < pc)).sum())

        h52 = int((h >= high_252.loc[dt]).sum())
        l52 = int((l <= low_252.loc[dt]).sum())

        history.append({
            "date": dt.strftime("%Y-%m-%d"),
            "total_stocks": total,
            "advancing": adv,
            "declining": dec,
            "cum_ad": cum_ad,
            "avg_clv": round(float(clv[valid_mask].mean()), 4),
            "pct_above_20sma": round(pct_20, 2),
            "pct_above_50sma": round(pct_50, 2),
            "pct_above_200sma": round(pct_200, 2),
            "vol_ratio": vol_ratio,
            "breakouts_4pct": bo_4,
            "breakdowns_4pct": bd_4,
            "new_52w_highs": h52,
            "new_52w_lows": l52
        })

    latest_dt = close_df.index[-1]
    latest_date_str = latest_dt.strftime("%Y-%m-%d")

    # Sector summary & stock screener for latest session
    sector_stats = {s: {"sector": s, "count": 0, "advancing": 0, "chg_sum": 0.0, "above_20": 0, "above_50": 0, "above_200": 0, "breakouts": 0} for s in UNIVERSE_BY_SECTOR}
    screener = []

    for t in close_df.columns:
        c = close_df[t].iloc[-1]
        pc = prev_close[t].iloc[-1]
        h = high_df[t].iloc[-1]
        if pd.isna(c) or pd.isna(pc):
            continue

        sec = ticker_to_sector.get(t, "Other")
        chg_pct = float((c - pc) / pc * 100)
        clv_val = float(clv_df[t].iloc[-1]) if not pd.isna(clv_df[t].iloc[-1]) else 0.0
        rvol_val = float(rvol_df[t].iloc[-1]) if not pd.isna(rvol_df[t].iloc[-1]) else 1.0
        s20 = sma20[t].iloc[-1]
        s50 = sma50[t].iloc[-1]
        s200 = sma200[t].iloc[-1]

        is_bo = ((h - pc) / pc >= 0.04) and (c > pc)
        is_52h = (not pd.isna(high_252[t].iloc[-1])) and (h >= high_252[t].iloc[-1])

        st = sector_stats[sec]
        st["count"] += 1
        st["chg_sum"] += chg_pct
        if c > pc:
            st["advancing"] += 1
        if not pd.isna(s20) and c > s20:
            st["above_20"] += 1
        if not pd.isna(s50) and c > s50:
            st["above_50"] += 1
        if not pd.isna(s200) and c > s200:
            st["above_200"] += 1
        if is_bo:
            st["breakouts"] += 1

        signals = []
        if is_bo:
            signals.append("4% Breakout")
        if is_52h:
            signals.append("52W High")
        if rvol_val >= 1.5:
            signals.append("High RVOL")

        if signals or abs(chg_pct) >= 2.0:
            screener.append({
                "ticker": t,
                "sector": sec,
                "close": round(float(c), 2),
                "chg_pct": round(chg_pct, 2),
                "clv": round(clv_val, 3),
                "rvol": round(rvol_val, 2),
                "dist_20sma": round(float((c - s20) / s20 * 100), 2) if not pd.isna(s20) else 0.0,
                "dist_50sma": round(float((c - s50) / s50 * 100), 2) if not pd.isna(s50) else 0.0,
                "signal": " • ".join(signals) if signals else "Momentum Move"
            })

    sectors_out = []
    for sec, st in sector_stats.items():
        cnt = max(st["count"], 1)
        sectors_out.append({
            "sector": sec,
            "count": st["count"],
            "advancing": st["advancing"],
            "avg_chg": round(st["chg_sum"] / cnt, 2),
            "pct_20sma": round(st["above_20"] / cnt * 100, 1),
            "pct_50sma": round(st["above_50"] / cnt * 100, 1),
            "pct_200sma": round(st["above_200"] / cnt * 100, 1),
            "breakouts": st["breakouts"]
        })

    payload = {
        "as_of_date": latest_date_str,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "latest": history[-1],
        "history": history,
        "sectors": sorted(sectors_out, key=lambda x: x["avg_chg"], reverse=True),
        "screener": sorted(screener, key=lambda x: x["chg_pct"], reverse=True)
    }

    with open("data/market_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f)
    print(f"Saved data/market_data.json for {latest_date_str} ({len(history)} sessions).")

if __name__ == "__main__":
    main()
