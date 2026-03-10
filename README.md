# Kimi Claw Bounty Hunter

一个用于授权范围内 bug bounty / audit contest 初筛的工作台骨架。

## 这个系统做什么

- 记录 bounty 目标（平台、项目、contest）
- 拉取公开源码并整理结构
- 保存静态分析结果（Slither、Mythril 等工具输出）
- 用 AI 做初步筛选和摘要，标记值得人工复查的线索
- 通过 Telegram 发送低噪音提醒
- 追踪 case 状态，方便人工复查和归档

## 这个系统不做什么

- ❌ 不是自动攻击器
- ❌ 不生成 exploit
- ❌ 不做未授权扫描
- ❌ 不做批量攻击性测试
- ❌ 不把工具结果当最终真相
- ❌ 不做最终审计判断

## 使用前提

**仅限授权范围内使用**：
- 公开 bounty 平台（Immunefi、Code4rena、Sherlock 等）
- 已报名参与的 audit contest
- 公开可访问的 GitHub 仓库
- 已获得明确授权的私有项目

## 目录说明

```
workspace/
├── configs/          # 配置文件（目标源、扫描器、Telegram）
├── prompts/          # AI 提示词模板
├── scripts/          # 自动化脚本
├── data/             # 数据存储
│   ├── incoming/     # 新目标
│   ├── repos/        # 克隆的仓库
│   ├── scans/        # 扫描结果
│   ├── triage/       # triage 摘要
│   └── cases/        # case 跟踪
└── memory/           # 每日日志和长期记忆
```

## 使用流程

1. **配置**
   ```bash
   # 复制示例配置并编辑
   cp configs/sources.example.json configs/sources.json
   cp configs/telegram.example.json configs/telegram.json
   # 编辑配置文件，填入真实值
   ```

2. **收集目标**
   ```bash
   python3 scripts/fetch_targets.py
   ```

3. **拉取仓库**
   ```bash
   python3 scripts/clone_repo.py --url <repo_url> --dir data/repos/<project_name>
   ```

4. **摄入扫描结果**
   ```bash
   python3 scripts/ingest_scan.py --input <scanner_output.json>
   ```

5. **Triage**
   ```bash
   python3 scripts/triage_findings.py --project <project_name>
   ```

6. **发送提醒**
   ```bash
   python3 scripts/format_alert.py && python3 scripts/send_telegram.py
   ```

## 安全边界

### Finding 等级定义

| 等级 | 含义 | 后续动作 |
|------|------|----------|
| **observation** | 观察到某种模式，但不确定是否有问题 | 记录，低优先级观察 |
| **candidate finding** | 可能是问题，需要人工复查 | 生成 case，进入复查队列 |
| **needs review** | 明显可疑，建议优先复查 | 生成 case，高优先级提醒 |

### 禁止事项

- 禁止将 observation 描述为"漏洞"
- 禁止将 candidate finding 描述为"已确认"
- 禁止在未授权情况下扫描私有目标
- 禁止自动化 exploit 生成或验证

## 第一轮测试（本地闭环）

无需真实配置，使用内置测试数据跑通整个流程。

### Step 1: 创建测试配置

```bash
# 进入工作目录
cd workspace/

# 复制配置（无需编辑，使用示例值即可）
cp configs/sources.example.json configs/sources.json
cp configs/telegram.example.json configs/telegram.json
```

### Step 2: 生成测试目标

```bash
# 从示例配置生成目标列表（无需真实 API）
python3 scripts/fetch_targets.py

# 输出：data/incoming/targets_YYYY-MM-DD.json
```

### Step 3: 模拟克隆仓库

```bash
# 模拟克隆（不下载真实代码，仅创建目录结构）
python3 scripts/clone_repo.py \
  --url https://github.com/example/test-protocol \
  --dir data/repos/test-protocol

# 输出：data/repos/test-protocol/ + .repo_meta.json
```

### Step 4: 摄入扫描结果（使用内置测试数据）

```bash
# 使用 --test 模式，内置 6 条模拟 finding
python3 scripts/ingest_scan.py \
  --project test-protocol \
  --scanner slither \
  --test

# 输出：data/scans/test-protocol_scan_YYYYMMDD.json
# 包含：reentrancy, access-control, unchecked-transfer 等测试数据
```

### Step 5: Triage（去重 + 优先级排序）

