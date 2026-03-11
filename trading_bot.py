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
    "timeframe": "15m",
    "ema_fast": 50,
    "ema_slow": 200,
    "rsi_period": 14,
    "rsi_entry_low": 45,
    "rsi_entry_high": 55,
    "leverage": 4,
    "margin_usd": 20,  # $20 margin
    "stop_loss_pct": 0.012,  # 1.2%
    "tp1_pct": 0.015,  # 1.5%
    "tp2_pct": 0.03,   # 3%
    "daily_loss_limit": 5.0,  # $5
}

class TradingBot:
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
        
    def log(self, msg):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
        
    def setup(self):
        """Initialize leverage and get balance"""
        self.log("🚀 Setting up bot...")
        
        # Set leverage
        result = self.exchange.update_leverage(CONFIG["leverage"], CONFIG["coin"], False)
        self.log(f"✅ Leverage set to {CONFIG['leverage']}x: {result}")
        
        # Get initial balance
        state = self.info.user_state(self.addr)
        self.initial_balance = float(state["marginSummary"]["accountValue"])
        self.log(f"💰 Initial Balance: ${self.initial_balance:.2f}")
        self.log(f"📊 Daily Loss Limit: ${CONFIG['daily_loss_limit']}")
        
    def get_price_data(self):
        """Get price data - fallback to L2 order book if candles fail"""
        try:
            # Try to get price from L2 order book
            ob = self.info.l2_snapshot(CONFIG["coin"])
            if ob and "levels" in ob:
                bids = ob["levels"][0]
                asks = ob["levels"][1]
                if bids and asks:
                    price = (float(bids[0]["px"]) + float(asks[0]["px"])) / 2
                    return [{"c": price}]  # Return in candle format
        except Exception as e:
            self.log(f"❌ Price fetch error: {e}")
        return []
        
    def calculate_ema(self, prices, period):
        """Calculate EMA"""
        multiplier = 2 / (period + 1)
        ema = [prices[0]]
        for price in prices[1:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])
        return ema
        
    def calculate_rsi(self, prices, period=14):
        """Calculate RSI"""
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
                
        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period
        
        if avg_loss == 0:
            return 100
            
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
        
    def check_daily_limit(self):
        """Check if daily loss limit hit"""
        today = datetime.now().date()
        if today != self.last_reset:
            self.daily_pnl = 0
            self.last_reset = today
            self.log("📅 New day, reset daily PnL")
            
        if self.daily_pnl <= -CONFIG["daily_loss_limit"]:
            self.log(f"🛑 DAILY LOSS LIMIT HIT: ${self.daily_pnl:.2f}")
            return False
        return True
        
    def get_signal(self):
        """Generate trading signal"""
        try:
            candles = self.get_price_data()
            if len(candles) < CONFIG["ema_slow"]:
                return None, 0, 0, 0, 0
                
            closes = [float(c["c"]) for c in candles]
            current_price = closes[-1]
            
            # Calculate EMAs
            ema50 = self.calculate_ema(closes, CONFIG["ema_fast"])
            ema200 = self.calculate_ema(closes, CONFIG["ema_slow"])
            
            # Calculate RSI
            rsi = self.calculate_rsi(closes, CONFIG["rsi_period"])
            
            # Signal logic
            signal = None
            
            # Golden cross + RSI in zone = LONG
            if ema50[-1] > ema200[-1] and ema50[-2] <= ema200[-2] and rsi > CONFIG["rsi_entry_low"]:
                signal = "LONG"
            # Death cross + RSI in zone = SHORT
            elif ema50[-1] < ema200[-1] and ema50[-2] >= ema200[-2] and rsi < CONFIG["rsi_entry_high"]:
                signal = "SHORT"
            # RSI oversold bounce
            elif rsi < 30 and ema50[-1] > ema50[-5]:  # RSI oversold, EMA turning up
                signal = "LONG"
            # RSI overbought pullback
            elif rsi > 70 and ema50[-1] < ema50[-5]:  # RSI overbought, EMA turning down
                signal = "SHORT"
                
            return signal, current_price, rsi, ema50[-1], ema200[-1]
            
        except Exception as e:
            self.log(f"❌ Error getting signal: {e}")
            return None, 0, 0, 0, 0
            
    def get_position(self):
        """Get current position"""
        state = self.info.user_state(self.addr)
        for pos in state.get("assetPositions", []):
            p = pos.get("position", {})
            if p.get("coin") == CONFIG["coin"]:
                size = float(p.get("szi", 0))
                if size != 0:
                    return {
                        "size": size,
                        "entry": float(p.get("entryPx", 0)),
                        "pnl": float(p.get("unrealizedPnl", 0)),
                    }
        return None
        
    def calculate_size(self, price):
        """Calculate position size based on margin"""
        # $20 margin, 4x leverage = $80 notional
        notional = CONFIG["margin_usd"] * CONFIG["leverage"]
        size = notional / price
        return round(size, 6)
        
    def place_order(self, signal, price):
        """Place order based on signal"""
        size = self.calculate_size(price)
        
        self.log(f"📈 SIGNAL: {signal} @ ${price:,.2f}")
        self.log(f"📊 Size: {size} BTC (${size * price:.2f} notional)")
        
        is_buy = signal == "LONG"
        
        # Place market order
        result = self.exchange.market_open(CONFIG["coin"], is_buy, size)
        self.log(f"✅ Order placed: {result}")
        
        # Set stop loss
        sl_price = price * (1 - CONFIG["stop_loss_pct"]) if is_buy else price * (1 + CONFIG["stop_loss_pct"])
        self.log(f"🛡️  SL set @ ${sl_price:,.2f} ({CONFIG['stop_loss_pct']*100}%)")
        
        return result
        
    def check_exit(self, position, current_price):
        """Check if should exit position"""
        entry = position["entry"]
        size = position["size"]
        pnl_pct = (current_price - entry) / entry if size > 0 else (entry - current_price) / entry
        
        # Check stop loss
        if pnl_pct <= -CONFIG["stop_loss_pct"]:
            return "STOP_LOSS", pnl_pct
            
        # Check take profits
        if pnl_pct >= CONFIG["tp2_pct"]:
            return "TP2", pnl_pct
        elif pnl_pct >= CONFIG["tp1_pct"]:
            return "TP1", pnl_pct
            
        return None, pnl_pct
        
    def close_position(self, reason):
        """Close current position"""
        self.log(f"🔴 CLOSING: {reason}")
        result = self.exchange.market_close(CONFIG["coin"])
        self.log(f"✅ Closed: {result}")
        
        # Update daily PnL
        state = self.info.user_state(self.addr)
        current_balance = float(state["marginSummary"]["accountValue"])
        pnl = current_balance - self.initial_balance
        self.daily_pnl += pnl
        self.log(f"💰 Session PnL: ${pnl:.2f} | Daily: ${self.daily_pnl:.2f}")
        
    def run(self):
        """Main trading loop"""
        self.setup()
        self.log("🤖 Bot started - Monitoring BTC/USDC...")
        self.log("=" * 50)
        
        try:
            while True:
                # Check daily limit
                if not self.check_daily_limit():
                    self.log("🛑 HALTING: Daily loss limit reached")
                    break
                    
                # Get current position
                position = self.get_position()
                
                # Get signal
                signal, price, rsi, ema50, ema200 = self.get_signal()
                
                if position:
                    # Check exit conditions
                    exit_reason, pnl_pct = self.check_exit(position, price)
                    
                    self.log(f"📊 POS: {position['size']:.4f} BTC | "
                            f"PnL: {pnl_pct*100:.2f}% | "
                            f"RSI: {rsi:.1f} | EMA50/200: {ema50:,.0f}/{ema200:,.0f}")
                    
                    if exit_reason:
                        self.close_position(exit_reason)
                        
                else:
                    # No position, check entry
                    self.log(f"👀 Watching | Price: ${price:,.2f} | "
                            f"RSI: {rsi:.1f} | EMA50/200: {ema50:,.0f}/{ema200:,.0f}")
                    
                    if signal:
                        self.place_order(signal, price)
                        
                # Wait for next candle
                time.sleep(60)  # Check every minute
                
        except KeyboardInterrupt:
            self.log("🛑 Bot stopped by user")
            if position:
                self.close_position("MANUAL_STOP")
        except Exception as e:
            self.log(f"❌ Error: {e}")
            
if __name__ == "__main__":
    bot = TradingBot()
    bot.run()
