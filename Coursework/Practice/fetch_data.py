import datetime as dt

import numpy as np
import pandas as pd
import requests

# Коды USD в API НБРБ после деноминации (июль 2016):
# до 2021-07-08 включительно -> 145, с 2021-07-09 -> 431
USD_CUR_SEGMENTS = [
    (145, dt.date(2016, 7, 1), dt.date(2021, 7, 8)),
    (431, dt.date(2021, 7, 9), dt.date.today()),
]

START_DATE = dt.date(2019, 1, 1)
END_DATE = dt.date.today()
OUTPUT_CSV = "usd_byn.csv"


def fetch_nbrb_usd(start_date: dt.date, end_date: dt.date) -> pd.DataFrame:
    """Выгружает динамику официального курса USD/BYN с учётом смены Cur_ID и лимита 365 дней."""
    records = []

    for cur_id, seg_min, seg_max in USD_CUR_SEGMENTS:
        seg_start = max(start_date, seg_min)
        seg_end = min(end_date, seg_max)
        if seg_start > seg_end:
            continue

        url = f"https://api.nbrb.by/exrates/rates/dynamics/{cur_id}"
        chunk_start = seg_start

        while chunk_start <= seg_end:
            chunk_end = min(chunk_start + dt.timedelta(days=364), seg_end)
            params = {
                "startdate": chunk_start.isoformat(),
                "enddate": chunk_end.isoformat(),
            }
            print(
                f"Запрос (Cur_ID={cur_id}): {params['startdate']} — {params['enddate']}..."
            )
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            records.extend(resp.json())
            chunk_start = chunk_end + dt.timedelta(days=1)

    df = pd.DataFrame(records)
    df["Date"] = pd.to_datetime(df["Date"])
    df = (
        df.rename(columns={"Cur_OfficialRate": "Rate"})[["Date", "Rate"]]
        .drop_duplicates(subset="Date")
        .sort_values("Date")
        .reset_index(drop=True)
    )
    return df


if __name__ == "__main__":
    raw_df = fetch_nbrb_usd(START_DATE, END_DATE)

    # Проверка, что нет разрывов в календарных датах (особенно на стыке 2021-07-08 / 09)
    date_gaps = (raw_df["Date"].diff().dt.days > 1).sum()

    # Убираем субботу (5) и воскресенье (6), где курс дублирует пятницу
    workdays_df = raw_df[raw_df["Date"].dt.day_of_week < 5].copy()
    workdays_df["LogReturn"] = np.log(
        workdays_df["Rate"] / workdays_df["Rate"].shift(1)
    )

    workdays_df.to_csv(OUTPUT_CSV, index=False)

    print(f"\nГотово! Сохранено в {OUTPUT_CSV}")
    print(f"Всего календарных дней: {len(raw_df)}, рабочих дней: {len(workdays_df)}")
    print(
        f"Разрывы в календарных датах: {date_gaps}, пропуски в курсе: {workdays_df['Rate'].isna().sum()}"
    )
    print("\nПервые 5 строк:")
    print(workdays_df.head())
    print("\nПоследние 5 строк:")
    print(workdays_df.tail())
    print("\nБазовая статистика по лог-доходностям:")
    print(workdays_df["LogReturn"].describe())
