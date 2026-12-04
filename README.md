# 🚀 Decision Intelligence Platform for Cost-Sensitive Business Optimization (AWS-Deployed)

## 📌 Overview

This project is an **end-to-end Decision Intelligence platform** designed to transform raw business data into **actionable, cost-aware decisions** using Machine Learning.  
Unlike traditional ML projects that optimize only for accuracy, this system focuses on **real-world business impact**, such as cost, risk, and operational trade-offs.

The platform supports **binary classification, multi-class classification, and regression** use cases, making it adaptable across multiple business domains including fraud detection, risk segmentation, churn prioritization, and loss estimation.

---

## ❓ Why This Project Exists

In real-world organizations, Machine Learning rarely fails due to poor algorithms.  
It fails because:

- Models optimize **accuracy**, not **business cost**
- Predictions are delivered without **decision guidance**
- Rare but critical cases (fraud, risk) are mishandled
- Stakeholders cannot understand or trust ML outputs

This project was built to address those gaps by creating a **decision-centric ML system**, where models are tools — not the final outcome.

---

## ⭐ What Makes This Project Different

| Traditional ML Projects | This Project |
|------------------------|--------------|
| Accuracy-driven | Decision & cost-driven |
| Model-centric | Business-outcome-centric |
| One-size-fits-all | Problem-aware (binary, multiclass, regression) |
| Black-box outputs | Interpretable decisions & visual trade-offs |
| Notebook-only | Fully deployed, production-style architecture |

This is **not AutoML**.  
Model choices, preprocessing logic, and decision rules are **explicit, intentional, and explainable**.

---

## 🧠 Business Problems This Platform Solves

The platform is applicable to any scenario where **wrong decisions have unequal costs**, such as:

- Fraud Detection (approve vs block transactions)
- Credit / Risk Scoring (risk band segmentation)
- Customer Churn Prioritization
- Insurance Claim Risk Assessment
- Loss or Revenue Estimation
- Operational Risk Ranking

Instead of asking *“What is the accuracy?”*, the system answers:
> **“What is the best decision given the business cost of mistakes?”**

---

## 🏗️ System Architecture (High-Level)

```
User Dataset + Business Objective
            ↓
Defensive Data Preprocessing
            ↓
Problem-Aware Modeling
            ↓
Decision Optimization & Evaluation
            ↓
Visual Trade-Off Analysis
            ↓
LLM-Based Business Explanation
            ↓
Final Business Decision Output
```

---

## 🔍 End-to-End Pipeline Explanation

### 1️⃣ Data Ingestion
- User uploads a real-world CSV dataset
- Selects target variable and problem type
- Defines business objective (and costs for binary decisions)

---

### 2️⃣ Defensive Data Preparation
The pipeline performs **conservative, real-world-safe preprocessing**:
- Removes technical identifiers (IDs, UUIDs)
- Handles missing values without destroying rare cases
- Caps outliers instead of deleting data
- Encodes categorical features safely
- Encodes target variable only when required
- Preserves minority classes (critical for fraud/risk)

---

### 3️⃣ Modeling Strategy
Two-model approach:
- **Baseline model** (Logistic / Linear Regression) for sanity checks
- **Tree-based ensemble model** (Gradient Boosting) for capturing non-linear patterns

This avoids blind model selection while maintaining performance and interpretability.

---

### 4️⃣ Problem-Specific Decision Logic

#### 🔹 Binary Classification
- Predicts probabilities
- Optimizes decision thresholds using **business cost of false positives and false negatives**
- Visualizes:
  - ROC Curve
  - Cost vs Threshold Curve
- Outputs an **optimal decision threshold**, not just predictions

#### 🔹 Multi-Class Classification
- Produces class probabilities
- Generates confusion matrix & macro-F1
- Enables **risk band segmentation**
- Explains class distribution in business terms

#### 🔹 Regression
- Predicts continuous values (loss, impact, score)
- Evaluates MAE and RMSE
- Ranks entities by predicted impact
- Supports prioritization and resource allocation

---

### 5️⃣ Explanation Layer (LLM Integration)

A dedicated LLM layer translates technical outputs into:
- Executive-friendly summaries
- Business trade-offs
- Risks and assumptions
- Recommended actions

The LLM **does not train models** or modify logic — it only explains results.

---

## 📊 Visual Outputs

The platform generates visual evidence to justify decisions:
- ROC curves
- Cost vs threshold plots
- Confusion matrix heatmaps
- Prediction vs actual plots

These visuals support stakeholder trust and decision transparency.

---

## 🖥️ Web Interface (Frontend)

The application includes a simple web interface for:
- Uploading datasets
- Selecting problem type & target
- Viewing model results, plots, and explanations

Two one-click sample datasets are built in: a synthetic **fraud** dataset and the
**German Credit** dataset (where the cost-optimal threshold cuts the expected cost by
~46% versus the default 0.5).


---

## ☁️ Deployment Architecture (AWS)

The platform runs on a single **AWS EC2** instance (Amazon Linux 2023, Elastic IP):

- **One Docker image**: the React app is built in a Node stage and served by the
  FastAPI backend, which also exposes the ML pipeline at `/api/run-pipeline`
  (same origin, so no CORS setup is needed)
- **One command** in AWS CloudShell creates the security group, Elastic IP and
  instance; the server builds and starts the app on first boot
- **LLM key is optional**: OpenAI (`sk-...`) or OpenRouter (`sk-or-...`); without
  one, the business summary is generated from the numbers

See **[DEPLOY.md](DEPLOY.md)** for the steps.

---

## 🧱 Project Structure

```
├── api.py                 # FastAPI: /api/run-pipeline, /api/health, serves the React app
├── app.py                 # The pipeline (run_pipeline)
├── config.py
├── data/                  # validation, ID / redundant column filtering
├── preprocessing/         # cleaning, encoding, target encoding
├── split/                 # random or time-aware train/test split
├── modeling/              # baseline (linear) + gradient boosting
├── decision/              # cost-optimal threshold, metrics
├── visualization/         # ROC, cost curve, confusion matrix, drivers, regression fit
├── llm/                   # GPT-4o-mini business summary (OpenAI or OpenRouter)
├── frontend/              # React (Vite + Tailwind): upload, progress, results pages
├── deploy/                # AWS setup / server deploy / teardown scripts
├── Dockerfile
├── requirements.txt       # direct dependencies (pinned)
└── requirements.lock.txt  # every package pinned for the Docker image
```

---

## 🧪 How to Use the Platform

1. Upload a CSV dataset
2. Select:
   - Target variable
   - Problem type (binary / multiclass / regression)
3. (For binary) Provide business cost parameters
4. Run the pipeline
5. Review:
   - Decisions
   - Visual trade-offs
   - Business explanation

---

## 🛠️ Tech Stack

- **Language:** Python
- **ML:** Scikit-learn
- **Visualization:** Matplotlib, Seaborn
- **Backend:** FastAPI
- **Frontend:** React (Vite, Tailwind CSS)
- **Cloud:** AWS EC2 (Docker), Elastic IP
- **LLM:** GPT-4o-mini (OpenAI or OpenRouter API)

---

## 🎯 Key Takeaway

This project demonstrates **how Machine Learning is actually used in production**:
- ML as a decision-support tool
- Business cost awareness
- Explainability and trust
- Deployment-ready architecture

It reflects real-world **AI/ML engineering**, not just model training.

---

## 📬 Contact

If you’re interested in discussing this project or similar decision-centric ML systems, feel free to connect.

**Author:** Mohamed Sahad  
**Domain:** AI / ML Engineering | Decision Intelligence | Data Science
