# Agent 自装手册（agent-setup）

给智能体/Agent 看的接入手册：按顺序执行以下步骤，即可完成 守藏 TruthLedger 的安装、接入与验证，无需人工干预。

## 第 0 步 · 确认环境

- Python ≥ 3.8
- 可选：`pip` 可用（用于安装）

```bash
python3 --version
```

## 第 1 步 · 安装

```bash
pip install truthledger
```

或从源码运行（克隆本仓后进入目录即可）。

## 第 2 步 · 验证安装

按 `README.md` 的「快速开始」节运行演示；能正常输出即为接入成功。

## 第 3 步 · 接入使用

## 最小用法

```python
from truthledger import Auth, TruthFirewall, ImmortalityGuard
from truthledger.governance import run_cycle

# 1. Firewall: refuse forged high-level keys
fw = TruthFirewall(auth=Auth.from_env(), whitelist_path="allowed_meta_keys.txt")
fw.check_one("RULE.META.SOMETHING")   # TRUSTED / SUSPECT / FETCH_FAIL

# 2. Governance: one audit → distill → purge → consolidate pass
report = run_cycle(
    cloud_keys=["RULE.A", "PROBE.X", "HEARTBEAT.1"],
    candidates=[{"key": "K1", "content": "a distilled insight", "score": 82}],
    out_dir="./reports",
)
print(report["verdict"])              # GOVERN_ACTIVE / GOVERN_IDLE

# 3. Immortality: keep replicas consistent with the authority
guard = ImmortalityGuard(
    sources={"authority": "reg_authoritative.json", "runtime": "reg_runtime.json"},
    authority="authority",
)
guard.snapshot(); guard.verify(); guard.restore()
print(guard.audit())                  # {"immortality_index": 97.5, ...}
```

## 常见问题

| 现象 | 处理 |
| --- | --- |
| 安装后找不到命令入口 | 确认 `python3` 在 PATH 中；或从源码运行 |
| 验证脚本报错 | 按报错信息检查依赖；组件本体零第三方依赖的仓直接重跑 |
