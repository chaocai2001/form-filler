# form-filler

用于扫描文件目录、生成 CSV 结果，以及按扫描结果回填 Excel 表单。

## 环境准备

创建虚拟环境：

```bash
python3 -m venv .venv
```

安装 Excel 依赖：

```bash
.venv/bin/pip install openpyxl
```

## Python 脚本

### `scan_to_csv.py`

递归扫描给定目录，生成门店结果 CSV。

输出列：

```text
pos_id,经营性质,文件路径,文件创建时间
```

规则：

1. 只处理文件。
2. 文件名必须以数字开头，提取开头连续数字作为 `pos_id`。
3. 文件完整路径包含 `直营` 时，`经营性质=直营`。
4. 文件完整路径包含 `加盟` 时，`经营性质=加盟`。
5. 如果结果文件中已经存在相同 `pos_id`，则不会重复写入。
6. `文件路径` 为文件所在目录，不包含文件名。
7. `文件路径` 会去掉 `nike经销商店铺信息` 及其之前的路径。
8. `文件创建时间` 精确到日期，格式为 `YYYY-MM-DD`。
9. 如果结果文件是旧格式表头，会直接报错，要求使用新的 CSV 文件。

用法：

```bash
.venv/bin/python scan_to_csv.py "扫描路径" "结果文件.csv"
```

示例：

```bash
.venv/bin/python scan_to_csv.py \
  "/Users/mbj0593/Library/CloudStorage/坚果云-pancong@hylandslaw.com/浩天团队" \
  "output/scan_result.csv"
```

### `fill_form.py`

根据扫描结果 CSV 回填 `output/form.xlsx`。

固定处理文件：

```text
output/form.xlsx
```

处理逻辑：

1. 使用 Excel 第 3 行作为表头。
2. 读取 `POS ID NEW` 列。
3. 用该值匹配扫描结果 CSV 中的 `pos_id`。
4. 匹配成功后，将扫描结果中的 `经营性质` 填入 `直营 vs 加盟`。
5. 同时将 `Submission Y/N` 设为 `Y`。

命令行参数：

1. `scan_result_csv`：扫描结果 CSV 路径。
2. `--overwrite-existing`：覆盖原表单中已有的 `直营 vs 加盟` 和 `Submission Y/N` 值。

默认行为：

1. 不带 `--overwrite-existing` 时，如果这两列已有值，则跳过该行。
2. 带 `--overwrite-existing` 时，直接覆盖。

用法：

```bash
.venv/bin/python fill_form.py "扫描结果.csv"
```

覆盖已有值：

```bash
.venv/bin/python fill_form.py "扫描结果.csv" --overwrite-existing
```

示例：

```bash
.venv/bin/python fill_form.py output/scan_result.csv
```

### `scan_unauthorized_files.py`

递归扫描给定目录，导出路径中包含 `非授权` 的文件。

输出列：

```text
文件路径,文件创建时间
```

规则：

1. 只扫描文件，不输出目录。
2. 只输出完整路径中包含 `非授权` 的文件。
3. 排除所有后缀为 `.xlsx` 的文件，大小写不敏感。
4. `文件路径` 会去掉 `nike经销商店铺信息` 及其之前的路径。
5. `文件创建时间` 精确到日期，格式为 `YYYY-MM-DD`。

用法：

```bash
.venv/bin/python scan_unauthorized_files.py "扫描路径" "结果文件.csv"
```

示例：

```bash
.venv/bin/python scan_unauthorized_files.py \
  "/Users/mbj0593/Library/CloudStorage/坚果云-pancong@hylandslaw.com/浩天团队" \
  "output/unauthorized_files.csv"
```

## 常见输出示例

`scan_to_csv.py`：

```csv
pos_id,经营性质,文件路径,文件创建时间
267214,加盟,宝盛/辽宁/辽宁-加盟/辽宁加盟0617,2026-06-17
18716,直营,宝盛/辽宁/辽宁-直营/辽宁-直营-2026#6#24,2026-06-24
```

`scan_unauthorized_files.py`：

```csv
文件路径,文件创建时间
RPOC/REALLY/江苏/直营/非授权/江苏省WXNK62 常州兰陵大润发合同 复印件.pdf,2026-06-18
```

## 调试建议

先用新的输出文件路径测试，避免旧 CSV 表头格式冲突：

```bash
.venv/bin/python scan_to_csv.py "扫描路径" "/tmp/scan_result_test.csv"
```

如果要验证 Excel 回填而不影响原表，先复制一份：

```bash
cp output/form.xlsx /tmp/form.xlsx
```

然后在临时目录中运行 `fill_form.py`，让脚本处理临时副本。
