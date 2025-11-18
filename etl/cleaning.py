# etl/cleaning.py (updated)
from typing import Tuple
import pandas as pd
import pandera.pandas as pa
from pandera import Check
import numpy as np

# Use pandera.pandas style (avoids the top-level pandera import deprecation warning)
schema = pa.DataFrameSchema({
    "id": pa.Column(int, Check.ge(1)),
    "name": pa.Column(str, Check.str_length(min_value=1)),
    "age": pa.Column(pa.Float, nullable=True),
    "salary": pa.Column(pa.Float, nullable=True),
    "joined_on": pa.Column(pa.DateTime, nullable=True),
    "department": pa.Column(str, nullable=True),
    "email": pa.Column(str, nullable=True),
})

def basic_cleaning(df: pd.DataFrame) -> pd.DataFrame:
    # work on an explicit copy to avoid chained-assignment issues
    df = df.copy()

    # Standardize column names
    df.columns = [c.strip().lower() for c in df.columns]

    # Trim whitespace only on object (string) columns instead of applymap
    obj_cols = df.select_dtypes(include=["object"]).columns
    if len(obj_cols) > 0:
        df[obj_cols] = df[obj_cols].apply(lambda s: s.str.strip())

    # Convert numeric columns safely (no inplace)
    if 'age' in df.columns:
        df['age'] = pd.to_numeric(df['age'], errors='coerce')
    if 'salary' in df.columns:
        df['salary'] = pd.to_numeric(df['salary'], errors='coerce')

    # Parse dates safely
    if 'joined_on' in df.columns:
        df['joined_on'] = pd.to_datetime(df['joined_on'], errors='coerce')

    # Fill missing age with median using assignment (avoids inplace warnings)
    if 'age' in df.columns:
        if not df['age'].isna().all():
            median_age = int(df['age'].median(skipna=True))
        else:
            median_age = 30
        df['age'] = df['age'].fillna(median_age).astype(int)

    # Fill salary with median using assignment
    if 'salary' in df.columns:
        if not df['salary'].isna().all():
            median_salary = int(df['salary'].median(skipna=True))
        else:
            median_salary = 50000
        df['salary'] = df['salary'].fillna(median_salary)

    # Feature engineering: years with company (assign result)
    if 'joined_on' in df.columns:
        df['years_with_company'] = ((pd.Timestamp.now() - df['joined_on']).dt.days / 365).round(2)
        df['years_with_company'] = df['years_with_company'].fillna(0)

    # Deduplicate using explicit columns
    if 'email' in df.columns:
        df = df.sort_values('id').drop_duplicates(subset=['email'], keep='first')
    else:
        df = df.sort_values('id').drop_duplicates(subset=['id'], keep='first')

    # Simple anomaly flag
    df['salary_anomaly'] = ((df['salary'] < 10000) | (df['salary'] > 1_000_000)).astype(int)

    return df

def validate(df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
    # Validate schema (pandera) and return summary stats
    try:
        schema.validate(df, lazy=True)
        validation = {"valid": True, "errors": None}
    except pa.errors.SchemaErrors as e:
        validation = {"valid": False, "errors": e.failure_cases.to_dict(orient="records")}
    return df, validation
