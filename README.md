# 🛡️ Token Scanner - GenLayer Intelligent Contract

**A token risk scanner that uses GenLayer's Intelligent Contracts to analyze ERC-20 tokens via GoPlus API.**

## What It Does

Token Scanner wraps rugcheck-style token risk analysis logic into a GenLayer Intelligent Contract. It can:

- **Scan any ERC-20 token** for 11 risk factors (honeypot, hidden owner, selfdestruct, etc.)
- **Calculate a weighted risk score** (0-100) based on factor severity
- **Classify risk levels**: LOW (80-100), MEDIUM (60-79), HIGH (40-59), CRITICAL (0-39)
- **Store scan history** on-chain via GenLayer contract storage
- **Fetch live data** from GoPlus API using GenLayer's native `gl.fetch()` — no oracle needed!

## Quick Start

### Install dependencies

```bash
cd /root/genlayer-token-scanner
pip install -r requirements.txt
```

### Run the demo

```bash
python scripts/demo.py
```

This simulates GoPlus API responses and runs through the risk scoring engine for 4 scenarios:
- 🟢 Safe token (USDC-like)
- 🟡 Suspicious token (low liquidity)
- 🔴 Dangerous token (scam)
- 🟠 Mixed risk token

### Run tests

```bash
python -m pytest tests/ -v
```

## How It Works

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  GoPlus API     │────▶│  Risk Factors    │────▶│  Weighted Score │
│  (gl.fetch())   │     │  (11 factors)    │     │  (0-100)        │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                                                          │
                                                          ▼
                                                  ┌─────────────────┐
                                                  │  Risk Level     │
                                                  │  LOW/MED/HIGH/  │
                                                  │  CRITICAL       │
                                                  └─────────────────┘
```

### Risk Factors & Weights

| Factor | Weight | Description |
|--------|--------|-------------|
| `is_honeypot` | 20% | Token prevents selling |
| `can_take_back_liquidity` | 12% | Owner can drain liquidity |
| `is_open_source` | 10% | Inverted: absence = risky |
| `owner_change_balance` | 10% | Owner can modify balances |
| `hidden_owner` | 10% | Ownership is concealed |
| `malicious_behavior` | 10% | Known malicious patterns |
| `selfdestruct` | 8% | Contract can self-destruct |
| `external_call` | 5% | Makes external calls |
| `is_proxy` | 5% | Proxy contract pattern |
| `slippage_modifiable` | 5% | Slippage can be changed |
| `is_blacklisted` | 5% | On token blacklist |

### Score Formula

```
score = (1.0 - total_penalty) * 100
```

Where `total_penalty` is the sum of weights for all flagged risk factors.

## GenLayer Deployment

This contract is designed to be deployed on GenLayer testnet:

```bash
# Install GenLayer CLI
pip install genlayer

# Deploy the contract
genlayer deploy contracts/token_scanner.py

# Interact with the contract
genlayer call <contract_address> scan_token "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
```

### Prerequisites

- GenLayer CLI installed (`pip install genlayer`)
- GenLayer testnet access
- ETH on testnet for gas

## Project Structure

```
genlayer-token-scanner/
├── contracts/
│   └── token_scanner.py    # Main GenLayer Intelligent Contract
├── tests/
│   └── test_scanner.py     # Pytest test suite (12+ tests)
├── scripts/
│   └── demo.py             # Standalone demo (no GenLayer needed)
├── requirements.txt        # Dependencies
└── README.md               # This file
```

## Key Differentiator

Unlike regular smart contracts, GenLayer Intelligent Contracts can:

1. **Fetch web data** via `gl.fetch()` — no oracle needed
2. **Run Python code** with full standard library access
3. **Store complex data** in contract storage
4. **Execute off-chain** with on-chain settlement

This makes them ideal for token analysis where you need real-time API data.

## Learn More

- [GenLayer Documentation](https://genlayer.com/docs)
- [GoPlus API](https://docs.gopluslabs.io/)
- [GenLayer Intelligent Contracts](https://genlayer.com/intelligent-contracts)
