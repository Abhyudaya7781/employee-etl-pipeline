# tests/test_cleaning.py
import pandas as pd
from etl.cleaning import basic_cleaning

def test_basic_cleaning_fills_age_salary():
    df = pd.DataFrame({
        "id":[1,2],
        "name":["A","B"],
        "age":[None, 30],
        "salary":[50000, None],
        "joined_on":["2020-01-01", None]
    })
    out = basic_cleaning(df)
    assert out['age'].isnull().sum() == 0
    assert out['salary'].isnull().sum() == 0
    assert 'years_with_company' in out.columns
