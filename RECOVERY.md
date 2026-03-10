# RECOVERY

## Purpose
当 Agent Workspace 丢失或损坏时，从 GitHub 快速恢复系统。

## Recovery Steps

### 1. Clone Repository
```bash
git clone https://github.com/Gitthack/KingsMemoryOS.git
cd KingsMemoryOS
```

### 2. Verify Core Files
确保以下文件存在：
- SOUL.md
- USER.md
- IDENTITY.md
- SYSTEM.md
- TOOLS.md
- MISSION.md
- TASKS.md
- MEMORY.md
- AGENTS.md
- HEARTBEAT.md
- SIGNALS.md

### 3. Load Boot Sequence
按顺序读取核心文件：
```
1. SOUL.md      → Core personality, thinking style
2. USER.md      → User profile, preferences, goals
3. IDENTITY.md  → Agent role and responsibilities
4. SYSTEM.md    → Architecture and core files list
5. TOOLS.md     → Available tools and rules
6. MISSION.md   → Strategic objectives
7. TASKS.md     → Active task queue
8. MEMORY.md    → Long-term memory
9. AGENTS.md    → Agent router and execution flow
10. skills/*     → Skill modules
11. memory/*     -> Daily logs
12. agents/*     -> Agent definitions
```

### 4. Verify Recovery Success

Check file structure:
```bash
ls -la *.md
ls -la skills/
ls -la agents/
ls -la memory/
```

Check git status:
```bash
git status
git log --oneline -3
```

Check backup script:
```bash
ls -la backup.sh
cat backup.sh
```

### 5. Post-Recovery Actions

1. Run system health check:
   - Read HEARTBEAT.md
   - Check memory/ for today's log
   - Review TASKS.md for pending items

2. Test backup system:
   ```bash
   ./backup.sh
   ```

3. Update memory with recovery event:
   - Create/update memory/YYYY-MM-DD.md
   - Record recovery timestamp

## Quick Checklist

- [ ] Repository cloned
- [ ] All core .md files present
- [ ] skills/ directory populated
- [ ] agents/ directory populated
- [ ] memory/ directory exists
- [ ] backup.sh exists and executable
- [ ] Git remote configured
- [ ] Latest commit synced

## Emergency Contacts

GitHub Repo: https://github.com/Gitthack/KingsMemoryOS
Backup Script: ./backup.sh (auto-commits and pushes)

## Recovery Complete When

All core files loaded
Git status shows clean worktree
backup.sh runs without error
HEARTBEAT_OK returned
