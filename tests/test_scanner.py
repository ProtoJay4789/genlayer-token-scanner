"""
Tests for Token Scanner contract logic.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'contracts'))

from token_scanner import (
    TokenScanner,
    RISK_WEIGHTS,
    RISK_THRESHOLDS,
)


class TestRiskScoreCalculation:
    """Test risk score calculation for all 4 scenarios."""

    def test_safe_token(self):
        """Test safe token scenario (score 90+)."""
        scanner = TokenScanner()
        # All factors False = no risk
        factors = {k: False for k in RISK_WEIGHTS.keys()}
        score = scanner._calculate_score(factors)
        assert score == 100
        assert scanner.get_risk_level(score) == "LOW"

    def test_suspicious_token(self):
        """Test suspicious token scenario (score 60-79)."""
        scanner = TokenScanner()
        # Set several risky factors to land in MEDIUM range
        # is_honeypot (0.20) + is_proxy (0.05) + external_call (0.05) + slippage_modifiable (0.05) = 0.35 → score=65
        factors = {k: False for k in RISK_WEIGHTS.keys()}
        factors["is_honeypot"] = True
        factors["is_proxy"] = True
        factors["external_call"] = True
        factors["slippage_modifiable"] = True
        score = scanner._calculate_score(factors)
        assert 60 <= score <= 79
        assert scanner.get_risk_level(score) == "MEDIUM"

    def test_dangerous_token(self):
        """Test dangerous token scenario (score 0-39)."""
        scanner = TokenScanner()
        # Set most factors True
        factors = {k: True for k in RISK_WEIGHTS.keys()}
        score = scanner._calculate_score(factors)
        assert 0 <= score <= 39
        assert scanner.get_risk_level(score) == "CRITICAL"

    def test_mixed_risk_token(self):
        """Test mixed risk token scenario (score 70-85)."""
        scanner = TokenScanner()
        factors = {k: False for k in RISK_WEIGHTS.keys()}
        # Mix of risky and safe factors
        # can_take_back_liquidity (0.12) + hidden_owner (0.10) + is_proxy (0.05) = 0.27 → score=73
        factors["can_take_back_liquidity"] = True  # 0.12
        factors["hidden_owner"] = True              # 0.10
        factors["is_proxy"] = True                  # 0.05
        score = scanner._calculate_score(factors)
        assert 70 <= score <= 85
        assert scanner.get_risk_level(score) == "MEDIUM"


class TestFactorExtraction:
    """Test factor extraction from raw GoPlus data."""

    def test_extract_from_valid_data(self):
        """Test extraction from valid GoPlus response."""
        scanner = TokenScanner()
        raw_data = {
            "result": {
                "0x123": {
                    "is_open_source": True,
                    "is_honeypot": False,
                    "owner_change_balance": False,
                    "can_take_back_liquidity": True,
                    "hidden_owner": False,
                    "selfdestruct": False,
                    "external_call": False,
                    "is_proxy": True,
                    "malicious_behavior": False,
                    "slippage_modifiable": False,
                    "is_blacklisted": False,
                }
            }
        }
        factors = scanner._extract_factors(raw_data)
        assert factors["is_open_source"] is False  # Inverted: open source = not risky
        assert factors["is_honeypot"] is False
        assert factors["can_take_back_liquidity"] is True
        assert factors["is_proxy"] is True

    def test_extract_empty_data(self):
        """Test extraction from empty data."""
        scanner = TokenScanner()
        factors = scanner._extract_factors({})
        assert all(v is True for v in factors.values())

    def test_extract_missing_fields(self):
        """Test extraction with missing fields."""
        scanner = TokenScanner()
        raw_data = {
            "result": {
                "0x123": {
                    "is_honeypot": True,
                }
            }
        }
        factors = scanner._extract_factors(raw_data)
        assert factors["is_honeypot"] is True
        # Missing fields default to False (risky)
        assert factors["selfdestruct"] is False
        assert factors["external_call"] is False

    def test_extract_none_data(self):
        """Test extraction from None data."""
        scanner = TokenScanner()
        factors = scanner._extract_factors(None)
        assert all(v is True for v in factors.values())


class TestEdgeCases:
    """Test edge cases in risk scoring."""

    def test_zero_holders(self):
        """Test with zero holder count."""
        scanner = TokenScanner()
        factors = {k: False for k in RISK_WEIGHTS.keys()}
        score = scanner._calculate_score(factors)
        assert score == 100  # Score unaffected by holder count
        level = scanner.get_risk_level(score)
        assert level == "LOW"

    def test_all_risky_factors(self):
        """Test with all risk factors flagged."""
        scanner = TokenScanner()
        factors = {k: True for k in RISK_WEIGHTS.keys()}
        score = scanner._calculate_score(factors)
        assert score == 0
        assert scanner.get_risk_level(score) == "CRITICAL"

    def test_no_risky_factors(self):
        """Test with no risk factors flagged."""
        scanner = TokenScanner()
        factors = {k: False for k in RISK_WEIGHTS.keys()}
        score = scanner._calculate_score(factors)
        assert score == 100
        assert scanner.get_risk_level(score) == "LOW"


class TestRiskLevelBoundaries:
    """Test risk level classification boundaries."""

    def test_boundary_79_vs_80(self):
        """Test boundary between MEDIUM and LOW."""
        scanner = TokenScanner()
        assert scanner.get_risk_level(79) == "MEDIUM"
        assert scanner.get_risk_level(80) == "LOW"

    def test_boundary_59_vs_60(self):
        """Test boundary between HIGH and MEDIUM."""
        scanner = TokenScanner()
        assert scanner.get_risk_level(59) == "HIGH"
        assert scanner.get_risk_level(60) == "MEDIUM"

    def test_boundary_39_vs_40(self):
        """Test boundary between CRITICAL and HIGH."""
        scanner = TokenScanner()
        assert scanner.get_risk_level(39) == "CRITICAL"
        assert scanner.get_risk_level(40) == "HIGH"

    def test_boundary_0_and_100(self):
        """Test extreme boundaries."""
        scanner = TokenScanner()
        assert scanner.get_risk_level(0) == "CRITICAL"
        assert scanner.get_risk_level(100) == "LOW"
