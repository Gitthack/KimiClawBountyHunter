#!/usr/bin/env python3
"""
trading_bot_simple.py - Simplified trading bot for ClawFi
Uses basic price momentum instead of complex EMA/RSI
"""

import os
import time
import sys
from datetime import datetime
from eth_account import Account
from hyperliquid.exchange import Exchange
from hyperliquid.info import Info
from hyperliquid.utils import constants

# Config
CONFIG = {
    "coin": "BTC",
    "leverage": 4,
    "margin_usd": 20,
    "stop_loss_pct": 0.012,
    "tp_pct": 0.025,
    "daily_loss_limit": 5.0,
    "check_interval": 60,  # Check every 60 seconds
}

class SimpleTradingBot:
    def __init__(self):
        self.pk = os.getenv("CLAWFI_PRIVATE_KEY")
        self.addr = os.getenv("CLAWFI_WALLET_ADDRESS")
        self.account = Account.from_key(self.pk)
        self.exchange = Exchange(self.account, constants.MAINNET_API_URL, account_address=self.addr)
        self.info = Info(constants.MAINNET_API_URL, skip_ws=True)
        
        self.initial_balance = None
        self.daily_pnl = 0
        self.last_reset = datetime.now().date()
        self.position = None
        self.price_history = []
        
    def log(self, msg):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
        
    def setup(self):
        self.log("🚀 Setting up bot...")
        self.exchange.update_leverage(CONFIG["leverage"], CONFIG["coin"], False)
        self.log(f"✅ Leverage set to {CONFIG['leverage']}x")
        
        state = self.info.user_state(self.addr)
        self.initial_balance = float(state["marginSummary"]["accountValue"])
        self.log(f"💰 Initial Balance: ${self.initial_balance:.2f}")
        self.log(f"📊 Daily Loss Limit: ${CONFIG['daily_loss_limit']}")
        
    def get_price(self):
        try:
            ob = self.info.l2_snapshot(CONFIG["coin"])
            if ob and "levels" in ob:
                bids = ob["levels"][0]
                asks = ob["levels"][1]
                if bids and asks:
                    return (float(bids[0]["px"]) + float(asks[0]["px"])) / 2
        except Exception as e:
            self.log(f"⚠️ Price fetch error: {e}")
        return None
        
    def get_position(self):
        try:
            state = self.info.user_state(self.addr)
            for pos in state.get("assetPositions", []):
                p = pos.get("position", {})
                if p.get("coin") == CONFIG["coin"]:
                    size = float(p.get("szi", 0))
                    if size != 0:
                        return {
                            "size": size,
                            "entry": float(p.get("entryPx", 0)),
                            "unrealized_pnl": float(p.get("unrealizedPnl", 0))
                        }
        except Exception as e:
            self.log(f"⚠️ Position fetch error: {e}")
        return None
        
    def calculate_size(self, price):
        notional = CONFIG["margin_usd"] * CONFIG["leverage"]
        size = notional / price
        # Hyperliquid BTC minimum is 0.001 BTC, use 4 decimal precision
        size = max(0.001, round(size, 4))
        return size
        
    def open_long(self, price):
        size = self.calculate_size(price)
        self.log(f"📈 OPEN LONG: {size} BTC @ ${price:,.2f}")
        result = self.exchange.market_open(CONFIG["coin"], True, size)
        self.log(f"✅ Order: {result}")
        return result
        
    def open_short(self, price):
        size = self.calculate_size(price)
        self.log(f"📉 OPEN SHORT: {size} BTC @ ${price:,.2f}")
        result = self.exchange.market_open(CONFIG["coin"], False, size)
        self.log(f"✅ Order: {result}")
        return result
        
    def close_position(self, reason):
        self.log(f"🔴 CLOSE: {reason}")
        result = self.exchange.market_close(CONFIG["coin"])
        self.log(f"✅ Closed: {result}")
        self.position = None
        return result
        
    def check_exit(self, position, current_price):
        entry = position["entry"]
        size = position["size"]
        
        if size > 0:  # Long
            pnl_pct = (current_price - entry) / entry
            if pnl_pct <= -CONFIG["stop_loss_pct"]:
                return "STOP_LOSS", pnl_pct
            elif pnl_pct >= CONFIG["tp_pct"]:
                return "TP", pnl_pct
        else:  # Short
            pnl_pct = (entry - current_price) / entry
            if pnl_pct <= -CONFIG["stop_loss_pct"]:
                return "STOP_LOSS", pnl_pct
            elif pnl_pct >= CONFIG["tp_pct"]:
                return "TP", pnl_pct
                
        return None, pnl_pct
        
    def run(self):
        self.setup()
        self.log("🤖 Bot started - Trading BTC...")
        self.log("=" * 50)
        
        try:
            while True:
                # Get current state
                price = self.get_price()
                position = self.get_position()
                
                if not price:
                    self.log("⚠️ Cannot get price, waiting...")
                    time.sleep(10)
                    continue
                    
                # Store price history
                self.price_history.append(price)
                if len(self.price_history) > 10:
                    self.price_history.pop(0)
                    
                # Check if in position
                if position:
                    exit_reason, pnl_pct = self.check_exit(position, price)
                    self.log(f"📊 POS: {position['size']:.4f} @ ${position['entry']:,.2f} | "
                            f"PnL: {pnl_pct*100:+.2f}% | Price: ${price:,.2f}")
                    
                    if exit_reason:
                        self.close_position(f"{exit_reason} ({pnl_pct*100:+.2f}%)")
                else:
                    # Simple momentum strategy
                    if len(self.price_history) >= 3:
                        # Check price trend
                        if self.price_history[-1] > self.price_history[-2] > self.price_history[-3]:
                            # Uptrend - go long
                            self.open_long(price)
                        elif self.price_history[-1] < self.price_history[-2] < self.price_history[-3]:
                            # Downtrend - go short
                            self.open_short(price)
                        else:
                            self.log(f"👀 No signal | Price: ${price:,.2f}")
                    else:
                        self.log(f"👀 Building history | Price: ${price:,.2f}")
                
                time.sleep(CONFIG["check_interval"])
                
        except KeyboardInterrupt:
            self.log("🛑 Bot stopped by user")
        except Exception as e:
            self.log(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    bot = SimpleTradingBot()
    bot.run()
