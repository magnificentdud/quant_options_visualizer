# **Options Greeks Visualizer**
### _An interactive multi‑leg options strategy builder powered by Black‑Scholes_

---

## 🚀 Overview

**Options Greeks Visualizer** is a local Python/Dash application that lets you build, analyze, and visualize multi‑leg options strategies with real‑time P&L curves, Greeks dashboards, and a full 3D P&L surface — all computed analytically using the Black‑Scholes model.

This project was **fully vibecoded** with the help of **Microsoft Copilot**, using iterative prompting, refinement, and a lot of “let’s make this cooler” energy.  
The goal: create a clean, modern, educational tool for understanding options behavior across price, volatility, and time.

Whether you're learning options, testing strategies, or just vibing with Greeks curves, this app gives you a fast, interactive playground.

---

## ✨ Features

### 🧱 **Strategy Builder**
- Add up to **6 option legs**
- Each leg includes:
  - Type: Call / Put  
  - Position: Long / Short  
  - Strike price  
  - Expiry (days)  
  - Quantity  
- One‑click presets:
  - Long Call / Long Put  
  - Straddle / Strangle  
  - Bull Call Spread / Bear Put Spread  
  - Iron Condor  
  - Butterfly  

### 📊 **P&L Profile (2D Plotly)**
- Total P&L curve  
- Individual leg P&Ls (faint dashed lines)  
- Breakeven markers  
- Max profit / max loss annotations  
- Spot marker  
- Dark theme visuals  

### 📈 **Greeks Dashboard**
- 2×2 grid of:
  - Delta  
  - Gamma  
  - Vega  
  - Theta (daily decay)  
- Fully analytical Black‑Scholes Greeks  
- Updates instantly with parameter changes  

### 🌋 **3D P&L Surface**
- Spot price × Days to expiry × P&L  
- Smooth Plotly 3D surface  
- Rotatable, zoomable, dark‑themed  

### 📟 **Live Greeks Summary Bar**
- Position Delta  
- Position Gamma  
- Position Vega  
- Position Theta (1‑day)  
- Estimated 1‑day P&L  

### 🧮 **Black‑Scholes Engine**
- Implemented from scratch  
- Uses `scipy.stats.norm`  
- Handles edge cases:
  - Zero time  
  - Zero volatility  
  - Intrinsic value fallback  

---

## 🖥️ Tech Stack

- **Python 3.12+**  
- **Dash** (UI framework)  
- **Plotly** (2D & 3D charts)  
- **NumPy / SciPy** (math & distributions)  

---

## 📁 Project Structure

options_visualizer/
app.py              # Entry point
ui.py               # Dash layout + callbacks
strategy.py         # Leg logic, presets, aggregation
bsm.py              # Black-Scholes pricing + Greeks
requirements.txt    # Fully pinned dependencies
README.md

Code

---

## ▶️ Running the App

### 1. Create a virtual environment (recommended)

```bash
python3.12 -m venv venv
source venv/bin/activate
2. Install dependencies
bash
pip install -r requirements.txt
3. Run the app
bash
python app.py
The app will automatically open in your browser at:

Code
http://127.0.0.1:8050/
🎯 Purpose of This Project
This tool was built to:

Help visualize how multi‑leg options strategies behave

Provide intuition for Greeks across price and time

Serve as a learning tool for students, traders, and quants

Demonstrate how to build a full analytics dashboard in Dash

Explore the Black‑Scholes model interactively

It’s intentionally clean, fast, and educational — not a trading platform.

🤖 About the Build
This project was created with the help of Microsoft Copilot, which assisted in:

Designing the architecture

Writing the Black‑Scholes engine

Building the Dash UI

Creating callbacks and charts

Debugging and refining the UX

The entire project was vibecoded — meaning built collaboratively, iteratively, and creatively through AI‑assisted development.