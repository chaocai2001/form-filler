import argparse
import csv
from datetime import datetime
import os


HEADER = ["文件路径", "文件创建时间"]
PATH_MARKER = "nike经销商店铺信息"
KEYWORD = "非授权"


def ensure_parent_dir(path: str) -> None:
    parent_dir = os.path.dirname(os.path.abspath(path))
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)


def normalize_output_path(file_path: str) -> str:
    normalized_path = os.path.normpath(file_path)
    parts = normalized_path.split(os.sep)
    if PATH_MARKER not in parts:
        return normalized_path

    marker_index = parts.index(PATH_MARKER)
    trimmed_parts = parts[marker_index + 1 :]
    return os.sep.join(trimmed_parts) if trimmed_parts else ""


def get_creation_date(file_path: str) -> str:
    stat_result = os.stat(file_path)
    created_at = getattr(stat_result, "st_birthtime", stat_result.st_ctime)
    return datetime.fromtimestamp(created_at).strftime("%Y-%m-%d")


def collect_rows(scan_path: str) -> list[list[str]]:
    rows: list[list[str]] = []
    for current_root, _, files in os.walk(scan_path):
        for filename in files:
            if filename.lower().endswith(".xlsx"):
                continue

            full_path = os.path.join(current_root, filename)
            if KEYWORD not in os.path.normpath(full_path):
                continue

            output_path = normalize_output_path(full_path)
            creation_date = get_creation_date(full_path)
            rows.append([output_path, creation_date])

    return rows


def write_rows(output_csv: str, rows: list[list[str]]) -> None:
    ensure_parent_dir(output_csv)
    with open(output_csv, "w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(HEADER)
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="扫描路径中包含非授权的文件并导出 CSV")
    parser.add_argument("scan_path", help="待扫描的根路径")
    parser.add_argument("output_csv", help="结果 CSV 文件路径")
    args = parser.parse_args()

    if not os.path.isdir(args.scan_path):
        raise SystemExit(f"扫描路径不存在或不是目录: {args.scan_path}")

    rows = collect_rows(args.scan_path)
    write_rows(args.output_csv, rows)
    print(f"写入 {len(rows)} 条记录到: {args.output_csv}")


if __name__ == "__main__":
    main()
