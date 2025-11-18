# streamlit_dashboard.py
import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

DB_PATH = Path("etl_output.db")
CSV_PATH = Path("data/sample.csv")

# ensure sidebar is expanded by default
st.set_page_config(
    page_title="Employee ETL Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 Employee ETL Dashboard — Advanced")

@st.cache_data
def load_data():
    if DB_PATH.exists():
        con = sqlite3.connect(DB_PATH)
        try:
            df = pd.read_sql_query("SELECT * FROM employees;", con)
        finally:
            con.close()
    elif CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH)
    else:
        df = pd.DataFrame()
    return df

df = load_data()

if df.empty:
    st.error("No data found. Run ETL first (python -m etl.cli --csv data/sample.csv).")
    st.stop()

# Show the pages as a visible list (radio) in the sidebar
page = st.sidebar.radio("Select page", [
    "Data Preview",
    "Data Quality Report",
    "Salary Insights",
    "Trends Over Time",
    "ML Predictions",
], index=0)

# -------------------------
# Helper functions (same as before)
# -------------------------
def show_preview(df):
    st.subheader("Data Preview")
    st.dataframe(df, use_container_width=True)
    st.write("Rows:", len(df), "Columns:", len(df.columns))

def data_quality_report(df):
    st.subheader("Data Quality Report")
    missing = df.isna().sum().rename("missing_count").reset_index().rename(columns={"index":"column"})
    missing['missing_pct'] = (missing['missing_count'] / len(df) * 100).round(2)
    st.markdown("### Missing values")
    st.dataframe(missing.sort_values('missing_pct', ascending=False), use_container_width=True)
    dup_count = df.duplicated().sum()
    st.markdown(f"**Duplicate rows:** {dup_count}")
    st.markdown("### Unique values (sample)")
    uniques = {col: int(df[col].nunique()) for col in df.columns}
    st.json(uniques)
    if 'salary' in df.columns:
        sal = pd.to_numeric(df['salary'], errors='coerce')
        q1 = sal.quantile(0.25)
        q3 = sal.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        anomalies = df[(sal < lower) | (sal > upper)]
        st.markdown(f"**Salary anomalies (outside [{int(lower)},{int(upper)}]):** {len(anomalies)} rows")
        if not anomalies.empty:
            st.dataframe(anomalies, use_container_width=True)
    st.markdown("### Quick distributions")
    num_cols = df.select_dtypes(include=["number"]).columns.tolist()
    if num_cols:
        st.write(df[num_cols].describe().T)

def salary_insights(df):
    st.subheader("Salary Insights")

    # Make a local copy to avoid modifying original df
    df_local = df.copy()

    # Ensure salary exists and convert safely
    if 'salary' not in df_local.columns:
        st.warning("No 'salary' column found in the data. Run ETL or check your source CSV.")
        return
    df_local['salary'] = pd.to_numeric(df_local['salary'], errors='coerce')

    # Basic summary
    st.markdown("**Summary**")
    st.write(df_local['salary'].describe())

    # Box plot (matplotlib) - display only if numeric values exist
    if df_local['salary'].notna().any():
        st.markdown("**Salary Boxplot**")
        fig, ax = plt.subplots()
        ax.boxplot(df_local['salary'].dropna())
        ax.set_ylabel("Salary")
        st.pyplot(fig)
    else:
        st.info("No numeric salary values to plot.")

    # Average salary by department (if department column exists)
    if 'department' in df_local.columns:
        try:
            dept = df_local.groupby('department')['salary'].mean().sort_values(ascending=False)
            st.markdown("**Average Salary by Department**")
            st.bar_chart(dept)
        except Exception as e:
            st.warning(f"Could not compute average salary by department: {e}")

    # Top N earners — only select columns that actually exist
    st.markdown("**Top 10 Earners**")
    desired_cols = ['id', 'name', 'department', 'job_title', 'salary']
    available_cols = [c for c in desired_cols if c in df_local.columns]
    if not available_cols:
        st.info("No columns available to show top earners.")
    else:
        top_n = df_local.nlargest(10, 'salary')
        st.dataframe(top_n[available_cols], use_container_width=True)

