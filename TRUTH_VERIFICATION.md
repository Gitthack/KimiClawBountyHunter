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

### Signal Status

| Status | Description | Publish Permission |
|--------|-------------|-------------------|
| **VERIFIED_OPPORTUNITY** | 满足所有验证标准 | ✅ 可发布确定事实 |
| **CANDIDATE_SIGNAL** | 有待验证的候选 | ⚠️ 需进一步验证 |
| **UNVERIFIED_SIGNAL** | 无法验证或缺乏一手源 | ❌ 不得作为事实发布 |
| **ANALYSIS_ONLY** | 仅适合分析，不适合作为事实 | ❌ 仅限观察性内容 |
| **CONFLICTED_CLAIM** | 来源间存在矛盾 | ❌ 需人工调查 |

## Output Fields

### Required Fields

**CLAIM**
- 需要验证的具体事实陈述
- 示例："OpenClaw 在 GitHub 上有 210,000 stars"

**SIGNAL_SOURCE**
- Fast signal 来源
- 示例：X Search / Grok / Telegram

**VERIFICATION_SOURCE**
- 用于验证的来源
- 示例：GitHub 官方页面 / 官方博客

**PRIMARY_SOURCE_PRESENT**
- 是否存在官方一手源
- 布尔值：true / false

**EVIDENCE_LINK**
- 直接证据链接
- 示例：https://github.com/openclaw/openclaw

**EVIDENCE_TYPE**
- 证据类型
- 选项：GitHub / Official Blog / Official X / Docs / Website / Secondary Source

**TIME_CHECK**
- 日期验证结果
- 选项：Consistent / Future Date / Conflicted / Unclear

**VERIFICATION_STATUS**
- 验证状态
- 选项：VERIFIED / UNVERIFIED / CONFLICTED

**CONFIDENCE_SCORE**
- 置信度评分 (0-100)
- 基于验证强度

## Auto-Downgrade Rules

自动降级为 **UNVERIFIED_SIGNAL** 的情况：

1. **只有搜索结果，没有一手源**
   - 仅有第三方博客/新闻，无官方 GitHub/官网确认

2. **日期异常或未来时间戳**
   - 文章日期在未来（如 2026-12-31 实际为 2026-03-10）
   - 时间逻辑冲突（如"昨天发布"但文章日期为一周前）

3. **数字无法在官方源复核**
   - 声称"210K stars"但 GitHub 实际显示 50K
   - 融资额、用户数等关键数字无官方确认

4. **不同来源相互冲突**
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

### VERIFIED Status
- ✅ 允许生成可发布内容
- ✅ 可作为确定事实陈述
- ✅ 适合深度分析和推荐

### UNVERIFIED / CONFLICTED Status
- ❌ 不得写成确定事实
- ⚠️ 只允许生成"观察性内容"
- ⚠️ 必须加免责声明：
  - "据报道称..."
  - "尚未完全验证..."
  - "社区流传..."
  - "需进一步确认..."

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
- [ ] PRIMARY_SOURCE_PRESENT == true
- [ ] TIME_CHECK == Consistent
- [ ] Key numbers confirmed from primary source
- [ ] No conflicting claims

### If UNVERIFIED
- [ ] Content marked as "Rumor/Analysis"
- [ ] Disclaimer added
- [ ] Not promoted as fact
- [ ] Flagged for re-verification

## Success Metrics

- Verification accuracy rate
- False claim prevention rate
- Time to verify new signals
- User trust score
