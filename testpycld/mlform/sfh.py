import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin

def check_sfh(url):
    try:
        # Gửi request lấy nội dung trang
        response = requests.get(url, timeout=8)
        response.raise_for_status()

        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        forms = soup.find_all('form')

        # Không có form nào
        if not forms:
            return -1  # không có form → nghi ngờ

        domain = urlparse(url).netloc

        for form in forms:
            action = form.get('action')
            if action is None or action.strip() == "" or action.strip().lower() == "about:blank":
                return -1  # nghi ngờ cao

            # Nếu action là đường dẫn tuyệt đối
            parsed_action = urlparse(action)
            if parsed_action.netloc and parsed_action.netloc != domain:
                return 0  # gửi đến domain khác → có thể nghi ngờ

        # Tất cả form đều gửi trong cùng domain
        return 1

    except requests.RequestException:
        return -1  # Không truy cập được URL → nghi ngờ


# 🧪 Test thử
print(check_sfh("https://www.facebook.com/"))
print(check_sfh("https://example-phishing-site.com/login"))
