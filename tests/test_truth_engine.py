"""Tests for truthledger.truth_engine — truth engine operators (v0.2 boundary).

Covers: entry model, three-level compression, confirmation chain (SHA256 +
Merkle-DAG + eFuse), four-layer axiom checks, patrol-level drift thresholds,
SM-BS mapping-level drift contract (pluggable encoder snapshots, angle drift
rate, reference-based direction judgment, needs_calibration refusal), and
rule-based purity scoring.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from truthledger.truth_engine import (
    TruthEntry,
    compress_l1, compress_l2, compress_l3,
    entry_hash, MerkleDAG,
    axiom_check,
    CoordinateSnapshot, drift_rate, judge_direction, compare_snapshots,
    top_n_drifted,
    purity_score,
)


class TestCompression(unittest.TestCase):
    def test_l1_is_verbatim(self):
        src = "退款时效指从申请提交到款项到账的整个周期。"
        e = TruthEntry(truth_id="T", truth_type="fact", content=src,
                       source="s", ts="t")
        card = compress_l1(e)
        self.assertEqual(card.content, src)

    def test_l2_rule_version_length_bound(self):
        long_text = "退款时效指从申请提交到款项到账的整个周期。" * 5
        e = TruthEntry(truth_id="T", truth_type="fact", content=long_text,
                       source="s", ts="t")
        card = compress_l2(e, max_chars=50)
        self.assertLessEqual(len(card.content), 50)
        # rule version must be extractive, never invented
        self.assertTrue(long_text.startswith(card.content[:10]))

    def test_l2_external_hook(self):
        e = TruthEntry(truth_id="T", truth_type="fact", content="some long text",
                       source="s", ts="t")
        card = compress_l2(e, compressor=lambda t: "MODEL OUTPUT")
        self.assertEqual(card.content, "MODEL OUTPUT")

    def test_l3_engraves_anchor_and_hash(self):
        e = TruthEntry(truth_id="T", truth_type="fact", content="truth body",
                       source="s", ts="t")
        card = compress_l3(e, anchor="Ω₀⊂⊙∞⊂Ω")
        self.assertIn("Ω₀", card.content)
        self.assertEqual(len(card.hash), 64)

    def test_l3_deterministic(self):
        e1 = TruthEntry(truth_id="T", truth_type="fact", content="x",
                        source="s", ts="t")
        e2 = TruthEntry(truth_id="T", truth_type="fact", content="x",
                        source="s", ts="t")
        self.assertEqual(compress_l3(e1).content, compress_l3(e2).content)


class TestConfirmationChain(unittest.TestCase):
    def test_entry_hash_recomputable(self):
        e = TruthEntry(truth_id="T1", truth_type="fact", content="hello",
                       source="doc-1", ts="2026-12-03T12:00:00+08:00")
        self.assertEqual(entry_hash(e), entry_hash(e))
        self.assertNotEqual(entry_hash(e), entry_hash(
            TruthEntry(truth_id="T1", truth_type="fact", content="hellp",
                       source="doc-1", ts="2026-12-03T12:00:00+08:00")))

    def test_merkle_root_changes_on_any_tamper(self):
        dag = MerkleDAG()
        dag.append(TruthEntry(truth_id="T1", truth_type="fact", content="a",
                              source="s", ts="t"))
        root1 = dag.root()
        dag.append(TruthEntry(truth_id="T2", truth_type="fact", content="b",
                              source="s", ts="t"))
        root2 = dag.root()
        self.assertNotEqual(root1, root2)

    def test_verify_detects_tamper(self):
        dag = MerkleDAG()
        dag.append(TruthEntry(truth_id="T1", truth_type="fact", content="a",
                              source="s", ts="t"))
        dag.append(TruthEntry(truth_id="T2", truth_type="fact", content="b",
                              source="s", ts="t"))
        self.assertTrue(dag.verify())
        dag.entries[0].content = "tampered"
        self.assertFalse(dag.verify())

    def test_efuse_freeze_is_readonly(self):
        dag = MerkleDAG()
        dag.append(TruthEntry(truth_id="T1", truth_type="fact", content="a",
                              source="s", ts="t"))
        dag.fuse("T1")
        with self.assertRaises(ValueError):
            dag.update("T1", content="rewrite")
        # unfused entries can still be updated
        dag.append(TruthEntry(truth_id="T2", truth_type="fact", content="b",
                              source="s", ts="t"))
        dag.update("T2", content="c")
        self.assertEqual(dag.get("T2").content, "c")

    def test_duplicate_append_refused(self):
        dag = MerkleDAG()
        e = TruthEntry(truth_id="T1", truth_type="fact", content="a",
                       source="s", ts="t")
        dag.append(e)
        with self.assertRaises(ValueError):
            dag.append(e)


class TestAxiomChecks(unittest.TestCase):
    def _dag(self):
        dag = MerkleDAG()
        dag.append(TruthEntry(truth_id="T1", truth_type="fact", content="a",
                              source="s", ts="t", version=1))
        dag.append(TruthEntry(truth_id="T2", truth_type="fact", content="b",
                              source="s", ts="t", version=2))
        return dag

    def test_l0_fixpoint_ok(self):
        report = axiom_check(self._dag(), root_anchor="Ω₀⊂⊙∞⊂Ω")
        self.assertEqual(report["L0_fixpoint"]["verdict"], "ok")

    def test_l0_root_anchor_mismatch(self):
        report = axiom_check(self._dag(), root_anchor="WRONG")
        self.assertEqual(report["L0_fixpoint"]["verdict"], "anchor_mismatch")

    def test_l1_version_regression_caught(self):
        dag = self._dag()
        dag.entries[1].version = 1  # regression
        report = axiom_check(dag)
        self.assertEqual(report["L1_temporal"]["verdict"], "version_regression")

    def test_l2_recompute_ok_and_fail(self):
        dag = self._dag()
        self.assertEqual(axiom_check(dag)["L2_recompute"]["verdict"], "ok")
        dag.entries[0].content = "mutated"
        self.assertEqual(axiom_check(dag)["L2_recompute"]["verdict"], "hash_mismatch")

    def test_l3_placeholder_without_hook(self):
        report = axiom_check(self._dag())
        self.assertEqual(report["L3_observation"]["verdict"], "placeholder")

    def test_l3_injected_hook(self):
        report = axiom_check(self._dag(), l3_checker=lambda dag: "ok")
        self.assertEqual(report["L3_observation"]["verdict"], "ok")


class TestPatrolDrift(unittest.TestCase):
    def test_thresholds(self):
        dag = MerkleDAG()
        for i in range(10):
            dag.append(TruthEntry(truth_id=f"T{i}", truth_type="fact",
                                  content=f"c{i}", source="s", ts="t"))
        # tamper 1 of 10 → 10% → orange
        dag.entries[0].content = "tampered"
        r = dag.patrol()
        self.assertEqual(r["drift_percent"], 10.0)
        self.assertEqual(r["level"], "orange")
        # tamper 3 of 10 → 30% → red (eFuse isolation)
        dag.entries[1].content = "tampered"
        dag.entries[2].content = "tampered"
        r = dag.patrol()
        self.assertEqual(r["drift_percent"], 30.0)
        self.assertEqual(r["level"], "red")
        self.assertEqual(r["action"], "efuse_isolate")

    def test_clean_ledger_silent(self):
        dag = MerkleDAG()
        dag.append(TruthEntry(truth_id="T1", truth_type="fact", content="a",
                              source="s", ts="t"))
        r = dag.patrol()
        self.assertEqual(r["level"], "normal")


class TestMappingDrift(unittest.TestCase):
    # 4-dim toy space: dims = 到账周期 / 审核环节 / 时效 / 金额
    REFS = {
        "近义": [[0.92, 0.18, 0.33, 0.05]],
        "对立": [[0.12, 0.90, 0.30, 0.02]],
    }

    def test_drift_rate_bounds(self):
        self.assertEqual(drift_rate([1, 0], [1, 0]), 0.0)
        self.assertEqual(drift_rate([1, 0], [0, 1]), 100.0)

    def test_encoder_mismatch_refuses_number(self):
        s1 = CoordinateSnapshot("Q1", "enc-v1", {"退款时效": [0.9, 0.2, 0.35, 0.05]})
        s2 = CoordinateSnapshot("Q2", "enc-v2", {"退款时效": [0.5, 0.7, 0.45, 0.07]})
        r = compare_snapshots(s1, s2, "退款时效")
        self.assertEqual(r["status"], "needs_calibration")
        self.assertIsNone(r["drift_rate"])

    def test_levels_and_direction(self):
        s1 = CoordinateSnapshot("Q1", "enc-v1", {"退款时效": [0.90, 0.20, 0.35, 0.05]})
        s2 = CoordinateSnapshot("Q2", "enc-v1", {"退款时效": [0.87, 0.26, 0.38, 0.05]})
        s3 = CoordinateSnapshot("Q3", "enc-v1", {"退款时效": [0.55, 0.70, 0.45, 0.07]})
        r2 = compare_snapshots(s1, s2, "退款时效", self.REFS)
        self.assertEqual(r2["status"], "ok")
        self.assertEqual(r2["level"], "normal")
        r3 = compare_snapshots(s1, s3, "退款时效", self.REFS)
        self.assertEqual(r3["level"], "suspend")
        self.assertEqual(r3["direction"], "reverse")

    def test_missing_concept(self):
        s1 = CoordinateSnapshot("Q1", "enc-v1", {"A": [1, 0]})
        s2 = CoordinateSnapshot("Q2", "enc-v1", {"B": [0, 1]})
        r = compare_snapshots(s1, s2, "A")
        self.assertEqual(r["status"], "missing")

    def test_top_n(self):
        s1 = CoordinateSnapshot("Q1", "enc-v1", {
            "A": [1, 0, 0, 0], "B": [0.9, 0.1, 0, 0], "C": [0.99, 0.01, 0, 0]})
        s2 = CoordinateSnapshot("Q2", "enc-v1", {
            "A": [0, 1, 0, 0], "B": [0.85, 0.15, 0, 0], "C": [0.98, 0.02, 0, 0]})
        top = top_n_drifted(s1, s2, n=2)
        self.assertEqual([c["concept"] for c in top], ["A", "B"])
        self.assertTrue(top[0]["drift_rate"] >= top[1]["drift_rate"])

    def test_direction_unknown_without_refs(self):
        s1 = CoordinateSnapshot("Q1", "enc-v1", {"A": [1, 0]})
        s2 = CoordinateSnapshot("Q2", "enc-v1", {"A": [0, 1]})
        r = compare_snapshots(s1, s2, "A", refs=None)
        self.assertEqual(r["direction"], "unknown")


class TestPurity(unittest.TestCase):
    def test_good_source_scores_high(self):
        e = TruthEntry(truth_id="T", truth_type="fact",
                       content="退款时效指从申请提交到款项到账的整个周期，依据客服规范第3条。",
                       source="doc-2026Q4", ts="t")
        self.assertGreaterEqual(purity_score(e)["purity"], 80)

    def test_no_source_penalized(self):
        e = TruthEntry(truth_id="T", truth_type="opinion",
                       content="可能大概也许是这样吧。", source="", ts="t")
        r = purity_score(e)
        self.assertLess(r["purity"], 50)
        self.assertIn("no_source", r["reasons"])

    def test_placeholder_judged_low_value(self):
        for bad in ("probe", "test entry", "TODO placeholder", "xxx"):
            e = TruthEntry(truth_id="T", truth_type="fact", content=bad,
                           source="s", ts="t")
            self.assertLess(purity_score(e)["purity"], 40, bad)

    def test_purity_in_range(self):
        e = TruthEntry(truth_id="T", truth_type="fact", content="内容",
                       source="s", ts="t")
        p = purity_score(e)["purity"]
        self.assertTrue(0 <= p <= 100)


if __name__ == "__main__":
    unittest.main()
