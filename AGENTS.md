# AGENTS

## 项目说明

这个仓库当前包含 3 个可直接执行的 Python 脚本：

1. `scan_to_csv.py`
2. `fill_form.py`
3. `scan_unauthorized_files.py`

它们用于：

1. 扫描文件目录并提取门店 `pos_id`
2. 生成 CSV 结果
3. 根据 CSV 回填 Excel 表单
4. 统计路径中包含 `非授权` 的文件

## 运行环境

推荐使用仓库根目录下的虚拟环境：

```bash
python3 -m venv .venv
.venv/bin/pip install openpyxl
```

说明：

1. `fill_form.py` 依赖 `openpyxl`
2. 另外两个扫描脚本只使用 Python 标准库

## 脚本约定

### `scan_to_csv.py`

输入：

1. `scan_path`
2. `output_csv`

输出列：

```text
pos_id,经营性质,文件路径,文件创建时间
```

关键逻辑：

1. 文件名必须数字开头，提取开头连续数字作为 `pos_id`
2. 路径包含 `直营` 或 `加盟` 决定 `经营性质`
3. 输出的 `文件路径` 为目录路径，不包含文件名
4. 输出路径会去掉 `nike经销商店铺信息` 及其之前部分
5. `文件创建时间` 只保留日期
6. 已存在 `pos_id` 不重复追加
7. 若输出文件是旧表头格式，脚本会直接退出

### `fill_form.py`

固定处理：

```text
output/form.xlsx
```

关键逻辑：

1. 使用第 3 行作为表头
2. 读取 `POS ID NEW`
3. 将匹配到的 `经营性质` 填入 `直营 vs 加盟`
4. 将 `Submission Y/N` 设为 `Y`
5. 默认不覆盖已有值
6. 加 `--overwrite-existing` 后才覆盖已有值

### `scan_unauthorized_files.py`

输入：

1. `scan_path`
2. `output_csv`

输出列：

```text
文件路径,文件创建时间
```

关键逻辑：

1. 只输出文件，不输出目录
2. 只输出完整路径中包含 `非授权` 的文件
3. 排除 `.xlsx` 文件
4. 输出路径会去掉 `nike经销商店铺信息` 及其之前部分
5. 创建时间只保留日期

## 常用命令

扫描门店结果：

```bash
.venv/bin/python scan_to_csv.py "扫描路径" "output/scan_result.csv"
```

回填 Excel：

```bash
.venv/bin/python fill_form.py "output/scan_result.csv"
```

覆盖已有单元格：

```bash
.venv/bin/python fill_form.py "output/scan_result.csv" --overwrite-existing
```

导出非授权文件：

```bash
.venv/bin/python scan_unauthorized_files.py "扫描路径" "output/unauthorized_files.csv"
```

## 开发与调试

### 调试扫描脚本

优先写到新的测试文件，避免旧表头影响：

```bash
.venv/bin/python scan_to_csv.py "扫描路径" "/tmp/scan_result_test.csv"
.venv/bin/python scan_unauthorized_files.py "扫描路径" "/tmp/unauthorized_test.csv"
```

### 调试 Excel 回填

`fill_form.py` 会直接保存回 `output/form.xlsx`。

如果不想改原表，先复制一份到临时目录，再在临时目录运行脚本。

示例：

```bash
mkdir -p /tmp/form-fill-test/output
cp output/form.xlsx /tmp/form-fill-test/output/form.xlsx
```

然后在 `/tmp/form-fill-test` 目录中运行：

```bash
/Users/mbj0593/git/form-filler/.venv/bin/python /Users/mbj0593/git/form-filler/fill_form.py /Users/mbj0593/git/form-filler/output/scan_result.csv
```

### 常见检查点

1. `scan_to_csv.py` 输出的 CSV 是否为四列表头
2. `scan_unauthorized_files.py` 输出中是否仍有 `.xlsx` 文件
3. `fill_form.py` 使用的表头是否仍在第 3 行
4. `output/form.xlsx` 是否存在且未被占用

## 变更注意事项

1. 不要随意修改 `fill_form.py` 的 `HEADER_ROW=3`，除非表头行真的变化
2. 如果后续扫描结果列再扩展，确保 `fill_form.py` 仍能通过列名读取 `pos_id` 和 `经营性质`
3. 若路径截断关键字变更，需要同步更新两个扫描脚本中的 `PATH_MARKER`
