# TRUTH_VERIFICATION

## Purpose
将所有 Creator Radar 输出分为"候选信号"和"已验证信号"，确保发布前事实可追溯。

## Core Principle
**Fast Signals 只负责发现，不负责定论。**

## Verification Standards

### VERIFIED_OPPORTUNITY 标准
必须同时满足：
- [x] 至少 1 个 Fast Signal
- [x] 至少 2 个独立验证来源
- [x] 至少 1 个官方或一手来源
- [x] 关键数字可复核
- [x] 没有时间戳冲突

## Verification Levels

### VERIFIED
**必须同时满足：**
- [x] 至少 2 个独立来源
- [x] 至少 1 个官方或一手来源
- [x] 关键数字可在官方源复核
- [x] 日期时间戳一致
- [x] 无明显冲突信息
- [x] **每个来源必须提供真实可访问 URL**
- [x] **URL 必须可访问（非搜索摘要）**

**发布权限**: ✅ 允许生成 Thread / Repo Radar / 确定事实内容

**注意**: 仅基于搜索摘要而无真实 URL 的信号自动降级为 PARTIALLY_VERIFIED

### PARTIALLY_VERIFIED
**必须满足：**
- [x] 至少 1 个可信来源
- [x] 无明显冲突信息
- [ ] 缺少一手源或无法完全复核数字

**发布权限**: ⚠️ 允许生成 "观察性内容"，必须加免责声明

### UNVERIFIED
**情况：**
- 仅有搜索结果或单一来源
- 无法找到验证来源
- 关键信息缺失

**发布权限**: ❌ 仅记录为 CANDIDATE_SIGNAL，不允许发布

### CONFLICTED
**情况：**
- 不同来源信息冲突
- 数字无法对齐
- 时间线矛盾

**发布权限**: ❌ 需人工调查，不允许自动发布

## Output Fields (Required)

### CLAIM
需要验证的具体事实陈述
- 示例："OpenClaw 在 GitHub 上有 210,000 stars"

### EVIDENCE_URL
**每个证据必须提供完整可访问链接**

