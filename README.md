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
├── configs/          # 配置文件
│   ├── sources.json          # 目标源配置
│   ├── telegram.json         # Telegram Bot 配置
│   ├── scanner.json          # 扫描器配置
│   ├── watchlist.json        # 目标队列
│   └── scoring_rules.json    # Protocol-Aware 评分规则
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

---

## 🚀 三命令运行模式（推荐）

为了简化日常操作，系统提供三个统一命令入口：

### 命令速查

| 命令 | 作用 | 使用场景 |
|------|------|----------|
| `make start` | 一键启动今日完整流程 | 每天早上启动 bounty radar |
| `make status` | 一键查看今日系统状态 | 随时检查运行进度 |
| `make restart` | 今天流程失败后一键重启 | 失败恢复，从断点继续 |

### 每日推荐操作顺序

```bash
# 1. 早上启动今日流程
make start

# 2. 随时检查状态（可选）
make status

# 3. 如果失败，一键恢复
make restart
```

### 详细说明

#### `make start` - 启动完整流程

执行顺序：
1. 发现新赏金项目 (`discover_bounties.py`)
2. 验证赏金范围 (`verify_bounty_scope.py`)
3. 选择今日目标 (`select_daily_targets.py`)
4. 审批目标 (`approve_daily_targets.py`)
5. 执行扫描流水线 (`run_daily_pipeline.py`)
6. 生成每日报告 (`generate_daily_summary.py`)
7. 发送 Telegram 通知 (`send_telegram.py`)

**日志路径:** `logs/start_daily_YYYYMMDD.log`

#### `make status` - 查看系统状态

检查内容：
- 今日是否生成 bounty discovery 文件
- 今日是否生成 daily targets
- 今日是否生成 triage / cases
- 今日是否发送 Telegram
- 最新日志文件路径
- 最新 triage 文件路径

**输出示例:**
```
🟢 FULLY RUNNING - 所有检查通过
📁 今日日志: logs/start_daily_2026-03-12.log
📁 Triage 文件: data/triage/synthetix_triage_20260312.json
```

#### `make restart` - 失败恢复

智能检测失败点，从断点重新开始：
- 如果 discovery 失败 → 从头开始
- 如果 targets 未生成 → 从 select 开始
- 如果 pipeline 失败 → 从 pipeline 开始
- 保留已有有效输出，只清理损坏文件

**日志路径:** `logs/restart_daily_YYYYMMDD.log`

### 常见失败恢复指南

| 问题 | 先跑哪个命令 | 说明 |
|------|--------------|------|
| Telegram 没发出去 | `make restart` | 自动检测，从 pipeline 恢复 |
| Discovery 没跑 | `make start` | 完整流程尚未开始 |
| 扫描卡住了 | `make restart` | 从 pipeline 步骤继续 |
| 不确定状态 | `make status` | 先检查，再决定 |

### 文件路径参考

| 类型 | 路径 |
|------|------|
| 每日日志 | `logs/start_daily_YYYYMMDD.log` |
| 健康状态 | `data/health/last_success.json` |
| 今日数据 | `data/incoming/` |
| Triage 结果 | `data/triage/*_triage_*.json` |
| Cases | `data/cases/*_cases_*.json` |

---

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

## 第三阶段：真实扫描（Slither）

自动运行 Slither 扫描器，将真实扫描结果接入现有 triage 流程。

### 准备工作

```bash
# 确保目录存在
mkdir -p data/{incoming,repos,scans,triage}

# 安装 Slither（若未安装）
pip3 install slither-analyzer

# 验证安装
slither --version
```

**Slither 安装问题排查**：

```bash
# 如果 pip 安装失败，尝试 pipx（隔离环境）
pip3 install pipx
pipx install slither-analyzer

# 如需 Solidity 编译器支持
pip3 install solc-select
solc-select install 0.8.19
solc-select use 0.8.19
```

### Step 1: Clone 真实 Repo

```bash
# 选择目标（示例：一个真实的 DeFi 协议）
PROJECT="example-protocol"
REPO_URL="https://github.com/example/protocol"
REPO_DIR="data/repos/$PROJECT"

# 真实 clone
python3 scripts/clone_repo.py \
  --url $REPO_URL \
  --dir $REPO_DIR \
  --execute

# 确认 clone 成功
ls $REPO_DIR/contracts/
```

### Step 2: 运行 Slither 扫描

```bash
# 运行扫描（自动检查 Slither 是否安装）
python3 scripts/run_scan.py \
  --project $PROJECT \
  --repo-dir $REPO_DIR

# 若未安装 Slither，会显示详细安装指南

# 扫描完成后，输出保存在：
# data/incoming/{PROJECT}_slither.json
```

**扫描参数**：

```bash
# 自定义超时（默认 300 秒）
python3 scripts/run_scan.py -p $PROJECT -r $REPO_DIR --timeout 600

# 自定义输出路径
python3 scripts/run_scan.py -p $PROJECT -r $REPO_DIR -o data/incoming/custom.json
```

### Step 3: 摄入扫描结果

```bash
# 自动检测 Slither 格式并标准化
python3 scripts/ingest_scan.py \
  --input data/incoming/${PROJECT}_slither.json \
  --project $PROJECT \
  --scanner slither

# 输出：
# - 解析的 finding 数量
# - 按 check 分类统计
# - 按 severity 分类统计
# - 保存到：data/scans/{PROJECT}_scan_YYYYMMDD.json
```

**支持的 Slither 字段**：
- `check`: 检测器名称（如 reentrancy-eth）
- `description`: 详细描述
- `filename`/`file`: 文件路径
- `lines`/`line`: 行号
- `impact`: 严重性（High/Medium/Low/Informational）
- `confidence`: Slither 置信度
- `elements`: 额外上下文（如 function name）

### Step 4: Triage + Alert + Telegram

```bash
# 一键跑通后续流程
python3 scripts/triage_findings.py --project $PROJECT && \
python3 scripts/format_alert.py --project $PROJECT && \
python3 scripts/send_telegram.py

# 按提示输入 "yes" 确认发送
```

### 完整命令链（第三阶段）

```bash
# 配置
PROJECT="my-target"
REPO_URL="https://github.com/example/protocol"

# 执行完整流程
python3 scripts/clone_repo.py --url $REPO_URL --dir data/repos/$PROJECT --execute && \
python3 scripts/run_scan.py --project $PROJECT --repo-dir data/repos/$PROJECT && \
python3 scripts/ingest_scan.py --input data/incoming/${PROJECT}_slither.json --project $PROJECT && \
python3 scripts/triage_findings.py --project $PROJECT && \
python3 scripts/format_alert.py --project $PROJECT && \
python3 scripts/send_telegram.py

echo "✅ 第三阶段真实扫描完成！"
```

### 未安装 Slither 时的降级方案

如果无法安装 Slither，使用手动导入：

```bash
# 1. 在外部运行扫描（如有其他机器支持 Slither）
# slither . --json output.json

# 2. 复制结果到 data/incoming/
cp /path/to/external/scan.json data/incoming/my_scan.json

# 3. 继续正常流程
python3 scripts/ingest_scan.py --input data/incoming/my_scan.json --project my-project
python3 scripts/triage_findings.py --project my-project
# ... 后续步骤
```

### 常见报错说明

**"Slither not found"**
- 未安装 Slither
- 解决方法：`pip3 install slither-analyzer`

**"No contract found"**
- Repo 中没有 Solidity 文件
- 或文件不在 `contracts/` 目录
- 解决方法：检查 repo 结构，确认是 Solidity 项目

**"Compilation failed"**
- Solidity 版本不匹配
- 解决方法：安装 solc-select 并设置正确版本

**"Timeout after 300 seconds"**
- 项目太大或太复杂
- 解决方法：增加 `--timeout 600` 参数

**"Invalid JSON at line X"**
- Slither 输出可能损坏
- 解决方法：重新运行扫描，检查磁盘空间

## 第四阶段：Case 管理与误报反馈回路

建立 Case 追踪和噪音沉淀机制，逐步减少重复误报。

### Case 生命周期

```
[triage] → [open] → [false_positive/monitoring/needs_review] → [closed]
                ↓
          [noise registry]
                ↓
        [deprioritize in future triage]
```

### Step 1: 查看生成的 Cases

运行 triage 后，会自动生成 case 文件：

```bash
# Triage（自动生成 cases）
python3 scripts/triage_findings.py --project my-project

# 查看生成的 cases
cat data/cases/my-project_cases_YYYYMMDD.json
```

**Case 文件结构**：

