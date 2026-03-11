#!/bin/bash
# start_bot.sh - 启动交易机器人

cd /root/.openclaw/workspace

# 加载环境变量
export $(cat /root/.openclaw/workspace/.env.clawfi | grep -v '^#' | xargs)

# 验证
if [ -z "$CLAWFI_PRIVATE_KEY" ]; then
    echo "❌ CLAWFI_PRIVATE_KEY not set"
    exit 1
fi

echo "✅ Environment loaded"
echo "Wallet: ${CLAWFI_WALLET_ADDRESS:0:10}...${CLAWFI_WALLET_ADDRESS: -6}"

# 启动机器人
nohup python3 -u /root/.openclaw/workspace/trading_bot_simple.py > /root/.openclaw/workspace/bot_output.log 2>&1 &
echo $! > /root/.openclaw/workspace/bot.pid

echo "✅ Bot started, PID: $!"
sleep 3
tail -5 /root/.openclaw/workspace/bot_output.log
