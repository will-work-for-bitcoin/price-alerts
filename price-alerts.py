#!/usr/bin/env python3
"""
price-alerts.py — Real-time cryptocurrency price alert system

Set up price alerts for Bitcoin, Ethereum, and other cryptocurrencies.
Zero dependencies, pure Python 3.7+.

Usage:
    python price-alerts.py --add-alert BTC 80000
    python price-alerts.py --list-alerts
    python price-alerts.py --check-alerts
    python price-alerts.py --watch
    python price-alerts.py --remove-alert BTC 80000

Support: https://github.com/will-work-for-bitcoin/price-alerts
BTC Tips: 1KPUa9Njq86NJwmwqVmdjZ4oC8eHrXKqf9
"""

import sys
import json
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ALERTS_FILE = Path.home() / ".price-alerts.json"

DEFAULT_COINS = ["bitcoin", "ethereum", "solana", "litecoin", "cardano"]
COIN_SYMBOLS = {
    "bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL",
    "litecoin": "LTC", "cardano": "ADA"
}


def fetch_prices():
    """Fetch current crypto prices"""
    ids = ",".join(DEFAULT_COINS)
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd"
    req = urllib.request.Request(url, headers={"User-Agent": "price-alerts/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e)}


def load_alerts():
    if ALERTS_FILE.exists():
        with open(ALERTS_FILE) as f:
            return json.load(f)
    return []


def save_alerts(alerts):
    with open(ALERTS_FILE, "w") as f:
        json.dump(alerts, f, indent=2)


def add_alert(coin, target_price):
    alerts = load_alerts()
    alert = {
        "coin": coin.upper(),
        "target": float(target_price),
        "triggered": False,
        "created": datetime.now().isoformat(),
    }
    alerts.append(alert)
    save_alerts(alerts)
    print(f"Alert added: {coin.upper()} at ${target_price}")


def remove_alert(coin, target_price):
    alerts = load_alerts()
    alerts = [a for a in alerts if not (a["coin"] == coin.upper() and abs(a["target"] - float(target_price)) < 1)]
    save_alerts(alerts)
    print(f"Alert removed: {coin.upper()} at ${target_price}")


def list_alerts():
    alerts = load_alerts()
    if not alerts:
        print("No alerts set up.")
        return
    print(f"{'#':<4} {'COIN':<8} {'TARGET':>10} {'STATUS':<10} {'CREATED':<12}")
    print("-" * 46)
    for i, alert in enumerate(alerts, 1):
        status = "Triggered" if alert.get("triggered") else "Waiting"
        created = alert.get("created", "")[:10] if alert.get("created") else ""
        print(f"{i:<4} {alert['coin']:<8} ${alert['target']:>9,.2f} {status:<10} {created:<12}")


def check_alerts():
    prices = fetch_prices()
    if "error" in prices:
        print(f"Error: {prices['error']}")
        return
    alerts = load_alerts()
    triggered_count = 0
    for alert in alerts:
        if not alert.get("triggered"):
            coin_lower = alert["coin"].lower()
            if coin_lower in prices:
                current_price = prices[coin_lower].get("usd", 0)
                target = alert["target"]
                if abs(current_price - target) / target < 0.01:
                    alert["triggered"] = True
                    alert["triggered_price"] = current_price
                    triggered_count += 1
                    print(f"ALERT: {alert['coin']} hit ${target:,.2f}! Current: ${current_price:,.2f}")
    if triggered_count > 0:
        save_alerts(alerts)
    else:
        print("No alerts triggered.")


def watch_mode():
    print("WATCH MODE: Monitoring prices every 30 seconds... (Ctrl+C to stop)")
    try:
        while True:
            check_alerts()
            time.sleep(30)
    except KeyboardInterrupt:
        print("\nStopped.\n")


def display_current_prices():
    prices = fetch_prices()
    if "error" in prices:
        print(f"Error: {prices['error']}")
        return
    print(f"{'COIN':<10} {'PRICE':>12} {'24H CHANGE':>12}")
    print("-" * 36)
    for coin, data in prices.items():
        symbol = COIN_SYMBOLS.get(coin, coin.upper())
        price = data.get("usd", 0)
        change = data.get("usd_24h_change", 0)
        print(f"{symbol:<10} ${price:>11,.2f} {change:>10.2f}%")


def main():
    args = sys.argv[1:]
    if not args or "--help" in args or "-h" in args:
        print(__doc__)
        return
    if "add-alert" in args and len(args) >= 3:
        add_alert(args[args.index("add-alert") + 1], args[args.index("add-alert") + 2])
    elif "remove-alert" in args and len(args) >= 3:
        remove_alert(args[args.index("remove-alert") + 1], args[args.index("remove-alert") + 2])
    elif "list-alerts" in args:
        list_alerts()
    elif "check-alerts" in args:
        check_alerts()
    elif "watch" in args:
        watch_mode()
    else:
        display_current_prices()


if __name__ == "__main__":
    main()
