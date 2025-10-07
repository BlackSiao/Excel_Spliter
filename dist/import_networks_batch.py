import os
import base64
import requests
import sys
import glob
import urllib3

# 忽略 HTTPS 证书警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# === 配置区 ===
# IP的地址
CMS_IP = "172.16.8.1"
# 用户名和密码
CMS_USER = "admin"
CMS_PASSWD = "Admin@123"
# 被切割后的csv存放的路径
IMPORT_PATH = r"D:\zdns\平安银行\import_script（20250925tmp）\script"  # CSV 文件目录

TIMEOUT = 120
# === 配置结束 ===


def import_networks(file_path):
    """读取文件 -> base64 编码 -> 调用 API"""
    with open(file_path, "rb") as f:
        file_data = f.read()
    b64_content = base64.b64encode(file_data).decode("utf-8")

    url = f"https://{CMS_IP}:20120/multi-networks"
    headers = {"Content-Type": "application/json"}
    payload = {
        "type": "network",
        "import_method": "add",
        "import_family_type": "ipv4",
        "resource_file": b64_content,
    }

    try:
        resp = requests.post(
            url,
            json=payload,
            headers=headers,
            auth=(CMS_USER, CMS_PASSWD),
            timeout=TIMEOUT,
            verify=False,
        )
        return resp.status_code, resp.text
    except requests.exceptions.RequestException as e:
        return None, str(e)


def main():
    # 匹配带 `-数字.csv` 的文件
    pattern = os.path.join(IMPORT_PATH, "*-[0-9]*.csv")
    files = sorted(glob.glob(pattern))

    if not files:
        print("未找到符合条件的 CSV 文件")
        sys.exit(1)

    for file_path in files:
        file_name = os.path.basename(file_path)
        print(f"正在导入: {file_name}")
        status, result = import_networks(file_path)
        if status == 200:
            print(f"✅ 导入成功: {file_name}")
        else:
            print(f"❌ 导入失败: {file_name}, 返回: {result}")


if __name__ == "__main__":
    main()
