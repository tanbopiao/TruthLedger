"""truthledger — TruthLedger: governance for an AI agent's truth store.

Distilled from ZONGYUAN-ROOT (branch converge-20260928), files:
07_代码与脚本/truth_firewall.py · truth_governance.py ·
truth_provenance_audit.py · truth_immortality_guard.py · truth_distill_engine.py

Submodules:
    firewall    — whitelist gate for high-level truth keys (client-side trust check)
    governance  — 4-phase loop: audit / distill / purge / consolidate
    provenance  — 5-dimension provenance verification of reported truths
    immortality — multi-source registry consistency: snapshot / verify / restore / audit
    truth_engine — truth engine operators: entry model, three-level compression,
                   SHA256+Merkle-DAG+eFuse confirmation chain, four-layer axiom
                   checks, patrol & SM-BS mapping-level drift, purity scoring

Credentials are NEVER hardcoded: pass tokens via environment
(TRUTHLEDGER_TOKEN / TRUTHLEDGER_ENDPOINT) or an explicit Auth object.
"""
from .auth import Auth
from .firewall import TruthFirewall
from .immortality import ImmortalityGuard
from .truth_engine import (
    TruthEntry, compress_l1, compress_l2, compress_l3,
    entry_hash, MerkleDAG, axiom_check,
    CoordinateSnapshot, drift_rate, judge_direction, compare_snapshots,
    top_n_drifted, purity_score,
)

__version__ = "0.2.0"
__all__ = [
    "Auth", "TruthFirewall", "ImmortalityGuard", "__version__",
    "TruthEntry", "compress_l1", "compress_l2", "compress_l3",
    "entry_hash", "MerkleDAG", "axiom_check",
    "CoordinateSnapshot", "drift_rate", "judge_direction",
    "compare_snapshots", "top_n_drifted", "purity_score",
]