```json
{
  "project": "my-project",
  "generated_at": "2026-03-10T10:00:00Z",
  "stats": {
    "total_cases": 5,
    "deprioritized": 1,
    "open": 5,
    "false_positive": 0
  },
  "cases": [
    {
      "case_id": "CASE-MY-PROJECT-20260310-001-a3f2",
      "project": "my-project",
      "rank": 1,
      "title": "Reentrancy in Vault.withdraw()",
      "location": "contracts/Vault.sol:45",
      "file": "contracts/Vault.sol",
      "line": 45,
      "check": "reentrancy-eth",
      "confidence": "needs_review",
      "severity": "high",
      "status": "open",
      "score": 1080,
      "created_at": "2026-03-10T10:00:00Z",
      "updated_at": "2026-03-10T10:00:00Z",
      "notes": ""
    }
  ]
}
```

### Step 2: 更新 Case 状态

人工复查后，更新 case 状态：

```bash
# 标记为 false positive（进入噪音登记簿）
python3 scripts/update_case.py \
  --project my-project \
  --case-id CASE-MY-PROJECT-20260310-001-a3f2 \
  --status false_positive \
  --notes "This is a known pattern, OZ handles it internally"

# 标记为需要复查
python3 scripts/update_case.py \
  --project my-project \
  --case-id CASE-MY-PROJECT-20260310-002-b4e1 \
  --status needs_review \
  --notes "Confirmed suspicious, need PoC"

# 标记为监控中
python3 scripts/update_case.py \
  --project my-project \
  --case-id CASE-MY-PROJECT-20260310-003-c5d0 \
  --status monitoring \
  --notes "Waiting for project response"

# 标记为已关闭
python3 scripts/update_case.py \
  --project my-project \
  --case-id CASE-MY-PROJECT-20260310-004-d6a9 \
  --status closed \
  --notes "Report submitted, bounty received"
```

**支持的状态**：
- `open`: 初始状态
- `false_positive`: 误报，进入噪音登记簿
- `needs_review`: 确认需要深入复查
- `monitoring`: 暂时无法确认，持续监控
- `closed`: 已处理完毕

### Step 3: False Positive 进入噪音登记簿

当 case 被标记为 `false_positive` 时，会自动更新 `data/cases/noise_registry.json`：

```json
{
  "entries": [
    {
      "project": "my-project",
      "title": "Reentrancy in Vault.withdraw()",
      "file": "contracts/Vault.sol",
      "check": "reentrancy-eth",
      "location": "contracts/Vault.sol:45",
      "notes": "OZ handles this internally",
      "first_marked_at": "2026-03-10T10:00:00Z",
      "updated_at": "2026-03-10T10:00:00Z",
      "count": 1
    }
  ],
  "updated_at": "2026-03-10T10:00:00Z"
}
```

### Step 4: 后续 Triage 自动降权

下次运行 triage 时，系统会自动：

1. **加载噪音登记簿**
2. **匹配已知噪音**：项目 + 文件 + 标题 或 项目 + 文件 + check
3. **降权处理**：分数减去 500（但不删除）
4. **标记说明**：在输出中显示 `DEPRIORITIZED`

```bash
python3 scripts/triage_findings.py --project my-project

# 输出示例：
# 📚 Loading noise registry...
#    Loaded 3 known noise patterns
#
# 🧹 Filtering noise...
#    After noise filter: 10
#
# 📊 Scoring and ranking...
#    (Known false positives will be deprioritized)
#
# 1. 🔴 [NEEDS_REVIEW] Score: 1080
#    🆔 Case ID: CASE-MY-PROJECT-20260310-001-a3f2
#
# 4. 🟡 [CANDIDATE] Score: 120
#    🆔 Case ID: CASE-MY-PROJECT-20260310-004-d6a9
#    ⚠️  DEPRIORITIZED: Known false positive from noise registry
```

### 降权 vs 硬过滤的区别

| 策略 | 行为 | 适用场景 |
|------|------|----------|
| **降权**（当前实现） | 分数 -500，排名降低，但仍可见 | 不确定的误报，保留观察 |
| **硬过滤** | 直接删除，不再出现 | 确认的噪音，永久排除 |

**为什么选择降权**：
- 防止误杀：如果登记有误，仍能看见
- 可追溯：保留完整记录，便于审计
- 可恢复：取消 false_positive 后自动恢复权重

### 禁用降权（如果需要）

```bash
# 使用 --no-deprioritize 禁用噪音降权
python3 scripts/triage_findings.py --project my-project --no-deprioritize
```

### Case ID 生成规则

```
CASE-{PROJECT_UPPER}-{DATE}-{INDEX}-{HASH}

示例：CASE-MY-PROJECT-20260310-001-a3f2

- PROJECT_UPPER: 项目名大写
- DATE: YYYYMMDD
- INDEX: 排名序号（001, 002, ...）
- HASH: 内容短 hash（区分不同 finding）
```

### 完整反馈回路流程

```bash
# 1. 运行 triage（生成 cases）
python3 scripts/triage_findings.py --project my-project

# 2. 人工复查后，标记误报
python3 scripts/update_case.py \
  --project my-project \
  --case-id CASE-MY-PROJECT-20260310-003-c5d0 \
  --status false_positive

# 3. 下次 triage 自动降权
python3 scripts/triage_findings.py --project my-project
#    该 finding 分数降低，排名靠后

# 4. 生成 alert（排除或降低已确认误报）
python3 scripts/format_alert.py --project my-project
python3 scripts/send_telegram.py
```

### Case 管理最佳实践

1. **及时更新**：复查后立即更新状态，不要积压
2. **写清楚 notes**：说明为什么标记为 false_positive
3. **定期回顾**：检查 noise_registry，确认误报模式是否正确
4. **不要硬删除**：保留所有记录，便于追溯

### 清理噪音登记簿（谨慎操作）

```bash
# 查看当前登记簿
cat data/cases/noise_registry.json

# 如需手动删除某条（不推荐）
# 直接编辑文件，删除对应 entry
```

## 第五阶段：目标队列（Watchlist + Target Queue）

管理一组值得持续扫描的公开 repo 目标，按优先级输出待处理队列。

### Watchlist 结构

维护需要持续关注的目标列表：

```bash
# 复制示例配置
cp configs/watchlist.example.json configs/watchlist.json

# 编辑配置
nano configs/watchlist.json
```

**字段说明**：

```json
{
  "project": "协议名称（唯一标识）",
  "repo_url": "GitHub 仓库地址",
  "source": "来源（manual/immunefi/code4rena/sherlock）",
  "protocol_type": "协议类型（lending/dex/bridge/governance/library）",
  "priority": "优先级（high/medium/low）",
  "enabled": "是否启用（true/false）",
  "notes": "备注信息"
}
```

**示例配置**：

```json
{
  "watchlist": [
    {
      "project": "openzeppelin-contracts",
      "repo_url": "https://github.com/OpenZeppelin/openzeppelin-contracts",
      "source": "manual",
      "protocol_type": "library",
      "priority": "medium",
      "enabled": true,
      "notes": "Widely used, high impact if vuln found"
    },
    {
      "project": "example-lending-protocol",
      "repo_url": "https://github.com/example/lending-protocol",
      "source": "immunefi",
      "protocol_type": "lending",
      "priority": "high",
      "enabled": true,
      "notes": "Active bounty, new release v2.0"
    }
  ]
}
```

### Step 1: 生成 Target Queue

从 watchlist 和 sources 生成排序后的目标队列：

```bash
python3 scripts/fetch_targets.py

# 输出：
# - data/incoming/targets_queue_YYYYMMDD.json
# - 按优先级排序（high -> medium -> low）
# - 按协议类型分组统计
# - 按来源分组统计
```

**Queue 结构**：

```json
{
  "generated_at": "2026-03-10T10:00:00Z",
  "total_targets": 10,
  "stats": {
    "by_protocol_type": {
      "lending": 3,
      "dex": 2,
      "bridge": 2
    },
    "by_source": {
      "manual": 5,
      "immunefi": 3,
      "code4rena": 2
    }
  },
  "targets": [
    {
      "target_id": "WL-EXAMPLE-LENDING-20260310",
      "type": "watchlist",
      "project": "example-lending-protocol",
      "repo_url": "https://github.com/example/lending-protocol",
      "priority": "high",
      "protocol_type": "lending",
      "source_name": "immunefi",
      "status": "ready"
    }
  ]
}
```

### Step 2: 获取下一个目标

从 queue 中选取最高优先级的目标：

```bash
# 获取第一个（最高优先级）
python3 scripts/next_target.py

# 获取第二个
python3 scripts/next_target.py --index 1

# 按协议类型过滤
python3 scripts/next_target.py --protocol-type lending

# 按来源过滤
python3 scripts/next_target.py --source manual

# 组合过滤
python3 scripts/next_target.py --protocol-type dex --source immunefi
```

**输出示例**：

