# AGENTS

## 系统架构

```
┌───────────────────────────────────────┐
│      Kimi Claw Bounty Hunter          │
│         (Orchestrator)                │
└──────────────┬────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
    ▼          ▼          ▼          ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│ Hunter │ │ Loader │ │Analyst │ │Messenger│
│        │ │        │ │        │ │         │
└────────┘ └────────┘ └────────┘ └────────┘
```

## 子代理定义

### Hunter（目标收集）

**职责**:
- 从 bounty 平台抓取公开目标
- 收集 audit contest 信息
- 提取 repo URL、赏金范围、截止日期
- 输出标准化目标列表到 data/incoming/

**输入**: configs/sources.json
**输出**: data/incoming/targets_YYYY-MM-DD.json

**触发条件**:
- 手动运行
- 定时任务（每日一次）
- 新项目发布时

---

### Loader（源码整理）

**职责**:
- 克隆目标 repo 到 data/repos/
- 整理目录结构
- 识别核心合约文件（非 test/script/dep）
- 生成 repo 摘要（协议类型、核心模块、敏感文件）

**输入**: data/incoming/targets.json
**输出**: data/repos/<project>/ + data/repos/<project>_summary.json

**触发条件**:
- Hunter 发现新目标后
- 手动指定 repo

---

### Analyst（结果分析）

**职责**:
- 读取扫描工具输出（Slither/Mythril 等）
- 按 triage 规则筛选 finding
- 生成结构化摘要（最多3条优先复查项）
- 标记置信度和下一步

**输入**: data/scans/<project>_scan.json
**输出**: data/triage/<project>_triage.json + data/cases/

**触发条件**:
- Loader 完成 repo 整理后
- 有新的扫描结果时

---

### Messenger（通知发送）

**职责**:
- 读取 triage 结果
- 格式化低噪音 Telegram 消息
- 发送提醒
- 控制频率，避免重复

**输入**: data/triage/<project>_triage.json
**输出**: Telegram 消息 + 发送记录

**触发条件**:
- Analyst 生成新的 candidate/needs review 时
- 定时摘要（每日一次）

## 执行顺序

```
Hunter → Loader → Analyst → Messenger → Case Update
```

1. **Hunter** 发现新目标
2. **Loader** 拉取并整理 repo
3. **Analyst** 分析扫描结果，生成 triage
4. **Messenger** 发送 Telegram 提醒
5. **Case Update** 创建/更新 case 状态

## 人工介入点

- Hunter 后：确认目标优先级
- Loader 后：确认核心文件识别是否正确
- Analyst 后：人工复查 candidate finding
- Messenger 后：根据提醒进行深度分析
- Case Update 后：最终提交或关闭 case
