import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

def check_url_of_anchor(url):
    """
    Kiểm tra tỷ lệ liên kết <a href> trỏ ra domain khác.
    Trả về:
      - 1: an toàn
      - 0: nghi ngờ
      - -1: nguy hiểm
    """
    try:
        # Gửi request lấy nội dung trang
        response = requests.get(url, timeout=8)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        domain = urlparse(url).netloc

        anchors = soup.find_all('a')
        if not anchors:
            return 1  # không có liên kết → an toàn

        total = len(anchors)
        external_links = 0

        for a in anchors:
            href = a.get('href')
            if not href:
                continue
            href = href.strip()
            if href.startswith('#') or href.lower().startswith('javascript:'):
                continue  # bỏ qua anchor nội bộ

            # Chuyển về URL tuyệt đối
            full_url = urljoin(url, href)
            link_domain = urlparse(full_url).netloc

            # Liên kết ngoài domain
            if link_domain and link_domain != domain:
                external_links += 1

        ratio = external_links / total

        # Đánh giá theo tỷ lệ
        if ratio < 0.31:
            return 1   # an toàn
        elif ratio <= 0.67:
            return 0   # nghi ngờ
        else:
            return -1  # nguy hiểm

    except requests.RequestException:
        return -1  # không truy cập được → nghi ngờ cao


# 🧪 Test thử
print(check_url_of_anchor("https://www.facebook.com/"))
print(check_url_of_anchor("https://prismafinance.com"))
