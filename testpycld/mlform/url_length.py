from urllib.parse import urlparse

def url_length(url: str) -> int:
    """
    Tính đặc trưng độ dài của URL.
    Trả về:
        1  : URL ngắn (độ tin cậy cao)
        0  : URL trung bình (có thể nghi ngờ)
        -1 : URL dài bất thường (nghi ngờ phishing)
    """
    try:
        # Loại bỏ khoảng trắng thừa
        url = url.strip()
        
        # Tính độ dài tổng thể
        length = len(url)
        print(f"Độ dài URL: {length}")

        # Phân loại theo ngưỡng
        if length <= 54:
            return 1
        elif 54 < length <= 75:
            return 0
        else:
            return -1

    except Exception as e:
        print("Lỗi khi tính độ dài URL:", e)
        return -1


# ----- TEST -----
if __name__ == "__main__":
    urls = [
        "https://google.com",
        "https://example.com/account/login",
        "https://secure-login-update-verify-account-info-security-service.example.phishingsite.co/login/verify/update/sessionID=389473928",
    ]
    for u in urls:
        feature = url_length(u)
        print(f"{u}\n → Feature: {feature}\n")