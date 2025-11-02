from __future__ import annotations
from pathlib import Path
import pandas as pd

INPUT_CSV = Path("employees.csv")
OUTPUT_XLSX = Path("employees.xlsx")

CATS = {
    "younger_18": (None, 17),
    "18-45": (18, 45),
    "45-70": (46, 70),
    "older_70": (71, None),
}

BASE_COLS = ["Прізвище", "Ім'я", "По батькові", "Дата народження"]

def compute_age(born: pd.Series) -> pd.Series:
    import pandas as pd

    b = pd.to_datetime(born, dayfirst=True, errors="coerce")
    today = pd.Timestamp.today().normalize()

    years = today.year - b.dt.year

    not_had_birthday = ((today.month < b.dt.month) |
                        ((today.month == b.dt.month) & (today.day < b.dt.day)))
    years = years - not_had_birthday.astype("int")

    years = years.where(b.notna(), pd.NA)
    return years

def filter_by_age(df: pd.DataFrame, low: int | None, high: int | None) -> pd.DataFrame:
    cond = pd.Series([True] * len(df), index=df.index)
    if low is not None:
        cond &= df["Вік"] >= low
    if high is not None:
        cond &= df["Вік"] <= high
    return df.loc[cond]

def to_simple(df: pd.DataFrame) -> pd.DataFrame:
    out = df[BASE_COLS + ["Вік"]].copy()
    out.insert(0, "№", range(1, len(out) + 1))
    return out

def main() -> None:
    try:
        df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig", sep=";")
    except Exception as e:
        print("Проблема при відкритті CSV:", e)
        return

    try:
        df["Вік"] = compute_age(df["Дата народження"])
        with pd.ExcelWriter(OUTPUT_XLSX, engine="openpyxl") as xw:
            df.to_excel(xw, sheet_name="all", index=False)
            for name, (lo, hi) in CATS.items():
                sub = filter_by_age(df, lo, hi)
                to_simple(sub).to_excel(xw, sheet_name=name, index=False)
    except PermissionError:
        print("Неможливо створити XLSX файл: недостатньо прав або файл відкритий.")
        return
    except Exception as e:
        print("Неможливо створити XLSX файл:", e)
        return

    print("Ok")

if __name__ == "__main__":
    main()
