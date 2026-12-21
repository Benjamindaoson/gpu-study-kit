# GPU Study Kit

一个用于 Codex 的 GPU 实验规划技能。多个窗口可以复用同一份只读观测，分别维护实验身份。默认离线运行，无需集群账号或 Python 第三方依赖。

## 安装与试用

需要 Python 3.10+。在仓库根目录执行以下命令。若已有同名技能，先检查已有版本。

```sh
mkdir -p "$HOME/.agents/skills"
test ! -e "$HOME/.agents/skills/gpu-study-kit" && cp -R skills/gpu-study-kit "$HOME/.agents/skills/"
python3 -B skills/gpu-study-kit/scripts/compute.py --demo --thread trial-a
python3 -B -m unittest discover -s tests
```

在新会话中试试「用 $gpu-study-kit 比较三种微调策略各跑五个种子的最快方案和最低卡时方案，先做离线规划。」

## 接入自己的快照

```sh
python3 -B skills/gpu-study-kit/scripts/compute.py --snapshot /path/to/snapshot.json --project study-a --thread trial-b
```

输入示例使用合成数据。真实只读观测需要受信任的采集端提供 Unix 秒时间戳和逐卡状态。建议原子替换快照文件。工具默认以 60 秒为新鲜度上限。

```json
{"source":"SIMULATED","timestamp":1700000000,"gpus":[{"node":"worker-a","index":0,"memory_used_mib":0,"util_pct":0,"processes":0,"scheduler":"idle","reserved":false}]}
```

只有 REAL 且新鲜、证据完整的空闲卡才会列为候选。来源标签由提供方声明，工具不验证签名。项目与会话标识用于区分记录，访问控制由外部平台负责。客户端不会登录服务器、锁卡、提交作业或上传数据。可选 MCP 工作流见 [Skill](skills/gpu-study-kit/SKILL.md)。