```
🎯 Next Target
============================================================
   Queue Index: #0
   Target ID: WL-EXAMPLE-LENDING-20260310
   Project: example-lending-protocol
   Priority: HIGH
   Protocol Type: lending
   Source: immunefi
   Type: watchlist

   Repo URL: https://github.com/example/lending-protocol

   Status: ready
   Notes: Active bounty, new release v2.0
============================================================

📌 Suggested next steps:

   # Clone the repo:
   python3 scripts/clone_repo.py --url https://github.com/example/lending-protocol --dir data/repos/example-lending-protocol --execute

   # Run Slither scan:
   python3 scripts/run_scan.py --project example-lending-protocol --repo-dir data/repos/example-lending-protocol
```

### 优先级排序规则

Queue 按以下顺序排序：

| Priority | Value | Order |
|----------|-------|-------|
| critical | 4 | 最高 |
| high | 3 | 第二 |
| medium | 2 | 第三 |
| low | 1 | 最低 |

同优先级按添加顺序排列。

### 推荐的日常使用顺序

```bash
# 1. 更新 watchlist（添加新项目、调整优先级）
nano configs/watchlist.json

# 2. 生成最新队列
python3 scripts/fetch_targets.py

# 3. 获取下一个目标
python3 scripts/next_target.py

# 4. 执行完整流程
PROJECT="example-lending-protocol"
REPO="https://github.com/example/lending-protocol"

python3 scripts/clone_repo.py --url $REPO --dir data/repos/$PROJECT --execute
python3 scripts/run_scan.py --project $PROJECT --repo-dir data/repos/$PROJECT
python3 scripts/ingest_scan.py --input data/incoming/${PROJECT}_slither.json --project $PROJECT
python3 scripts/triage_findings.py --project $PROJECT
python3 scripts/format_alert.py --project $PROJECT
python3 scripts/send_telegram.py

# 5. 标记完成（如需）
# 人工复查后更新 case 状态
python3 scripts/update_case.py --project $PROJECT --case-id CASE-XXX --status closed

# 6. 继续下一个目标
python3 scripts/next_target.py --index 1
```

### 批量处理多个目标

```bash
# 获取前 3 个目标并处理
for i in 0 1 2; do
  echo "Processing target #$i..."
  python3 scripts/next_target.py --index $i
  # 手动执行后续步骤...
done
```

### Queue 维护

```bash
# 查看当前 queue
cat data/incoming/targets_queue_*.json | jq '.stats'

# 查看特定协议类型的目标
cat data/incoming/targets_queue_*.json | jq '.targets[] | select(.protocol_type == "lending")'

# 清理旧 queue（保留最近 7 天）
find data/incoming -name "targets_queue_*.json" -mtime +7 -delete
```

## 第12阶段：多数据源 Bounty 发现 (Multi-Source Bounty Discovery)

自动从多个数据源发现新的 bounty repo，无需手动浏览器抓取。

### 支持的数据源

| 数据源 | 方法 | 说明 |
|--------|------|------|
| **GitHub API** | REST API | 搜索 DeFi/Smart Contract 项目 |
| **Immunefi** | GraphQL API | 官方 bounty 程序 |
| **Sherlock** | GitHub API | 审计比赛 repos |
| **Code4rena** | GitHub API | 代码审计比赛 repos |

### 使用方式

```bash
# 发现所有数据源的 bounty
python3 scripts/discover_bounties.py --source all

# 只从特定平台发现
python3 scripts/discover_bounties.py --source github
python3 scripts/discover_bounties.py --source immunefi
python3 scripts/discover_bounties.py --source sherlock
python3 scripts/discover_bounties.py --source code4rena

# 预览模式（不修改 watchlist）
python3 scripts/discover_bounties.py --source all --dry-run
```

### GitHub API Token（推荐）

```bash
# 设置环境变量
export GITHUB_TOKEN="ghp_xxxxxxxxxxxx"

# 或使用命令行参数
python3 scripts/discover_bounties.py --source github --github-token ghp_xxx
```

### 输出结构

**`data/incoming/bounty_repos_YYYYMMDD.json`**:

```json
{
  "generated_at": "2026-03-11T16:00:00Z",
  "source": "all",
  "total_discovered": 177,
  "new_count": 150,
  "existing_count": 27,
  "source_breakdown": {
    "github": 71,
    "code4rena": 98,
    "sherlock": 8
  },
  "new_bounties": [
    {
      "project": "1inchprotocol",
      "repo_url": "https://github.com/1inch/1inchprotocol",
      "source": "github",
      "stars": 615,
      "bounty_max": null,
      "discovered_at": "2026-03-11T16:00:00Z"
    }
  ]
}
```

### 自动添加到 Watchlist

发现的新 bounty 会自动添加到 `watchlist.json`：

```json
{
  "project": "1inchprotocol",
  "source": "github",
  "protocol_type": "dex",
  "priority": "medium",
  "risk_tier": "high",
  "scan_compatibility": "unknown",
  "notes": "Discovered from github. Stars: 615"
}
```

### 自动去重

系统会自动跳过已存在的 repo：
- 标准化 repo URL 进行比较
- 保留 watchlist 中已有的项目
- 只添加新的 bounty repos

### 每日自动运行（Cron）

```bash
# 已设置每天上午 9 点自动运行
python3 scripts/discover_bounties.py --source all

# 查看 cron 任务
openclaw cron list
```

### 各数据源特点

**GitHub API**:
- 搜索关键词：`defi protocol`, `smart contract audit`, `vault strategy`
- 按 stars 排序
- 适合发现新兴项目

**Sherlock**:
- 审计比赛 repos
- 通常有固定的审计周期
- 高质量项目

**Code4rena**:
- 代码审计比赛
- 大量 contest repos
- 需要手动筛选

**Immunefi**:
- 官方 bounty 程序
- 包含赏金金额
- API 可能需要认证

## 第六阶段：运行编排 + 状态流转

自动化执行单个 target 的完整 pipeline，并记录处理状态。

### Target 状态机

```
ready → cloned → scanned → triaged → reviewed
  ↓
skipped / failed_clone / failed_scan / failed_ingest / failed_triage / failed_format
```

**状态说明**：
- `ready`: 初始状态，等待处理
- `cloned`: 已克隆仓库
- `scanned`: 已完成 Slither 扫描
- `triaged`: 已完成 triage
- `reviewed`: 已生成 alert，等待人工复查
- `skipped`: 跳过处理
- `failed_*`: 某步骤失败

### Step 1: 选取下一个 Ready Target

```bash
# 默认只选 status=ready 的 target
python3 scripts/next_target.py

# 输出包含 target_id，用于后续命令
# 🆔 Target ID: WL-EXAMPLE-LENDING-20260310
```

### Step 2: 运行完整 Pipeline

自动执行：clone → scan → ingest → triage → format_alert

```bash
# 使用上一步的 target_id
TARGET_ID="WL-EXAMPLE-LENDING-20260310"

# 执行完整 pipeline
python3 scripts/run_target_pipeline.py --target-id $TARGET_ID

# 流程：
# 1. Clone repo → status: cloned
# 2. Run Slither → status: scanned
# 3. Ingest results → status: ingested
# 4. Triage findings → status: triaged
# 5. Format alert → status: reviewed

# 如果中途失败，会停止并显示失败步骤
```

**Dry Run 模式**（预览不执行）：

```bash
python3 scripts/run_target_pipeline.py --target-id $TARGET_ID --dry-run
```

**包含 Telegram 发送**（默认不发送）：

```bash
python3 scripts/run_target_pipeline.py --target-id $TARGET_ID --send-telegram
```

### Step 3: 查看 Pipeline 输出

```bash
# 查看生成的 cases
cat data/cases/example-lending-protocol_cases_*.json

# 查看 alert
cat data/triage/telegram_ready_*.txt
```

### Step 4: 人工复查后更新状态

```bash
# 标记为已复查（关闭）
python3 scripts/update_target_status.py \
  --target-id WL-EXAMPLE-LENDING-20260310 \
  --status reviewed \
  --notes "All findings reviewed, no actionable issues"

# 或标记为跳过（暂时不处理）
python3 scripts/update_target_status.py \
  --target-id WL-EXAMPLE-LENDING-20260310 \
  --status skipped \
  --notes "Too complex, revisit later"
```

### 失败后重试

```bash
# 查看失败状态
python3 scripts/next_target.py --include-status failed_clone failed_scan

# 重试特定 target
python3 scripts/run_target_pipeline.py --target-id WL-EXAMPLE-LENDING-20260310

# Pipeline 会自动从上次成功的步骤继续
```

### 完整的日常编排流程

```bash
# 1. 生成/更新 target queue
python3 scripts/fetch_targets.py

# 2. 获取下一个 ready target
python3 scripts/next_target.py
# 记录输出的 Target ID

# 3. 运行 pipeline（使用输出的 target_id）
python3 scripts/run_target_pipeline.py --target-id WL-EXAMPLE-LENDING-20260310

# 4. 人工复查 cases
# ... 打开生成的 case 文件，逐条复查 ...

# 5. 更新 case 状态（如有需要）
python3 scripts/update_case.py \
  --project example-lending-protocol \
  --case-id CASE-EXAMPLE-LENDING-20260310-001-a3f2 \
  --status false_positive

# 6. 更新 target 状态
python3 scripts/update_target_status.py \
  --target-id WL-EXAMPLE-LENDING-20260310 \
  --status reviewed

# 7. 继续下一个
clear && python3 scripts/next_target.py && python3 scripts/run_target_pipeline.py
```

