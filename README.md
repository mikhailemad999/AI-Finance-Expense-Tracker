# AI Finance Expense Tracker 🚀

A modern, full-stack personal finance application powered by AI for automated transaction classification, anomaly detection, and expense forecasting.

![Dashboard Preview](https://via.placeholder.com/1200x600.png?text=AI+Finance+Dashboard)

## ✨ Features

- **AI-Powered Categorization**: Automatically classifies transactions using machine learning (scikit-learn).
- **Anomaly Detection**: Detects unusual spending patterns and alerts you to potential errors or fraud.
- **Expense Forecasting**: Predicts future spending trends based on historical data.
- **Budget Management**: Set monthly limits per category and track your progress in real-time.
- **Interactive Dashboard**: Premium UI with glassmorphism effects, dynamic charts, and financial KPIs.
- **Transaction Export**: Download your financial data in CSV, Excel, or PDF formats.
- **Smart Insights**: Get AI-generated advice on how to improve your savings and optimize your budget.

## 🛠️ Tech Stack

- **Backend**: Django REST Framework (Python)
- **Frontend**: React, Vite, TailwindCSS
- **Database**: PostgreSQL (Dockerized) / SQLite (Local dev)
- **AI/ML**: Scikit-learn, NumPy, Pandas
- **Icons**: Lucide React
- **Animations**: Framer Motion / Tailwind Animate

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js (for local frontend dev)
- Python 3.11+ (for local backend dev)

### Running with Docker (Recommended)
1. Clone the repository:
   ```bash
   git clone https://github.com/mikhailemad999/AI-Finance-Expense-Tracker.git
   cd AI-Finance-Expense-Tracker
   ```
2. Build and start the services:
   ```bash
   docker-compose up --build
   ```
3. Access the application:
   - Frontend: `http://localhost:5173`
   - Backend API: `http://localhost:8000/api`

### Manual Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 🧠 AI Features Explained

- **Classification**: Uses a Random Forest classifier trained on common transaction patterns.
- **Anomalies**: Implements Isolation Forest to detect outliers in transaction amounts and frequencies.
- **Forecasting**: Uses linear regression and seasonal decomposition to estimate next month's spending.

## 🤝 Contributing
Feel free to fork the project and submit pull requests. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License
[MIT](LICENSE)