def trends_over_time(df):
    st.subheader("Trends Over Time")
    if 'joined_on' in df.columns:
        df['joined_on'] = pd.to_datetime(df['joined_on'], errors='coerce')
        df['join_year'] = df['joined_on'].dt.year
        joins = df.groupby('join_year').size().rename("new_hires")
        st.markdown("**New hires per year**")
        st.line_chart(joins)
        if 'salary' in df.columns:
            df['salary'] = pd.to_numeric(df['salary'], errors='coerce')
            avg_sal = df.groupby('join_year')['salary'].mean()
            st.markdown("**Average salary by join year**")
            st.line_chart(avg_sal)
    if 'attrition' in df.columns and 'joined_on' in df.columns:
        df['attrition_flag'] = df['attrition'].astype(str).str.lower().map({'yes':1,'no':0}).fillna(0)
        attr = df.groupby('join_year')['attrition_flag'].mean().rename("attrition_rate")
        st.markdown("**Attrition rate by join year**")
        st.line_chart(attr)

def ml_predictions(df):
    st.subheader("ML Predictions — Salary Predictor (simple)")
    try:
        from sklearn.ensemble import RandomForestRegressor
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import OneHotEncoder
        from sklearn.compose import ColumnTransformer
        from sklearn.pipeline import Pipeline
        from sklearn.metrics import mean_absolute_error, r2_score
    except Exception:
        st.error("scikit-learn is required for ML predictions. Install with:\n\npip install scikit-learn")
        return
    if 'salary' not in df.columns:
        st.warning("No salary column found.")
        return
    df2 = df.copy()
    df2['salary'] = pd.to_numeric(df2['salary'], errors='coerce')
    features = []
    if 'age' in df2.columns: features.append('age')
    if 'department' in df2.columns: features.append('department')
    if 'job_title' in df2.columns: features.append('job_title')
    if 'performance_score' in df2.columns: features.append('performance_score')
    if 'employment_type' in df2.columns: features.append('employment_type')
    if 'location' in df2.columns: features.append('location')
    if not features:
        st.warning("No usable features found for ML.")
        return
    df_ml = df2[features + ['salary']].dropna()
    if df_ml.shape[0] < 10:
        st.warning("Not enough rows with all required features for training. Need at least 10.")
        return
    X = df_ml[features]
    y = df_ml['salary']
    cat_cols = X.select_dtypes(include=['object', 'category']).columns.tolist()
    preprocessor = ColumnTransformer(transformers=[
        ('cat', OneHotEncoder(handle_unknown='ignore'), cat_cols)
    ], remainder='passthrough')
    pipeline = Pipeline(steps=[
        ('pre', preprocessor),
        ('model', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    test_size = st.slider("Test size (fraction)", 0.1, 0.4, 0.2)
    if st.button("Train model"):
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
        pipeline.fit(X_train, y_train)
        preds = pipeline.predict(X_test)
        mae = mean_absolute_error(y_test, preds)
        r2 = r2_score(y_test, preds)
        st.success("Model trained.")
        st.write(f"MAE: {mae:.2f}, R2: {r2:.3f}")
        sample = X_test.copy()
        sample['actual_salary'] = y_test
        sample['predicted_salary'] = preds
        st.markdown("**Sample predictions**")
        st.dataframe(sample.head(10), use_container_width=True)
    st.info("Tip: This is a demo predictor. For production use cross-validation, feature engineering, hyperparameter tuning, and proper train/test splits.")

# -------------------------
# Page Rendering
# -------------------------
if page == "Data Preview":
    show_preview(df)
elif page == "Data Quality Report":
    data_quality_report(df)
elif page == "Salary Insights":
    salary_insights(df)
elif page == "Trends Over Time":
    trends_over_time(df)
elif page == "ML Predictions":
    ml_predictions(df)
