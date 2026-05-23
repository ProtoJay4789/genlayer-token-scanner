"""
Token Scanner Demo - Standalone simulation (no GenLayer runtime needed).

Simulates GoPlus API responses and runs through the risk scoring engine.
Run: python scripts/demo.py
"""

import sys
import os

# Mock genlayer module for standalone execution
from unittest.mock import MagicMock


class MockStorageDescriptor:
    """Descriptor that mimics GenLayer Storage class attributes."""
    def __init__(self, type_arg=None):
        self.type_arg = type_arg
        self.name = None
    def __set_name__(self, owner, name):
        self.name = name
    def _make_default(self):
        return {} if self.type_arg is dict else [] if self.type_arg is list else {}
    def __get__(self, instance, owner):
        if instance is None:
            return self
        attr_name = f'_genlayer_storage_{self.name}'
        if not hasattr(instance, attr_name):
            setattr(instance, attr_name, self._make_default())
        storage_obj = getattr(instance, attr_name)
        return MockStorageInstance(storage_obj)
    def __set__(self, instance, value):
        attr_name = f'_genlayer_storage_{self.name}'
        current = getattr(instance, attr_name, None)
        if current is not None and isinstance(current, dict) and isinstance(value, dict):
            current.clear()
            current.update(value)
        elif current is not None and isinstance(current, list) and isinstance(value, list):
            current.clear()
            current.extend(value)
        else:
            setattr(instance, attr_name, value)


class MockStorageInstance:
    def __init__(self, data):
        self._data = data
    def get_or_default(self, default=None):
        if isinstance(self._data, dict):
            return self._data.get('value', default)
        return self._data if self._data is not None else default


class MockStorageFactory:
    def __init__(self, type_arg):
        self._type_arg = type_arg
    def __call__(self):
        return MockStorageDescriptor(type_arg=self._type_arg)


class MockStorage:
    def __class_getitem__(cls, type_arg):
        return MockStorageFactory(type_arg=type_arg)


mock_genlayer = MagicMock()
mock_genlayer.Storage = MockStorage
mock_genlayer.contract = lambda cls: cls
mock_genlayer.gl = MagicMock()
sys.modules['genlayer'] = mock_genlayer

# Now import from contracts
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'contracts'))
from token_scanner import TokenScanner, RISK_WEIGHTS


# Simulated GoPlus API responses
SCENARIOS = {
    "Safe Token (USDC-like)": {
        "result": {
            "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48": {
                "token_name": "USD Coin",
                "token_symbol": "USDC",
                "is_open_source": True,
                "is_honeypot": False,
                "owner_change_balance": False,
                "can_take_back_liquidity": False,
                "hidden_owner": False,
                "selfdestruct": False,
                "external_call": False,
                "is_proxy": False,
                "malicious_behavior": False,
                "slippage_modifiable": False,
                "is_blacklisted": False,
                "holder_count": 4500000,
                "total_supply": "100000000000000",
            }
        }
    },
    "Suspicious Token (Low liquidity)": {
        "result": {
            "0xDEAD...BEEF": {
                "token_name": "MemeCoin100x",
                "token_symbol": "MEME",
                "is_open_source": False,
                "is_honeypot": False,
                "owner_change_balance": False,
                "can_take_back_liquidity": False,
                "hidden_owner": True,
                "selfdestruct": False,
                "external_call": True,
                "is_proxy": True,
                "malicious_behavior": False,
                "slippage_modifiable": True,
                "is_blacklisted": False,
                "holder_count": 150,
                "total_supply": "1000000000000000000000000",
            }
        }
    },
    "Dangerous Token (Scam)": {
        "result": {
            "0xSCAM...SCAM": {
                "token_name": "SafeMoonClone",
                "token_symbol": "SCAM",
                "is_open_source": False,
                "is_honeypot": True,
                "owner_change_balance": True,
                "can_take_back_liquidity": True,
                "hidden_owner": True,
                "selfdestruct": True,
                "external_call": True,
                "is_proxy": True,
                "malicious_behavior": True,
                "slippage_modifiable": True,
                "is_blacklisted": True,
                "holder_count": 25,
                "total_supply": "99999999999999999999999999",
            }
        }
    },
    "Mixed Risk Token": {
        "result": {
            "0xMIXD...0001": {
                "token_name": "NewDefiToken",
                "token_symbol": "NDT",
                "is_open_source": True,
                "is_honeypot": False,
                "owner_change_balance": True,
                "can_take_back_liquidity": False,
                "hidden_owner": False,
                "selfdestruct": False,
                "external_call": True,
                "is_proxy": False,
                "malicious_behavior": False,
                "slippage_modifiable": False,
                "is_blacklisted": False,
                "holder_count": 850,
                "total_supply": "50000000000000000000000",
            }
        }
    },
}


