# MEMORY

## 长期有效信息

### 关注平台

| 平台 | 类型 | 优先级 | 备注 |
|------|------|--------|------|
| Immunefi | Bounty | High | 高赏金，复杂项目 |
| Code4rena | Contest | High | 公开 contest，规则清晰 |
| Sherlock | Contest | High | 快速 contest |
| Cantina | Contest | Medium | 新兴平台 |
| Hats Finance | Bounty | Medium | 去中心化 bounty |

### 偏好协议类型

1. **DeFi 协议** - DEX、借贷、衍生品
2. **跨链桥** - 锁仓量大，漏洞影响大
3. **再质押协议** - EigenLayer 生态
4. **治理合约** - 权限复杂，容易出错

### 常见噪音类型（需过滤）

- Slither "dead code" 警告
- 对 OpenZeppelin 标准合约的误报
- 测试文件的扫描结果
- 依赖库的警告（node_modules/lib）
- 纯风格问题（命名、注释）
- 已知可接受的模式（如 reentrancy guard 的 warning）

### Telegram 提醒偏好

- **频率**: 每日摘要 + 实时高优先级
- **安静时段**: 23:00-09:00 (UTC+8)
- **格式**: 结构化，使用 emoji 标记优先级
- **去重**: 同一项目 24h 内不重复提醒

### Case 状态流转规则

```
[发现] → candidate → [复查中] → needs_review
                      ↓
              [确认] → confirmed
              [误报] → false_positive
              [监控] → monitoring
              [关闭] → closed
```

### 历史有效发现

[编辑填写 - 记录过去确认有效的 pattern]

### 常用参考链接

- [Immunefi 漏洞严重性矩阵](https://immunefi.com/severity-updated/)
- [Code4rena 判断标准](https://docs.code4rena.com/awarding/judging-criteria)
- [SWC Registry](https://swcregistry.io/)
