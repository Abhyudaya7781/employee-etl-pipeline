# 🚀 Employee ETL Pipeline — Advanced Data Engineering Project

### **Python • Pandas • Pandera • SQLAlchemy • SQLite/MySQL • Streamlit • Machine Learning • Analytics Dashboard**

This project implements a **real-world ETL pipeline** combined with a **full interactive analytics dashboard** and a **salary prediction ML model**.  
Designed to demonstrate **end-to-end Data Engineering + Data Analytics + ML integration** for real-world hiring pipelines (*Data Engineer / ML Engineer / AI Engineer roles*).

---

# 🌟 Features

## 🔄 **1. ETL Pipeline (Python CLI)**

### ✔ Supports Large Datasets  
Reads CSV in **chunks** to efficiently handle large files.

### ✔ Data Cleaning
- Trims whitespace  
- Fixes invalid numeric fields  
- Median imputation for missing values  
- Date normalization  

### ✔ Feature Engineering
- `years_with_company`  
- `salary_anomaly` (IQR-based outlier detection)

### ✔ Schema Validation  
Using **Pandera** for strict data type and constraint validation.

### ✔ Logging  
Using **Loguru** for clean and structured logs.

### ✔ Database Storage  
Saves processed data to:
- **SQLite** (default)
- **MySQL** (optional, via env config)

### ✔ Profiling Output  
Generates CSV summary for quick profiling.

---

## 📊 **2. Streamlit Dashboard (Interactive UI)**  
A professional, multi-page analytics dashboard with a sidebar menu:

### 1️⃣ Data Preview  
- Explore DB records interactively  
- Filter, sort, and inspect columns  

### 2️⃣ Data Quality Report  
- Missing values  
- Schema validation summary  
- Outlier detection  
- Anomaly metrics  

### 3️⃣ Salary Insights  
- Salary distribution  
- Boxplots  
- Avg salary by department  
- Top N earners  

### 4️⃣ Trends Over Time  
- Hiring trends  
- Salary growth  
- Department-level changes  

### 5️⃣ ML Predictions — Salary Predictor  
- RandomForest / DecisionTree models  
- Auto-detected features  
- Missing-value handling  
- MAE & R² evaluation  
- Sample predictions table  

---

# 🗂 Project Structure

etl-pipelines/
│
├── data/
│   └── sample.csv
│
├── etl/
│   ├── cleaning.py
│   ├── pipeline.py
│   ├── db.py
│   ├── cli.py
│   ├── logger.py
│   └── __init__.py
│
├── tests/
│   └── test_cleaning.py
│
├── streamlit_dashboard.py
├── inspect_db.py
├── inspect_profile.py
├── interactive_sql.py
├── requirements.txt
├── etl_output.db
└── README.md


---

# ⚙️ Installation

```bash
pip install -r requirements.txt
pip install scikit-learn matplotlib



▶️ Running the ETL Pipeline
python -m etl.cli --csv data/sample.csv


This will:

Load & clean the data

Validate schema

Create DB: etl_output.db

Store table: employees

Generate profiling summary

🖥️ Launch Dashboard
python -m streamlit run streamlit_dashboard.py


Opens at:

http://localhost:8501

🔍 Database Tools
Inspect DB schema:
python inspect_db.py

View profiling CSV:
python inspect_profile.py

Run SQL interactively:
python interactive_sql.py

🧪 Run Tests
pytest -q

🧠 Tech Stack

Python

Pandas

Pandera

SQLAlchemy

SQLite / MySQL

Streamlit

scikit-learn

Matplotlib

PyTest

Loguru Logging

📌 Future Enhancements

Airflow DAG

ML model persistence

Kafka streaming ingestion

Employee attrition prediction model

REST API for ETL

📜 License

MIT License