**要求**:
- 必须是真实 URL，不是搜索摘要引用
- 必须可直接访问
- 必须包含协议 (https://)

**有效示例**:
- `https://x.com/sama/status/1891234567890`
- `https://github.com/openclaw/openclaw`
- `https://techcrunch.com/2026/02/15/openclaw-creator-joins-openai`
- `https://blog.openclaw.dev/future-announcement`

**无效示例**:
- ❌ `据 TechCrunch 报道...` (无 URL)
- ❌ `X 用户称...` (无 URL)
- ❌ `搜索摘要显示...` (无真实来源)
- ❌ `https://example.com/article` (无法访问/虚构)

**验证规则**:
- 如果 EVIDENCE_URL 缺失或无效 → 降级为 PARTIALLY_VERIFIED
- 如果无法访问 URL → 降级为 PARTIALLY_VERIFIED
- 如果仅提供搜索摘要 → 降级为 PARTIALLY_VERIFIED

### EVIDENCE_TYPE
证据类型
- **GitHub**: GitHub 官方仓库/发布
- **Official Blog**: 项目/公司官方博客
- **Official X**: 官方 X/Twitter 账号
- **Docs**: 官方文档
- **Website**: 官方网站
- **Secondary Source**: 第三方报道/分析

### PRIMARY_SOURCE
是否存在一手来源
- **true**: 有直接官方来源（GitHub/官网/官方账号）
- **false**: 仅有第三方报道

### TIME_CHECK
日期是否与当前时间一致
- **Consistent**: 时间线合理
- **Future Date**: 文章日期在未来（异常）
- **Conflicted**: 不同来源时间冲突
- **Unclear**: 时间信息不明确

### VERIFICATION_STATUS
验证状态
- **VERIFIED**: 完全验证
- **PARTIALLY_VERIFIED**: 部分验证
- **UNVERIFIED**: 未验证
- **CONFLICTED**: 来源冲突

## Auto-Downgrade Rules

### 降级为 PARTIALLY_VERIFIED 的情况

1. **无法获取真实可访问 URL**
   - 仅有搜索摘要，无真实来源链接
   - URL 无法访问或返回 404
   - 仅引用 "据报道" 而无具体链接

2. **缺少一手源但有多方报道**
   - 多个可信媒体报道但无官方确认
   - 行业分析师/专家观点
   - 社区讨论热度高但官方未表态

3. **数字无法完全复核**
   - 声称数据但无法在官方源确认
   - 统计口径不一致

### 降级为 UNVERIFIED 的情况

1. **只有搜索结果，没有一手源**
   - 仅有第三方博客/新闻，无官方 GitHub/官网确认

2. **日期异常或未来时间戳**
   - 文章日期在未来（如 2026-12-31 实际为 2026-03-10）
   - 时间逻辑冲突（如"昨天发布"但文章日期为一周前）

3. **数字无法在官方源复核**
   - 声称"210K stars"但 GitHub 实际显示 50K
   - 融资额、用户数等关键数字无官方确认

4. **无法找到验证来源**
   - 搜索无结果
   - 链接失效
   - 原始内容已删除

### 降级为 CONFLICTED 的情况

1. **不同来源相互冲突**
   - 来源 A 说"创始人加入 OpenAI"
   - 来源 B 说"创始人否认加入 OpenAI"

## Conflict Detection

如果存在明显冲突，标记为 **CONFLICTED_CLAIM**：

```
CLAIM: OpenClaw 创始人加入 OpenAI
Source A: 报道称已加入 (某科技媒体)
Source B: 创始人 X 账号称仍在独立运作
Result: CONFLICTED_CLAIM → 需人工调查
```

## Publishing Rules

### VERIFIED Status (Full Publish)
**必须满足**:
- ✅ VERIFICATION_STATUS == VERIFIED
- ✅ PRIMARY_SOURCE == true
- ✅ TIME_CHECK == Consistent
- ✅ **EVIDENCE_URL 存在且可访问**
- ✅ Key numbers confirmed from primary source
- ✅ No conflicting claims

**权限**: 允许生成可发布内容，可作为确定事实陈述

### PARTIALLY_VERIFIED Status (Analysis Only)
**情况**:
- ⚠️ VERIFICATION_STATUS == PARTIALLY_VERIFIED
- ⚠️ EVIDENCE_URL 缺失或无法访问
- ⚠️ 仅有搜索摘要或多方报道但无官方确认

**权限**:
- ⚠️ 允许生成 "观察性内容"
- ⚠️ 必须加免责声明：
  - "据报道称..."
  - "尚未完全验证..."
  - "社区流传..."
  - "需进一步确认..."
- ❌ 不得作为确定事实陈述

### UNVERIFIED / CONFLICTED Status (No Publish)
**情况**:
- ❌ VERIFICATION_STATUS == UNVERIFIED
- ❌ VERIFICATION_STATUS == CONFLICTED
- ❌ 无任何有效来源
- ❌ 来源间存在矛盾

**权限**:
- ❌ 不允许发布
- ❌ 仅记录为 CANDIDATE_SIGNAL
- ❌ 需人工调查后重新评估

## Verification Workflow

```
Creator Radar Pipeline v5 (with Truth Verification)

Radar Scan
    ↓
Trend Analytics
    ↓
Truth Verification (NEW)
    ├── Check Primary Source
    ├── Verify Numbers
    ├── Time Check
    └── Cross-Reference Sources
    ↓
Signal Verification
    ↓
Signal Scoring
    ↓
Content Generation (with status filter)
    ↓
Builder Engine
    ↓
Dashboard
```

## Example Output

### VERIFIED Example
```yaml
CLAIM: "OpenClaw 是一个本地 AI 助手项目"
SIGNAL_SOURCE: X Search
VERIFICATION_SOURCE: GitHub Repository
PRIMARY_SOURCE_PRESENT: true
EVIDENCE_LINK: https://github.com/openclaw/openclaw
EVIDENCE_TYPE: GitHub
TIME_CHECK: Consistent
VERIFICATION_STATUS: VERIFIED
CONFIDENCE_SCORE: 95
```

### UNVERIFIED Example
```yaml
CLAIM: "OpenClaw 达到 210K stars"
SIGNAL_SOURCE: X Search
VERIFICATION_SOURCE: 某科技博客
PRIMARY_SOURCE_PRESENT: false
EVIDENCE_LINK: https://example-blog.com/openclaw
EVIDENCE_TYPE: Secondary Source
TIME_CHECK: Future Date (article dated 2026-12-31)
VERIFICATION_STATUS: UNVERIFIED
CONFIDENCE_SCORE: 30
Notes: GitHub 实际显示 45K stars，文章日期在未来
```

### CONFLICTED Example
```yaml
CLAIM: "OpenClaw 创始人加入 OpenAI"
SIGNAL_SOURCE: X Trending
VERIFICATION_SOURCE_A: TechCrunch 报道
VERIFICATION_SOURCE_B: 创始人 X 账号否认
PRIMARY_SOURCE_PRESENT: false
EVIDENCE_TYPE: Secondary Source vs Primary Source
TIME_CHECK: Conflicted
VERIFICATION_STATUS: CONFLICTED
CONFIDENCE_SCORE: 20
Notes: 媒体报道与创始人声明矛盾，需人工核实
```

## Quality Gates

### Before Publishing
- [ ] VERIFICATION_STATUS == VERIFIED
- [ ] PRIMARY_SOURCE == true
- [ ] TIME_CHECK == Consistent
- [ ] **EVIDENCE_URL 存在且可访问**
- [ ] **至少 2 个独立来源提供真实 URL**
- [ ] Key numbers confirmed from primary source
- [ ] No conflicting claims

### Verification Checklist
| 检查项 | 要求 | 状态 |
|--------|------|------|
| 来源数量 | ≥2 独立来源 | ☐ |
| 官方来源 | ≥1 官方/一手源 | ☐ |
| URL 完整性 | 所有来源提供真实 URL | ☐ |
| URL 可访问 | 链接可直接访问 | ☐ |
| 时间一致性 | 无未来日期/冲突 | ☐ |
| 数字可复核 | 关键数据可验证 | ☐ |
| 无冲突 | 各来源信息一致 | ☐ |

### If UNVERIFIED
- [ ] Content marked as "Rumor/Analysis"
- [ ] Disclaimer added
- [ ] Not promoted as fact
- [ ] Flagged for re-verification

## Source Fetch Layer

### Purpose
确保所有验证基于**真实可访问来源**，而非搜索摘要。

### Rule
**搜索摘要 ≠ 证据**

搜索工具返回的摘要仅用于**信号发现**，不能作为验证依据。
真实验证必须基于**直接访问来源**获取的原始内容。

### Workflow
```
Signal Discovery (Search)
    ↓
Source Identification
    ↓
Direct URL Fetch (Source Fetch Layer)
    ↓
Content Verification
    ↓
Truth Verification
```

### Evidence Requirements

| 来源类型 | 必须提供 | 示例 |
|----------|----------|------|
| X/Twitter | 推文链接 | https://x.com/sama/status/123... |
| GitHub | 仓库/Release 链接 | https://github.com/org/repo |
| 官方博客 | 文章链接 | https://blog.company.com/post |
| 新闻报道 | 原文链接 | https://techcrunch.com/... |
| 文档 | 文档页面 | https://docs.project.com/... |

### Invalid Sources
❌ 搜索摘要引用
❌ "据报道" 无链接
❌ 无法访问的链接
❌ 社交媒体截图（无原帖链接）
❌ 论坛帖子（无 permalink）
