# 🛡️ Adaptive Cyber Defense System

> **A production-ready, enterprise-grade AI-based Adaptive Cyber Defense System designed to detect known attacks, flag zero-day anomalies, and predict intrusion escalation in real-time.**

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Next.js](https://img.shields.io/badge/next.js-14-black.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

---

## 📖 Overview

The **Adaptive Cyber Defense System** is a next-generation security platform that combines traditional signature-based detection with advanced machine learning to identify and mitigate cyber threats. Unlike static firewalls, this system **learns** from network traffic patterns, adapts to new attack vectors, and provides explainable insights to security analysts.

It features a **real-time packet sniffer** that captures live network traffic, feeds it into a **hybrid AI model** (XGBoost + Isolation Forest), and visualizes the threat landscape on a high-performance **interactive dashboard**.

---

## ✨ Key Features

- **🚀 Real-Time Traffic Analysis**: Captures and analyzes live network packets using `psutil` and raw sockets.
- **🧠 Hybrid AI Detection Engine**:
  - **XGBoost Classifier**: Detects known attack patterns (DDoS, Port Scanning, Brute Force) with high precision.
  - **Isolation Forest**: Identifies zero-day anomalies and outliers that don't match known signatures.
- **📊 Adaptive Risk Scoring**: Calculates a dynamic Risk Score based on attack probability (70%) and anomaly score (30%).
- **🔍 Explainable AI (XAI)**: Provides human-readable explanations for every alert (e.g., "High volume of traffic on unusual port").
- **🔁 Continuous Learning Loop**: Allows analysts to flag **False Positives**, logging feedback for future model retraining.
- **📈 Live Dashboard**: A cinematic, high-performance UI built with Next.js, Framer Motion, and Recharts.
- **⚡ High Performance**: Powered by FastAPI and WebSockets for sub-millisecond latency.

---

## 🏗️ Architecture

The system follows a modern microservices architecture:

1.  **Ingestion Layer (`src/ingestion`)**:
    - **Stream Producer**: Captures real-time network connections.
    - **Feature Extractor**: Converts raw packets into ML-ready feature vectors (Duration, Protocol, Bytes, etc.).

2.  **Intelligence Layer (`src/api`)**:
    - **FastAPI Backend**: Serves the REST API and WebSocket endpoints.
    - **Inference Engine**: Runs the XGBoost and Isolation Forest models in real-time.
    - **System Monitor**: Tracks CPU/GPU usage to ensure the defense system itself is healthy.

3.  **Presentation Layer (`src/dashboard`)**:
    - **Next.js Frontend**: Visualizes risk scores, attack requests, and system health.
    - **Real-Time Context**: Updates via WebSockets without page refreshes.

---

## 🛠️ Tech Stack

### Backend (Python)
- **FastAPI**: High-performance async API framework.
- **XGBoost & Scikit-learn**: Machine Learning core.
- **Pandas & NumPy**: Data processing.
- **Kafka-Python**: (Optional) For high-throughput simulations.
- **Psutil**: System and network monitoring.

### Frontend (TypeScript)
- **Next.js 14**: React framework for production.
- **TailwindCSS**: Utility-first styling.
- **Framer Motion**: Cinematic UI animations.
- **Recharts**: Data visualization.
- **Lucide React**: Iconography.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+ & npm
- Windows (Powershell) or Linux/Mac (Bash)

### 1️⃣ Installation

Clone the repository and install dependencies:

```bash
# 1. Set up Python Backend
python -m venv venv
.\venv\Scripts\activate      # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt

# 2. Set up Frontend
cd src/dashboard
npm install
cd ../..
```

### 2️⃣ Running the System (The Easy Way)

We have provided a unified launcher script that starts the API, Dashboard, and Data Ingestion service automatically.

```powershell
# Make sure you are in the root directory
.\run_unified.ps1
```

### 3️⃣ Running Services Manually

If you prefer to run services in separate terminals:

**Terminal 1: API Server**
```bash
.\venv\Scripts\activate
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2: Dashboard**
```bash
cd src/dashboard
npm run dev
```

**Terminal 3: Traffic Sniffer / Generator**
```bash
.\venv\Scripts\activate
python src/ingestion/stream_producer.py
```

---

## 🧪 Model Training

To retrain the models with new data (e.g., from `data/feedback_log.json`):

```bash
python src/models/train_model.py
# OR for the heavy model (better accuracy, slower training)
python src/models/train_heavy.py
```

This will save the updated models to `src/models/saved/`.

---

## 📂 Project Structure

```
giet-hackfest/
├── src/
│   ├── api/                 # FastAPI Backend
│   │   └── main.py          # Entry point
│   ├── dashboard/           # Next.js Frontend
│   │   ├── app/             # App Router pages
│   │   └── components/      # UI Components
│   ├── ingestion/           # Data Capture
│   │   └── stream_producer.py
│   ├── models/              # ML Models & Scripts
│   │   ├── saved/           # Serialized models
│   │   └── train_model.py   # Training script
│   └── processing/          # Data Transformers
├── data/                    # Datasets & Logs
├── launcher.py              # Python service orchestrator
├── run_unified.ps1          # Unified start script
└── requirements.txt         # Python dependencies
```

---

## 🤝 Contributing

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.
