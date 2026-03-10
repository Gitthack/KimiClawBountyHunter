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
