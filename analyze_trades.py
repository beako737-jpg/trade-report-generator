"""Turn a broker trade-history CSV into a stats JSON: win rate, profit factor,
max drawdown, equity curve, and monthly P&L breakdown.

Usage:
    python analyze_trades.py --csv trades.csv --out report_data.json

The CSV column names default to a common Japanese FX broker export format
(datetime/pair/side/qty/entry/exit/pnl/pips in Japanese headers). Pass
--mapping to point at a JSON file overriding any of those column names for
brokers that use different headers. Pass --symbol to filter to one pair.
"""
import argparse
import json
from pathlib import Path

DEFAULT_MAPPING = {
    "id": "約定番号",
    "datetime": "日時",
    "pair": "通貨ペア",
    "direction": "売買",
    "qty": "数量",
    "entry": "約定価格",
    "exit": "決済価格",
    "pnl": "損益",
    "pips": "pips",
}


def load_trades(csv_path: str, symbol: str, mapping: dict):
    import csv

    trades = []
    with open(csv_path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if symbol and row[mapping["pair"]] != symbol:
                continue
            dt = row[mapping["datetime"]]
            trades.append(
                {
                    "id": row[mapping["id"]],
                    "datetime": dt,
                    "date": dt.split(" ")[0],
                    "pair": row[mapping["pair"]],
                    "direction": row[mapping["direction"]],
                    "qty": float(row[mapping["qty"]]),
                    "entry": float(row[mapping["entry"]]),
                    "exit": float(row[mapping["exit"]]),
                    "pnl": float(row[mapping["pnl"]]),
                    "pips": float(row[mapping["pips"]]),
                }
            )
    trades.sort(key=lambda t: t["datetime"])
    return trades


def compute_stats(trades):
    n = len(trades)
    wins = [t for t in trades if t["pnl"] > 0]
    losses = [t for t in trades if t["pnl"] < 0]
    breakeven = n - len(wins) - len(losses)

    total_pnl = sum(t["pnl"] for t in trades)
    gross_win = sum(t["pnl"] for t in wins)
    gross_loss = sum(t["pnl"] for t in losses)  # negative

    win_rate = (len(wins) / n * 100) if n else 0.0
    avg_win = (gross_win / len(wins)) if wins else 0.0
    avg_loss = (gross_loss / len(losses)) if losses else 0.0
    profit_factor = (gross_win / abs(gross_loss)) if gross_loss else float("inf") if gross_win else 0.0

    # equity curve + max drawdown, in trade-close order
    equity_curve = []
    cum = 0.0
    peak = 0.0
    max_dd = 0.0
    for t in trades:
        cum += t["pnl"]
        peak = max(peak, cum)
        max_dd = max(max_dd, peak - cum)
        equity_curve.append({"datetime": t["datetime"], "date": t["date"], "cum_pnl": round(cum, 2)})

    # monthly breakdown
    monthly = {}
    for t in trades:
        month = t["date"][:7]  # YYYY-MM
        m = monthly.setdefault(month, {"month": month, "pnl": 0.0, "trades": 0, "wins": 0})
        m["pnl"] += t["pnl"]
        m["trades"] += 1
        if t["pnl"] > 0:
            m["wins"] += 1
    monthly_list = sorted(monthly.values(), key=lambda m: m["month"])
    for m in monthly_list:
        m["pnl"] = round(m["pnl"], 2)
        m["win_rate"] = round(m["wins"] / m["trades"] * 100, 1) if m["trades"] else 0.0

    return {
        "trade_count": n,
        "win_count": len(wins),
        "loss_count": len(losses),
        "breakeven_count": breakeven,
        "win_rate": round(win_rate, 1),
        "total_pnl": round(total_pnl, 2),
        "avg_win": round(avg_win, 2),
        "avg_loss": round(avg_loss, 2),
        "profit_factor": round(profit_factor, 2) if profit_factor != float("inf") else None,
        "max_drawdown": round(max_dd, 2),
    }, equity_curve, monthly_list


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", required=True, help="Broker trade history CSV")
    ap.add_argument("--symbol", default="", help="Filter to one pair, e.g. USD/JPY (blank = no filter)")
    ap.add_argument("--mapping", default="", help="Optional JSON file overriding column-name mapping")
    ap.add_argument("--out", default="report_data.json")
    args = ap.parse_args()

    mapping = dict(DEFAULT_MAPPING)
    if args.mapping:
        mapping.update(json.loads(Path(args.mapping).read_text(encoding="utf-8")))

    trades = load_trades(args.csv, args.symbol, mapping)
    if not trades:
        raise SystemExit("no trades matched (check --symbol / --mapping)")

    stats, equity_curve, monthly = compute_stats(trades)

    out = {"trades": trades, "stats": stats, "equity_curve": equity_curve, "monthly": monthly}
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)

    print(f"trades: {stats['trade_count']}, win rate: {stats['win_rate']}%, total P&L: {stats['total_pnl']}")
    print(f"written to {args.out}")


if __name__ == "__main__":
    main()
