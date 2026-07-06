# HNEG-A stability verification code

This repository contains the code and data used for the illustrative examples in the manuscript on the stability of hyper-networked evolutionary games under cross-group attacks.

The scripts construct hyper-networked evolutionary game instances, compute transition matrices under normal evolution, malicious strategy injection (MSI), and malicious topology tampering (MTT), and verify evolutionary stable profiles through cycle and reachability checks.

## Repository structure

```text
.
├── README.md
├── requirements.txt
├── src/
│   ├── Main.py
│   ├── EspCheck.py
│   ├── GraphOperation.py
│   ├── TransitionMatrixCalculation.py
│   └── data/
│       ├── HNEGGenerate.py
│       ├── HypergraphExtract.py
│       ├── email-Eu-core.txt
│       └── email-Eu-core-hypergraph.txt
├── data/
│   ├── email-Eu-core.txt
│   ├── email-Eu-core-hypergraph.txt
│   └── PGG_results.json
└── docs/
    ├── data_preprocessing.md
    └── reproducibility.md
```

## Environment

The code was prepared for Python 3.10+.

Install dependencies with:

```bash
pip install -r requirements.txt
```

The core transition-matrix and ESP verification scripts use only the Python standard library. `networkx` and `matplotlib` are required for graph extraction and optional visualization.

## Quick start

Run the main email-network example:

```bash
cd src
python Main.py
```

The script constructs a public-goods-game HNEG, applies MSI and MTT mechanisms, computes the merged transition matrix, prints the transition matrix, and reports all detected limit cycles.

## Data

- `data/email-Eu-core.txt`: edge-list data used to extract the reduced email-network example.
- `data/email-Eu-core-hypergraph.txt`: reduced hypergraph generated from the email network.
- `data/PGG_results.json`: generated public-goods-game payoff data.

Additional notes on preprocessing are provided in `docs/data_preprocessing.md`.

## Main scripts

- `src/Main.py`: constructs the email-network example and computes the transition matrix under MSI and MTT.
- `src/TransitionMatrixCalculation.py`: transition matrix construction under normal, MSI, and MTT settings.
- `src/EspCheck.py`: cycle detection and ESP verification by reachability.
- `src/GraphOperation.py`: profile enumeration and optional directed graph utilities.
- `src/data/HNEGGenerate.py`: generation of hyperedge games and payoff matrices.
- `src/data/HypergraphExtract.py`: extraction of a reduced hypergraph from `email-Eu-core.txt`.

## Reproducibility note

The code is intended to support the reproducibility of the illustrative examples and algorithmic procedures described in the manuscript. See `docs/reproducibility.md` for the mapping between scripts and manuscript components.
