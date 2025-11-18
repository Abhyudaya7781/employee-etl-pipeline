# inspect_profile.py
import pandas as pd
from pathlib import Path

PROFILE = Path("data/employees_profile.csv")

def main():
    if not PROFILE.exists():
        print("❌ Profiling file not found!")
        print("Run the ETL first:")
        print("    python -m etl.cli --csv data/sample.csv")
        return

    print("📊 Loading profiling file:", PROFILE)
    df = pd.read_csv(PROFILE)

    print("\n🔍 Profiling Summary:")
    print(df)

    print("\n✔️ Done.")

if __name__ == "__main__":
    main()
