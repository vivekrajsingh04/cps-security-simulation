# Resilient Cyber-Physical Systems (CPS): Cyberattack Tolerance Simulation

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)

This project provides a comprehensive simulation environment for designing and analyzing **Real-Time Cyber-Physical Systems (CPS) that are tolerant to cyberattacks**. It demonstrates how different attack vectors can compromise critical infrastructure and physical processes, and evaluates the effectiveness of various defensive and tolerance mechanisms to maintain safe operation.

The physical system modeled in this simulation is a **Smart Water Tank Level Control System**.

---

## 🎯 Project Objectives

1. **Simulate Real-World CPS Dynamics:** Accurately model the continuous dynamics of a physical process alongside discrete digital control algorithms.
2. **Model Security Threats:** Programmatically inject various cyberattacks (e.g., Sensor Spoofing, Denial of Service/Delays, Control Manipulation) into the system.
3. **Implement Defensive Mechanisms:** Design and apply tolerance strategies like **Triple Modular Redundancy (TMR)**, threshold validation, and fallback logic.
4. **Evaluate Resilience:** Visualize and quantify the performance difference between an unprotected CPS and a cyberattack-tolerant CPS.

---

## ⚙️ Implemented Features

### Simulated System Model
- **Smart Water Tank Level Controller:** Features variable inlet/outlet flow, natural process noise, and hysteresis-based level control.
- **Continuous Dynamics Integration:** Euler integration models real physics, ensuring system behavior relies on correct sensor timings and valid commands.

### Attack Scenarios (Threat Model)
- **Sensor Spoofing Attack:** Injects maliciously crafted, false sensor readings to deceive the control system.
- **Control Signal Manipulation:** Overrides actuator commands to force dangerous states (e.g., forcing a pump to over-fill the tank).
- **Delay Attack (DoS):** Introduces communication delays, forcing the controller to act on outdated sensor data.

### Cyberattack Tolerance Architecture
- **Triple Modular Redundancy (TMR):** Uses multiple sensors and strict voting algorithms (median filtering and outlier rejection) to isolate compromised components.
- **Range & Rate-of-Change Validation:** Discards sudden, physically impossible sensor jumps based on expected real-world physics.
- **Safe Fallback Mode:** Gracefully scales back operations or defaults to safe states when an active attack is detected.

---

## 📊 Visual Analysis & Results

Our simulations generate detailed visual comparisons that showcase the drastic differences between a vulnerable CPS and a cyber-resilient CPS.

### Attack Timeline: The Impact of Sensor Spoofing
This timeline highlights how a sensor spoofing attack leads an unprotected system into a dangerous overflow state, while the TMR-protected system successfully mitigates the false data and maintains stable behavior.

![Attack Timeline](attack_timeline.png)

### Comprehensive Defense Comparison
Below is a full scenario comparison demonstrating the water level stability, control error, and pump activity under normal operation versus malicious conditions. 

![Comprehensive Comparison](comprehensive_comparison.png)

### Performance Metrics Comparison
Key efficiency and safety metrics summarizing the control system's performance, highlighting how defensive mechanisms prevent system failures.

![Metrics Comparison](metrics_comparison.png)

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- NumPy
- Matplotlib

### Installation
Clone the repository and install the dependencies:
```bash
git clone https://github.com/vivekrajsngh04/cps-security-simulation.git
cd cps-security-simulation
pip install numpy matplotlib
```

### Running the Simulations

1. **Standard Analysis simulation:**
Runs a batch of 6 scenarios (with and without tolerance) and outputs individual visualizations.
```bash
python smart_water_tank_simulation.py
```

2. **Enhanced Dramatic Simulation:**
Runs a focused demonstration tailored for clear visual distinction of TMR effectiveness. Outputs the comprehensive dashboards shown above.
```bash
python enhanced_simulation.py
```

---

## 🏗️ Future Enhancements
- Integration of **Machine Learning models** for anomaly detection rather than static thresholds.
- Implementation of **Network-level simulations** connecting multiple distributed CPS nodes.
- Hardware-in-the-Loop (HIL) testing capabilities.

## 🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License
This project is licensed under the MIT License - see the LICENSE file for details.