```bash
# 自动过滤噪音、去重、按优先级排序，输出前 3 条
python3 scripts/triage_findings.py --project test-protocol

# 输出：
# - 过滤掉 2 条低价值 finding
# - 去重 0 条
# - 🔴 needs_review: X 条
# - 🟡 candidate: X 条
# 保存到：data/triage/test-protocol_triage_YYYYMMDD.json
```

### Step 6: 格式化 Alert

```bash
# 生成 Telegram 格式的消息文件
python3 scripts/format_alert.py --project test-protocol --test

# 输出：
# - data/triage/telegram_ready_needs_review_1.txt
# - data/triage/telegram_ready_batch.txt
# --test 模式会打印预览
```

### Step 7: 预览 Telegram 消息（无需真实 Token）

```bash
# 使用 --test 模式，无需配置真实 bot token
python3 scripts/send_telegram.py --test

# 输出：
# - 显示消息预览
# - 保存到 data/triage/telegram_preview.txt
# - 提示如何切换到真实发送模式
```

### 完整命令链

一键跑通测试流程：

```bash
cd workspace/

# 准备
mkdir -p data/{incoming,repos,scans,triage}
cp configs/*.example.json configs/

# 执行完整流程
python3 scripts/fetch_targets.py && \
python3 scripts/clone_repo.py --url https://github.com/test/protocol --dir data/repos/test-protocol && \
python3 scripts/ingest_scan.py --project test-protocol --test && \
python3 scripts/triage_findings.py --project test-protocol && \
python3 scripts/format_alert.py --project test-protocol --test && \
python3 scripts/send_telegram.py --test

echo "✅ 第一轮测试完成！"
```

### 预期输出

成功运行后，你应该看到：

```
📊 Total findings: 6
🧹 Filtering noise... After noise filter: 4
🔍 Deduplicating... After dedup: 4
📊 Scoring and ranking...
🎯 TOP 3 FINDINGS
   1. 🔴 [NEEDS_REVIEW] Score: 1080
   2. 🔴 [NEEDS_REVIEW] Score: 1070
   3. 🟡 [CANDIDATE] Score: 170
💾 Saved to: data/triage/test-protocol_triage_...
```

### 测试验证清单

- [ ] `data/incoming/` 生成了 targets json
- [ ] `data/repos/` 创建了目录和 meta 文件
- [ ] `data/scans/` 生成了标准化 finding
- [ ] `data/triage/` 生成了前 3 条结果
- [ ] `data/triage/` 生成了 telegram_ready txt 文件
- [ ] 终端显示了消息预览
- [ ] 没有看到错误堆栈

### 清理测试数据

```bash
rm -rf data/incoming/* data/repos/* data/scans/* data/triage/*
```

## 第二阶段真实测试

使用真实配置，发送真实 Telegram 消息，克隆真实仓库。

### 准备工作

```bash
# 确保已安装依赖
pip3 install python-telegram-bot

# 创建必要目录
mkdir -p data/{incoming,repos,scans,triage,cases}
```

### Step 1: 配置真实 Telegram Bot

1. **从 @BotFather 获取 Bot Token**
   - 打开 Telegram，搜索 @BotFather
   - 发送 `/newbot`，按提示创建
   - 保存 Token（格式：`123456789:ABCdefGHIjklMNOpqrsTUVwxyz`）

2. **从 @userinfobot 获取 Chat ID**
   - 打开 Telegram，搜索 @userinfobot
   - 发送 `/start`
   - 保存显示的 ID（格式：`123456789`）

3. **编辑配置文件**
   ```bash
   nano configs/telegram.json
   ```
   
   修改为：
   ```json
   {
     "telegram": {
       "bot_token": "123456789:YOUR_REAL_TOKEN_HERE",
       "chat_id": "123456789",
       "enabled": true,
       "send_mode": "batch",
       "quiet_hours": {
         "start": "23:00",
         "end": "09:00",
         "timezone": "Asia/Shanghai"
       }
     }
   }
   ```

### Step 2: 测试 Telegram 发送（真实）

```bash
# 先用 --test 模式验证配置
python3 scripts/send_telegram.py --test

# 如果显示 "✅ Config looks valid"，则继续真实发送
python3 scripts/send_telegram.py

# 会显示：
# - 配置校验结果
# - 消息预览
# - 安全确认提示
# 输入 "yes" 后真实发送
```

