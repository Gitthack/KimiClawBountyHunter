#!/usr/bin/env python3
"""
ClawFi 仓位报告 - 每小时发送盈亏状态
独立系统
"""

import json
import re
from datetime import datetime
from pathlib import Path

def parse_position_from_log():
    """从 bot_output.log 解析当前仓位"""
    log_file = Path("/root/.openclaw/workspace/bot_output.log")
    
    if not log_file.exists():
        return None
    
    # 读取最后 50 行，找到最新的 POS 记录
    try:
        with open(log_file, 'r') as f:
            lines = f.readlines()
        
        # 从后往前找最新的仓位记录
        for line in reversed(lines[-50:]):
            # 匹配格式: [HH:MM:SS] 📊 POS: -0.0011 @ $70,615.00 | PnL: -0.48% | Price: $70,952.50
            match = re.search(r'POS:\s+([\-\d\.]+)\s+@\s+\$([\d\.]+).*?PnL:\s+([\-\d\.]+)%.*?Price:\s+\$([\d\.]+)', line)
            if match:
                return {
                    "size": float(match.group(1)),
                    "entry_price": float(match.group(2)),
                    "pnl_percent": float(match.group(3)),
                    "current_price": float(match.group(4)),
                    "timestamp": line.split(']')[0][1:] if '[' in line else "未知"
                }
    except Exception as e:
        print(f"解析错误: {e}")
    
    return None

def parse_last_trade():
    """获取最后一笔交易"""
    log_file = Path("/root/.openclaw/workspace/bot_output.log")
    
    if not log_file.exists():
        return None
    
    try:
        with open(log_file, 'r') as f:
            content = f.read()
        
        # 查找最近的开仓/平仓记录
        # 开仓: OPEN LONG/SHORT
        # 平仓: CLOSE: STOP_LOSS / TAKE_PROFIT
        
        trades = []
        lines = content.split('\n')
        
        for line in lines:
            if 'OPEN LONG' in line or 'OPEN SHORT' in line:
                trades.append(("开仓", line))
            elif 'CLOSE:' in line:
                trades.append(("平仓", line))
        
        if trades:
            return trades[-1]
    except Exception as e:
        print(f"解析错误: {e}")
    
    return None

def calculate_balance(pnl_percent):
    """估算当前余额"""
    initial_balance = 100.0  # $100 USDT
    
    # 从日志中获取初始余额
    log_file = Path("/root/.openclaw/workspace/bot_output.log")
    try:
        with open(log_file, 'r') as f:
            content = f.read()
            match = re.search(r'Initial Balance:\s+\$([\d\.]+)', content)
            if match:
                initial_balance = float(match.group(1))
    except:
        pass
    
    # 计算当前余额
    current_balance = initial_balance * (1 + pnl_percent / 100)
    return initial_balance, current_balance

def generate_report():
    """生成仓位报告"""
    now = datetime.now()
    
    position = parse_position_from_log()
    last_trade = parse_last_trade()
    
    lines = []
    lines.append("📊 ClawFi 仓位报告")
    lines.append(f"🕐 {now.strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    lines.append("═" * 40)
    lines.append("")
    
    if position:
        size = position['size']
        entry = position['entry_price']
        pnl = position['pnl_percent']
        price = position['current_price']
        
        # 方向
        direction = "🟢 做多" if size > 0 else "🔴 做空"
        
        # 盈亏表情
        if pnl > 0:
            emoji = "🟢"
            status = "盈利"
        elif pnl < -1:
            emoji = "🔴"
            status = "亏损"
        else:
            emoji = "🟡"
            status = "持平"
        
        lines.append(f"📈 当前仓位: {direction}")
        lines.append(f"📦 数量: {abs(size):.4f} BTC")
        lines.append(f"💰 入场价: ${entry:,.2f}")
        lines.append(f"📊 当前价: ${price:,.2f}")
        lines.append("")
        lines.append(f"{emoji} 盈亏: {pnl:+.2f}% ({status})")
        
        # 计算盈亏金额
        initial, current = calculate_balance(pnl)
        pnl_usd = current - initial
        lines.append(f"💵 盈亏金额: ${pnl_usd:+.2f}")
        lines.append(f"💼 当前余额: ${current:.2f} / ${initial:.2f}")
        
    else:
        lines.append("⏳ 当前状态: 空仓")
        lines.append("📝 等待交易信号...")
    
    lines.append("")
    lines.append("═" * 40)
    
    # 最后一笔交易
    if last_trade:
        action, detail = last_trade
        lines.append("")
        lines.append(f"📝 最近{action}:")
        # 简化显示
        if len(detail) > 60:
            detail = detail[:57] + "..."
        lines.append(f"   {detail.split(']')[1].strip() if ']' in detail else detail}")
    
    lines.append("")
    lines.append("🤖 每小时自动更新")
    
    return "\n".join(lines)

def save_report(report):
    """保存报告"""
    now = datetime.now()
    log_dir = Path("/root/.openclaw/workspace/gh-trends/logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    filepath = log_dir / f"clawfi_report_{now.strftime('%Y%m%d_%H')}.txt"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(report)
    
    return filepath

def main():
    print("📊 生成 ClawFi 仓位报告...")
    report = generate_report()
    
    save_report(report)
    
    print("\n" + "="*40)
    print(report)
    print("="*40)
    
    return report

if __name__ == "__main__":
    main()
