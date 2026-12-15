
# QuantumServe

### Hybrid Quantum-Classical Optimization for Intelligent Surplus Food Redistribution

**Less waste. More nourishment.**

![Python](https://img.shields.io/badge/Python-3.13-blue)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)
![Qiskit](https://img.shields.io/badge/Quantum-Qiskit-purple)
![Flask](https://img.shields.io/badge/Backend-Flask-black)
![SQLite](https://img.shields.io/badge/Database-SQLite-blue)
![Tests](https://img.shields.io/badge/Tests-12%2F12_Passed-success)
![Benchmark](https://img.shields.io/badge/Optimal_Matches-9%2F9-success)

## Overview

QuantumServe is a full-stack research prototype that explores
the application of quantum computing to surplus food
redistribution.

The system connects food donors such as restaurants, wedding
halls and college canteens with recipient organizations,
including NGOs, shelters and community kitchens.

It uses classical exhaustive search and the Quantum
Approximate Optimization Algorithm (QAOA) to identify
efficient food allocation strategies while respecting
recipient capacity and transportation deadlines.

The project was developed as an intermediate-level project
for the Quantum Computing Virtual Internship.

## Problem Statement

Food waste and food insecurity continue to coexist in many
communities. Restaurants, events and institutional kitchens
often generate surplus food, while nearby organizations
struggle to meet their food requirements.

Redistributing this food efficiently involves several
constraints, including available quantities, recipient
capacity, transportation distance and time limitations.

QuantumServe models this challenge as a constrained
combinatorial optimization problem and investigates how
hybrid quantum-classical computing can contribute to
finding effective allocation strategies.

## Objectives

- Maximize the number of surplus meals rescued.
- Minimize transportation distance.
- Respect recipient capacity constraints.
- Respect modeled transportation deadlines.
- Prevent duplicate allocation of food batches.
- Compare classical and quantum optimization results.
- Provide interactive visualization of quantum experiments.
- Evaluate solution quality and computational performance.

## Key Features

- Interactive food redistribution dashboard.
- Food donor and recipient management.
- Custom scenario builder.
- Editable distance and travel-time matrices.
- Exact classical optimization.
- Hybrid quantum-classical QAOA optimization.
- Classical versus quantum comparison.
- Quantum energy convergence visualization.
- Quantum measurement analysis.
- Actual Qiskit circuit reconstruction.
- Quantum gate distribution visualization.
- Quantum measurement probability charts.
- Persistent experiment history using SQLite.
- Downloadable JSON experiment results.
- Downloadable quantum circuit diagrams.
- Automated software testing.
- Reproducible performance benchmarking.

## System Architecture

```mermaid
flowchart TD
    A[React Frontend] --> B[Flask REST API]
    B --> C[Scenario Validation]
    C --> D[Classical Optimizer]
    C --> E[QUBO Formulation]
    E --> F[Ising Hamiltonian]
    F --> G[QAOA Circuit]
    G --> H[Classical Parameter Optimization]
    H --> I[Quantum Simulation and Sampling]
    D --> J[Result Comparison]
    I --> J
    J --> K[SQLite Database]
    J --> L[Quantum Analytics]
    K --> A
    L --> A
```

## Quantum Computing Methodology

### 1. Binary Decision Variables

Each possible donor-recipient allocation is represented
by a binary decision variable.

A value of 1 indicates that a food batch is assigned to
a recipient, while 0 indicates that it is not assigned.

The baseline scenario contains three donors and three
recipients, resulting in nine binary decision variables
and nine qubits.

### 2. QUBO Formulation

The food redistribution problem is represented as a
Quadratic Unconstrained Binary Optimization (QUBO) model.

The objective rewards rescued meals and penalizes
transportation distance and constraint violations.

### 3. Ising Hamiltonian

The QUBO model is converted into an Ising Hamiltonian
using the relationship:

x = (1 - Z) / 2

This enables the optimization problem to be represented
using quantum operators.

### 4. Quantum Approximate Optimization Algorithm

The QAOA implementation uses:

- Hadamard gates for initial superposition.
- RZ gates for individual cost terms.
- RZZ gates for quadratic interaction terms.
- RX gates for the mixer Hamiltonian.
- Classical COBYLA optimization for parameter tuning.
- Quantum statevector simulation and measurement sampling.

Optimized quantum states are evaluated to identify
feasible food redistribution solutions.

### 5. Classical Comparison

An exhaustive classical search evaluates all possible
binary assignments and identifies the exact optimum.

The classical result serves as the reference for evaluating
the quality of the sampled QAOA solutions.

## Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | React, Vite |
| Styling | CSS |
| Visualization | Recharts |
| Icons | Lucide React |
| Backend | Python, Flask |
| Quantum Computing | Qiskit, Qiskit Aer |
| Numerical Computing | NumPy, SciPy |
| Classical Optimization | Exhaustive Search, COBYLA |
| Database | SQLite |
| Automated Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
QuantumServe/
├── backend/
│   ├── app.py
│   ├── benchmark.py
│   ├── circuit_visualizer.py
│   ├── classical_optimizer.py
│   ├── data_loader.py
│   ├── database.py
│   ├── qaoa_circuit.py
│   ├── quantum_optimizer.py
│   ├── quantum_test.py
│   ├── qubo_model.py
│   └── scenario_validator.py
├── data/
│   └── scenario.json
├── docs/
│   └── benchmark_results.csv
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── QuantumCircuit.jsx
│   │   ├── ScenarioBuilder.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── screenshots/
├── tests/
│   └── test_quantumserve.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation and Setup

### Prerequisites

- Python 3.13
- Node.js and npm
- Git
- Visual Studio Code (recommended)

Download or clone this repository and open the
QuantumServe project directory.

### Backend Setup

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the Flask backend:

```powershell
python -m backend.app
```

The backend runs at:

http://127.0.0.1:5000

The local SQLite database is initialized automatically.

### Frontend Setup

Open a separate terminal:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev -- --port 5173 --strictPort
```

Open the application in a browser:

http://localhost:5173

Keep both the Flask and React servers running.

## Application Usage

1. Open the QuantumServe dashboard.
2. Review the available food donors and recipients.
3. Modify the dataset using Scenario Builder if required.
4. Navigate to Optimization Lab.
5. Run classical optimization, quantum optimization,
   or compare both algorithms.
6. Inspect the recommended food allocation.
7. Open Quantum Analytics.
8. View the reconstructed quantum circuit.
9. Review gate counts and measurement probabilities.
10. Download experimental results.

Previously saved experiments can be reopened using
Experiment History after a browser refresh or restart.

## Baseline Experimental Results

| Metric | Result |
|--------|-------:|
| Food donors | 3 |
| Recipient organizations | 3 |
| Available meals | 130 |
| Required meals | 150 |
| Meals rescued | 130 |
| Unallocated meals | 0 |
| Unmet demand | 20 |
| Transportation distance | 11 km |
| Food rescue rate | 100% |
| Binary decision variables | 9 |
| Classical search combinations | 512 |

## Quantum Circuit Results

| Parameter | Result |
|-----------|-------:|
| Qubits | 9 |
| QAOA layers | 2 |
| Measurement samples | 8192 |
| Circuit depth | 17 |
| Total quantum gates | 81 |
| Hadamard gates | 9 |
| RX gates | 18 |
| RZ gates | 18 |
| RZZ gates | 36 |
| Valid measurement samples | 72.45% |
| Unique measured states | 165 |
| Valid unique states | 20 |
| Optimizer evaluations | 789 |
| Initial expected energy | 12776.2950 |
| Optimized expected energy | -2381.7983 |

These values correspond to a recorded baseline experiment.

## Performance Benchmarking

Three scenarios were evaluated using three random seeds
per scenario, producing nine independent comparisons.

| Scenario | Classical Meals | Quantum Meals | Optimal Matches |
|----------|----------------:|--------------:|----------------:|
| Baseline | 130 | 130 | 3/3 |
| Reduced food supply | 125 | 125 | 3/3 |
| Strict transportation deadline | 90 | 90 | 3/3 |

### Average Execution Times

| Scenario | Classical | Simulated QAOA |
|----------|----------:|---------------:|
| Baseline | 0.000819 s | 4.821014 s |
| Reduced food supply | 0.000774 s | 4.602573 s |
| Strict deadline | 0.000635 s | 4.255421 s |

### Benchmark Summary

- Total comparative trials: 9
- Optimal solutions matched: 9
- Observed optimal match rate: 100%

The results demonstrate that the simulated QAOA
implementation matched the classical optimum in all
nine tested trials.

Classical exhaustive search remains substantially faster
for the small problem instances considered.

No quantum computational speed advantage is claimed.

Complete experimental records are available in:

[Benchmark Results](docs/benchmark_results.csv)

To reproduce the experiments, run from the project root:

```powershell
python -m backend.benchmark
```

## Automated Testing

The project includes 12 automated tests covering:

- Dataset integrity.
- Classical optimization.
- Duplicate donor constraints.
- Recipient capacity constraints.
- Transportation deadlines.
- Custom scenarios.
- QUBO correctness.
- Ising Hamiltonian conversion.
- Invalid input handling.
- Unsupported capacity configurations.
- Flask and SQLite integration.
- Quantum optimization and circuit reconstruction.

Run the automated tests from the project root:

```powershell
python -m pytest tests/test_quantumserve.py -v
```

Verified result:

```text
12 passed in 7.22s
```

### Frontend Production Build

```powershell
cd frontend
npm.cmd run build
```

The production build completed successfully in 1.52 seconds,
with 2,817 modules transformed.

A non-blocking JavaScript bundle-size warning was reported.
Future optimization may include code splitting.

## Screenshots

Application screenshots and experimental evidence are
available in the [screenshots directory](screenshots/).

The screenshots document the application interface,
quantum circuits, optimization results, automated testing
and performance benchmarking.

## Target Users

- Food donation organizations.
- Non-governmental organizations.
- Community kitchens.
- Restaurants and institutional food donors.
- Food redistribution coordinators.
- Quantum computing students and researchers.

## Anticipated Impact

QuantumServe demonstrates how optimization techniques can
support more efficient allocation of surplus food.

The prototype explores opportunities to reduce food waste,
improve resource utilization and provide transparent
allocation recommendations.

It also demonstrates a practical educational application
of quantum computing to a socially relevant problem.

## Limitations

- The application uses illustrative datasets.
- Quantum computations are performed using local simulation.
- The current implementation supports up to three donors
  and three recipients.
- Each food batch can be assigned to at most one recipient.
- Some higher-order capacity constraints are unsupported.
- Transportation deadlines are simplified.
- Real-time traffic and food safety verification are not
  implemented.
- Quantum advantage has not been demonstrated.
- The observed optimal match rate applies only to the
  nine benchmark trials.

This is a research prototype, not a production food
safety or logistics management system.

## Future Scope

- Larger food redistribution networks.
- Split-batch food allocation.
- Advanced constraint encoding.
- Real-time traffic and mapping integration.
- Donor and recipient authentication.
- Verified food safety and freshness tracking.
- Physical quantum hardware experiments.
- Alternative quantum optimization algorithms.
- Cloud deployment and improved scalability.

## Acknowledgements

This project was developed as part of the Quantum Computing
Virtual Internship learning experience.

The project uses the Qiskit ecosystem, open-source
scientific computing libraries and modern web development
technologies.

AI-assisted development tools were used to support project
planning, implementation, debugging, testing and
documentation. Application execution and experimental
verification were performed locally.

---

**QuantumServe — Technology for Humanity**

Exploring quantum computing for a more sustainable future.
