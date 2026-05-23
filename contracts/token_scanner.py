"""
Token Scanner - GenLayer Intelligent Contract
Wraps rugcheck token risk analysis using GoPlus API.
"""

from genlayer import *
import time

# Risk factor weights (total = 1.0)
RISK_WEIGHTS = {
    "is_honeypot": 0.20,
    "is_open_source": 0.10,  # negative factor (open source = good)
    "owner_change_balance": 0.10,
    "can_take_back_liquidity": 0.12,
    "hidden_owner": 0.10,
    "selfdestruct": 0.08,
    "external_call": 0.05,
    "is_proxy": 0.05,
    "malicious_behavior": 0.10,
    "slippage_modifiable": 0.05,
    "is_blacklisted": 0.05,
}

# Risk thresholds
RISK_THRESHOLDS = {
    "LOW": (80, 100),
    "MEDIUM": (60, 79),
    "HIGH": (40, 59),
    "CRITICAL": (0, 39),
}


@contract
class TokenScanner:
    def __init__(self):
        self.scans = Storage[dict]()
        self.scan_history = Storage[list]()

    def scan_token(self, token_address: str) -> dict:
        """
        Scan a token for risk factors using GoPlus API.
        
        Args:
            token_address: The contract address of the token to scan
            
        Returns:
            dict with scan results including score, level, and risk factors
        """
        # Fetch token data from GoPlus API
        response = gl.fetch(
            f"https://api.gopluslabs.io/api/v1/token_security/1?contract_addresses={token_address}"
        )
        data = response.json()
        
        # Extract risk factors
        factors = self._extract_factors(data)
        
        # Calculate risk score
        score = self._calculate_score(factors)
        
        # Get risk level
        level = self.get_risk_level(score)
        
        # Build result
        result = {
            "token_address": token_address,
            "token_name": data.get("token_name", "Unknown"),
            "token_symbol": data.get("token_symbol", "Unknown"),
            "score": score,
            "level": level,
            "risk_factors": [k for k, v in factors.items() if v is True],
            "holder_count": data.get("holder_count", 0),
            "total_supply": data.get("total_supply", "0"),
            "scan_timestamp": time.time(),
        }
        
        # Store in history
        self.scans[token_address] = result
        
        # Update scan history (keep last 10)
        history = self.scan_history.get_or_default([])
        history.append(result)
        if len(history) > 10:
            history = history[-10:]
        self.scan_history = history
        
        return result

    def get_scan_history(self) -> list:
        """
        Get the last 10 scan results.
        
        Returns:
            list of scan results
        """
        return self.scan_history.get_or_default([])

    def get_risk_level(self, score: int) -> str:
        """
        Classify risk score into level.
        
        Args:
            score: Risk score (0-100)
            
        Returns:
            Risk level string: LOW, MEDIUM, HIGH, or CRITICAL
        """
        if score >= 80:
            return "LOW"
        elif score >= 60:
            return "MEDIUM"
        elif score >= 40:
            return "HIGH"
        else:
            return "CRITICAL"

    def _extract_factors(self, raw_data: dict) -> dict:
        """
        Extract risk factors from GoPlus API response.
        
        Args:
            raw_data: Raw API response from GoPlus
            
        Returns:
            dict of risk factors and their boolean values
        """
        # Handle empty or malformed data
        if not raw_data or "result" not in raw_data:
            return {k: True for k in RISK_WEIGHTS.keys()}
        
        result = raw_data.get("result", {})
        if not result:
            return {k: True for k in RISK_WEIGHTS.keys()}
        
        # Get first token data (API returns dict keyed by address)
        token_data = list(result.values())[0] if result else {}
        
        # Extract factors with default values
        factors = {}
        for factor in RISK_WEIGHTS.keys():
            if factor == "is_open_source":
                # Inverted logic: ABSENCE is risky
                factors[factor] = not bool(token_data.get("is_open_source", False))
            else:
                factors[factor] = bool(token_data.get(factor, False))
        
        return factors

    def _calculate_score(self, factors: dict) -> int:
        """
        Calculate weighted risk score.
        
        Args:
            factors: dict of risk factors and their boolean values
            
        Returns:
            Risk score (0-100)
        """
        total_penalty = 0.0
        
        for factor, weight in RISK_WEIGHTS.items():
            if factors.get(factor, False):
                total_penalty += weight
        
        score = int((1.0 - total_penalty) * 100)
        
        # Clamp to [0, 100]
        return max(0, min(100, score))