**预期结果**：手机上收到 Telegram 消息。

### Step 3: 真实 Clone 一个公开 Repo

```bash
# 选择一个真实的公开 repo（示例使用 OpenZeppelin Contracts）
REPO_URL="https://github.com/OpenZeppelin/openzeppelin-contracts"
REPO_DIR="data/repos/openzeppelin-contracts"

# Dry-run 先验证
python3 scripts/clone_repo.py \
  --url $REPO_URL \
  --dir $REPO_DIR

# 确认无误后，执行真实 clone（加 --execute）
python3 scripts/clone_repo.py \
  --url $REPO_URL \
  --dir $REPO_DIR \
  --execute

# 输出：
# - 真实 git clone 进度
# - repo 元数据（branch、top-level dirs、file count）
# - 保存到 .repo_meta.json
```

### Step 4: 导入本地 Scan JSON

手动创建或使用工具生成 scan 结果，放入 `data/incoming/`。

**示例：创建手动 scan JSON**

```bash
cat > data/incoming/my_manual_scan.json << 'EOF'
[
  {
    "check": "reentrancy-eth",
    "title": "Reentrancy in Vault.withdraw",
    "description": "External call before state update",
    "file": "contracts/Vault.sol",
    "line": 45,
    "severity": "High"
  },
  {
    "check": "access-control",
    "title": "Missing onlyOwner on mint",
    "description": "Function lacks access control",
    "file": "contracts/Token.sol",
    "line": 128,
    "severity": "High"
  }
]
EOF
```

**导入 scan 结果**

```bash
python3 scripts/ingest_scan.py \
  --input data/incoming/my_manual_scan.json \
  --project my-project \
  --scanner custom

# 如果格式错误，会显示清晰的错误信息：
# - JSON 解析错误位置
# - 格式帮助说明
```

### Step 5: 完整流程跑通

```bash
# 使用真实项目名
PROJECT="my-project"

# 1. Triage
python3 scripts/triage_findings.py --project $PROJECT

# 2. 格式化 Alert
python3 scripts/format_alert.py --project $PROJECT

# 3. 真实发送 Telegram
python3 scripts/send_telegram.py
# 按提示输入 "yes" 确认发送
```

**预期结果**：手机上收到格式化的 Telegram 提醒，包含：
- 🔴 needs_review 级别 finding
- 文件位置和行号
- 快速判断建议

### 完整命令链（真实模式）

```bash
# 配置
PROJECT="my-audit-target"
REPO_URL="https://github.com/example/protocol"

# 执行
python3 scripts/clone_repo.py --url $REPO_URL --dir data/repos/$PROJECT --execute && \
python3 scripts/ingest_scan.py --input data/incoming/my_scan.json --project $PROJECT && \
python3 scripts/triage_findings.py --project $PROJECT && \
python3 scripts/format_alert.py --project $PROJECT && \
python3 scripts/send_telegram.py

echo "✅ 第二阶段真实测试完成！"
```

### 故障排查

**Telegram 发送失败**
- 检查 token 格式（包含冒号）
- 检查 chat_id 是数字（可为负数，如群组）
- 检查 enabled 设为 true
- 检查 bot 是否已启动（向 bot 发送 /start）

**Git clone 失败**
- 检查 git 已安装：`git --version`
- 检查 URL 可访问：`curl -I $REPO_URL`
- 检查目录权限：`ls -la data/repos/`

**JSON 格式错误**
- 使用 `python3 -m json.tool < file.json` 验证
- 检查逗号、引号、括号匹配
- 查看 ingest_scan.py 给出的行号提示

## 快速开始

```bash
# 1. 检查系统状态
openclaw read HEARTBEAT.md

# 2. 查看当前任务
openclaw read TASKS.md

# 3. 配置目标源
# 编辑 configs/sources.json

# 4. 运行完整流程
python3 scripts/fetch_targets.py
python3 scripts/clone_repo.py
python3 scripts/ingest_scan.py
python3 scripts/triage_findings.py
python3 scripts/format_alert.py
python3 scripts/send_telegram.py
```

## 注意事项

- 所有结果都必须经过人工复查才能提交给 bounty 平台
- 工具输出可能有误报，不要盲目相信
- 尊重项目方的披露政策和时间窗口
- 遵守各 bounty 平台的规则
