import re
from urllib.parse import urlparse

def having_ip_address(url: str) -> int:
    """
    Kiểm tra xem URL có chứa địa chỉ IP hay không.
    Trả về:
        -1 → nếu URL chứa địa chỉ IP (phishing)
         1 → nếu URL là tên miền bình thường (hợp lệ)
    """
    try:
        # Lấy phần netloc (ví dụ: google.com hoặc 192.168.1.1)
        hostname = urlparse(url).netloc

        # Nếu netloc rỗng (URL sai định dạng)
        if not hostname:
            return -1

        # Regex nhận diện địa chỉ IPv4 hoặc IPv6
        ipv4_pattern = r"^(?:\d{1,3}\.){3}\d{1,3}$"
        ipv6_pattern = r"^\[?([a-fA-F0-9:]+)\]?$"

        # Nếu trùng khớp IPv4 hoặc IPv6 → phishing
        if re.match(ipv4_pattern, hostname) or re.match(ipv6_pattern, hostname):
            return -1

        # Ngoài ra, kiểm tra nếu hostname bắt đầu bằng số (dạng giả IP)
        if re.match(r"^\d+\.", hostname):
            return -1

        # Nếu không có IP → hợp lệ
        return 1

    except Exception as e:
        print(f"⚠️ Lỗi khi kiểm tra URL: {e}")
        return -1


# 🧪 Kiểm thử nhanh
if __name__ == "__main__":
    urls = [
        "http://192.168.1.1/login",
        "https://[2001:db8::1]/page",
        "https://google.com",
        "https://123abc.com",
        "https://www.facebook.com/"
    ]
    for u in urls:
        print(f"{u} → Feature: {having_ip_address(u)}")
