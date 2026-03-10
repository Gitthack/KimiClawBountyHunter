# HEARTBEAT

## 目的

轻量巡检，检查系统运行状态和健康状况。

## 检查项

### 1. 配置文件
- [ ] configs/sources.json 存在且可读
- [ ] configs/telegram.json 存在且 bot_token 不是占位符
- [ ] configs/scanner.json 存在且路径有效

### 2. Telegram 连接
- [ ] bot_token 格式正确
- [ ] chat_id 已设置
- [ ] 可以发送测试消息（可选，避免频繁测试）

### 3. 目录结构
- [ ] data/incoming/ 存在
- [ ] data/repos/ 存在
- [ ] data/scans/ 存在
- [ ] data/triage/ 存在
- [ ] data/cases/ 存在

### 4. 运行状态
- [ ] 最近一次 triage 是否成功（检查日志）
- [ ] 是否有未处理的错误日志

### 5. 提醒健康度
- [ ] 过去 24h 提醒数量是否在合理范围（< 20条）
- [ ] 是否有重复提醒（同一项目多次发送）
- [ ] 是否有高频率发送异常（> 5条/小时）

### 6. Case 状态
- [ ] 未关闭 case 数量（正常应 < 10）
- [ ] 是否有长期未更新的 case（> 7天）

## 响应

**全部正常**: HEARTBEAT_OK

**有异常**: 列出具体问题项，建议修复动作

## 检查频率

- 启动时自动检查
- 每日定时检查（可选）
- 手动触发：`python3 scripts/health_check.py`

## 检查脚本

```bash
#!/bin/bash
# 快速健康检查
echo "Checking heartbeat..."

# 检查配置文件
for config in sources.json telegram.json scanner.json; do
    if [ ! -f "configs/$config" ]; then
        echo "❌ Missing: configs/$config"
    fi
done

# 检查数据目录
for dir in incoming repos scans triage cases; do
    if [ ! -d "data/$dir" ]; then
        echo "❌ Missing: data/$dir"
    fi
done

echo "✅ Check complete"
```
