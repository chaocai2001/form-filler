import argparse
import csv
from datetime import datetime
import os
import re
from typing import Set


HEADER = ["pos_id", "经营性质", "文件路径", "文件创建时间"]
LEGACY_HEADERS = [
    ["pos_id", "经营性质"],
    ["pos_id", "经营性质", "文件路径"],
]
PATH_MARKER = "nike经销商店铺信息"


def extract_pos_id(filename: str) -> str | None:
    match = re.match(r"^(\d+)", filename)
    return match.group(1) if match else None


def detect_business_type(path: str) -> str | None:
    normalized_path = os.path.normpath(path)
    if "直营" in normalized_path:
        return "直营"
    if "加盟" in normalized_path:
        return "加盟"
    return None


def load_existing_pos_ids(output_csv: str) -> Set[str]:
    existing_pos_ids: Set[str] = set()
    if not os.path.exists(output_csv) or os.path.getsize(output_csv) == 0:
        return existing_pos_ids

    with open(output_csv, "r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.reader(csv_file)
        for index, row in enumerate(reader):
            if not row:
                continue
            if index == 0:
                if any(row[: len(legacy_header)] == legacy_header for legacy_header in LEGACY_HEADERS):
                    raise SystemExit(f"检测到旧格式表头，请使用新的 CSV 文件: {output_csv}")
                if row[:4] == HEADER:
                    continue
            existing_pos_ids.add(row[0])

    return existing_pos_ids


def ensure_parent_dir(path: str) -> None:
    parent_dir = os.path.dirname(os.path.abspath(path))
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)


def normalize_output_path(file_dir: str) -> str:
    normalized_dir = os.path.normpath(file_dir)
    parts = normalized_dir.split(os.sep)
    if PATH_MARKER not in parts:
        return normalized_dir

    marker_index = parts.index(PATH_MARKER)
    trimmed_parts = parts[marker_index + 1 :]
    return os.sep.join(trimmed_parts) if trimmed_parts else ""


def get_creation_time(full_path: str) -> str:
    stat_result = os.stat(full_path)
    created_at = getattr(stat_result, "st_birthtime", stat_result.st_ctime)
    return datetime.fromtimestamp(created_at).strftime("%Y-%m-%d")


def collect_rows(scan_path: str, seen_pos_ids: Set[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for current_root, _, files in os.walk(scan_path):
        for filename in files:
            pos_id = extract_pos_id(filename)
            if pos_id is None or pos_id in seen_pos_ids:
                continue

            full_path = os.path.join(current_root, filename)
            business_type = detect_business_type(full_path)
            if business_type is None:
                continue

            file_dir = normalize_output_path(os.path.dirname(full_path))
            creation_time = get_creation_time(full_path)
            rows.append([pos_id, business_type, file_dir, creation_time])
            seen_pos_ids.add(pos_id)

    return rows


def append_rows(output_csv: str, rows: list[list[str]]) -> None:
    ensure_parent_dir(output_csv)
    file_has_content = os.path.exists(output_csv) and os.path.getsize(output_csv) > 0

    with open(output_csv, "a", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.writer(csv_file)
        if not file_has_content:
            writer.writerow(HEADER)
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="扫描目录并追加导出 pos_id 与经营性质")
    parser.add_argument("scan_path", help="待扫描的根路径")
    parser.add_argument("output_csv", help="结果 CSV 文件路径")
    args = parser.parse_args()

    if not os.path.isdir(args.scan_path):
        raise SystemExit(f"扫描路径不存在或不是目录: {args.scan_path}")

    existing_pos_ids = load_existing_pos_ids(args.output_csv)
    new_rows = collect_rows(args.scan_path, existing_pos_ids)
    append_rows(args.output_csv, new_rows)
    print(f"新增写入 {len(new_rows)} 条记录到: {args.output_csv}")


if __name__ == "__main__":
    main()
