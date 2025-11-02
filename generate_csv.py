from __future__ import annotations
import csv
import random
from datetime import date
from pathlib import Path

from faker import Faker

OUTPUT_CSV = Path("employees.csv")
NUM_RECORDS = 500
FEMALE_SHARE = 0.40

fake = Faker(locale="uk_UA")

PATRONYMICS = {
    "female": [
        "Іванівна", "Петрівна", "Олександрівна", "Василівна", "Миколаївна",
        "Григорівна", "Сергіївна", "Андріївна", "Володимирівна", "Юріївна",
        "Олегівна", "Романівна", "Богданівна", "Степанівна", "Дмитрівна",
        "Михайлівна", "Ярославівна", "Тарасівна", "Олексіївна", "Віталіївна",
        "Євгенівна", "Валентинівна"
    ],
    "male": [
        "Іванович", "Петрович", "Олександрович", "Васильович", "Миколайович",
        "Григорович", "Сергійович", "Андрійович", "Володимирович", "Юрійович",
        "Олегович", "Романович", "Богданович", "Степанович", "Дмитрович",
        "Михайлович", "Ярославович", "Тарасович", "Олексійович", "Віталійович",
        "Євгенович", "Валентинович"
    ],
}

POSITIONS = [
    "Менеджер", "Аналітик", "Бухгалтер", "Розробник", "Тестувальник",
    "Адміністратор", "Маркетолог", "Дизайнер", "HR-спеціаліст", "Юрист",
    "Логіст", "Оператор", "Секретар", "Керівник відділу", "Проєктний менеджер",
]

def random_birthdate(start_year: int = 1938, end_year: int = 2008) -> date:
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    return fake.date_between_dates(date_start=start, date_end=end)

def first_name_by_gender(gender: str) -> str:
    if gender == "Жіноча":
        fn = getattr(fake, "first_name_female", None)
        return fn() if fn else fake.first_name()
    else:
        fn = getattr(fake, "first_name_male", None)
        return fn() if fn else fake.first_name()

def generate_record(gender: str) -> list[str]:
    last_name = fake.last_name()
    first_name = first_name_by_gender(gender)
    patronymic = random.choice(PATRONYMICS["female" if gender == "Жіноча" else "male"])
    birth = random_birthdate()
    position = random.choice(POSITIONS)
    city = fake.city()
    address = fake.address().replace("\n", ", ")
    phone = fake.phone_number()
    email = fake.free_email()
    return [
        last_name,
        first_name,
        patronymic,
        gender,
        birth.strftime("%d.%m.%Y"),
        position,
        city,
        address,
        phone,
        email,
    ]

def main() -> None:
    num_females = int(NUM_RECORDS * FEMALE_SHARE)
    num_males = NUM_RECORDS - num_females
    genders = ["Жіноча"] * num_females + ["Чоловіча"] * num_males
    random.shuffle(genders)

    headers = [
        "Прізвище", "Ім'я", "По батькові", "Стать", "Дата народження",
        "Посада", "Місто проживання", "Адреса проживання", "Телефон", "Email",
    ]

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_CSV.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(headers)
        for g in genders:
            writer.writerow(generate_record(g))

    print(f"Ok: CSV створено — {OUTPUT_CSV.resolve()}")

if __name__ == "__main__":
    main()