### 批量处理脚本示例

```bash
#!/bin/bash
# batch_process.sh - 批量处理多个 targets

MAX_TARGETS=5
PROCESSED=0

while [ $PROCESSED -lt $MAX_TARGETS ]; do
  echo "=== Processing target #$((PROCESSED + 1)) ==="
  
  # 获取下一个 ready target
  TARGET_INFO=$(python3 scripts/next_target.py 2>&1)
  TARGET_ID=$(echo "$TARGET_INFO" | grep "Target ID:" | awk '{print $NF}')
  
  if [ -z "$TARGET_ID" ]; then
    echo "No more ready targets"
    break
  fi
  
  echo "Target: $TARGET_ID"
  
  # 运行 pipeline
  python3 scripts/run_target_pipeline.py --target-id $TARGET_ID
  
  if [ $? -eq 0 ]; then
    echo "✅ Success"
    PROCESSED=$((PROCESSED + 1))
  else
    echo "❌ Failed, continuing to next..."
  fi
  
  echo ""
done

echo "Processed $PROCESSED targets"
```

### Target 状态查询

```bash
# 查看特定 target 状态
cat data/incoming/targets_queue_*.json | \
  jq '.targets[] | select(.target_id == "WL-EXAMPLE-LENDING-20260310") | {target_id, status, updated_at}'

# 统计各状态数量
cat data/incoming/targets_queue_*.json | \
  jq '.targets | group_by(.status) | map({status: .[0].status, count: length})'
```

## Phase 8: Protocol-Aware Scoring

Protocol-Aware Scoring 根据协议类型、Slither check 类型和文件路径对 finding 进行加权/降权，使 triage 结果更符合不同协议的实际风险分布。

### 为什么需要 Protocol-Aware Scoring？

**问题**：所有 Slither findings 使用相同评分规则
- Library / governance 项目产生大量低价值 observation
- Vault / Pool / Bridge 类资金风险没有得到更高优先级

**解决方案**：根据协议特性动态调整权重
- Lending/Bridge/Vault 协议：资金相关 finding 加权
- Library 项目：finding 降权（标准库经过大量审计）
- Governance 项目：权限相关 finding 适当降权

### 评分规则配置

配置文件：`configs/scoring_rules.json`

```json
{
  "protocol_weights": {
    "lending": 1.3,
    "dex": 1.2,
    "bridge": 1.4,
    "vault": 1.4,
    "governance": 0.7,
    "library": 0.5
  },
  "check_weights": {
    "reentrancy-eth": 1.4,
    "access-control": 1.2,
    "arbitrary-send-eth": 1.3,
    "unchecked-transfer": 1.2,
    "shadowing-state": 0.8
  },
  "file_path_weights": {
    "vault": 1.4,
    "pool": 1.3,
    "bridge": 1.4,
    "oracle": 1.3,
    "governor": 0.6,
    "timelock": 0.7,
    "utils": 0.7
  }
}
```

### 评分公式

```
final_score = base_score × protocol_weight × check_weight × file_weight

base_score 组成：
- 置信度权重 (needs_review=1000, candidate=100, observation=0)
- severity 权重 (high=50, medium=20, low=5)
- 资金操作 bonus (+30)
- 噪音登记簿 penalty (-500)
```

**示例对比**：

| Finding | Protocol | Check | File | Base | Calculation | Final |
|---------|----------|-------|------|------|-------------|-------|
| Vault.sol reentrancy | vault (1.4) | reentrancy-eth (1.4) | vault (1.4) | 1000 | 1000×1.4×1.4×1.4 | **2744** |
| Governor.sol shadowing | library (0.5) | shadowing-state (0.8) | governor (0.6) | 1000 | 1000×0.5×0.8×0.6 | **240** |

### 协议类型检测

系统自动根据项目名称和文件路径检测协议类型：

```python
# 从项目名称推断
"aave", "compound", "morpho" → "lending"
"uniswap", "sushiswap", "curve" → "dex"
"openzeppelin", "solmate" → "library"
"yearn", "convex" → "vault"

# 从文件路径推断
"vault/", "strategy/" → "vault"
"pool/", "amm/", "swap/" → "dex"
"bridge/", "gateway/" → "bridge"
```

### Triage 输出增强

每个 case 包含 score_breakdown 字段：

```json
{
  "case_id": "CASE-VAULT-20260311-001",
  "score": 2744,
  "score_breakdown": {
    "base_score": 1000,
    "protocol_weight": 1.4,
    "protocol_type": "vault",
    "check_weight": 1.4,
    "file_weight": 1.4,
    "final_score": 2744
  }
}
```

### 查看评分详情

运行 triage 时，终端会显示评分拆解：

```bash
python3 scripts/triage_findings.py --project my-project

# 输出示例：
# 🔢 Base: 1080 × Proto: 1.4 × Check: 1.4 × File: 1.4 = 2964
```

### 自定义评分规则

编辑 `configs/scoring_rules.json`：

1. **调整协议权重**：根据你关注的协议类型调整
2. **调整 check 权重**：根据历史有效发现调整
3. **调整文件路径权重**：根据项目结构调整

**推荐调整场景**：
- 专注 DeFi：提高 dex/lending/vault 权重
- 专注跨链：提高 bridge 权重
- 减少噪音：降低 library/utils/math 权重

### 测试验证

用三个不同类型项目验证评分效果：

```bash
# 1. Library 项目（应降权）
python3 scripts/triage_findings.py --project oz
# 预期：Governor/Timelock finding 分数较低

# 2. DeFi 项目（应加权）
python3 scripts/triage_findings.py --project aave-v3-core
# 预期：Pool/Vault 相关 finding 分数较高

# 3. DEX 项目（应加权）
python3 scripts/triage_findings.py --project uniswap-v3-core
# 预期：Router/Swap 相关 finding 分数较高
```

### 与 Noise Registry 的关系

Protocol-Aware Scoring 与 Noise Registry 独立工作：

1. **Base Score**：基础评分（置信度 + severity + 资金 bonus）
2. **Protocol Weight × Check Weight × File Weight**：协议感知加权
3. **Noise Penalty**：已知误报降权（-500）

```
final_score = (base_score - noise_penalty) × protocol_weight × check_weight × file_weight
```

这样可以同时实现：
- 对 Vault/Bridge 的 finding 加权
- 对已知误报的 finding 降权

## 第七阶段：日报与运营摘要

生成每日运营报告，评估 bounty triage 工作流的价值。

### 生成日报

每天结束时生成当天摘要：

```bash
python3 scripts/generate_daily_summary.py

# 输出：
# - data/reports/daily_summary_YYYYMMDD.json（详细数据）
# - data/reports/daily_summary_YYYYMMDD.md（可读摘要）

# 指定日期
python3 scripts/generate_daily_summary.py --date 20260310
```

**日报包含指标**：

| 类别 | 指标 |
|------|------|
| **Target Processing** | 总目标数、各状态数量、协议类型分布、失败项目 |
| **Case Analysis** | 新增 case 数、false positive 数、severity 分布、Top 5 findings |
| **Triage** | 被降权的 finding 数 |
| **Noise Registry** | 噪音模式总数、最常见噪音类型 |
| **Value Indicators** | Processing Rate、False Positive Rate、Failure Rate |

### 查看日报

```bash
# 查看最新日报
python3 scripts/show_daily_summary.py

# 查看指定日期
python3 scripts/show_daily_summary.py --date 20260310

# 按协议类型过滤
python3 scripts/show_daily_summary.py --protocol-type lending
```

**输出示例**：

```
📊 Daily Operations Summary - 2026-03-10
======================================================================
Generated: 2026-03-10 23:59:59

🎯 TARGET PROCESSING
----------------------------------------------------------------------
Total Targets: 5

Status Breakdown:
  ⏳ ready             1 ( 20.0%) ██
  📦 cloned            0 (  0.0%) 
  🔍 scanned           1 ( 20.0%) ██
  🎯 triaged           1 ( 20.0%) ██
  ✅ reviewed          2 ( 40.0%) ████████

Protocol Types:
  - lending: 2
  - dex: 1
  - bridge: 2

🔍 CASE ANALYSIS
----------------------------------------------------------------------
New Cases: 8
False Positives: 2
FP Rate: 25.0%

Severity Distribution:
  🔴 high      3
  🟡 medium    4
  🟢 low       1

Top 5 Findings:
  1. [1080] Reentrancy in Vault.withdraw()... (needs_review, high)
  2. [1050] Missing access control on Bridge.mint()... (needs_review, high)
  ...

💡 VALUE INDICATORS
----------------------------------------------------------------------
  ✅ Processing Rate     40.0%
  ✅ False Positive Rate 25.0%
  ✅ Failure Rate         0.0%

📋 RECOMMENDATIONS
----------------------------------------------------------------------
  • Continue current workflow
  • Review top 5 findings for manual inspection
```

