# Reproducibility guide

This document summarizes how the repository materials correspond to the computations in the manuscript.

## 1. Hypergraph and payoff generation

The preprocessing pipeline for the email-network example is:

```text
src/data/HypergraphExtract.py
  -> data/email-Eu-core-hypergraph.txt
  -> src/data/HNEGGenerate.py
  -> games and payoff matrices
```

`HypergraphExtract.py` extracts a small ego-network from the email-Eu-core graph and converts cliques into hyperedges. `HNEGGenerate.py` constructs local games and payoff matrices for the hyperedges.

## 2. Transition matrix construction

`src/TransitionMatrixCalculation.py` provides:

- normal transition matrix construction,
- transition matrix construction under MSI,
- transition matrix construction under MTT,
- merging rules for overlapping MSI/MTT effects.

These routines correspond to the algebraic transition-matrix construction in the manuscript.

## 3. Stability and ESP verification

`src/EspCheck.py` implements the reachability and cycle-based ESP check:

1. enumerate all global profiles;
2. identify limit cycles in the deterministic transition graph;
3. build admissible initial profile sets;
4. verify whether each initial profile reaches a target invariant subset.

This corresponds to the verification procedure based on cycle detection and reachability checking.

## 4. Running the main example

From the repository root:

```bash
pip install -r requirements.txt
cd src
python Main.py
```

The output includes the merged transition matrix and detected cycles for the email-network HNEG under MSI and MTT.

## 5. Notes

The scripts are kept close to the manuscript computations for transparency. They are not packaged as a library; the intended use is to inspect and rerun the calculations behind the illustrative examples.
