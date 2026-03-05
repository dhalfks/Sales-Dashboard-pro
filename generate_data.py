from __future__ import annotations

from pathlib import Path
import random

import pandas as pd


def build_item_master(n: int = 100, seed: int = 42) -> pd.DataFrame:
    random.seed(seed)
    categories = ["곡물", "가공식품", "유제품", "음료", "조미료"]
    base_names = [
        "쌀",
        "밀가루",
        "옥수수",
        "대두",
        "참치캔",
        "김치",
        "라면",
        "즉석밥",
        "고추장",
        "된장",
        "식용유",
        "올리브유",
        "사과주스",
        "오렌지주스",
        "커피원두",
        "녹차",
        "우유",
        "치즈",
        "버터",
        "요거트",
    ]
    grades = ["일반", "프리미엄", "유기농", "저염", "고단백"]

    rows: list[dict[str, str]] = []
    idx = 1
    while len(rows) < n:
        for name in base_names:
            if len(rows) >= n:
                break
            rows.append(
                {
                    "item_code": f"ITEM{idx:03d}",
                    "item_name": f"{random.choice(grades)} {name}",
                    "category": random.choice(categories),
                    "unit": "EA",
                }
            )
            idx += 1
    return pd.DataFrame(rows)


def build_country_master() -> pd.DataFrame:
    rows = [
        ("US", "미국", "북미"),
        ("CN", "중국", "아시아"),
        ("JP", "일본", "아시아"),
        ("VN", "베트남", "아시아"),
        ("TH", "태국", "아시아"),
        ("AU", "호주", "오세아니아"),
        ("BR", "브라질", "남미"),
        ("DE", "독일", "유럽"),
        ("FR", "프랑스", "유럽"),
        ("CA", "캐나다", "북미"),
        ("ID", "인도네시아", "아시아"),
        ("MX", "멕시코", "북미"),
    ]
    return pd.DataFrame(rows, columns=["country_code", "country_name", "region"])


def build_transactions(
    item_master: pd.DataFrame,
    country_master: pd.DataFrame,
    tx_count: int = 4000,
    seed: int = 42,
) -> pd.DataFrame:
    random.seed(seed)
    dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")

    import_count = int(tx_count * 0.6)
    trade_types = ["수입"] * import_count + ["수출"] * (tx_count - import_count)
    random.shuffle(trade_types)

    item_codes = item_master["item_code"].tolist()
    country_codes = country_master["country_code"].tolist()

    rows = []
    for i in range(tx_count):
        d = random.choice(dates)
        qty = random.randint(50, 2500)
        unit_price_fc = random.randint(1500, 60000)
        fx_rate = random.randint(1200, 1450)
        amount_fc = qty * unit_price_fc
        amount_krw = amount_fc * fx_rate

        rows.append(
            {
                "transaction_id": f"TX{i + 1:06d}",
                "transaction_date": d.strftime("%Y-%m-%d"),
                "year": d.year,
                "month": d.month,
                "trade_type": trade_types[i],
                "item_code": random.choice(item_codes),
                "country_code": random.choice(country_codes),
                "quantity": qty,
                "unit_price_fc": unit_price_fc,
                "currency": "USD",
                "fx_rate": fx_rate,
                "amount_fc": amount_fc,
                "amount_krw": amount_krw,
            }
        )
    return pd.DataFrame(rows).sort_values("transaction_date").reset_index(drop=True)


def main() -> None:
    output_dir = Path("data")
    output_dir.mkdir(parents=True, exist_ok=True)

    item_master = build_item_master(100)
    country_master = build_country_master()
    transactions = build_transactions(item_master, country_master, tx_count=4000)

    item_master.to_csv(output_dir / "item_master.csv", index=False, encoding="utf-8-sig")
    country_master.to_csv(output_dir / "country_master.csv", index=False, encoding="utf-8-sig")
    transactions.to_csv(output_dir / "transactions.csv", index=False, encoding="utf-8-sig")

    print("생성 완료:")
    print("- data/item_master.csv")
    print("- data/country_master.csv")
    print("- data/transactions.csv")
    print(transactions["trade_type"].value_counts())


if __name__ == "__main__":
    main()
