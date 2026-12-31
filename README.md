# Pharmacokinetic Modeling and Simulation Laboratory

An interactive educational application demonstrating a simplified one-compartment pharmacokinetic model with first-order elimination.

## Features

- Interactive concentration-time simulation
- Single-dose and repeated-dose concentration curves
- Half-life comparisons
- Sensitivity heatmap for half-life and dosing interval
- Downloadable simulation data (CSV)
- Equations, assumptions, and limitations

## Model

For a single instantaneous input:

\[
C(t)=C_0e^{-kt}, \qquad k=\frac{\ln 2}{t_{1/2}}
\]

For repeated instantaneous inputs, the model sums the remaining contribution from each dose:

\[
C_{total}(t)=\sum_{t_i\leq t} C_0e^{-k(t-t_i)}
\]

## Run locally

1. Install Python 3.10 or later.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the app:

   ```bash
   streamlit run app.py
   ```

## Run on an Android phone

You can use a browser-based Python environment that supports Streamlit, or use a computer. GitHub stores the code but does not itself run this Streamlit app. For a shareable hosted demo, deploy the repository using Streamlit Community Cloud after pushing it to GitHub.

## Project structure

```text
.
├── app.py
├── requirements.txt
└── README.md
```

## Important limitations

This is a learning and demonstration project, not a clinical tool. It assumes a one-compartment model, first-order elimination, instantaneous dose input, and constant parameters. It does not model absorption, distribution phases, bioavailability, clearance estimation from patient data, organ impairment, drug interactions, or therapeutic/toxic thresholds. Do not use it to calculate or recommend real patient doses.

All example values are simulated.
