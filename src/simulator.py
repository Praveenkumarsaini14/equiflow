"""
EquiFlow — 52-Week Simulation Engine
======================================
Orchestrates a complete simulation comparing:
  - Static rigid EMI schedule
  - EquiFlow dynamic adaptive schedule

Loads data from CSV, runs the ARE + SDC, computes metrics,
and returns a clean summary + per-period DataFrame for visualization.
"""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import Optional

from engine import AdaptiveRepaymentEngine
from classifier import ShockDownturnClassifier, BorrowerRiskProfile
from metrics import RiskMetricsEngine


# ─────────────────────────────────────────────
#  Simulation Runner
# ─────────────────────────────────────────────

class EquiFlowSimulator:
    """
    End-to-end simulation runner.

    Loads a 52-week merchant ledger CSV, runs both the static EMI
    and EquiFlow dynamic schedule, and produces a comparison DataFrame
    ready for visualization in the Streamlit UI.
    """

    def __init__(
        self,
        alpha: float = 0.20,
        beta: float = 0.40,
        max_tenure_multiplier: float = 1.35,
        profile: BorrowerRiskProfile = BorrowerRiskProfile.SEASONAL,
    ):
        self.engine = AdaptiveRepaymentEngine(
            alpha=alpha,
            beta=beta,
            max_tenure_multiplier=max_tenure_multiplier,
        )
        self.classifier = ShockDownturnClassifier(seasonal_profile=profile)
        self.metrics = RiskMetricsEngine()

    # ── Load Data ─────────────────────────────────────────────────────

    @staticmethod
    def load_ledger(path: str | Path) -> pd.DataFrame:
        """Load and validate a merchant cash-flow ledger CSV."""
        df = pd.read_csv(path)
        required = {"week_number", "gross_revenue", "essential_expenses"}
        missing = required - set(df.columns)
        if missing:
            raise ValueError(f"Ledger CSV missing required columns: {missing}")

        df = df.sort_values("week_number").reset_index(drop=True)
        df["net_cash_flow"] = df["gross_revenue"] - df["essential_expenses"]
        df["event_flag"] = df.get("event_flag", pd.Series(["normal"] * len(df)))
        df["event_flag"] = df["event_flag"].fillna("normal")
        return df

    # ── Run Simulation ────────────────────────────────────────────────

    def run(
        self,
        ledger_df: pd.DataFrame,
        principal: float = 20000.0,
        annual_rate: float = 0.24,
        living_floor_pct: float = 0.30,
        cohort_benchmarks: Optional[dict] = None,
    ) -> dict:
        """
        Execute full simulation and return results dictionary.

        Parameters
        ----------
        ledger_df         : 52-week cash-flow DataFrame
        principal         : Loan principal (₹)
        annual_rate       : Annual interest rate (e.g. 0.24 = 24%)
        living_floor_pct  : Fraction of revenue reserved as living floor
        cohort_benchmarks : Optional external cohort medians per period

        Returns
        -------
        dict with keys:
            'results_df'       : Per-period results DataFrame
            'classification_df': SDC classification results DataFrame
            'dscr_df'          : DSCR series DataFrame
            'volatility_df'    : Cash-flow volatility DataFrame
            'summary'          : LoanSummary dataclass
            'par30'            : PAR-30 metrics dict
            'par90'            : PAR-90 metrics dict
            'config'           : Simulation configuration dict
        """
        # ── Run ARE Simulation ─────────────────────────────────────────
        results, summary = self.engine.simulate(
            cashflow_df=ledger_df,
            principal=principal,
            annual_rate=annual_rate,
            periods_per_year=52,
            living_floor_pct=living_floor_pct,
        )
        results_df = self.engine.results_to_dataframe(results)

        # ── Run SDC Classification ─────────────────────────────────────
        classification_df = self.classifier.classify_series(
            cashflow_df=ledger_df,
            cohort_benchmarks=cohort_benchmarks,
        )

        # ── Merge Results ──────────────────────────────────────────────
        combined_df = results_df.merge(
            classification_df[["period", "category", "deviation_pct",
                               "rolling_z_score", "confidence", "explanation"]],
            on="period",
            how="left",
        )

        # ── Compute Risk Metrics ───────────────────────────────────────
        dscr_df = self.metrics.compute_dscr_series(results_df)
        dscr_df["rolling_dscr"] = self.metrics.rolling_dscr(results_df)
        volatility_df = self.metrics.cash_flow_volatility(ledger_df["gross_revenue"])
        par30 = self.metrics.compute_par(results_df, par_days=30)
        par90 = self.metrics.compute_par(results_df, par_days=90)

        # ── Add Static EMI reference columns ──────────────────────────
        static_principal_series = [principal]
        rate_pp = annual_rate / 52
        emi_target = (
            principal * (rate_pp * (1 + rate_pp) ** len(ledger_df))
            / ((1 + rate_pp) ** len(ledger_df) - 1)
        ) if rate_pp > 0 else principal / len(ledger_df)

        static_principals = [principal]
        for _, row in ledger_df.iterrows():
            if static_principals[-1] <= 0:
                static_principals.append(0.0)
                continue
            interest = static_principals[-1] * rate_pp
            static_principals.append(max(0.0, static_principals[-1] - max(0.0, emi_target - interest)))

        combined_df["static_emi_line"] = emi_target
        combined_df["static_principal"] = static_principals[1:len(combined_df) + 1]
        combined_df["revenue"] = ledger_df["gross_revenue"].values[:len(combined_df)]
        combined_df["event_flag"] = ledger_df["event_flag"].values[:len(combined_df)]

        config = {
            "principal": principal,
            "annual_rate_pct": annual_rate * 100,
            "target_emi": round(emi_target, 2),
            "alpha": self.engine.alpha,
            "beta": self.engine.beta,
            "max_tenure_multiplier": self.engine.max_tenure_multiplier,
            "profile": self.classifier.seasonal_profile.value,
            "periods": len(ledger_df),
        }

        return {
            "results_df": combined_df,
            "dscr_df": dscr_df,
            "volatility_df": volatility_df,
            "summary": summary,
            "par30": par30,
            "par90": par90,
            "config": config,
        }

    # ── Convenience: Generate Synthetic Ledger ────────────────────────

    @staticmethod
    def generate_synthetic_ledger(
        profile: BorrowerRiskProfile = BorrowerRiskProfile.SEASONAL,
        seed: int = 42,
    ) -> pd.DataFrame:
        """
        Generate a realistic synthetic 52-week cash-flow ledger for demo/testing.

        Profiles:
          SEASONAL — monsoon agri-trader with harvest peak in weeks 38–48
          ERRATIC  — festival retail with high week-to-week variance
          SHOCK    — urban auto-driver with single disruption in week 28–30
        """
        rng = np.random.default_rng(seed)
        weeks = np.arange(1, 53)
        records = []

        for w in weeks:
            if profile == BorrowerRiskProfile.SEASONAL:
                # Revenue dips in monsoon sowing (weeks 22–30), peaks at harvest (38–48)
                base = 3500
                if 22 <= w <= 30:
                    rev = base * rng.uniform(0.25, 0.50)
                    flag = "monsoon_sowing_season"
                elif 38 <= w <= 48:
                    rev = base * rng.uniform(2.5, 4.2)
                    flag = "harvest_surplus"
                elif w in (25, 26):
                    rev = base * rng.uniform(0.10, 0.20)
                    flag = "monsoon_flood"
                else:
                    rev = base * rng.uniform(0.70, 1.30)
                    flag = "normal"
                opex = rev * rng.uniform(0.30, 0.45)

            elif profile == BorrowerRiskProfile.ERRATIC:
                # Festival peaks (weeks 18–20 Eid, 40–44 Diwali), random troughs
                base = 4200
                if w in range(18, 21):
                    rev = base * rng.uniform(2.0, 3.5)
                    flag = "festival_eid_surge"
                elif w in range(40, 45):
                    rev = base * rng.uniform(2.5, 4.0)
                    flag = "festival_diwali_surge"
                elif rng.random() < 0.15:  # 15% chance of a bad week
                    rev = base * rng.uniform(0.10, 0.35)
                    flag = "supply_chain_disruption"
                else:
                    rev = base * rng.uniform(0.50, 1.80)
                    flag = "normal"
                opex = rev * rng.uniform(0.35, 0.55)

            else:  # SHOCK
                # Stable urban driver; vehicle repair shock weeks 28–30
                base = 5500
                if 28 <= w <= 30:
                    rev = base * rng.uniform(0.05, 0.20)
                    flag = "vehicle_repair_shock"
                else:
                    rev = base * rng.uniform(0.85, 1.15)
                    flag = "normal"
                opex = rev * rng.uniform(0.25, 0.40)

            records.append({
                "week_number": int(w),
                "gross_revenue": round(float(rev), 2),
                "essential_expenses": round(float(opex), 2),
                "net_cash_flow": round(float(rev - opex), 2),
                "event_flag": flag,
            })

        return pd.DataFrame(records)


