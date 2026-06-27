import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openpyxl import load_workbook


FORM_PATH = Path("output/form.xlsx")
HEADER_ROW = 3
POS_ID_HEADER = "POS ID NEW"
BUSINESS_TYPE_HEADER = "直营 vs 加盟"
SUBMISSION_HEADER = "Submission Y/N"


def normalize_pos_id(value: object) -> str | None:
    if value is None:
        return None

    if isinstance(value, int):
        return str(value)

    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return format(value, "f").rstrip("0").rstrip(".")

    text = str(value).strip()
    if not text:
        return None

    try:
        decimal_value = Decimal(text)
    except InvalidOperation:
        return text

    if decimal_value == decimal_value.to_integral_value():
        return str(decimal_value.quantize(Decimal("1")))

    return format(decimal_value.normalize(), "f")


def load_scan_result(csv_path: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    with csv_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            pos_id = normalize_pos_id(row.get("pos_id"))
            business_type = (row.get("经营性质") or "").strip()
            if pos_id and business_type and pos_id not in result:
                result[pos_id] = business_type
    return result


def get_column_indexes(worksheet) -> dict[str, int]:
    headers: dict[str, int] = {}
    for cell in worksheet[HEADER_ROW]:
        if isinstance(cell.value, str):
            headers[cell.value.strip()] = cell.column

    required_headers = [POS_ID_HEADER, BUSINESS_TYPE_HEADER, SUBMISSION_HEADER]
    missing_headers = [header for header in required_headers if header not in headers]
    if missing_headers:
        missing_text = ", ".join(missing_headers)
        raise SystemExit(f"表头缺失: {missing_text}")

    return headers


def should_skip_row(business_cell, submission_cell, overwrite_existing: bool) -> bool:
    if overwrite_existing:
        return False
    return business_cell.value not in (None, "") or submission_cell.value not in (None, "")


def main() -> None:
    parser = argparse.ArgumentParser(description="根据扫描结果填充 output/form.xlsx")
    parser.add_argument("scan_result_csv", help="扫描结果 CSV 文件路径")
    parser.add_argument(
        "--overwrite-existing",
        action="store_true",
        help="覆盖原表单中已有的直营 vs 加盟和 Submission Y/N 值",
    )
    args = parser.parse_args()

    csv_path = Path(args.scan_result_csv)
    if not csv_path.is_file():
        raise SystemExit(f"扫描结果文件不存在: {csv_path}")

    if not FORM_PATH.is_file():
        raise SystemExit(f"表单文件不存在: {FORM_PATH}")

    scan_result = load_scan_result(csv_path)
    workbook = load_workbook(FORM_PATH)
    worksheet = workbook[workbook.sheetnames[0]]
    columns = get_column_indexes(worksheet)

    total_rows = 0
    matched_rows = 0
    updated_rows = 0
    skipped_rows = 0
    unmatched_rows = 0

    for row_index in range(HEADER_ROW + 1, worksheet.max_row + 1):
        pos_cell = worksheet.cell(row=row_index, column=columns[POS_ID_HEADER])
        pos_id = normalize_pos_id(pos_cell.value)
        if pos_id is None:
            continue

        total_rows += 1
        business_type = scan_result.get(pos_id)
        if business_type is None:
            unmatched_rows += 1
            continue

        matched_rows += 1
        business_cell = worksheet.cell(row=row_index, column=columns[BUSINESS_TYPE_HEADER])
        submission_cell = worksheet.cell(row=row_index, column=columns[SUBMISSION_HEADER])

        if should_skip_row(business_cell, submission_cell, args.overwrite_existing):
            skipped_rows += 1
            continue

        business_cell.value = business_type
        submission_cell.value = "Y"
        updated_rows += 1

    workbook.save(FORM_PATH)
    print(f"表单文件: {FORM_PATH}")
    print(f"扫描结果文件: {csv_path}")
    print(f"总数据行数: {total_rows}")
    print(f"匹配到扫描结果的行数: {matched_rows}")
    print(f"实际更新行数: {updated_rows}")
    print(f"因已有值跳过的行数: {skipped_rows}")
    print(f"未匹配到扫描结果的行数: {unmatched_rows}")


if __name__ == "__main__":
    main()
