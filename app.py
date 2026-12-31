import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Pharmacokinetic Modeling Lab", page_icon="🧪", layout="wide")

st.title("🧪 Pharmacokinetic Modeling and Simulation Laboratory")
st.caption("An educational, interactive one-compartment pharmacokinetic simulation")

st.info(
    "Educational model only. This application uses simplified assumptions and simulated values. "
    "It is not a clinical dosing calculator and must not be used to make treatment decisions."
)

def concentration_single(t, c0, half_life):
    k = np.log(2) / half_life
    return c0 * np.exp(-k * t)

def concentration_multiple(t, c0, half_life, interval, n_doses):
    """Instantaneous input doses, each adding c0 concentration units."""
    k = np.log(2) / half_life
    total = np.zeros_like(t, dtype=float)
    dose_times = np.arange(n_doses) * interval
    for dose_time in dose_times:
        elapsed = t - dose_time
        mask = elapsed >= 0
        total[mask] += c0 * np.exp(-k * elapsed[mask])
    return total, dose_times

with st.sidebar:
    st.header("Simulation parameters")
    c0 = st.number_input("Concentration added per dose (mg/L)", min_value=0.1, max_value=10000.0, value=100.0, step=5.0)
    half_life = st.number_input("Half-life (hours)", min_value=0.1, max_value=500.0, value=4.0, step=0.5)
    interval = st.number_input("Dosing interval (hours)", min_value=0.5, max_value=168.0, value=8.0, step=0.5)
    n_doses = st.slider("Number of doses", min_value=1, max_value=20, value=6)
    duration = st.number_input("Simulation duration after first dose (hours)", min_value=1.0, max_value=500.0, value=48.0, step=1.0)
    points = st.slider("Graph resolution", min_value=100, max_value=2000, value=500, step=100)

k = np.log(2) / half_life
times = np.linspace(0, duration, points)
single = concentration_single(times, c0, half_life)
multiple, dose_times = concentration_multiple(times, c0, half_life, interval, n_doses)

tab1, tab2, tab3, tab4 = st.tabs(["Concentration-time", "Half-life comparison", "Sensitivity analysis", "Data & equations"])

with tab1:
    st.subheader("Drug concentration over time")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=times, y=single, mode="lines", name="Single dose", line=dict(width=3)))
    fig.add_trace(go.Scatter(x=times, y=multiple, mode="lines", name="Multiple doses", line=dict(width=3)))
    for i, dt in enumerate(dose_times):
        if dt <= duration:
            fig.add_vline(x=float(dt), line_dash="dot", opacity=0.35,
                          annotation_text=f"Dose {i+1}" if i < 8 else None,
                          annotation_position="top")
    fig.update_layout(
        xaxis_title="Time (hours)", yaxis_title="Concentration (mg/L)",
        hovermode="x unified", legend_title="Simulation",
        margin=dict(l=20, r=20, t=35, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)

    peak = float(np.max(multiple))
    trough = float(np.min(multiple[times >= min(duration, dose_times[-1])])) if len(times) else 0.0
    a, b, c = st.columns(3)
    a.metric("Elimination rate constant", f"{k:.4f} h⁻¹")
    b.metric("Half-life", f"{half_life:.2f} h")
    c.metric("Maximum simulated concentration", f"{peak:.2f} mg/L")
    st.caption("Each dose is represented as an instantaneous increase of c₀ concentration units. The model does not represent absorption or distribution phases.")

with tab2:
    st.subheader("How half-life changes elimination")
    half_lives = sorted(set([max(0.1, half_life * 0.5), half_life, half_life * 1.5, half_life * 2]))
    fig2 = go.Figure()
    for hl in half_lives:
        fig2.add_trace(go.Scatter(
            x=times, y=concentration_single(times, c0, hl),
            mode="lines", name=f"Half-life = {hl:.2f} h"
        ))
    fig2.update_layout(xaxis_title="Time (hours)", yaxis_title="Concentration (mg/L)", hovermode="x unified")
    st.plotly_chart(fig2, use_container_width=True)
    st.write("A longer half-life means slower elimination, so concentration declines more gradually under this model.")

with tab3:
    st.subheader("Sensitivity to half-life and dosing interval")
    hl_values = np.linspace(max(0.2, half_life * 0.5), half_life * 2, 30)
    interval_values = np.linspace(max(0.5, interval * 0.5), interval * 2, 30)
    z = np.zeros((len(hl_values), len(interval_values)))
    t_end = max(duration, interval * n_doses)
    t_grid = np.linspace(0, t_end, 1200)
    for i, hl in enumerate(hl_values):
        for j, tau in enumerate(interval_values):
            curve, _ = concentration_multiple(t_grid, c0, hl, tau, n_doses)
            z[i, j] = np.max(curve)
    heat = go.Figure(data=go.Heatmap(
        x=np.round(interval_values, 2), y=np.round(hl_values, 2), z=z,
        colorbar=dict(title="Peak mg/L"), colorscale="Viridis"
    ))
    heat.update_layout(xaxis_title="Dosing interval (hours)", yaxis_title="Half-life (hours)")
    st.plotly_chart(heat, use_container_width=True)
    st.caption("Heatmap shows simulated peak concentration as half-life and dosing interval vary, while dose size and dose count remain fixed.")

with tab4:
    st.subheader("Model equations")
    st.latex(r"C(t)=C_0e^{-kt}")
    st.latex(r"k=\\frac{\\ln(2)}{t_{1/2}}")
    st.markdown(
        """
        **Symbols**

        - `C(t)`: concentration at time `t` (mg/L)
        - `C₀`: concentration contribution from one dose (mg/L)
        - `k`: first-order elimination rate constant (h⁻¹)
        - `t½`: elimination half-life (hours)

        **Multiple-dose assumption**

        The concentration is the sum of the remaining contributions from all doses already administered:

        `C_total(t) = Σ C₀ exp[-k(t − tᵢ)]`, for each dose time `tᵢ ≤ t`.

        **Assumptions and limitations**

        - One-compartment, first-order elimination.
        - Instantaneous dose input; no absorption phase.
        - Constant elimination rate; no patient-to-patient variability.
        - No clinical target range, toxicity threshold, or patient-specific dose recommendation.
        """
    )

df = pd.DataFrame({
    "time_hours": times,
    "single_dose_concentration_mg_L": single,
    "multiple_dose_concentration_mg_L": multiple
})
csv = df.to_csv(index=False).encode("utf-8")
st.download_button("Download simulation data (CSV)", data=csv,
                   file_name="pharmacokinetic_simulation.csv", mime="text/csv")

st.divider()
st.markdown("**Project purpose:** Demonstrate how first-order elimination, half-life, and repeated instantaneous dose inputs influence simulated concentration-time profiles.")
st.caption("Created as an educational programming and mathematical modeling project. Not validated for clinical use.")