### 推荐每日结束流程

```bash
#!/bin/bash
# daily_wrap_up.sh

echo "=== Daily Wrap Up ==="
echo ""

# 1. 生成日报
echo "1. Generating daily summary..."
python3 scripts/generate_daily_summary.py

# 2. 查看摘要
echo ""
echo "2. Daily summary:"
python3 scripts/show_daily_summary.py

# 3. 检查失败项目
echo ""
echo "3. Failed targets (if any):"
cat data/reports/daily_summary_*.json | jq '.target_stats.failed_targets[]?'

# 4. 备份数据（可选）
echo ""
echo "4. Backing up..."
./backup.sh

echo ""
echo "=== Wrap up complete ==="
echo "Check data/reports/ for full summary"
```

### 周报生成（手动）

```bash
# 查看连续 7 天的摘要
for d in 20260304 20260305 20260306 20260307 20260308 20260309 20260310; do
  echo "=== $d ==="
  python3 scripts/show_daily_summary.py --date $d 2>/dev/null | grep -A5 "VALUE INDICATORS"
  echo ""
done
```

### 关键价值指标解读

| 指标 | 健康范围 | 说明 |
|------|----------|------|
| **Processing Rate** | > 50% | 目标从 ready → reviewed 的比例 |
| **False Positive Rate** | < 40% | 误报率，越低表示 triage 越精准 |
| **Failure Rate** | < 20% | scan/pipeline 失败比例 |
| **Deprioritized Count** | N/A | 噪音登记簿生效次数 |

### 日报文件结构

**JSON 版本**（详细数据）：
```json
{
  "date": "20260310",
  "generated_at": "2026-03-10T23:59:59Z",
  "target_stats": {
    "total_targets": 5,
    "status_breakdown": {...},
    "failed_targets": [...]
  },
  "case_stats": {
    "total_new_cases": 8,
    "false_positive_count": 2,
    "severity_breakdown": {...},
    "top_5_findings": [...]
  },
  "triage_stats": {
    "deprioritized_count": 3
  },
  "noise_stats": {
    "total_noise_patterns": 10
  }
}
```

**Markdown 版本**（可读摘要）：
- 执行摘要
- 详细表格
- Top findings
- 建议事项

### 清理旧日报

```bash
# 保留最近 30 天
find data/reports -name "daily_summary_*.json" -mtime +30 -delete
find data/reports -name "daily_summary_*.md" -mtime +30 -delete
```

## Phase 9: 日常实跑节奏 (Watchlist Curation + Daily Run Discipline)

基于已验证的 Protocol-Aware Scoring，建立可持续的日常运营节奏。

### Watchlist 运营字段

每个目标现在包含以下运营字段：

```json
{
  "project": "synthetix",
  "protocol_type": "bridge",
  "priority": "high",
  "risk_tier": "high",           // high / medium / low
  "enabled": true,
  "last_run_at": "2026-03-11T12:30:00Z",
  "last_status": "reviewed",     // ready / cloned / scanned / triaged / reviewed
  "run_count": 3,
  "last_top_score": 2540
}
```

### Target Queue 生成逻辑

`fetch_targets.py` 综合考虑以下因素排序：

| 因素 | 权重 | 说明 |
|------|------|------|
| priority | ×10 | high=30, medium=20, low=10 |
| risk_tier | ×5 | high=15, medium=10, low=5 |
| never run | +5 | 从未跑过的项目优先 |
| within 24h | -50 | 24小时内跑过的降权 |
| within 72h | -20 | 72小时内跑过的轻微降权 |

### 推荐的每日节奏

#### 每天推荐跑 2-3 个 target

根据风险等级分配：

| Risk Tier | 频率 | 说明 |
|-----------|------|------|
| **high** | 每天 1-2 个 | Vault/Bridge/Lending，资金风险高 |
| **medium** | 每天 1 个 | DEX/Staking/Oracle |
| **low** | 每周 1-2 个 | Library/Governance |

#### Protocol Type 优先级

```
1. vault, bridge, lending (资金密集)
   └─ 优先扫描：withdraw/deposit/bridge 函数
   
2. dex, perp (交易密集)
   └─ 优先扫描：swap/liquidation/price oracle
   
3. staking, restaking (锁仓密集)
   └─ 优先扫描：stake/unstake/claim
   
4. oracle (依赖密集)
   └─ 优先扫描：price update/consume
   
5. library, governance (低频)
   └─ 月度扫描或版本更新时扫描
```

### 典型 7 天运营计划

```
Day 1: vault + dex + oracle
       └─ 熟悉流程，建立 baseline

Day 2: bridge + lending
       └─ 跨链和借贷是高频风险区

Day 3: vault + staking + library
       └─ 周末前处理完高风险项目

Day 4: dex + oracle (轻量)
       └─ 周日适当减量

Day 5: bridge + lending + vault
       └─ 周一处理周末积压

Day 6: staking + perp + governance
       └─ 覆盖衍生品和治理

Day 7: review + reporting
       └─ 整理日报，标记 false_positive
```

### 根据日报调整第二天计划

**运行** `generate_daily_summary.py` 后查看：

| 日报指标 | 含义 | 次日行动 |
|----------|------|----------|
| Avg top score > 2000 | 发现高价值目标 | 继续同类型项目 |
| Avg top score < 500 | 扫描质量低 | 切换 protocol_type |
| False positive rate > 40% | triage 过松 | 检查 noise_registry |
| Failed targets > 2 | 环境问题 | 修复后再继续 |
| Last 3d top protocol: vault | vault 类多 | 明天侧重其他类型 |

### 高频 vs 低频项目

**高频（每 1-3 天）**：
- Vault/Yield Aggregator（策略更新快）
- Bridge（跨链风险高）
- New Lending Protocols（新上线）
- Active Perp DEX（交易量大）

**中频（每周）**：
- Established DEX（Uniswap, Curve）
- Staking Protocols（升级时）
- Oracle Networks（版本更新）

**低频（每月或触发时）**：
- Standard Libraries（OpenZeppelin）
- Governance Contracts（提案后）
- Stable Infrastructure（除非有重大更新）

### 日常命令流程

```bash
# 1. 生成今日 target queue（自动考虑最近运行时间）
python3 scripts/fetch_targets.py

# 2. 查看今天应该跑哪个
python3 scripts/next_target.py

# 3. 跑完整流程
python3 scripts/run_target_pipeline.py --target-id WL-XXX-YYYYMMDD

# 4. 标记完成
python3 scripts/update_target_status.py \
  --target-id WL-XXX-YYYYMMDD \
  --status reviewed \
  --top-score 2540

# 5. 生成日报（晚上）
python3 scripts/generate_daily_summary.py
python3 scripts/show_daily_summary.py

# 6. 根据日报决定明天计划
# ... 查看 avg_top_score 和 protocol 分布 ...
```

### 维护 Watchlist

定期（每周）更新 watchlist：

```bash
# 添加新项目
# 编辑 configs/watchlist.json

# 禁用暂时不想跑的项目
# "enabled": false

# 更新风险等级
# 基于最近 bounty 活动和代码变更频率
```

## Phase 10: 兼容性注册表 (Compatibility Registry)

记录项目的扫描兼容性状态，避免重复踩坑，帮助决定哪些 repo 适合直接跑。

### 兼容性状态定义

| 状态 | 含义 | 处理方式 |
|------|------|----------|
| **direct** | ✅ 可直接扫描 | npm install + slither 即可 |
| **unknown** | ❓ 未测试 | 可以尝试，失败后更新注册表 |
| **needs_env** | ⚠️ 需要特殊环境 | 需要 Node 版本调整/预编译/手动导入 |
| **unsupported** | ❌ 不支持 | Vyper 合约或其他不支持的语言 |

### Blocker 类型

| Blocker | 说明 | 解决方案 |
|---------|------|----------|
| **vyper** | Slither 不支持 Vyper | 跳过或使用其他工具 |
| **node_version** | Node.js 版本不兼容 | 使用 nvm 切换版本 |
| **hardhat_compile** | Hardhat 编译失败 | 使用预编译 artifacts |
| **foundry_compile** | Foundry 编译失败 | 检查 forge 安装 |
| **missing_artifacts** | 缺少依赖或编译输出 | 手动安装依赖 |
| **timeout** | 编译或扫描超时 | 增加超时时间或分段扫描 |

### 配置文件

**configs/compatibility_registry.json**:

