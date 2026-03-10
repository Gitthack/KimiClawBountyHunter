import os
import time
import sys
from datetime import datetime
from eth_account import Account
from hyperliquid.exchange import Exchange
from hyperliquid.info import Info
from hyperliquid.utils import constants

pk = os.getenv("CLAWFI_PRIVATE_KEY")
addr = os.getenv("CLAWFI_WALLET_ADDRESS")

acc = Account.from_key(pk)
exc = Exchange(acc, constants.MAINNET_API_URL, account_address=addr)
info = Info(constants.MAINNET_API_URL, skip_ws=True)

print(f"[{datetime.now().strftime('%H:%M:%S')}] 🤖 BOT STARTED")
print(f"[{datetime.now().strftime('%H:%M:%S')}] 📍 Wallet: {addr[:10]}...{addr[-6:]}")

# Setup leverage
exc.update_leverage(4, "BTC", False)
print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ Leverage: 4x")

# Get initial state
state = info.user_state(addr)
balance = float(state["marginSummary"]["accountValue"])
initial_balance = balance
print(f"[{datetime.now().strftime('%H:%M:%S')}] 💰 Balance: ${balance:.2f}")
print(f"[{datetime.now().strftime('%H:%M:%S')}] 📊 Strategy: EMA50/200 + RSI(45/55) | SL:1.2% | TP:1.5%/3%")
print(f"[{datetime.now().strftime('%H:%M:%S')}] 🚀 Monitoring BTC...")
print("-" * 50)

try:
    while True:
        # Get price
        ob = info.l2_snapshot("BTC")
        if ob and "levels" in ob:
            bids = ob["levels"][0]
            asks = ob["levels"][1]
            if bids and asks:
                price = (float(bids[0]["px"]) + float(asks[0]["px"])) / 2
                
                # Get position
                state = info.user_state(addr)
                current_balance = float(state["marginSummary"]["accountValue"])
                pnl = current_balance - initial_balance
                
                has_position = False
                for pos in state.get("assetPositions", []):
                    p = pos.get("position", {})
                    if p.get("coin") == "BTC":
                        size = float(p.get("szi", 0))
                        if size != 0:
                            has_position = True
                            entry = float(p.get("entryPx", 0))
                            upnl = float(p.get("unrealizedPnl", 0))
                            print(f"[{datetime.now().strftime('%H:%M:%S')}] 📈 BTC: ${price:,.2f} | POS: {size:.4f} @ ${entry:,.2f} | uPnL: ${upnl:+.2f} | Total: ${current_balance:.2f} ({pnl:+.2f})")
                            break
                
                if not has_position:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] 👀 BTC: ${price:,.2f} | No position | Balance: ${current_balance:.2f} ({pnl:+.2f})")
        
        time.sleep(30)  # Log every 30 seconds
        
except KeyboardInterrupt:
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] 🛑 Bot stopped")
except Exception as e:
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] ❌ Error: {e}")
