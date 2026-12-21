# GPU Study Kit

**English** · [简体中文](README.zh-CN.md)

Plan GPU experiments in Codex using a shared, read-only snapshot. Compare elapsed time with GPU-hours, give each research session a distinct identity, and see when the evidence is too old to use.

The Python CLI runs offline with the standard library. It reads a JSON file or a built-in demo and prints a summary. The [Codex skill](skills/gpu-study-kit/SKILL.md) guides experiment planning. Neither component grants access to a GPU.

[Quick start](#quick-start) · [Install in Codex](#install-in-codex) · [Examples](#examples) · [Snapshot format](#snapshot-format) · [中文教程](README.zh-CN.md)

## Quick start

Use Git and Python 3.10+ in a macOS or Linux shell. The demo needs no GPU, driver, account, or running service.

```sh
git clone https://github.com/Benjamindaoson/gpu-study-kit.git
cd gpu-study-kit
python3 -B skills/gpu-study-kit/scripts/compute.py --demo --project paper-a --thread trial-a
```

The demo deliberately returns **four observed devices and zero candidates**. Its source is synthetic, so it cannot establish availability.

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

## Install in Codex

From the repository root, copy the skill into your user skills directory. This skips existing installations.

```sh
dest="$HOME/.agents/skills/gpu-study-kit"
mkdir -p "$HOME/.agents/skills"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  echo "Existing installation found. Review it before updating."
else
  cp -R skills/gpu-study-kit "$dest"
fi
```

Start a new Codex session and mention `$gpu-study-kit`. If the skill is missing, check that `$HOME/.agents/skills/gpu-study-kit/SKILL.md` exists and restart Codex. The CLI also works without installing the skill.

## Examples

### Compare two experiment plans

Paste this into Codex, outside the shell.

> Use $gpu-study-kit to compare three methods across five seeds. Assume four GPUs, one GPU per run, and 40 minutes per run. Compare sequential execution with four parallel runs. Keep all 15 runs. Show assumptions and do not submit jobs.

| Plan | Waves | Elapsed time | GPU-hours |
|---|---:|---:|---:|
| Sequential | 15 | 10 h | 10 |
| Four in parallel | 4 | 2 h 40 min | 10 |

These are arithmetic estimates. Both plans consume 15 × 40 GPU-minutes. The final parallel wave uses three GPUs. Queueing, startup, contention, and billing for idle reservations are excluded.

### Share an observation between windows

Run one command per window from the same checkout. The [sample file](examples/snapshot.json) is synthetic.

```sh
python3 -B skills/gpu-study-kit/scripts/compute.py --snapshot examples/snapshot.json --project paper-a --thread baseline
python3 -B skills/gpu-study-kit/scripts/compute.py --snapshot examples/snapshot.json --project paper-a --thread ablation
```

Compare the two outputs. The same input produces the same `snapshot_id` while `conversation_id` differs. Set a stable project ID across worktrees. If omitted, the CLI derives one from the working directory. Pass `--thread` outside Codex unless `CODEX_THREAD_ID` is available. IDs accept 1–48 ASCII letters, digits, underscores, or hyphens.

### Inspect an approved local snapshot

```sh
python3 -B skills/gpu-study-kit/scripts/compute.py --snapshot "$HOME/gpu-snapshot.json" --project paper-a --thread review
```

Provide your own trusted export at that path. Keep real snapshots out of Git. If two windows see different snapshot IDs, compare their timestamps and refresh from the same authorized source before planning.

## Snapshot format

| Field | Required for candidacy |
|---|---|
| `source`, `timestamp` | Exactly `REAL` and a Unix time in seconds, from 0 to 60 seconds old |
| `gpus[].node`, `index` | Nonempty node name and nonnegative integer index, unique as a pair |
| `memory_used_mib`, `util_pct`, `processes` on each GPU | All three must be numeric zero |
| `scheduler`, `reserved` on each GPU | Exactly `"idle"` and JSON `false` |

A candidate appears as `["worker-a", 0]`. Missing activity evidence excludes the device. Duplicate identities invalidate the input. An empty list can mean stale or incomplete data as well as busy devices. Check the source clock and export units before interpreting a result. Never relabel demo data as real.

## Scope and verification

- The CLI trusts the supplied source label. It does not verify provenance, contact a cluster, upload data, or run training.
- Session IDs label output. They do not enforce isolation or persist experiments. A separately configured platform can provide storage, access control, or optional MCP tools.
- Planning does not reserve devices. Recheck capacity and use the authorized scheduler for allocation. Two plans may name the same candidate.
- Run the synthetic test suite from the repository root with `python3 -B -m unittest discover -s tests`.
