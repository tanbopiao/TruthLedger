# TruthLedger

[![PyPI version](https://img.shields.io/pypi/v/truthledger.svg)](https://pypi.org/project/truthledger/)
[![Downloads](https://img.shields.io/pypi/dm/truthledger.svg)](https://pypistats.org/packages/truthledger)
[![License](https://img.shields.io/pypi/l/truthledger.svg)](https://pypi.org/project/truthledger/)
[![Python](https://img.shields.io/pypi/pyversions/truthledger.svg)](https://pypi.org/project/truthledger/)


> **Governance for an AI agent's truth store — firewall, provenance, immortality.**
> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
>
> AI 记忆真值库的治理套件：白名单防火墙 + 溯源校验 + 多源不灭守卫。

[English](#english) | [中文](#中文)

---


## Agent 一键接入

给智能体/Agent 用的最短路径：

```bash
# 1. 安装
pip install truthledger

# 3. 验证（从源码克隆本仓后）
# 见 README 快速开始
```

完整自装手册（环境确认 → 安装 → 接入方式 → 验证 → 常见问题）见 **[docs/agent-setup.md](docs/agent-setup.md)**。
## English

Autonomous agents accumulate a growing store of "truths" — rules, decisions, distilled facts they rely on. Three failure modes kill such stores: **forged keys** injected into the high-level rule space, **silent drift** between replicas, and **unverifiable provenance** (nobody can prove what was reported, when, or whether it rolled back).

TruthLedger addresses all three with four orthogonal primitives, distilled from the ZONGYUAN-ROOT governance kernel:

| Module | What it does |
|---|---|
| **`firewall`** | Client-side whitelist gate: high-level keys (`RULE.META*`, `PROTOCOL*`, `AXIOM*`…) not matching the local whitelist are treated as forged and refused |
| **`provenance`** | 5-dimension verification — existence, version (anti-rollback), timestamp, SHA256 content integrity, upload-receipt match |
| **`immortality`** | N-source registry consistency: snapshot / verify / restore against one authoritative copy, with an "immortality index" (0–100) |
| **`governance`** | 4-phase loop — audit (category/coverage analysis) → distill (weighted scoring, cloud-dedup) → purge (probe/test-key detection) → consolidate (JSON+Markdown ledger) |
| **`truth_engine`** | Truth-engine operators — three-level compression (L1 verbatim / L2 extractive / L3 kernel cipher), SHA256 + Merkle-DAG + eFuse confirmation chain, four-layer axiom checks, patrol-level drift thresholds (5/10/20%), SM-BS mapping-level drift contract, rule-based purity scoring |

### Security posture

- **Zero hardcoded credentials.** The upstream scripts carried embedded capture tokens and file-based token fallbacks; both were removed in distillation. Tokens come only from the environment (`TRUTHLEDGER_TOKEN` / `TRUTHLEDGER_ENDPOINT`), and a missing token is a hard error.
- `auth.redact()` masks tokens in any log output.
- Network transport is injectable — every verdict is unit-testable offline.

### 60-second tour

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

Requirements: Python 3.10+, **zero dependencies**.

---

## 中文

自治智能体会不断积累「真值」——它赖以运行的规则、决策、蒸馏事实。三类失效会毁掉真值库：高层规则空间被**伪造注入**、多副本间**静默漂移**、**溯源不可验证**。TruthLedger 以四个正交原语应对（提炼自 ZONGYUAN-ROOT 治理内核）：

| 模块 | 机制 |
|---|---|
| **`firewall`** | 节点侧白名单防火墙：高层 key（`RULE.META*`/`PROTOCOL*`/`AXIOM*`…）不在白名单内即视为伪造，拒绝执行 |
| **`provenance`** | 五维溯源校验 — 存在性、版本（防回滚）、时间戳、SHA256 内容完整性、上报回执核对 |
| **`immortality`** | 多源注册表一致性：快照 / 校验 / 自动恢复（以权威源为准），输出「不灭指数」0–100 |
| **`governance`** | 四阶段闭环 — 体检（类别/覆盖率分析）→ 提炼（四维加权评分、云端去重）→ 净化（探针/测试 key 识别）→ 固化（JSON+Markdown 台账） |
| **`truth_engine`** | 真值引擎算子 — 三级压缩（L1 原文卡 / L2 规则压缩 / L3 内核密文）、SHA256＋Merkle-DAG＋eFuse 确权链、四层公理校验、巡检级漂移阈值（5/10/20%）、SM-BS 映射级漂移契约、规则版纯度评分 |

### 安全姿态

- **零硬编码凭证**。上游脚本内嵌明文令牌并回退读取私有凭证文件，提炼时全部移除；令牌仅从环境变量注入（`TRUTHLEDGER_TOKEN` / `TRUTHLEDGER_ENDPOINT`），缺失即报错，不静默降级。
- `auth.redact()` 对日志输出中的令牌打码。
- 网络传输可注入，所有判定均可离线单测。

### 快速上手

```python
from truthledger import Auth, TruthFirewall, ImmortalityGuard
from truthledger.governance import run_cycle

fw = TruthFirewall(auth=Auth.from_env(), whitelist_path="allowed_meta_keys.txt")
fw.check_one("RULE.META.SOMETHING")   # TRUSTED / SUSPECT / FETCH_FAIL

report = run_cycle(
    cloud_keys=["RULE.A", "PROBE.X", "HEARTBEAT.1"],
    candidates=[{"key": "K1", "content": "一条有价值的蒸馏结论", "score": 82}],
    out_dir="./reports",
)

guard = ImmortalityGuard(
    sources={"authority": "reg_authoritative.json", "runtime": "reg_runtime.json"},
    authority="authority",
)
guard.snapshot(); guard.verify(); guard.restore()
guard.audit()
```

依赖：Python 3.10+，**零第三方依赖**。

---

## Truth engine operators (v0.2)

```python
from truthledger import TruthEntry, MerkleDAG, compress_l3, axiom_check
from truthledger import CoordinateSnapshot, compare_snapshots, purity_score

# 1. Register truths on an append-only Merkle chain; fuse what must never change
dag = MerkleDAG()
dag.append(TruthEntry(truth_id="T1", truth_type="fact",
                      content="退款时效指从申请提交到款项到账的整个周期。",
                      source="doc-2026Q4", ts="2026-12-03T12:00:00+08:00"))
dag.fuse("T1")                      # eFuse: read-only from now on
print(dag.root())                   # Merkle root covers the whole history
print(dag.verify())                 # recompute every hash -> True

# 2. Three-level compression
entry = dag.get("T1")
print(compress_l1(entry).content)   # verbatim card
print(compress_l2(entry).content)   # extractive ultra-short (rule version)
print(compress_l3(entry).content)   # Ω₀⊂⊙∞⊂Ω|<sha256>

# 3. Axiom checks (L0 fixpoint / L1 temporal / L2 recompute / L3 hook)
print(axiom_check(dag))

# 4. SM-BS mapping-level drift: pluggable encoder snapshots, never fabricated
s1 = CoordinateSnapshot("Q1", "enc-v1", {"退款时效": [0.90, 0.20, 0.35, 0.05]})
s2 = CoordinateSnapshot("Q2", "enc-v1", {"退款时效": [0.55, 0.70, 0.45, 0.07]})
r = compare_snapshots(s1, s2, "退款时效",
                      refs={"近义": [[0.92, 0.18, 0.33, 0.05]],
                            "对立": [[0.12, 0.90, 0.30, 0.02]]})
print(r["drift_rate"], r["level"], r["direction"])   # e.g. 40.3 suspend reverse
# different encoder version -> needs_calibration, drift_rate=None (refuses to lie)

# 5. Purity scoring (rule version)
print(purity_score(entry)["purity"])
```

**Honest boundaries.** The metric tensor `g_ij` and the semantic encoder stay
external — the operator only accepts version-tagged coordinate snapshots and
refuses to compare across encoder versions. L2 deep compression and L3
semantic checks are injectable interfaces. Drift thresholds (5/10/20%) are
empirical values from the whitepapers; recalibrate on your own corpus.

## 来源与治理

- 本仓库从 [ZONGYUAN-ROOT](https://atomgit.com/zongyuangen/ZONGYUAN-ROOT)（branch `converge-20260928`）提炼：`07_代码与脚本/truth_firewall.py` · `truth_governance.py` · `truth_provenance_audit.py` · `truth_immortality_guard.py` · `truth_distill_engine.py`
- 技术白皮书（官网）：[真值引擎白皮书 V3.0](https://www.huodouai.com/whitepaper/truth-value-engine-whitepaper.html) · [真值引擎 V2](https://www.huodouai.com/whitepaper/truth-value-engine-v2.html) · [全域真值引擎 V2](https://www.huodouai.com/whitepaper/global-truth-engine-v2.html) · [真值蒸馏 Worker 闭环](https://www.huodouai.com/whitepaper/truth-distill-worker-closed-loop.html) · [SM-BS 语义黎曼流形双向稳态映射](https://www.huodouai.com/whitepaper/sm-bs-riemannian-mapping.html) · [语义漂移度量](https://www.huodouai.com/whitepaper/semantic-drift-metric.html)
- 遵循「元极恒一」治理规范：基准资产只读、衍生独立建库、提炼中移除全部明文凭证
- 许可：Apache-2.0
---

> **种子档归一**（2026-11-03 谳定）：本仓原随附的 `YUANSHEN-SEED.md` / `YUANSHEN-SEED.json` 已归一至 [Replicore 种子正仓](https://github.com/tanbopiao/Replicore)，正本唯一，本仓不再另存副本。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is TruthLedger?**
TruthLedger (TruthLedger) — Autonomous agents accumulate a growing store of "truths" — rules, decisions, distilled facts they rely on. Three failure. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
