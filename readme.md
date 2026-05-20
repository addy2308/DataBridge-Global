# DataBridge Global – AI Malnutrition Crisis Predictor

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)

**Real‑time malnutrition crisis early warning system using World Bank open data and Random Forest machine learning.**

## Overview

DataBridge Global fetches real‑time malnutrition and GDP per capita data for 200+ countries via the World Bank API, imputes missing values, engineers time‑series features (lags, rolling means), and trains a Random Forest classifier to predict whether a country will face a malnutrition crisis (malnutrition > 20%) in the next year. The result is presented in a modern, interactive dashboard with a 3D globe, risk map, historical trends, and model explainability.

## Features

- **Real Data Only** – Uses cached World Bank API data; no synthetic fallback in production.
- **Model Performance Metrics** – Accuracy, precision, recall, F1 displayed on dashboard.
- **Interactive Dashboard** – Custom country dropdown with search, live prediction, confidence meter.
- **3D Globe Visualisation** – Rotating Earth background (Three.js).
- **Global Risk Map** – Leaflet map with risk legend.
- **Model Explainability** – Feature importance chart and per‑prediction explanation.
- **Export Reports** – PDF export of dashboard with prediction results.
- **Dark/Light Theme** – Toggle for comfortable viewing.

## Tech Stack

| Layer          | Technologies                                                                 |
|----------------|-------------------------------------------------------------------------------|
| Backend        | Python 3.9+, Flask, scikit‑learn, pandas, numpy, joblib, requests            |
| Frontend       | HTML5, CSS3 (flex/grid, glassmorphism), JavaScript (ES6), Chart.js, Leaflet  |
| 3D Graphics    | Three.js                                                                      |
| Data           | World Bank Open API (cached locally)                                         |
| ML             | Random Forest, TimeSeriesSplit, feature engineering (lag & rolling means)    |

## Installation & Setup

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Git (optional)

### Clone the repository
```bash
git clone https://github.com/addy2308/databridge-global.git
cd databridge-global