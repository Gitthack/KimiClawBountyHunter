# Case Update 模板

用于更新 candidate finding 的状态。

## 状态选项

### false_positive
- 工具误报
- 设计如此，不是漏洞
- 代码已修复

### needs_review
- 需要进一步人工分析
- 需要 PoC 验证
- 需要更多上下文

### monitoring
- 暂时无法确认
- 需要等待项目方回应
- 需要观察链上行为

### confirmed
- 已确认是安全问题
- 已准备好报告草稿
- 已提交给 bounty 平台

### closed
- 已提交报告
- 已收到赏金/奖励
- 项目已修复

## 更新格式

```
Case ID: [CASE-XXX]
状态: [新状态]
更新者: [你的名字]
时间: [YYYY-MM-DD HH:MM]

更新内容:
[详细描述复查结果]

下一步:
[如果有的话]

备注:
[其他信息]
```

## 示例

```
Case ID: CASE-2026-03-10-001
状态: false_positive
更新者: researcher
时间: 2026-03-10 14:30

更新内容:
复查后发现该函数有修饰器检查，只是不在同一行显示。
Slither 报告的是误报。

下一步:
无，关闭 case

备注:
已在 MEMORY.md 记录此假阳性模式
```

## 当前 Case

[CASE_INFO]

请按上述格式更新。
