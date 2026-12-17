---
name: TruthLedger
description: 数据溯源与防篡改审计台账：来源白名单、全程留痕、篡改即断链
---

# 守藏 TruthLedger

当需要数据溯源与防篡改审计台账相关能力时使用（智能体治理、智能体安全、权限管控、数据溯源）。

## 用法

```bash
pip install truthledger
# 见 README 快速开始
```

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

详细接入手册见 `docs/agent-setup.md`。
