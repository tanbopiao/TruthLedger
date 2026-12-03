"""Truth engine operators — entry model, three-level compression,
confirmation chain, axiom checks, drift patrol, purity scoring.

Boundary (v0.2, distilled from the truth-engine whitepapers, the SM-BS
mapping page and the semantic-drift-metric note):

Fully implemented here (pure stdlib):
  - Truth entry model (truth_id / truth_type / content / source / purity /
    ratio / ts / did / anchor / version)
  - Three-level compression: L1 verbatim card, L2 rule-based extractive
    compression (external model hook injectable), L3 kernel cipher
    (SHA256 short hash with the Omega-0 anchor engraved)
  - Confirmation chain: per-entry SHA256, Merkle-DAG append-only chain,
    eFuse read-only freeze (fused entries can never be rewritten)
  - Four-layer axiom checks: L0 fixpoint (count + root anchor),
    L1 temporal (version monotonicity), L2 recompute (hash recheck),
    L3 observation (injectable hook; placeholder when absent)
  - Patrol-level drift: content-hash drift quantification over the whole
    ledger with the 5 / 10 / 20 percent thresholds (normal / yellow /
    orange / red; red ties to eFuse isolation)
  - SM-BS mapping-level drift contract: pluggable encoder coordinate
    snapshots, angle-based drift rate (theta / 90deg x 100), reference-
    concept direction judgment (refine / reverse / isolate / shift),
    cumulative vs per-period drift, Top-N drifted concepts, and the hard
    rule that snapshots from different encoder versions are never compared
    (needs_calibration, drift_rate=None)

Honest placeholders (never fabricated):
  - The metric tensor g_ij and the semantic encoder itself stay external;
    the operator only accepts version-tagged coordinate snapshots.
  - P7 external anchoring and L2/L3 deep compression are interfaces;
    real semantics come from injectable external components.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field, replace
from typing import Callable, Dict, List, Optional, Sequence, Tuple


# ── entry model ──────────────────────────────────────────────────────────

@dataclass
class TruthEntry:
    """One truth asset. ``version`` must increase on every rewrite."""
    truth_id: str
    truth_type: str          # fact / opinion / rule / ...
    content: str
    source: str              # provenance anchor; empty = unanchored
    ts: str
    did: str = ""            # DID attribution binding (optional)
    anchor: str = "Ω₀⊂⊙∞⊂Ω"  # traceability anchor engraved on L3
    purity: int = 0          # 0-100, filled by purity_score
    ratio: float = 0.0       # compression ratio, filled by compress_*
    version: int = 1
    _hash: str = ""          # registered content hash (internal)

    def to_json(self) -> str:
        return json.dumps({k: v for k, v in self.__dict__.items()
                           if not k.startswith("_")},
                          ensure_ascii=False, sort_keys=True)


def entry_hash(entry: TruthEntry) -> str:
    """Full SHA256 over the canonical entry payload (recomputable)."""
    return hashlib.sha256(entry.to_json().encode("utf-8")).hexdigest()


# ── three-level compression ─────────────────────────────────────────────

@dataclass
class CompressedCard:
    truth_id: str
    level: str            # L1 / L2 / L3
    content: str
    ratio: float          # len(compressed) / len(original)
    hash: str = ""        # full SHA256 (L3)


def compress_l1(entry: TruthEntry) -> CompressedCard:
    """L1 truth card: the original text, kept verbatim."""
    n = max(len(entry.content), 1)
    return CompressedCard(entry.truth_id, "L1", entry.content, len(entry.content) / n)


def _first_clause(text: str, max_chars: int) -> str:
    for sep in ("。", "；", "！", "？", ".", ";", "!", "?"):
        idx = text.find(sep)
        if 0 < idx <= max_chars:
            return text[:idx + 1]
    return text[:max_chars]


def compress_l2(entry: TruthEntry, max_chars: int = 50,
                compressor: Optional[Callable[[str], str]] = None) -> CompressedCard:
    """L2 ultra-short card. Rule version is extractive (never invents);
    an external model compressor may be injected for deep compression."""
    if compressor is not None:
        out = compressor(entry.content)
    else:
        out = _first_clause(entry.content.replace("\n", " ").strip(), max_chars)
        if len(out) > max_chars:
            out = out[:max_chars]
    n = max(len(entry.content), 1)
    return CompressedCard(entry.truth_id, "L2", out, round(len(out) / n, 4))


def compress_l3(entry: TruthEntry, anchor: str = "Ω₀⊂⊙∞⊂Ω") -> CompressedCard:
    """L3 kernel cipher: one line — anchor + full SHA256. Deterministic."""
    h = entry_hash(entry)
    content = f"{anchor}|{h}"
    return CompressedCard(entry.truth_id, "L3", content, len(content) / max(len(entry.content), 1), h)


# ── confirmation chain: Merkle-DAG + eFuse ───────────────────────────────

class MerkleDAG:
    """Append-only truth chain. Every entry is hashed on arrival; the root
    covers the whole history, so any tamper breaks verification."""

    def __init__(self, root_anchor: str = "Ω₀⊂⊙∞⊂Ω"):
        self.root_anchor = root_anchor
        self.entries: List[TruthEntry] = []
        self._fused: set = set()

    def append(self, entry: TruthEntry) -> str:
        if any(e.truth_id == entry.truth_id for e in self.entries):
            raise ValueError(f"duplicate truth_id: {entry.truth_id}")
        entry._hash = entry_hash(entry)
        self.entries.append(entry)
        return entry._hash

    def get(self, truth_id: str) -> Optional[TruthEntry]:
        for e in self.entries:
            if e.truth_id == truth_id:
                return e
        return None

    def update(self, truth_id: str, **fields) -> TruthEntry:
        """Rewrite an entry. Refused outright when the entry is eFuse-locked."""
        if truth_id in self._fused:
            raise ValueError(f"entry {truth_id} is eFuse-locked (read-only)")
        e = self.get(truth_id)
        if e is None:
            raise KeyError(truth_id)
        new_version = fields.pop("version", e.version + 1)
        if new_version <= e.version:
            raise ValueError("version must strictly increase")
        fused = replace(e, version=new_version, **fields)
        fused._hash = entry_hash(fused)
        self.entries[self.entries.index(e)] = fused
        return fused

    def fuse(self, truth_id: str) -> None:
        """eFuse: read-only freeze. Irreversible within this process."""
        if self.get(truth_id) is None:
            raise KeyError(truth_id)
        self._fused.add(truth_id)

    @property
    def fused_ids(self) -> List[str]:
        return sorted(self._fused)

    def _leaf_hashes(self) -> List[str]:
        return [e._hash for e in self.entries]

    def root(self) -> str:
        """Merkle root over the leaf hashes (duplicates last leaf when odd)."""
        layer = self._leaf_hashes()
        if not layer:
            return hashlib.sha256(self.root_anchor.encode("utf-8")).hexdigest()
        while len(layer) > 1:
            if len(layer) % 2 == 1:
                layer.append(layer[-1])
            layer = [hashlib.sha256((layer[i] + layer[i + 1]).encode("utf-8")).hexdigest()
                     for i in range(0, len(layer), 2)]
        return layer[0]

    def verify(self) -> bool:
        """Recompute every entry hash; any mismatch means tampering."""
        return all(entry_hash(e) == e._hash for e in self.entries)

    # ── patrol-level drift ───────────────────────────────────────────
    def patrol(self) -> Dict:
        """Quantify content drift across the ledger: entries whose current
        content no longer matches the registered hash."""
        if not self.entries:
            return {"drift_percent": 0.0, "level": "normal", "action": "silent",
                    "drifted": []}
        drifted = [e.truth_id for e in self.entries if entry_hash(e) != e._hash]
        pct = round(len(drifted) / len(self.entries) * 100, 1)
        if pct < 5:
            level, action = "normal", "silent"
        elif pct < 10:
            level, action = "yellow", "record_alert"
        elif pct < 20:
            level, action = "orange", "convergence_pullback"
        else:
            level, action = "red", "efuse_isolate"
        return {"drift_percent": pct, "level": level, "action": action,
                "drifted": drifted}


# ── four-layer axiom checks ──────────────────────────────────────────────

def axiom_check(dag: MerkleDAG, root_anchor: Optional[str] = None,
                l3_checker: Optional[Callable[[MerkleDAG], str]] = None) -> Dict:
    """Run the codeable layers of the four-layer axiom validation.

    L0 fixpoint   — entry count consistency + root anchor match
    L1 temporal   — versions strictly increasing in append order
    L2 recompute  — every entry hash recomputes to its registered value
    L3 observation— injectable semantic/esthetic check; placeholder when
                    no hook is provided (never fakes a verdict)
    """
    report: Dict[str, Dict] = {}

    counts_ok = len(dag.entries) == len({e.truth_id for e in dag.entries})
    anchor_ok = (root_anchor is None) or (dag.root_anchor == root_anchor)
    if not anchor_ok:
        verdict = "anchor_mismatch"
    elif not counts_ok:
        verdict = "count_mismatch"
    else:
        verdict = "ok"
    report["L0_fixpoint"] = {"verdict": verdict,
                             "entries": len(dag.entries),
                             "root": dag.root()}

    versions = [e.version for e in dag.entries]
    if any(b <= a for a, b in zip(versions, versions[1:])):
        report["L1_temporal"] = {"verdict": "version_regression"}
    else:
        report["L1_temporal"] = {"verdict": "ok"}

    bad = [e.truth_id for e in dag.entries if entry_hash(e) != e._hash]
    report["L2_recompute"] = {"verdict": "hash_mismatch" if bad else "ok",
                              "mismatched": bad}

    if l3_checker is not None:
        report["L3_observation"] = {"verdict": l3_checker(dag)}
    else:
        report["L3_observation"] = {
            "verdict": "placeholder",
            "note": "semantic/esthetic constraint check requires an injected "
                    "external hook; the operator does not fabricate one",
        }
    return report


# ── SM-BS mapping-level drift contract ───────────────────────────────────

@dataclass(frozen=True)
class CoordinateSnapshot:
    """One moment's coordinates. ``encoder`` tags the embedding version —
    snapshots from different encoders are NEVER compared."""
    ts: str
    encoder: str
    vectors: Dict[str, Sequence[float]]


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        raise ValueError("zero vector has no direction")
    dot = sum(x * y for x, y in zip(a, b))
    return max(-1.0, min(1.0, dot / (na * nb)))


def drift_rate(a: Sequence[float], b: Sequence[float]) -> float:
    """Drift rate (%): angle between the two coordinates over 90 degrees.
    Same direction = 0, orthogonal (unrelated) = 100."""
    ang = math.degrees(math.acos(_cosine(a, b)))
    return round(ang / 90.0 * 100, 1)


def judge_direction(new_vec: Sequence[float],
                    refs: Optional[Dict[str, List[Sequence[float]]]]) -> Tuple[str, str]:
    """Direction judgment via reference concepts — distance alone cannot
    tell 'narrowed' from 'reversed'."""
    if not refs or (not refs.get("近义") and not refs.get("对立")):
        return "unknown", "无参照概念，无法判定方向"

    def avg_cos(group: List[Sequence[float]]) -> Optional[float]:
        if not group:
            return None
        return sum(_cosine(new_vec, g) for g in group) / len(group)

    near = avg_cos(refs.get("近义", []))
    opp = avg_cos(refs.get("对立", []))
    if near is not None and near >= 0.95:
        return "refine", "与近义参照高度一致，属细化或收窄，可接受"
    if opp is not None and opp >= 0.80:
        return "reverse", "与对立参照高度接近，含义可能反转，必须拦截"
    if near is not None and near < 0.80 and (opp is None or opp < 0.60):
        return "isolate", "与所有参照都变远，语义正在模糊化，需人工确认"
    return "shift", "整体偏移但未触及对立面，按漂移率分级处置"


_LEVELS = ((5.0, "normal"), (10.0, "record"), (20.0, "alert"), (math.inf, "suspend"))
_ACTIONS = {
    "normal": "稳态，静默观察",
    "record": "写入变更日志，下次人工编辑时留意",
    "alert": "触发告警，发布前复核定义",
    "suspend": "暂停参与检索与回答，进入人工裁定（红档接 eFuse 熔断隔离）",
}


def _classify(rate: float) -> Tuple[str, str]:
    for limit, level in _LEVELS:
        if rate < limit:
            return level, _ACTIONS[level]
    return "suspend", _ACTIONS["suspend"]  # pragma: no cover


def compare_snapshots(prev: CoordinateSnapshot, curr: CoordinateSnapshot,
                      concept: str,
                      refs: Optional[Dict[str, List[Sequence[float]]]] = None) -> Dict:
    """Compare one concept across two snapshots.

    Hard rule: different encoder versions produce incomparable coordinate
    spaces. The operator refuses to output a number (needs_calibration)
    rather than emit a meaningless percentage.
    """
    if prev.encoder != curr.encoder:
        return {"concept": concept, "status": "needs_calibration",
                "drift_rate": None, "level": None, "action": None,
                "note": "编码器版本不同，坐标空间不可比，须先锚点校准再度量"}
    if concept not in prev.vectors or concept not in curr.vectors:
        return {"concept": concept, "status": "missing",
                "drift_rate": None, "level": None, "action": None}
    rate = drift_rate(prev.vectors[concept], curr.vectors[concept])
    level, action = _classify(rate)
    direction, why = judge_direction(curr.vectors[concept], refs)
    return {"concept": concept, "status": "ok", "drift_rate": rate,
            "level": level, "action": action, "direction": direction,
            "note": why}


def top_n_drifted(prev: CoordinateSnapshot, curr: CoordinateSnapshot,
                  n: int = 5) -> List[Dict]:
    """Top-N most-drifted concepts between two snapshots (same encoder).
    This is the SM-BS patrol output: drift rate + Top-N concept list."""
    if prev.encoder != curr.encoder:
        raise ValueError("encoder version mismatch: calibrate before comparing")
    common = sorted(set(prev.vectors) & set(curr.vectors))
    rows = [{"concept": c,
             "drift_rate": drift_rate(prev.vectors[c], curr.vectors[c])}
            for c in common]
    rows.sort(key=lambda r: -r["drift_rate"])
    return rows[:n]


# ── rule-based purity scoring ────────────────────────────────────────────

_LOW_VALUE_MARKS = ("probe", "test", "todo", "placeholder", "占位", "待定", "xxx")


def purity_score(entry: TruthEntry) -> Dict:
    """Heuristic purity (0-100). Rule version:
    +40 source anchored, +30 non-trivial content, +30 not low-value pattern.
    External model scoring may be layered on later; never fabricated here."""
    reasons: List[str] = []
    score = 0
    if entry.source.strip():
        score += 40
    else:
        reasons.append("no_source")
    body = entry.content.strip()
    if len(body) >= 12:
        score += 30
    else:
        reasons.append("thin_content")
    low = body.lower()
    if any(m in low for m in _LOW_VALUE_MARKS):
        reasons.append("low_value_pattern")
        score = min(score, 30)  # low-value pattern caps the score
    else:
        score += 30
    return {"truth_id": entry.truth_id, "purity": min(score, 100),
            "reasons": reasons}
