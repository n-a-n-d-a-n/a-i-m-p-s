# AI Model Performance Simulator

[![Live Demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://a-i-m-p-s.streamlit.app/)

[![Classifier experiment](https://github.com/n-a-n-d-a-n/a-i-m-p-s/actions/workflows/experiment.yml/badge.svg)](https://github.com/n-a-n-d-a-n/a-i-m-p-s/actions/workflows/experiment.yml)

How much does a classifier change when its inputs become noisy? Train several models on the same data, distort the held-out examples and compare six metrics. The CLI runs offline with built-in datasets. The web dashboards support interactive exploration and saved runs.

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&amp;logo=python&amp;logoColor=white" />
  <img alt="scikit-learn" src="https://img.shields.io/badge/scikit--learn-BA540C?style=for-the-badge&amp;logo=scikitlearn&amp;logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-007E72?style=for-the-badge&amp;logo=fastapi&amp;logoColor=white" />
  <img alt="React" src="https://img.shields.io/badge/React-166689?style=for-the-badge&amp;logo=react&amp;logoColor=white" />
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-C83A43?style=for-the-badge&amp;logo=streamlit&amp;logoColor=white" />
  <img alt="Plotly" src="https://img.shields.io/badge/Plotly-51399C?style=for-the-badge&amp;logo=plotly&amp;logoColor=white" />
</p>

The React dashboard uses Vite and Tailwind CSS. The [Iris example](#reproduce-an-iris-evaluation) runs from the command line.

[Explore the 36 saved experiments and Wine comparison](results/README.md)

## Which classifier changed the most?

In [Wine experiment 035](results/run_035/run_035.json), SVM accuracy fell from 97.22% to 51.85%. Random Forest went from 100% to 92.59%. Each bar shows the accuracy lost between distortion levels 0 and 0.4. A shorter bar means a smaller drop.

```mermaid
xychart-beta
    title "Wine experiment 035 · accuracy loss"
    x-axis ["Random Forest", "Logistic Regression", "SVM"]
    y-axis "Percentage points" 0 --> 50
    bar [7.41, 12.04, 45.37]
```

This run combined noise, drift, distribution shift and class imbalance. The [saved accuracy curves](results/run_035/results.png) show all five levels. To isolate the effect of noise, use the experiment below.

## Reproduce an Iris evaluation

From the repository root, use a Python 3.12 environment and run

```sh
python -m pip install -r requirements-cli.txt
python main.py --dataset iris --distortion noise --levels 0 0.2 --save out/iris.png --report out/iris.json --no-show
```

Each classifier trains once on 120 examples. The experiment evaluates the same 30 held-out examples first unchanged and then with Gaussian noise of standard deviation 0.2 in the original feature units. Here is the result with seed 42 and scikit-learn 1.8.0.

| Classifier | Clean accuracy | Noisy accuracy | Clean ROC-AUC | Noisy ROC-AUC |
| --- | ---: | ---: | ---: | ---: |
| Random Forest | 0.900 | 0.967 | 0.987 | 0.984 |
| Logistic Regression | 0.967 | 0.967 | 1.000 | 0.993 |
| SVM | 0.967 | 0.967 | 0.997 | 0.993 |

**What changed?** Random Forest classified two more examples correctly, yet its ROC-AUC fell slightly. Accuracy counts correct decisions. ROC-AUC measures how well scores rank classes across thresholds. One small test split cannot establish that noise improves a model.

The six-panel PNG shows accuracy, macro precision, macro recall, macro F1, ROC-AUC and mean prediction confidence. The JSON report records the split sizes, seed, scikit-learn version, per-level sample count and full metrics. A missing ROC-AUC appears as `N/A` in the terminal and `null` in JSON.

### Check the saved results

Open [the CLI implementation](main.py) to trace how each report is written. To compare the two Iris runs without reading rounded values from the chart, run this Python snippet from the repository root after the command above.

```python
import json
from pathlib import Path

report = json.loads(Path("out/iris.json").read_text(encoding="utf-8"))
clean, noisy = report["results"]
print("Seed", report["seed"], "scikit-learn", report["sklearn_version"])
for name, baseline in clean["metrics"].items():
    delta = noisy["metrics"][name]["accuracy"] - baseline["accuracy"]
    print(f"{name}: {delta * 100:+.2f} percentage points")
```

For the run above, Random Forest gains 6.67 percentage points. Logistic Regression and SVM each change by 0.00 points. With only 30 test examples, one changed decision moves accuracy by 3.33 points.

### Change the experiment

- Select `iris`, `wine` or `breast_cancer` with `--dataset`. Alternatively pass `--csv samples.csv` with a header, finite numeric features and the class in the final column. Each class needs at least two rows and the stratified split needs room for each class.
- Choose one effect with `--distortion` from `noise`, `drift`, `dist_shift`, `imbalance`, `missing`, `label_noise`, `outlier` or `corruption`. The default `combined` applies noise, drift, distribution shift and imbalance together.
- Use levels from 0 to 1. The CLI resets the random seed for each level so changing the list of levels preserves previously computed scores. Imbalance can reduce the evaluated sample count.
- Download the PNG and JSON from the **iris-experiment** artifact in a recent successful [workflow run](https://github.com/n-a-n-d-a-n/a-i-m-p-s/actions/workflows/experiment.yml). Artifacts are retained for 14 days.

Related work: [team simulator](https://github.com/AtharvaK2465-tech/AI-Model-Performance-Simulator)
and [Nandan's contributions](https://github.com/AtharvaK2465-tech/AI-Model-Performance-Simulator/commits?author=n-a-n-d-a-n).

## Streamlit SaaS Dashboard

The Streamlit application has been refactored from a single page into a polished multipage AI dashboard platform. It preserves the original simulator logic from `backend/core/` while adding reusable UI components, session state management, Plotly dashboards, saved-run analytics, dataset profiling, system status, and settings screens.

### Run The Streamlit App

```bash
python3 -m pip install -r requirements.txt
python3 -m streamlit run Dashboard.py
```

Local app URL:

```text
http://localhost:8501
```

### Streamlit Folder Structure

```text
AI-Model-Performance-Simulator/
├── Dashboard.py
├── pages/
│   ├── 2_Model_Simulator.py
│   ├── 3_Results_Analytics.py
│   ├── 4_Model_Comparison.py
│   ├── 5_Dataset_Info.py
│   ├── 6_About_Project.py
│   ├── 7_System_Status.py
│   ├── 8_Settings.py
│   └── 9_Simulation_History.py
├── components/
│   ├── cards.py
│   ├── charts.py
│   ├── metrics.py
│   ├── navbar.py
│   └── theme.py
├── utils/
│   ├── data.py
│   ├── simulator.py
│   └── state.py
├── assets/
│   ├── animations/
│   ├── backgrounds/
│   ├── css/
│   └── icons/
└── requirements.txt
```

### What Each Area Does

| Area | Purpose |
|---|---|
| `Dashboard.py` | Main dashboard entrypoint with KPI cards, hero, recent runs, and performance overview. |
| `pages/2_Model_Simulator.py` | Preserves and upgrades the original simulator workflow: dataset input, model selection, distortion controls, run/save/export. |
| `pages/3_Results_Analytics.py` | Reliability horizons, degradation tables, per-distortion analysis, confusion matrix artifacts, recommendation output. |
| `pages/4_Model_Comparison.py` | Multi-model leaderboard, aggregate metrics, robustness ranking, and radar comparison. |
| `pages/5_Dataset_Info.py` | Built-in dataset profiling and custom CSV preprocessing diagnostics. |
| `pages/6_About_Project.py` | Visual project overview, objectives, architecture diagram, future scope. |
| `pages/7_System_Status.py` | CPU, memory, uptime, run count, runtime diagnostics, operational log panel. |
| `pages/8_Settings.py` | Theme preference, default model preferences, reliability threshold, settings export/import. |
| `pages/9_Simulation_History.py` | Full saved-run archive with expanded charts, artifact images, and CSV-backed result tables. |
| `components/` | Reusable UI blocks for theme, cards, metrics, navigation, and Plotly charts. |
| `utils/` | Shared session state, data loading, saved-run helpers, and centralized simulator orchestration. |

### Preserved Core Functionality

- 7 supported models: Random Forest, Logistic Regression, SVM, Decision Tree, KNN, Gradient Boosting, XGBoost.
- Built-in datasets and custom CSV classification uploads.
- 8 distortion types: Gaussian noise, covariate drift, distribution shift, class imbalance, missing values, label noise, outliers, feature corruption.
- Metrics: accuracy, precision, recall, F1, ROC-AUC, confidence.
- Reliability horizons, degradation summaries, confusion matrices, recommendation scoring, saved run artifacts, CSV exports.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    UI["React dashboard"] -->|REST requests| API["FastAPI"]
    API -->|Progress over SSE| UI
    API --> Core["Model training and input distortion"]
    CLI["Python CLI"] --> Core
    Core --> Metrics["Evaluate six metrics"]
    Metrics --> Plots["CLI chart and JSON report"]
    Metrics --> Analysis["Confusion matrices and degradation analysis"]
    Analysis --> Rank["Reliability and recommendations"]
    Analysis --> Log["Saved runs and history"]
```

---

## 📁 Project Structure

```
AI-Model-Performance-Simulator/
│
├── backend/
│   ├── main.py                      ← FastAPI app entry point
│   ├── routes/
│   │   ├── simulate.py              ← POST /api/simulate (SSE)
│   │   ├── analysis.py              ← POST /api/analysis
│   │   ├── recommend.py             ← POST /api/recommend
│   │   └── history.py               ← GET  /api/history
│   ├── core/
│   │   ├── model.py                 ← 7 models + dataset loading
│   │   ├── distortions.py           ← 8 distortion functions
│   │   ├── evaluation.py            ← 6 metrics
│   │   ├── distortion_analysis.py
│   │   ├── degradation_analysis.py
│   │   ├── confusion_matrix_analysis.py
│   │   ├── reliability_analysis.py
│   │   ├── recommendation_engine.py
│   │   └── run_logger.py
│   ├── results/                     ← saved runs (gitignored)
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx                  ← step router
│   │   ├── api.js                   ← all fetch calls
│   │   ├── store.js                 ← Zustand global state
│   │   ├── pages/
│   │   │   ├── Step1_Dataset.jsx
│   │   │   ├── Step2_Config.jsx
│   │   │   ├── Step3_Run.jsx
│   │   │   ├── Step4_Results.jsx
│   │   │   ├── Step5_Analysis.jsx
│   │   │   ├── Step6_Recommend.jsx
│   │   │   └── Step7_History.jsx
│   │   └── components/
│   │       ├── StepNav.jsx
│   │       ├── MetricChart.jsx
│   │       ├── RadarChart.jsx
│   │       └── ConfusionMatrix.jsx
│   └── package.json
│
├── Dashboard.py                     ← Streamlit dashboard entrypoint
├── render.yaml                      ← Render deployment config
├── .gitignore
└── README.md
```

---

## 🚀 Local Development

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Swagger UI → `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App → `http://localhost:5173`

### Streamlit Dashboard

```bash
pip install -r requirements.txt
streamlit run Dashboard.py
```

---

## 🔌 API Reference

### `POST /api/simulate`

Streams progress via Server-Sent Events, then returns full results.

**Request:**
```json
{
  "dataset": "iris",
  "models": ["Random Forest", "Logistic Regression"],
  "distortion_type": "noise",
  "levels": [0.0, 0.1, 0.2, 0.3, 0.4]
}
```

**SSE stream:**
```
data: {"step": 1, "total": 5, "level": 0.0, "done": false}
data: {"step": 2, "total": 5, "level": 0.1, "done": false}
...
data: {"done": true, "results": [...]}
```

### `POST /api/analysis`

Returns per-distortion metrics, degradation %, and reliability scores.

```json
{ "results": [ ...simulate results array... ] }
```

### `POST /api/recommend`

Returns composite scores and the recommended model.

```json
{
  "results": [ ...simulate results array... ],
  "weights": { "accuracy": 0.4, "f1": 0.3, "robustness": 0.3 }
}
```

### `GET /api/history`

Returns all saved simulation runs from `backend/results/`.

---

## 🤖 Models

| Model | Details |
|---|---|
| Random Forest | 100 estimators |
| Logistic Regression | max_iter=2000 |
| SVM | RBF kernel, probability=True |
| Decision Tree | Default sklearn |
| KNN | 5 neighbors |
| Gradient Boosting | 100 estimators |
| XGBoost | 100 estimators, mlogloss eval metric |

---

## 📊 Metrics Tracked

| Metric | Description |
|---|---|
| Accuracy | Overall correct predictions |
| Precision (macro) | Avg precision across all classes |
| Recall (macro) | Avg recall across all classes |
| F1 Score (macro) | Harmonic mean of precision & recall |
| ROC-AUC | Discrimination ability across classes |
| Confidence | Mean max prediction probability |

---

## 💥 Distortion Types

| Type | Parameter | Effect |
|---|---|---|
| Gaussian Noise | `noise_level` | Random noise added to features |
| Data Drift | `drift_level` | Feature mean shift over time |
| Distribution Shift | `dist_shift_level` | Feature variance change |
| Missing Values | `missing_level` | Random NaN injection |
| Class Imbalance | `imbalance_level` | Minority class undersampling |
| Label Noise | `label_noise_level` | Random label flipping |
| Outliers | `outlier_level` | Extreme value injection |
| Feature Corruption | `corruption_level` | Feature columns zeroed out |

---

## 📉 Degradation Analysis

Tracks how fast each model degrades as distortion increases.

| Metric | Description |
|---|---|
| Baseline | Performance at zero distortion |
| Worst | Performance at max distortion |
| Abs Drop | Baseline minus Worst |
| % Drop | Percentage of baseline lost |
| Deg Rate/Level | Performance lost per distortion unit |
| Robustness Score | AUC under performance curve, 0–100 |

**Robustness tiers:**

| Score | Tier |
|---|---|
| 90–100 | Excellent |
| 75–89 | Good |
| 55–74 | Moderate |
| 0–54 | Fragile |

---

## ⏱️ Reliability Horizon

Identifies the exact distortion level at which each model becomes untrustworthy.

- Set a reliability threshold (e.g. accuracy ≥ 0.75)
- Simulator interpolates the precise crossing point per model
- Auto-suggests threshold at 80% of best model's clean baseline
- Models that never drop below threshold → **Always Reliable**

---

## 🏆 Recommendation Engine

Composite score combining three sub-scores with adjustable weights:

| Sub-score | What it measures | Default weight |
|---|---|---|
| Robustness Score | AUC under accuracy curve, 0–100 | 40% |
| Peak Accuracy | Best accuracy across all levels | 35% |
| Stability Score | 1 - std(accuracy) | 25% |

---

## 💾 Run History

Every simulation is saved to `backend/results/run_NNN/`:

```
results/
└── run_001/
    ├── run_001.json
    ├── per_distortion_analysis.csv
    ├── degradation_summary.csv
    ├── reliability_horizons.csv
    └── model_recommendation.csv
```

**JSON structure:**
```json
{
  "run_id": 1,
  "timestamp": "2026-05-01 14:32:00",
  "dataset": "iris",
  "settings": { "max_distortion_level": 0.4, "num_levels": 5 },
  "levels": [0.0, 0.1, 0.2, 0.3, 0.4],
  "results": {
    "Random Forest": [{ "accuracy": 0.95, "f1": 0.94, "roc_auc": 0.99 }]
  },
  "degradation": [{ "Model": "Random Forest", "Robustness Score": 91.2 }],
  "reliability": { "threshold": 0.75, "horizons": [] },
  "recommendation": [{ "Model": "Random Forest", "Composite Score": 0.934 }]
}
```

---

## 🧪 Tests

```bash
python -m pip install -r requirements-cli.txt pytest
python -m pytest -q backend/tests
```

---

## 📦 Requirements

```
fastapi
uvicorn
scikit-learn
numpy
pandas
matplotlib
xgboost
python-multipart
pydantic
```

---

## 🚢 Build Status

| Session | Status | What was built |
|---|---|---|
| Session 1 | ✅ Complete | FastAPI backend - all 4 routes, core wrappers |
| Session 2 | ✅ Complete | React frontend Steps 1-3, Tailwind dark theme, SSE progress bar |
| Session 3 | ✅ Complete | Results charts, Analysis tabs, Recommend page |
| Session 4 | ✅ Complete | History page, Render deployment |

---

## 🔑 Key Design Decisions

**Why SSE over polling for the progress bar?**
SSE streams each distortion level result as it completes, giving genuine real-time feedback. Polling would require a separate status endpoint and introduce latency between completion and UI update.

**Why area under the curve for robustness score?**
A model that degrades slowly is more robust than one that holds well then suddenly collapses. AUC captures the full trajectory, not just the endpoint.

**Why interpolate the reliability horizon?**
A coarse distortion grid means the true crossing point sits between two measured levels. Linear interpolation gives a precise horizon rather than just the last known good level.

**Why a composite score for recommendation?**
No single metric captures deployment readiness. High peak accuracy with poor stability is risky in production. The composite score balances robustness, accuracy, and stability - with user-adjustable weights.

**Why auto-suggest the reliability threshold?**
A fixed default of 0.75 fails on hard datasets where even the best model scores 0.50 at baseline. Auto-suggesting 80% of the best baseline always produces meaningful results.
