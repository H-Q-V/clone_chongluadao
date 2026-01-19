import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

def check_request_url(url):
    """
    Kiểm tra tỷ lệ tài nguyên (image, script, iframe) được tải từ domain khác.
    Trả về:
      - 1: an toàn
      - 0: nghi ngờ
      - -1: nguy hiểm
    """
    try:
        # Lấy nội dung HTML
        response = requests.get(url, timeout=8)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        domain = urlparse(url).netloc

        # Tìm tất cả các thẻ chứa tài nguyên
        tags = soup.find_all(['img', 'script', 'iframe', 'link'])
        if not tags:
            return 1  # không có tài nguyên ngoài → an toàn

        total = len(tags)
        external = 0

        for tag in tags:
            src = tag.get('src') or tag.get('href')
            if src:
                src = src.strip()
                # Chuyển URL tương đối thành tuyệt đối
                full_url = urljoin(url, src)
                src_domain = urlparse(full_url).netloc

                # Nếu domain khác
                if src_domain and src_domain != domain:
                    external += 1

        ratio = external / total

        # Đánh giá mức độ nguy hiểm
        if ratio < 0.22:
            return 1   # an toàn
        elif ratio < 0.61:
            return 0   # nghi ngờ
        else:
            return -1  # nguy hiểm

    except requests.RequestException:
        return -1  # không truy cập được → nghi ngờ cao


# 🧪 Test thử
print(check_request_url("https://chongluadao.vn/"))
print(check_request_url("https://prismafinance.com"))