```json
{
  "compatibility_registry": [
    {
      "project": "synthetix",
      "repo_url": "https://github.com/synthetixio/synthetix",
      "language": "solidity",
      "framework": "hardhat",
      "scan_status": "compatible",
      "compatibility": "direct",
      "preferred_scanner": "slither",
      "blocker_type": null,
      "blocker_detail": null,
      "suggested_workaround": null,
      "notes": "Works with npm install + slither",
      "last_checked_at": "2026-03-11T12:30:00Z",
      "updated_at": "2026-03-11T12:30:00Z"
    },
    {
      "project": "yearn-vaults",
      "repo_url": "https://github.com/yearn/yearn-vaults",
      "language": "vyper",
      "framework": "brownie",
      "scan_status": "blocked",
      "compatibility": "unsupported",
      "preferred_scanner": "skip",
      "blocker_type": "vyper",
      "blocker_detail": "Slither does not support Vyper language",
      "suggested_workaround": "Use manual audit or wait for Vyper support",
      "notes": "Main logic in Vault.vy",
      "last_checked_at": "2026-03-11T14:40:00Z",
      "updated_at": "2026-03-11T14:40:00Z"
    }
  ]
}
```

### 更新兼容性状态

```bash
# 标记为可直接扫描
python3 scripts/update_compatibility.py \
  --project uniswap-v3-core \
  --status direct \
  --scanner slither \
  --notes "Requires solc 0.7.6"

# 标记为需要特殊环境
python3 scripts/update_compatibility.py \
  --project aave-v3-core \
  --status needs_env \
  --blocker-type node_version \
  --blocker-detail "Requires Node 18, current is 22" \
  --workaround "Use nvm to switch Node version"

# 标记为不支持
python3 scripts/update_compatibility.py \
  --project yearn-vaults \
  --status unsupported \
  --blocker-type vyper \
  --language vyper \
  --scanner skip
```

### Watchlist 兼容性字段

每个 watchlist 条目可以包含：

```json
{
  "project": "synthetix",
  "scan_compatibility": "direct",
  "preferred_scanner": "slither",
  "enabled": true
}
```

### Queue 生成逻辑

`fetch_targets.py` 根据兼容性优先排序：

1. **direct** (×100) - 最高优先级
2. **unknown** (×20) - 未测试的项目
3. **needs_env** (×5) - 需要环境准备
4. **unsupported** (×0) - 跳过（enabled=false 时）

```bash
# 生成队列（兼容性优先）
python3 scripts/fetch_targets.py

# 输出示例：
# By Compatibility:
#    ✅ direct: 3 (ready to scan)
#    ⚠️  needs_env: 3 (requires setup)
#    ❌ unsupported: 1 (skip)
#    ❓ unknown: 3 (not tested)
```

### 当前兼容性状态

**✅ Direct（可直接跑）**：
- synthetix
- uniswap-v3-core
- openzeppelin-contracts

**⚠️ Needs Env（需要环境）**：
- aave-v3-core（Node 版本）
- compound-comet（编译超时）
- lidofinance/core（依赖缺失）

**❌ Unsupported（不支持）**：
- yearn-vaults（Vyper 合约）

**❓ Unknown（未测试）**：
- eigenlayer-contracts
- chainlink-contracts
- gmx-synthetics

### 日常操作建议

1. **优先跑 direct 项目**：当天日常扫描
2. **尝试 unknown 项目**：测试兼容性，更新注册表
3. **记录 needs_env 项目**：积累 workaround
4. **跳过 unsupported 项目**：节省时间和资源

## Phase 10: 兼容性管理 (Compatibility Registry)

记录项目的扫描兼容性，避免重复踩环境坑，帮助决定哪些 repo 可以直接跑，哪些需要特殊环境。

### 兼容性分类

| 分类 | 含义 | 示例 |
|------|------|------|
| **direct** | 可直接扫描 | Synthetix, Uniswap V3, OpenZeppelin |
| **needs_env** | 需要特殊环境 | Aave (Node 18), Compound (编译超时) |
| **unsupported** | 不支持 | Yearn (Vyper 合约) |
| **unknown** | 未测试 | 新添加的项目 |

### 配置文件

**`configs/compatibility_registry.json`**:

```json
{
  "compatibility_registry": [
    {
      "project": "synthetix",
      "repo_url": "https://github.com/synthetixio/synthetix",
      "language": "solidity",
      "framework": "hardhat",
      "scan_status": "compatible",
      "compatibility": "direct",
      "preferred_scanner": "slither",
      "blocker_type": null,
      "blocker_detail": null,
      "suggested_workaround": null,
      "notes": "Works with npm install + slither",
      "last_checked_at": "2026-03-11T12:30:00Z",
      "updated_at": "2026-03-11T12:30:00Z"
    },
    {
      "project": "yearn-vaults",
      "repo_url": "https://github.com/yearn/yearn-vaults",
      "language": "vyper",
      "framework": "brownie",
      "scan_status": "blocked",
      "compatibility": "unsupported",
      "preferred_scanner": "skip",
      "blocker_type": "unsupported_language",
      "blocker_detail": "Slither does not support Vyper language",
      "suggested_workaround": "Use manual audit or wait for Vyper support",
      "notes": "Main logic in Vault.vy, BaseStrategy.vy",
      "last_checked_at": "2026-03-11T14:40:00Z",
      "updated_at": "2026-03-11T14:40:00Z"
    }
  ]
}
```

### Blocker 类型

| 类型 | 说明 | 解决方案 |
|------|------|----------|
| `vyper` | Vyper 合约 | 手动审计 |
| `node_version` | Node 版本不兼容 | 使用 nvm 切换版本 |
| `hardhat_compile` | Hardhat 编译失败 | 使用预编译 artifacts |
| `missing_artifacts` | 缺少构建产物 | 运行 npm install / forge build |
| `unsupported_language` | 不支持的编程语言 | 跳过或手动审计 |

### 更新兼容性状态

```bash
# 标记为可直接扫描
python3 scripts/update_compatibility.py \
  --project eigenlayer-contracts \
  --status direct \
  --scanner slither \
  --notes "Tested successfully with Foundry"

# 标记为需要环境
python3 scripts/update_compatibility.py \
  --project aave-v3-core \
  --status needs_env \
  --scanner manual \
  --blocker node_version \
  --detail "Requires Node.js ^18.0.0" \
  --workaround "Use nvm to switch Node version"

# 标记为不支持
python3 scripts/update_compatibility.py \
  --project yearn-vaults \
  --status unsupported \
  --scanner skip \
  --blocker unsupported_language \
  --detail "Slither does not support Vyper"
```

### 队列生成与兼容性排序

`fetch_targets.py` 默认按以下优先级排序：

1. **direct** (score: 3) - 最高优先级
2. **unknown** (score: 2) - 中等优先级（鼓励测试新项目）
3. **needs_env** (score: 1) - 较低优先级
4. **unsupported** (score: 0) - 最低优先级（默认不进入队列）

```bash
python3 scripts/fetch_targets.py

# 输出示例：
# By Compatibility:
#    ✅ direct: 4 (ready to scan)
#    ⚠️  needs_env: 1 (requires setup)
#    ❌ unsupported: 0 (skip)
#    ❓ unknown: 5 (not tested)
```

### Watchlist 兼容性字段

可以在 `watchlist.json` 中直接标记兼容性：

```json
{
  "project": "synthetix",
  "scan_compatibility": "direct",
  "preferred_scanner": "slither",
  "enabled": true
}
```

或标记为不支持：

```json
{
  "project": "yearn-vaults",
  "scan_compatibility": "unsupported",
  "preferred_scanner": "skip",
  "enabled": false
}
```

### 当前可直接扫描的项目

根据兼容性注册表，以下项目可以直接跑：

| 项目 | 协议类型 | 风险等级 | 最后验证 |
|------|----------|----------|----------|
| **Synthetix** | bridge | high | ✅ 2026-03-11 |
| **Uniswap V3** | dex | medium | ✅ 2026-03-11 |
| **OpenZeppelin** | library | low | ✅ 2026-03-11 |
| **EigenLayer** | staking | high | ✅ 2026-03-11 |

### 需要环境准备的项目

| 项目 | 协议类型 | 阻碍 | 解决方案 |
|------|----------|------|----------|
| **Aave V3** | lending | Node 版本 | nvm use 18 |
| **Compound** | lending | 编译超时 | 预编译 artifacts |
| **Lido** | staking | 依赖问题 | npm legacy-peer-deps |

### 不支持的项目

| 项目 | 协议类型 | 原因 |
|------|----------|------|
| **Yearn Vaults** | vault | Vyper 合约 |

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


## 第13阶段：每日利润目标选择器 (Daily Profit Target Selector)

从 bounty discovery 结果中自动筛选最有价值的 repo，每天只扫描 2-3 个目标。

### 评分逻辑

```
score = (bounty_max_score * 5) + (repo_stars / 100) + (protocol_risk * 10) + recency_bonus
```

