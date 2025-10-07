import csv
import os
import chardet

def detect_encoding(file_path, sample_size=100000):
    """检测文件编码"""
    with open(file_path, 'rb') as f:
        raw_data = f.read(sample_size)
    result = chardet.detect(raw_data)
    return result['encoding']

def split_csv(input_file, lines_per_file=300):
    output_dir = os.path.dirname(input_file)
    base_name = os.path.splitext(os.path.basename(input_file))[0]

    print("I am here")
    # 检测源文件编码
    encoding = detect_encoding(input_file)
    print(f"检测到文件编码: {encoding}")

    with open(input_file, 'r', newline='', encoding=encoding, errors='ignore') as f:
        reader = list(csv.reader(f))

    header = reader[0]
    data = reader[1:]
    total_rows = len(data)
    file_count = 1

    for i in range(0, total_rows, lines_per_file):
        chunk = data[i:i + lines_per_file]

        output_file = os.path.join(output_dir, f"{base_name}-{file_count}.csv")
        with open(output_file, 'w', newline='', encoding=encoding, errors='ignore') as out_f:
            writer = csv.writer(out_f)
            writer.writerow(header)
            writer.writerows(chunk)

        print(f"生成文件: {output_file} ({len(chunk)} 行数据, 编码={encoding})")
        file_count += 1


if __name__ == "__main__":
    # 这里要修改为对应切割的表格信息
    # split_csv("ipv4网络地址池管理20250926180603.csv", lines_per_file=300)
    split_csv("记录.csv", lines_per_file=300)