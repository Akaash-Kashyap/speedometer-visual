# Speedometer Visualizer

An animated speedometer gauge built with Python and Matplotlib.

## Requirements

- Python 3.8+
- pip

## Setup

1. **Clone the repository**

   ```bash
   git clone <repo-url>
   cd speedometer-visual
   ```

2. **Create a virtual environment** (recommended)

   ```bash
   python -m venv venv
   source venv/bin/activate        # macOS/Linux
   venv\Scripts\activate           # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the visualizer**

   ```bash
   python speedometer.py
   ```

## What it shows

- A semicircular gauge with color-coded speed zones:
  - Green: 0–60 km/h
  - Amber: 60–120 km/h
  - Red: 120–200 km/h
- An animated needle following a demo speed profile (accelerate → cruise → brake)
- A digital speed readout that changes color to match the current zone
