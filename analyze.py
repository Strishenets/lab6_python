from __future__ import annotations
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

INPUT_CSV = Path("employees.csv")

CATS = {
    "younger_18": (None, 17),
    "18-45": (18, 45),
    "45-70": (46, 70),
    "older_70": (71, None),
}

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

def load_df() -> pd.DataFrame | None:
    try:
        df = pd.read_csv(INPUT_CSV, encoding="utf-8-sig", sep=";")
        print("Ok")
        return df
    except Exception as e:
        print("Проблема при відкритті CSV:", e)
        return None

def count_gender(df: pd.DataFrame) -> pd.Series:
    return df["Стать"].value_counts().reindex(["Жіноча", "Чоловіча"], fill_value=0)

def age_category_counts(df: pd.DataFrame) -> pd.Series:
    counts = {}
    for name, (lo, hi) in CATS.items():
        cond = pd.Series([True] * len(df), index=df.index)
        if lo is not None:
            cond &= df["Вік"] >= lo
        if hi is not None:
            cond &= df["Вік"] <= hi
        counts[name] = int(cond.sum())
    return pd.Series(counts)

def sex_by_age_counts(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, (lo, hi) in CATS.items():
        cond = pd.Series([True] * len(df), index=df.index)
        if lo is not None:
            cond &= df["Вік"] >= lo
        if hi is not None:
            cond &= df["Вік"] <= hi
        sub = df.loc[cond]
        s = sub["Стать"].value_counts().reindex(["Жіноча", "Чоловіча"], fill_value=0)
        rows.append((name, s["Жіноча"], s["Чоловіча"]))
    out = pd.DataFrame(rows, columns=["Категорія", "Жіноча", "Чоловіча"]).set_index("Категорія")
    return out

def plot_all(gender_counts, age_counts, sex_age_df):
    fig, axs = plt.subplots(3, 1, figsize=(8, 12))

    axs[0].bar(gender_counts.index, gender_counts.values)
    axs[0].set_title("Кількість співробітників за статтю")
    axs[0].set_ylabel("Кількість")

    axs[1].bar(age_counts.index, age_counts.values)
    axs[1].set_title("Кількість за віковими категоріями")
    axs[1].set_ylabel("Кількість")

    sex_age_df.plot(kind="bar", ax=axs[2])
    axs[2].set_title("Ж/Ч у кожній віковій категорії")
    axs[2].set_ylabel("Кількість")

    plt.tight_layout()
    plt.show()


def main() -> None:
    df = load_df()
    if df is None:
        return

    df["Вік"] = compute_age(df["Дата народження"]).astype("Int64")

    # 1) Кількість за статтю
    s_gender = count_gender(df)
    print("Кількість співробітників за статтю:\n", s_gender.to_string())

    # 2) Кількість за віком
    s_age = age_category_counts(df)
    print("\nКількість співробітників за віковими категоріями:\n", s_age.to_string())

    # 3) Ж/Ч у кожній віковій категорії
    df_sex_age = sex_by_age_counts(df)
    print("\nЖ/Ч у кожній віковій категорії:\n", df_sex_age.to_string())

    plot_all(s_gender, s_age, df_sex_age)


if __name__ == "__main__":
    main()