协议风险权重：
- bridge/vault = 50
- lending = 40
- dex/derivatives/staking/oracle = 30
- nft/governance = 20
- library = 10

### 使用方式

```bash
# 选择今日 top 3 目标
python3 scripts/select_daily_targets.py --top 3

# 运行每日扫描 pipeline
python3 scripts/run_daily_pipeline.py --max-targets 3
```

### Telegram 日报

每日 09:03 自动发送扫描结果到 Telegram，包含：
- 扫描目标列表
- 发现的问题数量
- needs_review/candidate/observation 统计

### Cron 时间表

- 09:00 - bounty-discovery
- 09:02 - select-daily-targets
- 09:03 - run-daily-pipeline


## 第14阶段：Bounty Scope 验证 + 人工审核门 (Bounty Scope Verifier + Human Review Gate)

为自动 bounty radar 增加目标真实性与可打性校验，避免每天选出看起来像 DeFi、但其实不在 bounty scope、不是官方 repo、或不值得研究的目标。

### 核心原则

- ✅ 只提高目标质量
- ❌ 不做 exploit
- ❌ 不做未授权扫描
- ❌ 不做攻击自动化
- ✅ 所有自动发现的 repo 在进入每日 top 3 前，必须经过 scope / relevance / official-ness 校验

### Relevance Rules 配置

**`configs/relevance_rules.json`**:

```json
{
  "deny_name_keywords": [
    "starter", "toolkit", "awesome", "docs", "example", 
    "template", "demo", "tutorial", "sdk"
  ],
  "prefer_name_keywords": [
    "vault", "bridge", "pool", "protocol", "core",
    "lending", "staking", "dex", "oracle"
  ],
  "deprioritize_if_fork": true,
  "auto_reject_if_archived": true
}
```

### Scope 验证流程

```
发现 repo → 验证 scope → 选择候选 → 人工批准 → 扫描
```

**Scope Status 四个等级**:

| 等级 | 分数要求 | 含义 | 处理 |
|------|---------|------|------|
| **verified** | official ≥ 80 | 高度可信的官方 repo | ✅ 自动批准 |
| **likely** | official ≥ 60 | 可能是官方 repo | ✅ 可以扫描 |
| **weak** | official ≥ 40 | 信号较弱 | 🔍 手动审核 |
| **reject** | official < 40 | 不可信 | ⏭️ 跳过 |

### 验证脚本

```bash
# 验证 bounty scope
python3 scripts/verify_bounty_scope.py --source github

# 查看验证结果
cat data/incoming/verified_targets_20260311.json | jq '.by_status'
```

### 自动拒绝的 Repo

以下类型的 repo 会被自动拒绝：

- **starter-pack** - 入门套件，不是主协议
- **toolkit** - 工具包，不是协议实现
- **awesome-list** - 资源列表
- **docs-only** - 仅文档
- **sdk-only** - 仅 SDK
- **mirror/fork** - 分叉仓库
- **archived** - 已归档
- **demo/tutorial** - 演示/教程

### 人工批准机制

```bash
# 默认模式：显示建议，不生成批准文件
python3 scripts/approve_daily_targets.py

# 交互式审核
python3 scripts/approve_daily_targets.py --review

# 自动批准（需要显式启用）
python3 scripts/approve_daily_targets.py --auto-approve --min-score 50
```

**批准流程**:
1. 查看 daily targets 候选
2. 评估 scope_status 和分数
3. 选择批准/跳过
4. 生成 approved_daily_targets.json

### Pipeline 安全控制

**`run_daily_pipeline.py`** 默认行为：
- 只扫描 approved_daily_targets.json 中的目标
- 如果没有批准文件，只打印候选，不自动扫描
- 需要 `--auto-approve` 参数才允许自动运行

### 新的评分公式

```
score = (bounty_max * 5) + (stars / 100) + (protocol_risk * 10) + recency_bonus
        + verified_bonus + official_bonus + relevance_bonus + fork_penalty

其中:
- verified_bonus: verified=+20, likely=+10, weak=0, reject=-50
- official_bonus: official_score / 100 * 15 (max 15)
- relevance_bonus: relevance_score / 100 * 10 (max 10)
- fork_penalty: -20 (如果是 fork)
```

### 两层评分体系

**第一层：资格门槛**
- scope_status = reject → 不进入候选
- official_score < 30 且不是 verified → 降权
- is_fork = true → 降权

**第二层：盈利排序**
- 通过资格门槛后，使用完整评分公式
- 高分者优先

### Telegram 报告增强

日报现在包含：
- ✅ scope_status (verified/likely/weak)
- ✅ official_score (官方性分数)
- ✅ relevance_score (相关性分数)
- ✅ 选择原因
- ✅ 为什么没选其他高分 repo

### 使用示例

```bash
# 1. 发现 bounty repos
python3 scripts/discover_bounties.py --source all

# 2. 验证 scope
python3 scripts/verify_bounty_scope.py

# 3. 选择候选
python3 scripts/select_daily_targets.py --top 3

# 4. 人工批准
python3 scripts/approve_daily_targets.py --review

# 5. 运行扫描（只跑批准的）
python3 scripts/run_daily_pipeline.py
```

### 今日验证结果示例

从 71 个 GitHub repos 中：

| 状态 | 数量 | 说明 |
|------|------|------|
| ❌ rejected | 6 | starter/toolkit/demo 等低质量 |
| 🟡 weak | 65 | 需要进一步验证 |
| ✅ scan 候选 | 0 | 当天没有 verified 级别的 |

**被拒绝的项目**:
- security-blockchains-toolkit (deny: toolkit)
- llmsmartaudittool (deny: tool)
- yearn-starter-pack (deny: starter)
- defi-liquidations-bot (deny: ui)

### 安全约束

Phase 14 严格遵守：
- ✅ 不新增 exploit 相关模块
- ✅ 不新增攻击自动化
- ✅ 不自动对未验证目标进行深度扫描
- ✅ 所有自动选择优先保证"目标是真、范围对、值得扫"



## README 备份隔离

### 问题背景

早期版本存在 README 备份路径混淆问题：
- 误将当前工作台的 README.md 备份为目标项目的 README
- 所有项目备份到同一位置，导致覆盖
- 没有校验机制区分工作台 README 和项目 README

### 解决方案

**1. 路径隔离**
```
data/readmes/
├── synthetix/
│   ├── README_20260311_174218.md
│   └── README_20260311_174218.json
├── uniswap-v3-core/
│   ├── README_20260311_174352.md
│   └── README_20260311_174352.json
└── openzeppelin-contracts/
    ├── README_20260311_174416.md
    └── README_20260311_174416.json
```

**2. 安全校验机制**

`scripts/backup_repo_readme.py` 实现以下保护：
- ✅ 拒绝备份工作台 README（检测路径是否为 /root/.openclaw/workspace/README.md）
- ✅ 拒绝备份当前目录 README（检测路径是否在工作台根目录）
- ✅ 必须提供 project 名和 repo_dir 或 repo_url
- ✅ 查找顺序：本地 README → 远程 raw README

**3. 备份方法**

| 方法 | 说明 |
|------|------|
| local | 从已克隆的 repo_dir 读取 README.md |
| remote | 从 GitHub raw 内容获取 |
| fallback_none | 找不到时返回错误，不回退 |

**4. 使用方式**

```bash
# 备份单个项目 README
python3 scripts/backup_repo_readme.py \
  --project synthetix \
  --repo-dir data/repos/synthetix \
  --repo-url https://github.com/synthetixio/synthetix

# 自动在 pipeline 中备份
python3 scripts/run_daily_pipeline.py
# clone 成功后自动调用备份脚本
```

**5. 验证备份正确性**

```bash
# 检查备份内容
cat data/readmes/synthetix/README_*.md | head -3
# 应显示 "# Synthetix" 而非 "# Kimi Claw Bounty Hunter"

# 检查元数据
cat data/readmes/synthetix/README_*.json
# 应包含 source_path 指向 repo 目录而非工作台
```

**6. 安全错误示例**

如果尝试备份工作台 README，会得到错误：
```
🚫 Security error:
REFUSING TO BACKUP WORKSPACE README FOR TARGET REPO
Project: test-fake
Detected workspace README at: ./README.md
This is likely a bug...
```

## Phase 15: Submission Draft Builder

为人工确认后的 finding 生成标准化 bounty submission 草稿，帮助更快提交 Sherlock / Code4rena / Immunefi 类报告。

### 安全约束

- ❌ 不做 exploit 自动化
- ❌ 不做攻击能力生成
- ✅ 只为人工确认后的 finding 生成草稿
- ✅ 所有 hypothesis 明确标注 "needs validation"
- ✅ 非 needs_review 状态显示警告

### 使用方式

```bash
python3 scripts/build_submission_draft.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001 \
  --notes "发现于跨链桥ETH转账函数，需验证重入保护"
```

