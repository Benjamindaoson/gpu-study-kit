# GPU Study Kit

[English](README.md) · **简体中文**

用同一份只读快照规划 GPU 实验，在多个 Codex 窗口区分研究会话，比较完成时间和 GPU 卡时。数据过期或证据不足时，工具会将相关设备排除在候选列表之外。

Python 命令行工具仅依赖标准库，离线读取 JSON 文件或内置演示并输出摘要。[Codex 技能](skills/gpu-study-kit/SKILL.md) 负责指导实验规划。使用这两个组件不会获得 GPU 使用权。

## 快速开始

在 macOS 或 Linux 终端准备 Git 和 Python 3.10 及以上版本。演示无需 GPU、驱动、集群账号或后台服务。

```sh
git clone https://github.com/Benjamindaoson/gpu-study-kit.git
cd gpu-study-kit
python3 -B skills/gpu-study-kit/scripts/compute.py --demo --project paper-a --thread trial-a
```

演示会显示 **4 张观测卡、0 张候选卡**。这是预期行为，合成数据不能证明设备当前可用。

```json
{
  "project_id": "paper-a",
  "conversation_id": "trial-a",
  "snapshot_id": "62208f59658947325227",
  "source": "SIMULATED",
  "timestamp": 1700000000,
  "fresh": false,
  "observed": 4,
  "candidates_only": [],
  "assignment_enabled": false
}
```

## 安装到 Codex

在仓库根目录执行以下命令。脚本会跳过已有的同名技能，避免覆盖个人修改。

```sh
dest="$HOME/.agents/skills/gpu-study-kit"
mkdir -p "$HOME/.agents/skills"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  echo "已存在同名技能，请先检查再更新。"
else
  cp -R skills/gpu-study-kit "$dest"
fi
```

新开一个 Codex 会话，输入 `$gpu-study-kit`。如果未识别，请确认 `$HOME/.agents/skills/gpu-study-kit/SKILL.md` 存在，再重启 Codex。单独使用命令行工具可以跳过安装步骤。

## 使用案例

### 比较实验完成时间与卡时

将下面的需求发给 Codex。

> 用 $gpu-study-kit 比较三种方法，每种跑五个随机种子。假设共有四张 GPU，每次实验占一张卡、耗时 40 分钟。保留全部 15 次实验，比较串行与四路并行。列明假设，只规划，不提交。

| 方案 | 批次 | 预计耗时 | GPU 卡时 |
|---|---:|---:|---:|
| 串行 | 15 | 10 小时 | 10 |
| 四路并行 | 4 | 2 小时 40 分钟 | 10 |

两种方案都消耗 15 × 40 卡分钟，并行最后一批只用三张卡。上述数字来自算术估算，未计排队、启动、资源争用和闲置预留计费。

### 两个窗口共享一份观测

在同一份仓库的两个窗口分别执行一条命令。[示例文件](examples/snapshot.json) 仅含合成数据。

```sh
python3 -B skills/gpu-study-kit/scripts/compute.py --snapshot examples/snapshot.json --project paper-a --thread baseline
python3 -B skills/gpu-study-kit/scripts/compute.py --snapshot examples/snapshot.json --project paper-a --thread ablation
```

两份结果的 `snapshot_id` 应相同，`conversation_id` 应不同。跨工作树使用相同的项目编号。省略 `--project` 时，工具根据当前工作目录生成编号。若环境中没有 `CODEX_THREAD_ID`，请显式指定 `--thread`。编号长度为 1 至 48 个字符，可用英文字母、数字、下划线和连字符。

### 读取获准使用的本地快照

```sh
python3 -B skills/gpu-study-kit/scripts/compute.py --snapshot "$HOME/gpu-snapshot.json" --project paper-a --thread review
```

请先在上述路径准备可信采集端导出的快照。不要把真实快照提交到 Git。若两个窗口得到不同快照编号，先对比时间戳，并使用同一授权来源刷新。

## 快照格式

| 字段 | 成为候选的条件 |
|---|---|
| `source`、`timestamp` | 来源为 `REAL`，时间为 Unix 秒，距当前 0 至 60 秒 |
| `gpus[].node`、`index` | 节点名非空，卡号为非负整数，两者组合唯一 |
| 每张卡的 `memory_used_mib`、`util_pct`、`processes` | 三项均为数字 0 |
| 每张卡的 `scheduler`、`reserved` | 分别为 `"idle"` 和 JSON 布尔值 `false` |

候选项形如 `["worker-a", 0]`。缺少活动证据的卡会被排除，重复的设备标识会使整份输入无效。空列表也可能表示数据过期或信息不足。请检查采集端时钟和时间戳单位，不要把演示数据改标为真实数据。

## 能力边界与测试

- 命令行工具信任输入文件声明的来源，不验证签名，不连接集群、不上传数据、不运行训练。
- 会话编号用于区分输出。实验持久化、访问隔离与可选 MCP 工具由另行配置的平台提供。
- 计划不会预留 GPU。不同窗口可能推荐同一张卡，执行前必须复核状态，由获授权的调度器统一分配。
- 在仓库根目录运行 `python3 -B -m unittest discover -s tests` 即可执行合成测试。
