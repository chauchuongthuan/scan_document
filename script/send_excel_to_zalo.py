import os
import time
import subprocess
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def copy_files_to_clipboard(file_paths: list[str]):
    """Dùng PowerShell để copy danh sách file vào Windows Clipboard dưới dạng File Object."""
    abs_paths = [f"'{os.path.abspath(p)}'" for p in file_paths]
    paths_str = ",".join(abs_paths)
    # Lệnh PowerShell tương đương với việc chọn file và bấm Ctrl+C trong File Explorer
    cmd = f'powershell -command "Set-Clipboard -Path {paths_str}"'
    subprocess.run(cmd, shell=True, check=True)

def kill_zalo_process():
    """Tắt tiến trình Zalo ngầm."""
    os.system("taskkill /F /IM Zalo.exe /T >nul 2>&1")
    time.sleep(1)

def launch_zalo_debug_mode(zalo_exe_path: str, port: int = 9222):
    """Khởi chạy Zalo PC ở chế độ Debug."""
    kill_zalo_process()
    cmd = f'"{zalo_exe_path}" --remote-debugging-port={port}'
    subprocess.Popen(cmd, shell=True)
    time.sleep(3)

def send_excel_via_zalo_pc(contact_name: str, file_paths: list[str], zalo_exe_path: str = None, debug_port: int = 9222):
    if not zalo_exe_path:
        zalo_exe_path = "C:/Users/COMPUTER/AppData/Local/Programs/Zalo/Zalo.exe"

    if not os.path.exists(zalo_exe_path):
        raise FileNotFoundError(f"Không tìm thấy Zalo tại: {zalo_exe_path}")

    # Kiểm tra file tồn tại
    for fp in file_paths:
        if not os.path.exists(fp):
            raise FileNotFoundError(f"Không tìm thấy file: {fp}")

    # 2. Copy file vào Clipboard
    copy_files_to_clipboard(file_paths)
    print("Đã copy danh sách file vào Clipboard.")

    # 3. Bật Zalo Debug & Kết nối Selenium
    launch_zalo_debug_mode(zalo_exe_path, port=debug_port)

    options = webdriver.ChromeOptions()
    options.add_experimental_option("debuggerAddress", f"127.0.0.1:{debug_port}")

    driver_path = ChromeDriverManager(driver_version="108.0.5359.71").install()
    service = Service(driver_path)

    driver = webdriver.Chrome(service=service, options=options)
    wait = WebDriverWait(driver, 15)

    try:
        # 4. Tìm kiếm người nhận
        search_selector = 'input#contact-search-input, input[placeholder*="Tìm kiếm"]'
        search_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, search_selector)))
        
        search_input.click()
        search_input.send_keys(Keys.CONTROL + "a")
        search_input.send_keys(Keys.BACKSPACE)
        time.sleep(0.3)
        
        search_input.send_keys(contact_name)
        time.sleep(1.2)

        search_input.send_keys(Keys.ARROW_DOWN)
        time.sleep(0.3)
        search_input.send_keys(Keys.ENTER)
        time.sleep(1.5)

        chat_input_selector = '#input_chat_buf, .chat-input__content, div[contenteditable="true"]'
        chat_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, chat_input_selector)))
        chat_input.click()
        time.sleep(0.5)

        # 6. Dán (Ctrl + V) file từ Clipboard vào ô chat
        chat_input.send_keys(Keys.CONTROL + "v")
        time.sleep(2)  # Đợi Zalo nạp xem trước file

        # 7. Nhấn Enter để gửi
        chat_input.send_keys(Keys.ENTER)

        print(f"Đã gửi thành công {len(file_paths)} file cho '{contact_name}'.")
        time.sleep(3)

    finally:
        driver.quit()

if __name__ == "__main__":
    excel_files = [
        "D:/Download/data_RCF2027_2026_09_30_08_45.xlsx",
        "D:/Download/data_KCZ2026_2026_09_30_08_45.xlsx"
    ]

    send_excel_via_zalo_pc(
        contact_name="My Documents",
        file_paths=excel_files
    )