def print_header(title: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"🔍 {title}")
    print("=" * 60)


def print_result(result: dict) -> None:
    """Print scan result with formatting."""
    score = result["score"]
    level = result["level"]
    
    # Emoji for level
    level_emojis = {
        "LOW": "🟢",
        "MEDIUM": "🟡",
        "HIGH": "🟠",
        "CRITICAL": "🔴",
    }
    
    print(f"\n  📝 Token: {result['token_name']} ({result['token_symbol']})")
    print(f"  📌 Address: {result['token_address'][:20]}...")
    print(f"  👥 Holders: {result['holder_count']:,}")
    print(f"  📊 Supply: {result['total_supply'][:20]}...")
    print(f"\n  {level_emojis[level]} Score: {score}/100 ({level})")
    
    if result["risk_factors"]:
        print(f"\n  ⚠️  Risk Factors:")
        for factor in result["risk_factors"]:
            weight = RISK_WEIGHTS.get(factor, 0)
            print(f"     • {factor} (weight: {weight:.0%})")
    else:
        print(f"\n  ✅ No risk factors detected!")


def main():
    """Run the demo simulation."""
    print("\n" + "🌟" * 30)
    print("  GENLAYER TOKEN SCANNER - STANDALONE DEMO")
    print("🌟" * 30)
    print("\nSimulating GoPlus API responses...")
    print("This demonstrates the risk scoring engine without GenLayer runtime.\n")
    
    scanner = TokenScanner()
    
    for scenario_name, api_response in SCENARIOS.items():
        print_header(scenario_name)
        
        # Extract token address from response
        token_address = list(api_response["result"].keys())[0]
        
        # Manually run the scoring (simulating contract behavior)
        factors = scanner._extract_factors(api_response)
        score = scanner._calculate_score(factors)
        level = scanner.get_risk_level(score)
        
        result = {
            "token_address": token_address,
            "token_name": api_response["result"][token_address].get("token_name", "Unknown"),
            "token_symbol": api_response["result"][token_address].get("token_symbol", "Unknown"),
            "score": score,
            "level": level,
            "risk_factors": [k for k, v in factors.items() if v is True],
            "holder_count": api_response["result"][token_address].get("holder_count", 0),
            "total_supply": api_response["result"][token_address].get("total_supply", "0"),
        }
        
        print_result(result)
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 SUMMARY")
    print("=" * 60)
    print(f"  Scanned: {len(SCENARIOS)} tokens")
    print(f"  Risk Weights: {len(RISK_WEIGHTS)} factors")
    print(f"\n  Score Ranges:")
    print(f"    🟢 LOW (80-100): Safe tokens")
    print(f"    🟡 MEDIUM (60-79): Suspicious tokens")
    print(f"    🟠 HIGH (40-59): Dangerous tokens")
    print(f"    🔴 CRITICAL (0-39): Scam tokens")
    print("\n  This scoring logic is wrapped in a GenLayer Intelligent Contract")
    print("  that fetches live data from GoPlus API via gl.fetch().\n")


if __name__ == "__main__":
    main()
