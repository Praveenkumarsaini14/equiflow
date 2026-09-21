"""
EquiFlow — Unit Tests: Adaptive Repayment Engine
=================================================
Tests contractual invariants of the ARE:
  1. Installment never drops below floor (α × EMI)
  2. Surplus payments accelerate principal reduction
  3. Tenure cannot exceed max extension cap
  4. Zero-revenue edge case handled gracefully
  5. Interest decomposition is always non-negative
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
import numpy as np
import pandas as pd

from engine import AdaptiveRepaymentEngine, PeriodResult


# ─────────────────────────────────────────────
#  Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def standard_engine():
    return AdaptiveRepaymentEngine(alpha=0.20, beta=0.40, max_tenure_multiplier=1.35)


@pytest.fixture
def sample_ledger():
    """52-week synthetic ledger for simulation tests."""
    rng = np.random.default_rng(42)
    weeks = range(52)
    return pd.DataFrame({
        "week_number": list(range(1, 53)),
        "gross_revenue": [
            500 if 22 <= i <= 28 else 8000 if 38 <= i <= 46 else 3500 + rng.uniform(-500, 500)
            for i in weeks
        ],
        "essential_expenses": [1200.0] * 52,
        "net_cash_flow": [0.0] * 52,
        "event_flag": [
            "monsoon_flood" if 22 <= i <= 28 else
            "harvest_surplus" if 38 <= i <= 46 else "normal"
            for i in weeks
        ],
    })


@pytest.fixture
def base_loan_params():
    return dict(
        principal=20000.0,
        annual_rate=0.24,       # 24% per annum
        rate_per_period=0.24 / 52,
        target_emi=20000 * (0.24/52 * (1 + 0.24/52)**52) / ((1 + 0.24/52)**52 - 1),
        contracted_tenure=52,
    )


# ─────────────────────────────────────────────
#  Test 1: Floor Invariant
# ─────────────────────────────────────────────

class TestFloorInvariant:
    """
    Contractual guarantee: P_t ≥ α × EMI_target for all t.
    Even with zero revenue, borrower pays at least the floor.
    """

    def test_floor_held_at_zero_revenue(self, standard_engine, base_loan_params):
        """P_t ≥ floor even when revenue = 0."""
        result = standard_engine.evaluate_period(
            period=1,
            revenue=0.0,
            opex=0.0,
            living_floor=0.0,
            target_emi=base_loan_params["target_emi"],
            unpaid_principal=base_loan_params["principal"],
            rate_per_period=base_loan_params["rate_per_period"],
            contracted_tenure=base_loan_params["contracted_tenure"],
        )
        expected_floor = standard_engine.alpha * base_loan_params["target_emi"]
        assert result.allocated_payment >= expected_floor - 0.01, (
            f"Floor violated: ₹{result.allocated_payment:.2f} < floor ₹{expected_floor:.2f}"
        )

    def test_floor_held_at_low_revenue(self, standard_engine, base_loan_params):
        """P_t ≥ floor when revenue barely covers living expenses."""
        result = standard_engine.evaluate_period(
            period=5,
            revenue=1000.0,     # Low revenue (below EMI)
            opex=600.0,
            living_floor=300.0,
            target_emi=base_loan_params["target_emi"],
            unpaid_principal=base_loan_params["principal"],
            rate_per_period=base_loan_params["rate_per_period"],
            contracted_tenure=base_loan_params["contracted_tenure"],
        )
        expected_floor = standard_engine.alpha * base_loan_params["target_emi"]
        assert result.allocated_payment >= expected_floor - 0.01

    def test_floor_consistent_across_alpha_values(self, base_loan_params):
        """Floor scales correctly with different alpha settings."""
        for alpha in [0.10, 0.15, 0.20, 0.25, 0.30]:
            engine = AdaptiveRepaymentEngine(alpha=alpha, beta=0.40)
            result = engine.evaluate_period(
                period=1,
                revenue=0.0, opex=0.0, living_floor=0.0,
                target_emi=base_loan_params["target_emi"],
                unpaid_principal=base_loan_params["principal"],
                rate_per_period=base_loan_params["rate_per_period"],
                contracted_tenure=base_loan_params["contracted_tenure"],
            )
            expected = alpha * base_loan_params["target_emi"]
            assert result.allocated_payment >= expected - 0.01, (
                f"alpha={alpha}: floor={expected:.2f}, got={result.allocated_payment:.2f}"
            )

    def test_floor_emi_field_matches_alpha(self, standard_engine, base_loan_params):
        """PeriodResult.floor_emi should equal α × EMI."""
        result = standard_engine.evaluate_period(
            period=1,
            revenue=500.0, opex=200.0, living_floor=150.0,
            target_emi=base_loan_params["target_emi"],
            unpaid_principal=base_loan_params["principal"],
            rate_per_period=base_loan_params["rate_per_period"],
            contracted_tenure=base_loan_params["contracted_tenure"],
        )
        expected = standard_engine.alpha * base_loan_params["target_emi"]
        assert abs(result.floor_emi - expected) < 0.01


# ─────────────────────────────────────────────
#  Test 2: Surplus Acceleration
# ─────────────────────────────────────────────

class TestSurplusAcceleration:
    """
    When NACF >> EMI, surplus reduces principal faster than static schedule.
    """

    def test_high_revenue_exceeds_emi(self, standard_engine, base_loan_params):
        """High-revenue period allocates more than static EMI."""
        result = standard_engine.evaluate_period(
            period=1,
            revenue=50000.0,    # Harvest windfall
            opex=5000.0,
            living_floor=10000.0,
            target_emi=base_loan_params["target_emi"],
            unpaid_principal=base_loan_params["principal"],
            rate_per_period=base_loan_params["rate_per_period"],
            contracted_tenure=base_loan_params["contracted_tenure"],
        )
        assert result.allocated_payment >= base_loan_params["target_emi"], (
            "Surplus period should allocate ≥ target EMI"
        )
        assert result.status == "SURPLUS_ACCELERATION"

    def test_surplus_reduces_principal_faster(self, standard_engine, base_loan_params):
        """Surplus period leaves less remaining principal than static."""
        result = standard_engine.evaluate_period(
            period=1,
            revenue=50000.0,
            opex=5000.0,
            living_floor=10000.0,
            target_emi=base_loan_params["target_emi"],
            unpaid_principal=base_loan_params["principal"],
            rate_per_period=base_loan_params["rate_per_period"],
            contracted_tenure=base_loan_params["contracted_tenure"],
        )
        static_remaining = result.static_remaining_principal
        equiflow_remaining = result.remaining_principal
        assert equiflow_remaining <= static_remaining, (
            f"Surplus should reduce principal faster: "
            f"EquiFlow ₹{equiflow_remaining:.2f} vs Static ₹{static_remaining:.2f}"
        )

    def test_principal_is_non_negative(self, standard_engine, base_loan_params):
        """Remaining principal should never go below zero."""
        for revenue in [0, 500, 5000, 50000, 500000]:
            result = standard_engine.evaluate_period(
                period=1,
                revenue=float(revenue), opex=100.0, living_floor=200.0,
                target_emi=base_loan_params["target_emi"],
                unpaid_principal=base_loan_params["principal"],
                rate_per_period=base_loan_params["rate_per_period"],
                contracted_tenure=base_loan_params["contracted_tenure"],
            )
            assert result.remaining_principal >= 0.0, (
                f"Negative principal at revenue={revenue}: ₹{result.remaining_principal:.2f}"
            )


# ─────────────────────────────────────────────
#  Test 3: Tenure Extension Cap
# ─────────────────────────────────────────────

class TestTenureExtensionCap:
    """
    T_revised ≤ T_contracted × (1 + λ_max)
    """

    def test_simulation_does_not_exceed_max_tenure(
        self, standard_engine, sample_ledger, base_loan_params
    ):
        """Full simulation should close within max_tenure_multiplier × contracted tenure."""
        contracted = 52
        results, summary = standard_engine.simulate(
            cashflow_df=sample_ledger,
            principal=base_loan_params["principal"],
            annual_rate=0.24,
            contracted_tenure=contracted,
        )
        max_allowed = int(contracted * standard_engine.max_tenure_multiplier)
        assert summary.equiflow_periods_to_closure <= max_allowed, (
            f"Tenure exceeded cap: {summary.equiflow_periods_to_closure} > {max_allowed}"
        )

    def test_zero_revenue_does_not_infinite_loop(self, base_loan_params):
        """Engine should terminate even on all-zero revenue ledger."""
        engine = AdaptiveRepaymentEngine(alpha=0.20, beta=0.40)
        zero_ledger = pd.DataFrame({
            "gross_revenue": [0.0] * 52,
            "essential_expenses": [0.0] * 52,
        })
        results, summary = engine.simulate(
            cashflow_df=zero_ledger,
            principal=10000.0,
            annual_rate=0.24,
            contracted_tenure=52,
        )
        assert len(results) <= 52   # Should not run infinitely


# ─────────────────────────────────────────────
#  Test 4: Interest Decomposition
# ─────────────────────────────────────────────

class TestInterestDecomposition:
    """
    Interest portion ≥ 0, principal portion ≥ 0.
    allocated_payment ≈ interest + principal (within rounding).
    """

    @pytest.mark.parametrize("revenue,opex", [
        (0.0, 0.0), (2000.0, 500.0), (10000.0, 2000.0), (50000.0, 10000.0),
    ])
    def test_payment_decomposition_non_negative(
        self, standard_engine, base_loan_params, revenue, opex
    ):
        result = standard_engine.evaluate_period(
            period=1,
            revenue=revenue, opex=opex, living_floor=opex * 0.3,
            target_emi=base_loan_params["target_emi"],
            unpaid_principal=base_loan_params["principal"],
            rate_per_period=base_loan_params["rate_per_period"],
            contracted_tenure=base_loan_params["contracted_tenure"],
        )
        assert result.interest_portion >= 0.0, "Interest must be ≥ 0"
        assert result.principal_portion >= 0.0, "Principal reduction must be ≥ 0"

    def test_payment_equals_interest_plus_principal(
        self, standard_engine, base_loan_params
    ):
        result = standard_engine.evaluate_period(
            period=1,
            revenue=5000.0, opex=1000.0, living_floor=500.0,
            target_emi=base_loan_params["target_emi"],
            unpaid_principal=base_loan_params["principal"],
            rate_per_period=base_loan_params["rate_per_period"],
            contracted_tenure=base_loan_params["contracted_tenure"],
        )
        total = result.interest_portion + result.principal_portion
        assert abs(total - result.allocated_payment) < 1.0, (
            f"Payment decomposition mismatch: {result.interest_portion:.2f} + "
            f"{result.principal_portion:.2f} ≠ {result.allocated_payment:.2f}"
        )


# ─────────────────────────────────────────────
#  Test 5: Alpha / Beta Validation
# ─────────────────────────────────────────────

class TestParameterValidation:
    """Engine should reject out-of-range parameters."""

    def test_alpha_below_minimum_raises(self):
        with pytest.raises(ValueError, match="alpha"):
            AdaptiveRepaymentEngine(alpha=0.05)

    def test_alpha_above_maximum_raises(self):
        with pytest.raises(ValueError, match="alpha"):
            AdaptiveRepaymentEngine(alpha=0.50)

    def test_beta_below_minimum_raises(self):
        with pytest.raises(ValueError, match="beta"):
            AdaptiveRepaymentEngine(beta=0.10)

    def test_tenure_multiplier_below_one_raises(self):
        with pytest.raises(ValueError, match="max_tenure_multiplier"):
            AdaptiveRepaymentEngine(max_tenure_multiplier=0.90)
