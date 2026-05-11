import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import unquote
import re

download_path = "./downloads"
if not os.path.exists(download_path):
    os.makedirs(download_path)
    print(f"Đã tạo thư mục: {download_path}")

def download_from_mediafire(mediafire_url, download_path):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    session = requests.Session()
    
    print("Đang truy cập trang MediaFire để trích xuất thông tin...")
    try:
        response = session.get(mediafire_url, headers=headers)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Lỗi khi truy cập trang: {e}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    
    #Lấy tên file 
    file_name_tag = soup.find('div', class_='dl-info-file-name')
    if file_name_tag:
        file_name = file_name_tag.get_text(strip=True)
    else:
        file_name = soup.title.string.replace(" - MediaFire", "").strip()
        file_name = re.sub(r'[\\/*?:"<>|]', "", file_name)

    #Tìm link tải trực tiếp
    download_btn = soup.find('a', id='downloadButton')
    if not download_btn:
        print("Lỗi: Không tìm thấy nút tải.")
        return
        
    direct_link = download_btn.get('href')
    
    full_file_name = unquote(direct_link.split('/')[-1])
    
    # Làm sạch tên file khỏi các ký tự lạ nếu có
    full_file_name = re.sub(r'[\\/*?:"<>|]', "", full_file_name)
    
    # Đường dẫn lưu file
    full_save_path = os.path.join(download_path, full_file_name)

    print(f"-> Tên file: {file_name}")
    print(f"-> Bắt đầu tải về: {full_save_path}...")

    # Tiến hành tải file
    try:
        file_res = session.get(direct_link, headers=headers, stream=True)
        file_res.raise_for_status()
        
        with open(full_save_path, 'wb') as file:
            for chunk in file_res.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)
                    
        print(f"\nHoàn tất! File đã được lưu tại: {os.path.abspath(full_save_path)}")
        
    except requests.exceptions.RequestException as e:
        print(f"\nLỗi trong quá trình tải file: {e}")

# URL từ trang bạn đang xem
url = "https://www.mediafire.com/file/pzrd9n4upesuc8o/%5BPandoratv-raws%5D+Doraemon+%282005%29+130426+-+%280327%29+%28EX+1280x720%29+.mp4"

if __name__ == "__main__":
    download_from_mediafire(url, download_path)