### 输出模板结构

草稿模板包含以下字段：
- **Title**: Finding 标题
- **Severity (Draft)**: 草稿严重级别
- **Summary**: 简要描述
- **Affected File/Function**: 具体位置
- **Score Breakdown**: 评分来源解释
- **Root Cause Hypothesis**: [TO BE VALIDATED]
- **Attack Path Hypothesis**: [TO BE VALIDATED] 待验证的攻击场景
- **Required Validation**: 人工检查清单
- **Open Questions**: 待解答问题
- **Suggested Fix Direction**: 修复建议

### 关键安全机制

| 机制 | 作用 |
|------|------|
| **Hypothesis 标签** | 所有未验证内容标注 `[TO BE VALIDATED]` |
| **Observation 警告** | 非 needs_review 状态显示警告横幅 |
| **强制声明** | 底部必须声明 "DO NOT submit without full manual validation" |
| **验证清单** | Required Validation 强制人工检查项 |

### 草稿 vs 正式提交

| 草稿 (Draft) | 正式提交 |
|--------------|----------|
| 自动生成的假设 | 人工验证后的确认 |
| `[TO BE VALIDATED]` 标注 | 已验证的事实 |
| 理论攻击路径 | 可复现的 PoC |
| 待填写的占位符 | 完整的详细信息 |

## Phase 16: Manual Validation Workflow

将高分 finding 转成"人工验证工作流"，帮助判断一个 finding 是否值得提交 bounty。

### 核心原则

- ✅ 只做授权范围内的 bug bounty / contest 研究
- ❌ 不做攻击自动化
- ❌ 不做 exploit 生成
- ❌ 不做绕过
- ❌ 不做未授权测试
- ✅ 所有输出都服务于"人工验证"和"高质量报告准备"

### Triage ≠ 可提交 Finding

**重要区分**：
- **Triage** 是自动筛选，判断"是否值得人工看"
- **Validation** 是人工确认，判断"是否真的是漏洞"
- **Submission** 是最终报告，只有验证后才能提交

### 工作流概览

```
┌─────────────────┐
│  Triage Score   │
│  High (≥2000)   │
└────────┬────────┘
         ▼
┌─────────────────┐
│ Generate Draft  │
│  (Hypothesis)   │
└────────┬────────┘
         ▼
┌─────────────────┐
│Validation Check │
│    Checklist    │
└────────┬────────┘
         ▼
   ┌─────┴─────┐
   ▼           ▼
┌────────┐  ┌────────┐
│likely  │  │likely  │
│valid   │  │false   │
└───┬────┘  └────────┘
    │
    ▼
┌─────────────────┐
│  Final Report   │
│   Template      │
└────────┬────────┘
         ▼
┌─────────────────┐
│   Bounty        │
│   Submission    │
└─────────────────┘
```

### 1. 生成验证清单

```bash
python3 scripts/build_validation_checklist.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001 \
  --case-file data/cases/case_synthetix_WL-SYNTH-20260311_001.json
```

**输出内容**：
- Finding 标题、文件/函数/行号
- 为什么会被高分排序（评分解释）
- 需要人工确认的前置条件（scope、duplicate check）
- 需要查看的 modifier / access control
- 敏感操作检查（external call / transfer / mint / burn / bridge / oracle）
- 保护机制验证（nonReentrant、onlyOwner、pause、rate limit）
- 实际资金影响评估
- 现有逻辑缓解检查
- False positive 可能性分析
- **最终判断栏**：likely_valid / unclear / likely_false_positive

### 2. 更新验证结果

```bash
# 标记为有效
python3 scripts/update_validation_result.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001 \
  --status likely_valid \
  --notes "验证完成：外部调用后状态更新，存在重入风险"

# 标记为 false positive
python3 scripts/update_validation_result.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_002 \
  --status likely_false_positive \
  --notes "已有 nonReentrant 保护，Slither 误报"

# 标记为 duplicate
python3 scripts/update_validation_result.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_003 \
  --status duplicate \
  --reason "已在审计报告 #45 中报告"

# 标记为 out_of-scope
python3 scripts/update_validation_result.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_004 \
  --status out_of_scope \
  --reason "仅 mock 合约受影响"
```

### 3. 生成正式报告模板

**只有 `likely_valid` 的 case 才能生成**：

```bash
python3 scripts/build_final_report_template.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001 \
  --cases-file data/triage/synthetix_cases.json
```

**如果不是 likely_valid，会拒绝生成**：
```
❌ Cannot generate final report for status: observation
   Only 'likely_valid' cases can proceed to final report

   To proceed:
   1. Complete validation checklist
   2. Run: build_validation_checklist.py
   3. Update status to 'likely_valid' if confirmed
```

### 状态定义

| 状态 | 含义 | 后续动作 |
|------|------|----------|
| **likely_valid** | 人工验证确认是真实漏洞 | 可生成 final report，准备 PoC |
| **unclear** | 需要更多调查 | 继续研究，24h 后重新评估 |
| **likely_false_positive** | 误报或不可利用 | 记录到 noise registry，停止 |
| **duplicate** | 已报告过 | 停止，不提交 |
| **out_of_scope** | 超出范围 | 记录原因，停止 |

### Noise Registry

标记为 `likely_false_positive` 的 finding 会自动记录到：

```json
// data/triage/noise_registry.json
{
  "entries": [...],
  "patterns": {
    "reentrancy_false_positive": {
      "count": 5,
      "examples": [...]
    }
  }
}
```

用于未来改进自动过滤。

### Final Report vs Draft 的区别

| Draft (Phase 15) | Final Report (Phase 16) |
|------------------|-------------------------|
| 自动生成，假设性质 | 仅 likely_valid 可生成 |
| `[TO BE VALIDATED]` 标注 | 已验证的事实 |
| 通用模板 | 项目特定的详细模板 |
| 占位符 TODO | 必须填写的完整内容 |
| 任何状态都可生成 | 只有 likely_valid 可生成 |

### 什么时候该做什么

| 场景 | 动作 |
|------|------|
| Triage score ≥ 2000 | 生成 draft + validation checklist |
| 完成 validation checklist | update_validation_result.py |
| 标记为 likely_valid | build_final_report_template.py |
| 标记为 false_positive | 停止，记录到 noise registry |
| 标记为 duplicate | 停止，检查原始报告 |
| 标记为 out_of_scope | 停止，记录原因 |

### 完整流程示例

```bash
# 1. 发现高分 finding，生成草稿
python3 scripts/build_submission_draft.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001

# 2. 生成验证清单，逐项检查
python3 scripts/build_validation_checklist.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001 \
  --case-file data/cases/case_synthetix_WL-SYNTH-20260311_001.json

# 3. 完成检查后，更新状态
python3 scripts/update_validation_result.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001 \
  --status likely_valid \
  --notes "外部调用在状态更新前，无重入保护，确认可利用"

# 4. 生成正式报告模板
python3 scripts/build_final_report_template.py \
  --project synthetix \
  --case-id WL-SYNTH-20260311_001 \
  --cases-file data/triage/synthetix_cases.json

# 5. 填写报告，开发 PoC，提交 bounty
# ... 人工完成 ...
```


## Phase 17: Always-On Automation Hardening

确保 bounty radar 系统每天稳定自动运行、失败可见、状态可查。

### 核心目标

- ✅ 每天自动运行完整流程
- ✅ 失败时中断并告警
- ✅ 状态可追溯
- ✅ 一键健康检查

### 统一入口脚本

**`scripts/run_daily.sh`** - 按顺序执行所有步骤：

```bash
./scripts/run_daily.sh
```

执行步骤：
1. **Discover Bounties** - 发现新 repos
2. **Verify Bounty Scope** - 验证 repo 真实性
3. **Select Daily Targets** - 选择今日扫描目标
4. **Approve Daily Targets** - 批准目标（支持 auto-approve）
5. **Run Daily Pipeline** - 运行扫描和 triage
6. **Generate Daily Summary** - 生成日报
7. **Send Telegram** - 发送通知

### 日志系统

每天生成日志：`logs/daily_run_YYYYMMDD.log`

### 健康状态文件

`data/health/last_success.json` - 记录最后运行状态

### 失败告警

任一步失败时自动生成 failure report 并发送 Telegram 通知

### 系统巡检

```bash
python3 scripts/system_health_check.py
```

### 自动调度配置

```bash
# 安装 cron
crontab configs/crontab.example
```

### 故障排查

**今天 09:00 没跑？**

检查：
1. `crontab -l` - Cron 是否安装
2. `ps aux | grep cron` - 服务是否运行
3. `cat data/health/last_success.json` - 最后运行时间
4. `ls logs/daily_run_*.log` - 日志文件是否存在

**最可能原因：**
- Cron 未安装或配置错误
- 脚本使用了相对路径而非绝对路径
