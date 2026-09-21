"""
EquiFlow — Unit Tests: Shock & Downturn Classifier
===================================================
Tests correctness of the SDC classification logic:
  1. Known event flags classify as EXOGENOUS
  2. Consecutive low periods trigger STRUCTURAL signal
  3. Moderate dip classifies as OPERATIONAL_SLUMP
  4. Healthy revenue classifies as NOMINAL
  5. Z-score computation is directionally correct
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
import numpy as np
import pandas as pd

from classifier import (
    ShockDownturnClassifier,
    ShockCategory,
    BorrowerRiskProfile,
)


# ─────────────────────────────────────────────
#  Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def seasonal_classifier():
    return ShockDownturnClassifier(
        exogenous_threshold=-0.50,
        slump_threshold=-0.20,
        structural_consecutive_periods=4,
        z_score_window=8,
        seasonal_profile=BorrowerRiskProfile.SEASONAL,
    )


@pytest.fixture
def normal_history():
    """8 weeks of stable revenue around ₹5,000."""
    return [5000.0, 5200.0, 4800.0, 5100.0, 4900.0, 5050.0, 5150.0, 4950.0]


@pytest.fixture
def low_history():
    """4 consecutive weeks of low revenue (structural signal territory)."""
    return [5000.0, 5200.0, 4800.0, 1000.0, 900.0, 800.0, 950.0, 1100.0]


# ─────────────────────────────────────────────
#  Test 1: Exogenous Event Flag Detection
# ─────────────────────────────────────────────

class TestExogenousEventDetection:
    """Known exogenous flags should always classify as TRANSIENT_EXOGENOUS_SHOCK."""

    @pytest.mark.parametrize("flag", [
        "monsoon_flood", "drought", "transport_halt",
        "market_closure", "cyclone", "cold_wave", "power_outage",
    ])
    def test_known_flags_classify_exogenous(
        self, seasonal_classifier, normal_history, flag
    ):
        result = seasonal_classifier.classify_period(
            period=9,
            revenue=1500.0,           # Low revenue due to event
            revenue_history=normal_history,
            event_flag=flag,
        )
        assert result.category == ShockCategory.TRANSIENT_EXOGENOUS_SHOCK, (
            f"Flag '{flag}' should classify EXOGENOUS, got {result.category}"
        )

    def test_exogenous_confidence_is_high(
        self, seasonal_classifier, normal_history
    ):
        result = seasonal_classifier.classify_period(
            period=9,
            revenue=1000.0,
            revenue_history=normal_history,
            event_flag="monsoon_flood",
        )
        assert result.confidence >= 0.90, (
            f"Exogenous confidence should be ≥ 0.90, got {result.confidence:.3f}"
        )

    def test_exogenous_action_mentions_floor(
        self, seasonal_classifier, normal_history
    ):
        result = seasonal_classifier.classify_period(
            period=9, revenue=500.0,
            revenue_history=normal_history,
            event_flag="drought",
        )
        assert "floor" in result.recommended_action.lower() or \
               "scale" in result.recommended_action.lower() or \
               "minimum" in result.recommended_action.lower()


# ─────────────────────────────────────────────
#  Test 2: Structural Default Signal
# ─────────────────────────────────────────────

class TestStructuralDefaultSignal:
    """4+ consecutive low periods should raise STRUCTURAL_DEFAULT_SIGNAL."""

    def test_four_consecutive_low_triggers_structural(
        self, seasonal_classifier, low_history
    ):
        """History has 4 low periods at the tail — next period should flag structural."""
        result = seasonal_classifier.classify_period(
            period=9,
            revenue=950.0,            # Still low
            revenue_history=low_history,
            event_flag="normal",
        )
        assert result.category == ShockCategory.STRUCTURAL_DEFAULT_SIGNAL, (
            f"4 consecutive lows should trigger STRUCTURAL, got {result.category}"
        )

    def test_structural_action_mentions_escalation(
        self, seasonal_classifier, low_history
    ):
        result = seasonal_classifier.classify_period(
            period=9, revenue=950.0,
            revenue_history=low_history,
            event_flag="normal",
        )
        action_lower = result.recommended_action.lower()
        assert "escalate" in action_lower or "field" in action_lower or "officer" in action_lower

    def test_three_consecutive_does_not_trigger_structural(
        self, seasonal_classifier
    ):
        """Only 3 consecutive lows — should NOT yet trigger structural."""
        history = [5000.0, 5000.0, 5000.0, 5000.0, 5000.0, 1000.0, 900.0, 800.0]
        result = seasonal_classifier.classify_period(
            period=9, revenue=850.0,
            revenue_history=history,
            event_flag="normal",
        )
        # Should be exogenous or slump, NOT structural
        assert result.category != ShockCategory.STRUCTURAL_DEFAULT_SIGNAL

    def test_consecutive_count_is_correct(
        self, seasonal_classifier, low_history
    ):
        """_count_consecutive_low should return correct count."""
        count = seasonal_classifier._count_consecutive_low(
            history=low_history,
            median=float(np.median(low_history)),
        )
        assert count >= 4


# ─────────────────────────────────────────────
#  Test 3: Operational Slump
# ─────────────────────────────────────────────

class TestOperationalSlump:
    """Moderate dip (−20% to −50%) without event flag → TRANSIENT_OPERATIONAL_SLUMP."""

    def test_moderate_dip_is_slump(self, seasonal_classifier, normal_history):
        # Revenue at ~75% of median (~₹3,750 vs ₹5,000)
        result = seasonal_classifier.classify_period(
            period=9,
            revenue=3750.0,
            revenue_history=normal_history,
            event_flag="normal",
        )
        assert result.category == ShockCategory.TRANSIENT_OPERATIONAL_SLUMP, (
            f"Moderate dip should be SLUMP, got {result.category}"
        )

    def test_slump_action_mentions_proportional(
        self, seasonal_classifier, normal_history
    ):
        result = seasonal_classifier.classify_period(
            period=9, revenue=3750.0,
            revenue_history=normal_history, event_flag="normal",
        )
        action_lower = result.recommended_action.lower()
        assert "proportional" in action_lower or "reduction" in action_lower or "maintain" in action_lower


# ─────────────────────────────────────────────
#  Test 4: Nominal / Healthy
# ─────────────────────────────────────────────

class TestNominalClassification:
    """Revenue at or above cohort median should classify NOMINAL."""

    def test_healthy_revenue_is_nominal(self, seasonal_classifier, normal_history):
        result = seasonal_classifier.classify_period(
            period=9,
            revenue=5100.0,           # Slightly above median
            revenue_history=normal_history,
            event_flag="normal",
        )
        assert result.category == ShockCategory.NOMINAL

    def test_surplus_revenue_is_nominal(self, seasonal_classifier, normal_history):
        result = seasonal_classifier.classify_period(
            period=9,
            revenue=18000.0,          # Harvest windfall
            revenue_history=normal_history,
            event_flag="harvest_surplus",
        )
        # Harvest surplus should be NOMINAL (not exogenous — positive deviation)
        assert result.category == ShockCategory.NOMINAL

    def test_nominal_confidence_is_very_high(
        self, seasonal_classifier, normal_history
    ):
        result = seasonal_classifier.classify_period(
            period=9, revenue=5100.0,
            revenue_history=normal_history, event_flag="normal",
        )
        assert result.confidence >= 0.90


# ─────────────────────────────────────────────
#  Test 5: Deviation and Z-Score
# ─────────────────────────────────────────────

class TestDeviationComputation:
    """Deviation % and Z-score should be directionally correct."""

    def test_low_revenue_has_negative_deviation(
        self, seasonal_classifier, normal_history
    ):
        result = seasonal_classifier.classify_period(
            period=9, revenue=1000.0,
            revenue_history=normal_history, event_flag="normal",
        )
        assert result.deviation_pct < 0, "Low revenue should have negative deviation"

    def test_high_revenue_has_positive_deviation(
        self, seasonal_classifier, normal_history
    ):
        result = seasonal_classifier.classify_period(
            period=9, revenue=12000.0,
            revenue_history=normal_history, event_flag="normal",
        )
        assert result.deviation_pct > 0, "High revenue should have positive deviation"

    def test_low_revenue_has_negative_z_score(
        self, seasonal_classifier, normal_history
    ):
        result = seasonal_classifier.classify_period(
            period=9, revenue=500.0,
            revenue_history=normal_history, event_flag="normal",
        )
        assert result.rolling_z_score < 0, "Dramatically low revenue should have negative Z"

    def test_classify_series_returns_dataframe(self, seasonal_classifier):
        """classify_series should return a valid DataFrame with expected columns."""
        df = pd.DataFrame({
            "gross_revenue": [5000.0, 4800.0, 1000.0, 5200.0, 5100.0],
            "essential_expenses": [1500.0] * 5,
            "event_flag": ["normal", "normal", "monsoon_flood", "normal", "normal"],
        })
        result_df = seasonal_classifier.classify_series(df)
        assert isinstance(result_df, pd.DataFrame)
        assert "category" in result_df.columns
        assert len(result_df) == len(df)
        # Period 3 (monsoon_flood) should be EXOGENOUS
        assert result_df.iloc[2]["category"] == ShockCategory.TRANSIENT_EXOGENOUS_SHOCK


# ─────────────────────────────────────────────
#  Test 6: Profile Threshold Adjustment
# ─────────────────────────────────────────────

class TestProfileThresholds:
    """ERRATIC profile should have wider variance bands (more lenient thresholds)."""

    def test_erratic_thresholds_wider_than_seasonal(self):
        seasonal_clf = ShockDownturnClassifier(
            seasonal_profile=BorrowerRiskProfile.SEASONAL
        )
        erratic_clf = ShockDownturnClassifier(
            seasonal_profile=BorrowerRiskProfile.ERRATIC
        )
        # Erratic exogenous threshold should be more negative (wider band)
        assert erratic_clf.exogenous_threshold < seasonal_clf.exogenous_threshold
        assert erratic_clf.slump_threshold < seasonal_clf.slump_threshold
