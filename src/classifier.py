"""
EquiFlow — Shock & Downturn Classifier (SDC)
=============================================
Evaluates incoming cash-flow signals against regional, seasonal,
and cohort baselines to classify each liquidity deviation into
one of three operational categories:

  TRANSIENT_EXOGENOUS_SHOCK   → Climate/monsoon anomaly, transport halt
  TRANSIENT_OPERATIONAL_SLUMP → Cyclic drop within historic variance bands
  STRUCTURAL_DEFAULT_SIGNAL   → Continuous decay, escalate to field officer
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass
from enum import Enum
from typing import Optional


# ─────────────────────────────────────────────
#  Classification Enumerations
# ─────────────────────────────────────────────

class ShockCategory(str, Enum):
    TRANSIENT_EXOGENOUS_SHOCK    = "TRANSIENT_EXOGENOUS_SHOCK"
    TRANSIENT_OPERATIONAL_SLUMP  = "TRANSIENT_OPERATIONAL_SLUMP"
    STRUCTURAL_DEFAULT_SIGNAL    = "STRUCTURAL_DEFAULT_SIGNAL"
    NOMINAL                      = "NOMINAL"


class BorrowerRiskProfile(str, Enum):
    SEASONAL   = "SEASONAL"   # Farmer / agri-retail — predictable cycle
    ERRATIC    = "ERRATIC"    # Handicraft / gig — high week-to-week variance
    SHOCK      = "SHOCK"      # Urban worker — stable with isolated disruptions


# ─────────────────────────────────────────────
#  Data Containers
# ─────────────────────────────────────────────

@dataclass
class ClassificationResult:
    period: int
    revenue: float
    cohort_median: float
    deviation_pct: float        # % deviation from cohort median
    rolling_z_score: float      # Z-score vs rolling window
    consecutive_low_periods: int
    category: ShockCategory
    recommended_action: str
    confidence: float           # 0.0 – 1.0
    explanation: str


# ─────────────────────────────────────────────
#  Classifier
# ─────────────────────────────────────────────

class ShockDownturnClassifier:
    """
    Shock & Downturn Classifier (SDC).

    Evaluates each period's revenue against rolling cohort baselines
    and classifies it into one of four categories, triggering appropriate
    downstream actions in the Adaptive Repayment Engine.

    Parameters
    ----------
    exogenous_threshold : float
        Revenue deviation (%) below cohort median that triggers EXOGENOUS classification.
        Default: -0.50 (50% drop — severe shock)
    slump_threshold : float
        Revenue deviation (%) that triggers OPERATIONAL_SLUMP classification.
        Default: -0.20 (20% drop — moderate cyclic dip)
    structural_consecutive_periods : int
        Number of consecutive low periods before STRUCTURAL_DEFAULT_SIGNAL is raised.
        Default: 4 (4 consecutive stressed periods)
    z_score_window : int
        Rolling window for Z-score computation.
        Default: 8 periods
    seasonal_profile : BorrowerRiskProfile
        Borrower's income profile type — affects classification thresholds.
    """

    def __init__(
        self,
        exogenous_threshold: float = -0.50,
        slump_threshold: float = -0.20,
        structural_consecutive_periods: int = 4,
        z_score_window: int = 8,
        seasonal_profile: BorrowerRiskProfile = BorrowerRiskProfile.SEASONAL,
    ):
        self.exogenous_threshold = exogenous_threshold
        self.slump_threshold = slump_threshold
        self.structural_consecutive_periods = structural_consecutive_periods
        self.z_score_window = z_score_window
        self.seasonal_profile = seasonal_profile

        # Adjust thresholds by profile — ERRATIC borrowers have wider variance bands
        if seasonal_profile == BorrowerRiskProfile.ERRATIC:
            self.exogenous_threshold *= 1.30   # More lenient for erratic profiles
            self.slump_threshold *= 1.25

    # ── Single-Period Classification ──────────────────────────────────

    def classify_period(
        self,
        period: int,
        revenue: float,
        revenue_history: list[float],
        event_flag: Optional[str] = None,
        cohort_median: Optional[float] = None,
    ) -> ClassificationResult:
        """
        Classify a single period's cash-flow health state.

        Parameters
        ----------
        period          : Period index (1-based)
        revenue         : Current period gross revenue
        revenue_history : Historical revenue list (preceding periods)
        event_flag      : Optional event label (e.g. 'monsoon_flood', 'harvest_surplus')
        cohort_median   : External regional cohort median; if None, uses history median

        Returns
        -------
        ClassificationResult dataclass
        """
        history = np.array(revenue_history) if revenue_history else np.array([revenue])
        cohort_med = cohort_median if cohort_median else float(np.median(history))

        # ── Deviation from Cohort Median ──────────────────────────────
        deviation_pct = (revenue - cohort_med) / (cohort_med + 1e-9)

        # ── Rolling Z-Score ───────────────────────────────────────────
        window = history[-self.z_score_window:] if len(history) >= self.z_score_window else history
        rolling_mean = float(np.mean(window))
        rolling_std  = float(np.std(window)) + 1e-9
        z_score = (revenue - rolling_mean) / rolling_std

        # ── Consecutive Low Period Count ──────────────────────────────
        consecutive = self._count_consecutive_low(revenue_history, cohort_med)

        # ── Classification Logic ──────────────────────────────────────
        category, action, confidence, explanation = self._apply_rules(
            deviation_pct=deviation_pct,
            z_score=z_score,
            consecutive=consecutive,
            event_flag=event_flag,
            revenue=revenue,
            cohort_median=cohort_med,
        )

        return ClassificationResult(
            period=period,
            revenue=round(revenue, 2),
            cohort_median=round(cohort_med, 2),
            deviation_pct=round(deviation_pct * 100, 2),
            rolling_z_score=round(z_score, 3),
            consecutive_low_periods=consecutive,
            category=category,
            recommended_action=action,
            confidence=round(confidence, 3),
            explanation=explanation,
        )

    # ── Full DataFrame Classification ─────────────────────────────────

    def classify_series(
        self,
        cashflow_df: pd.DataFrame,
        cohort_benchmarks: Optional[dict] = None,
    ) -> pd.DataFrame:
        """
        Classify all periods in a cash-flow DataFrame.

        Parameters
        ----------
        cashflow_df        : DataFrame with at least [gross_revenue, event_flag]
        cohort_benchmarks  : Optional dict mapping period → cohort median

        Returns
        -------
        DataFrame with classification results appended
        """
        results = []
        revenue_history = []

        for idx, row in cashflow_df.iterrows():
            period = int(idx) + 1
            revenue = float(row["gross_revenue"])
            event_flag = str(row.get("event_flag", "normal"))
            cohort_med = (
                cohort_benchmarks.get(period) if cohort_benchmarks else None
            )

            result = self.classify_period(
                period=period,
                revenue=revenue,
                revenue_history=revenue_history.copy(),
                event_flag=event_flag,
                cohort_median=cohort_med,
            )
            results.append(vars(result))
            revenue_history.append(revenue)

        return pd.DataFrame(results)

    # ── Private Helpers ───────────────────────────────────────────────

    def _count_consecutive_low(self, history: list[float], median: float) -> int:
        """Count consecutive periods below slump threshold from the tail."""
        count = 0
        threshold = median * (1 + self.slump_threshold)
        for rev in reversed(history):
            if rev < threshold:
                count += 1
            else:
                break
        return count

    def _apply_rules(
        self,
        deviation_pct: float,
        z_score: float,
        consecutive: int,
        event_flag: Optional[str],
        revenue: float,
        cohort_median: float,
    ) -> tuple[ShockCategory, str, float, str]:
        """Apply rule-based classification logic."""

        # Rule 1: Known exogenous event flag
        exogenous_flags = {
            "monsoon_flood", "drought", "transport_halt",
            "market_closure", "cyclone", "cold_wave", "power_outage",
        }
        if event_flag and any(f in event_flag.lower() for f in exogenous_flags):
            return (
                ShockCategory.TRANSIENT_EXOGENOUS_SHOCK,
                "Auto-scale installment to floor minimum. No penalties. Document event.",
                0.95,
                f"Verified exogenous event '{event_flag}' detected. Revenue is "
                f"{abs(deviation_pct*100):.1f}% below cohort median. "
                "Automated downward scaling applied per policy.",
            )

        # Rule 2: Structural default signal — consecutive low periods
        if consecutive >= self.structural_consecutive_periods:
            return (
                ShockCategory.STRUCTURAL_DEFAULT_SIGNAL,
                "Escalate to field officer. Do NOT auto-adjust. Schedule physical visit.",
                0.87,
                f"Borrower has {consecutive} consecutive periods below slump threshold. "
                "This exceeds variance bounds and indicates structural income decline, "
                "not a transient shock. Human intervention required.",
            )

        # Rule 3: Exogenous shock by magnitude + Z-score
        if deviation_pct <= self.exogenous_threshold and z_score <= -2.0:
            return (
                ShockCategory.TRANSIENT_EXOGENOUS_SHOCK,
                "Auto-scale installment to floor minimum. Flag for field verification.",
                0.82,
                f"Revenue dropped {abs(deviation_pct*100):.1f}% below cohort median "
                f"(Z-score: {z_score:.2f}). Severity exceeds exogenous threshold. "
                "Likely non-recurring external shock. Installment scaled to floor.",
            )

        # Rule 4: Operational slump by deviation
        if self.slump_threshold <= deviation_pct <= 0.0:
            confidence = min(0.90, 0.60 + abs(deviation_pct) * 0.5)
            return (
                ShockCategory.TRANSIENT_OPERATIONAL_SLUMP,
                "Apply proportional installment reduction. Maintain repayment habit.",
                confidence,
                f"Revenue is {abs(deviation_pct*100):.1f}% below cohort median — "
                "within expected cyclic variance. Proportional installment applied. "
                "No structural concern at this stage.",
            )

        # Rule 5: Nominal / Surplus
        return (
            ShockCategory.NOMINAL,
            "Collect standard or surplus installment. No adjustment required.",
            0.98,
            f"Revenue is {deviation_pct*100:.1f}% vs cohort median. "
            "Borrower cash flow is healthy. Standard or accelerated repayment applied.",
        )