# ─────────────────────────────────────────────
#  CLI Entry Point
# ─────────────────────────────────────────────

if __name__ == "__main__":
    import json

    print("=" * 60)
    print("  EquiFlow — 52-Week Simulation Demo")
    print("=" * 60)

    sim = EquiFlowSimulator(profile=BorrowerRiskProfile.SEASONAL)
    ledger = EquiFlowSimulator.generate_synthetic_ledger(BorrowerRiskProfile.SEASONAL)

    print(f"\nSynthetic Ledger Preview (first 5 rows):")
    print(ledger.head().to_string(index=False))

    output = sim.run(
        ledger_df=ledger,
        principal=20000,
        annual_rate=0.24,
    )

    s = output["summary"]
    print(f"\n{'─'*40}")
    print(f"  SIMULATION SUMMARY")
    print(f"{'─'*40}")
    print(f"  Target EMI         : ₹{output['config']['target_emi']:,.2f}/week")
    print(f"  Static Defaults    : {s.default_periods_static} periods")
    print(f"  EquiFlow Defaults  : {s.default_periods_equiflow} periods")
    print(f"  PAR-30 (Static)    : {s.par30_static:.1f}%")
    print(f"  PAR-30 (EquiFlow)  : {s.par30_equiflow:.1f}%")
    print(f"  Interest (Static)  : ₹{s.total_interest_static:,.2f}")
    print(f"  Interest (EquiFlow): ₹{s.total_interest_equiflow:,.2f}")
    print(f"  Interest Saved     : ₹{s.interest_saved:,.2f}")
    print(f"  Tenure Δ (periods) : {s.tenure_delta:+d}")
    print(f"{'─'*40}")
