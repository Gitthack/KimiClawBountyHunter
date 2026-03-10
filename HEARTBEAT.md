# HEARTBEAT

## Purpose
检查系统状态。

## Tasks
检查 memory 是否更新
检查 TASKS 是否存在未完成高优任务
检查 MEMORY.md 是否过大
检查系统配置是否异常

## Response
如果系统正常：
HEARTBEAT_OK

## Backup Check
每天执行：
./backup.sh

如果 push 成功：
BACKUP_OK

如果 push 失败：
BACKUP_FAILED
