# TASKS

## 任务板

### NOW（当前进行中）

- [ ] **配置 bounty 来源**
  - 编辑 configs/sources.json
  - 添加 Immunefi、Code4rena 等平台
  - 测试 fetch_targets.py 运行

- [ ] **配置 Telegram bot**
  - 创建 bot（@BotFather）
  - 编辑 configs/telegram.json
  - 测试 send_telegram.py --test

### NEXT（接下来）

- [ ] **接入本地扫描结果**
  - 确认 Slither/Mythril 输出格式
  - 测试 ingest_scan.py
  - 验证 finding 归一化逻辑

- [ ] **完成第一条 triage alert**
  - 运行完整流程：fetch → clone → ingest → triage → alert
  - 验证 Telegram 消息格式
  - 记录 case 状态

### LATER（后续优化）

- [ ] **建立 case 状态文件**
  - 设计 case 数据结构
  - 实现 case 创建/更新/关闭流程
  - 建立状态查询命令

- [ ] **优化提醒去重规则**
  - 实现 24h 内同一项目不重复提醒
  - 实现相似 finding 合并
  - 测试去重效果

- [ ] **积累噪音模式库**
  - 记录常见假阳性
  - 添加到过滤规则
  - 定期更新 MEMORY.md

### BLOCKED（阻塞中）

- [ ] **接入 Immunefi API** → 需要官方 API key
- [ ] **自动化 repo 更新检测** → 需要 webhook 或定期 poll 策略

## 任务状态标记

- `[ ]` 待开始
- `[-]` 进行中
- `[x]` 已完成
- `[!]` 阻塞/问题

## 备注

- 优先级：NOW > NEXT > LATER
- 阻塞任务需记录原因和解除条件
- 完成后更新 README.md 使用示例
