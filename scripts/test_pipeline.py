# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy>=1.26", "pandas>=2.2", "openpyxl>=3.1"]
# ///
"""Automated statistical and empirical verification checks for paper tables and revision outputs."""

from __future__ import annotations

import json
import math
from pathlib import Path
import random
import runpy
import unittest

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"
FIGURES = ROOT / "results" / "figures" / "generated"
ordinal = runpy.run_path(str(ROOT / "scripts" / "rebuild_tables.py"))["ordinal"]


class StatisticalAndPaperChecks(unittest.TestCase):
    def test_pair_reference_with_ties(self):
        rng = random.Random(42)
        for _ in range(100):
            x = [rng.randrange(5) for _ in range(16)]
            y = [rng.randrange(5) for _ in range(16)]
            c = d = tx = ty = 0
            for i in range(len(x)):
                for j in range(i):
                    dx = x[i] - x[j]
                    dy = y[i] - y[j]
                    c += dx * dy > 0
                    d += dx * dy < 0
                    tx += dx == 0
                    ty += dy == 0
            n0 = len(x) * (len(x) - 1) // 2
            expected_tau = (c - d) / math.sqrt((n0 - tx) * (n0 - ty))
            expected_gamma = (c - d) / (c + d)
            res = ordinal(x, y)
            self.assertAlmostEqual(res["tau_b"], expected_tau, places=12)
            self.assertAlmostEqual(res["gamma"], expected_gamma, places=12)

    def test_undefined_is_none(self):
        self.assertIsNone(ordinal([], [])["tau_b"])
        self.assertIsNone(ordinal([1, 1], [1, 2])["tau_b"])
        self.assertIsNone(ordinal([1, 1], [1, 2])["gamma"])

    def test_annual_counts_and_dimension_sums(self):
        annual = pd.read_csv(TABLES / "annual_score_summary.csv")
        self.assertEqual(len(annual), 11)
        self.assertEqual(int(annual["summary_firms_n"].sum()), 20709)
        self.assertEqual(int(annual["master_n"].sum()), 20446)
        self.assertTrue((annual["summary_firms_n"] == annual["response_letter_firms_n"]).all())
        self.assertEqual(int(annual["dimension_sum_mismatches"].sum()), 0)

        # Verify Table 7 scored firm counts cited in Section 5.2
        scored_by_year = dict(zip(annual["year"], annual["master_n"]))
        for year, expected in {
            2014: 1875,
            2015: 2163,
            2016: 2502,
            2017: 2862,
            2018: 1578,
            2019: 2719,
            2020: 3302,
        }.items():
            self.assertEqual(scored_by_year[year], expected)

    def test_table5_yearly_vs_master_kendall(self):
        k = pd.read_csv(TABLES / "kendall_yearly_vs_master.csv")
        self.assertEqual(len(k), 11)
        for row in k.itertuples():
            self.assertAlmostEqual(row.legacy_positional_tau, row.paper_tau, delta=0.00005)
            self.assertAlmostEqual(row.matched_company_tau, row.legacy_positional_tau, places=9)

    def test_table6_official_grade_agreement(self):
        g = pd.read_csv(TABLES / "official_grade_agreement.csv")
        for row in g[g["year"] >= 2013].itertuples():
            self.assertAlmostEqual(row.tau_b_continuous_total, row.paper_tau, delta=0.00005)
            self.assertAlmostEqual(row.gamma_continuous_total, row.paper_gamma, delta=0.00005)
        row_2020 = g[g["year"] == 2020].iloc[0]
        self.assertEqual(int(row_2020["merged_prefilter_n"]), 3006)
        self.assertEqual(int(row_2020["legacy_reported_n"]), 925)
        self.assertEqual(int(row_2020["valid_letter_n"]), 913)

    def test_appendix_pvalues_and_small_sample_filter(self):
        pv = pd.read_csv(TABLES / "cdp_pvalues_data.csv")
        pv_min5 = pd.read_csv(TABLES / "cdp_pvalues_data_min_n5.csv")
        self.assertEqual(len(pv), len(pv_min5))
        self.assertGreater(len(pv), 0)

        country = pd.read_csv(TABLES / "country_year_sensitivity.csv")
        rus_2012 = country[(country["country_code"] == "RUS") & (country["year"] == 2012)].iloc[0]
        self.assertEqual(int(rus_2012["n"]), 1)
        self.assertFalse(bool(rus_2012["meets_min_n_5"]))
        self.assertAlmostEqual(float(rus_2012["mean_pct_total"]), 100.0, places=6)

        # Both comparisons touching Russia 2012 should fail the minimum count.
        rus_pv5 = pv_min5[
            (pv_min5["scope"] == "country")
            & (pv_min5["group"] == "RUS")
            & (pv_min5["year"].isin([2012, 2013]))
        ]
        self.assertEqual(len(rus_pv5), 4)
        self.assertFalse(rus_pv5["meets_min_n"].any())
        self.assertTrue(rus_pv5["p_value"].isna().all())

        adjusted = pv_min5.dropna(subset=["holm_p_value"])
        self.assertTrue(adjusted["holm_p_value"].between(0, 1).all())
        self.assertTrue((adjusted["holm_p_value"] >= adjusted["p_value"]).all())
        sector = adjusted[adjusted["scope"] == "sector"]
        by_panel = sector.pivot(index=["group", "year"], columns="panel", values="holm_p_value")
        pd.testing.assert_series_equal(by_panel["A"], by_panel["B"], check_names=False)
        self.assertTrue(sector["holm_family_n"].eq(len(by_panel)).all())

    def test_length_and_language_sensitivity_outputs(self):
        overall = json.loads((TABLES / "length_sensitivity_overall.json").read_text(encoding="utf-8"))
        self.assertEqual(overall["n_firm_years"], 20446)
        self.assertGreater(overall["pooled_r2_total_vs_char_len"], 0.50)
        self.assertGreater(overall["pooled_r2_disclosure_vs_log1p_char_len"], 0.80)

        lang_len = pd.read_csv(TABLES / "language_length_sensitivity.csv")
        self.assertEqual(len(lang_len), 6)
        # In both 2017 and 2018, unadjusted JPN - ENG total diff is negative, length-controlled diff is positive
        for year in (2017, 2018):
            row = lang_len[(lang_len["year"] == year) & (lang_len["outcome"] == "Total_Score")].iloc[0]
            self.assertLess(float(row["jpn_vs_eng_unadj_diff"]), 0.0)
            self.assertGreater(float(row["jpn_vs_eng_len_ctrl_diff"]), 0.0)

        # Verify 2018 and 2017 language script outputs exist
        self.assertTrue((TABLES / "cdp_2018_japanese_score_pairwise.csv").is_file())
        self.assertTrue((ROOT / "data" / "language" / "cdp_2017_japanese_score_pairwise.csv").is_file())

    def test_generated_figures_present(self):
        expected_figs = [
            "cdp_sector_pvalues.eps",
            "cdp_sector_pvalues.png",
            "cdp_country_pvalues.eps",
            "cdp_country_pvalues.png",
            "cdp_country_pvalues_min_n5.png",
            "cdp_country_trends_min_n5.png",
            "length_sensitivity_analysis.png",
            "master_dimension_distributions.png",
            "official_grade_violin_2020.png",
            "cdp_2018_japanese_language_score_comparison.png",
            "cdp_2017_japanese_language_score_comparison.png",
            "rubric_free_Figure3a.pdf",
        ]
        for name in expected_figs:
            path = FIGURES / name
            self.assertTrue(path.is_file() and path.stat().st_size > 1000, f"Missing or empty figure: {name}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
