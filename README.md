# Buckley-Leverett Analyzer

A web-based petroleum reservoir engineering tool for **Buckley-Leverett fractional flow and frontal advance analysis** using the Welge tangent construction method.

## Features

- **Corey Relative Permeability** model with adjustable exponents and endpoints
- **Fractional Flow Curve** with automatic Welge tangent construction
- **Saturation Profile** showing flood-front propagation with ghost profiles
- **Recovery Factor** vs. pore volumes injected (pre- and post-breakthrough)
- Interactive sliders for all input parameters with real-time updates

## Live Demo

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://buckley-leverett.streamlit.app)

## Run Locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Parameters

| Category | Parameter | Symbol | Unit |
|---|---|---|---|
| Rock & Fluid | Connate Water Saturation | Swc | fraction |
| Rock & Fluid | Residual Oil Saturation | Sor | fraction |
| Rock & Fluid | Water Rel. Perm. Endpoint | krw° | - |
| Rock & Fluid | Oil Rel. Perm. Endpoint | kro° | - |
| Rock & Fluid | Corey Water Exponent | nw | - |
| Rock & Fluid | Corey Oil Exponent | no | - |
| Viscosity | Water Viscosity | μw | cp |
| Viscosity | Oil Viscosity | μo | cp |
| Reservoir | Porosity | φ | fraction |
| Reservoir | Cross-sectional Area | A | ft² |
| Reservoir | Reservoir Length | L | ft |
| Reservoir | Injection Rate | qt | RB/day |

## Tech Stack

- **Streamlit** — interactive web UI
- **NumPy / SciPy** — numerical computation
- **Matplotlib** — scientific plotting
