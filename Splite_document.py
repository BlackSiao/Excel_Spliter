import sys
import os
import csv
import openpyxl
from datetime import datetime
import pytz
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QFileDialog, QMessageBox, QProgressBar, QStatusBar
)
from PySide6.QtGui import QFont, QValidator
from PySide6.QtCore import Qt


def get_date_str():
    # 获取当前日期（上海时区，格式：YYYYMMDD）
    tz = pytz.timezone('Asia/Shanghai')
    now = datetime.now(tz=tz)
    return now.strftime('%Y%m%d')


def split_table_by_rowcount(input_file, chunk_size, output_path, date, progress_callback):
    # 分割表格文件为多个小文件
    file_name, ext = os.path.splitext(os.path.basename(input_file))
    ext = ext.lower()

    if ext in [".xlsx", ".xls"]:
        wb = openpyxl.load_workbook(input_file, read_only=True)
        sheetname = wb.sheetnames[0]
        sheet = wb[sheetname]
        max_row = sheet.max_row
        max_col = sheet.max_column

        total_chunks = (max_row + chunk_size - 1) // chunk_size
        processed_chunks = 0

        for start_row in range(1, max_row + 1, chunk_size):
            end_row = min(start_row + chunk_size - 1, max_row)
            wb2 = openpyxl.Workbook()
            sheet2 = wb2.active
            sheet2.title = sheetname
            for i, row in enumerate(sheet.iter_rows(min_row=start_row, max_row=end_row, max_col=max_col)):
                for j, cell in enumerate(row):
                    sheet2.cell(row=i + 1, column=j + 1, value=cell.value)

            # 输出文件名格式，可自定义，目前默认用原始文件后面加时间
            save_path = f"{output_path}/{file_name}_{start_row}-{end_row}_{date}.xlsx"
            wb2.save(save_path)
            wb2.close()

            processed_chunks += 1
            progress_callback(int(processed_chunks / total_chunks * 100))

        wb.close()

    elif ext == ".csv":
        with open(input_file, newline='', encoding='utf-8-sig') as infile:
            reader = list(csv.reader(infile))

        max_row = len(reader)
        total_chunks = (max_row + chunk_size - 1) // chunk_size
        processed_chunks = 0

        for start_row in range(0, max_row, chunk_size):
            end_row = min(start_row + chunk_size, max_row)
            chunk = reader[start_row:end_row]
            # 输出文件名格式，可自定义
            save_path = f"{output_path}/{file_name}_{start_row+1}-{end_row}_{date}.csv"
            with open(save_path, "w", newline='', encoding="utf-8-sig") as out_f:
                writer = csv.writer(out_f)
                writer.writerows(chunk)

            processed_chunks += 1
            progress_callback(int(processed_chunks / total_chunks * 100))

    else:
        raise ValueError("目前仅支持 .xlsx / .xls / .csv 文件")


class RowValidator(QValidator):
    # 验证输入行数（1-100000），最多输入的行数可以到100000
    def validate(self, value, pos):
        if value.isdigit() and 1 <= int(value) <= 100000:
            return (QValidator.Acceptable, value, pos)
        elif value == "":
            return (QValidator.Intermediate, value, pos)
        else:
            return (QValidator.Invalid, value, pos)


class TableSplitor(QMainWindow):
    def __init__(self):
        super().__init__()
        # 设置全局字体，可自定义
        QApplication.setFont(QFont("微软雅黑", 10))
        # 设置窗口标题和大小，可自定义
        self.setWindowTitle("表格分割工具（支持 Excel / CSV ）")
        self.resize(500, 350)

        self.file_path = None
        self.chunk_size = None
        self.output_path = None

        self.init_ui()

    def init_ui(self):
        # 初始化UI布局
        self.main_widget = QWidget()
        self.layout = QVBoxLayout()

        self.file_label = QLabel("未选择文件")
        self.open_file_button = QPushButton("选择文件")
        self.open_file_button.clicked.connect(self.open_file)

        self.chunk_label = QLabel("请输入拆分后每个文件的行数：")
        self.chunk_entry = QLineEdit()
        self.chunk_entry.setValidator(RowValidator())
        # 输入框占位符，可自定义
        self.chunk_entry.setPlaceholderText("例如 200")
        self.chunk_entry.textChanged.connect(self.on_chunk_entry_changed)

        self.output_path_button = QPushButton("选择输出文件夹")
        self.output_path_button.clicked.connect(self.choose_output_path)
        # 初始化进度条
        self.process_button = QPushButton("开始处理")
        self.process_button.clicked.connect(self.process_file)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setAlignment(Qt.AlignCenter)

        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.layout.addWidget(self.file_label)
        self.layout.addWidget(self.open_file_button)
        self.layout.addWidget(self.chunk_label)
        self.layout.addWidget(self.chunk_entry)
        self.layout.addWidget(self.output_path_button)
        self.layout.addWidget(self.process_button)
        self.layout.addWidget(self.progress_bar)
        self.layout.addStretch()

        self.main_widget.setLayout(self.layout)
        self.setCentralWidget(self.main_widget)

    def open_file(self):
        # 打开文件选择对话框，可自定义文件类型
        self.file_path, _ = QFileDialog.getOpenFileName(
            self, "选择文件", "", "表格文件 (*.xlsx *.xls *.csv)"
        )
        if self.file_path:
            self.file_label.setText(f"文件: {os.path.basename(self.file_path)}")

    def on_chunk_entry_changed(self, text):
        # 更新输入的行数
        if text:
            self.chunk_size = int(text)
        else:
            self.chunk_size = None

    def choose_output_path(self):
        # 选择输出目录
        self.output_path = QFileDialog.getExistingDirectory(self)
        if self.output_path:
            self.output_path_button.setText(f"输出目录: {self.output_path}")

    def process_file(self):
        # 处理文件分割
        if not all([self.file_path, self.chunk_size, self.output_path]):
            QMessageBox.critical(self, "错误", "请先选择文件、行数和输出文件夹")
            return

        try:
            self.progress_bar.setValue(0)
            self.status_bar.showMessage("处理中...")

            date = get_date_str()
            split_table_by_rowcount(
                self.file_path, self.chunk_size, self.output_path, date,
                progress_callback=self.progress_bar.setValue
            )

            self.status_bar.showMessage("处理完成！", 5000)
            QMessageBox.information(self, "成功", "处理完成，请检查输出目录！")

        except Exception as e:
            self.status_bar.showMessage("处理失败")
            QMessageBox.critical(self, "处理失败", str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TableSplitor()
    window.show()
    sys.exit(app.exec())
