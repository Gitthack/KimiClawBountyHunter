# Telegram Alert 模板

## 格式要求

简短、稳、可读。使用 emoji 标记优先级。

## 模板

```
🎯 [项目名称] | [来源]

📍 [标题]
位置: [文件:行号]
置信度: [needs_review/candidate]

🔍 [一句话原因]

➡️ [下一步建议]

---
⏰ [时间戳]
```

## 优先级标记

- 🔴 needs_review（明显可疑，建议优先复查）
- 🟡 candidate（可能是问题，需要复查）
- ⚪ observation（不发送 Telegram，仅记录）

## 长度限制

- 单条消息 < 400 字符
- 超过则拆分为多条或使用省略号

## 示例

```
🎯 Example Protocol | Slither

📍 Vault.withdraw() 缺少访问控制
位置: contracts/Vault.sol:45
置信度: needs_review

🔍 函数允许任何人提取资金，无权限检查

➡️ 确认是设计如此还是遗漏

---
⏰ 2026-03-10 10:00 UTC
```

## 当前 Finding

[FINDING_INFO]

请按上述格式生成消息。
