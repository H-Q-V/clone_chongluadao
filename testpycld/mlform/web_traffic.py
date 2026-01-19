import requests
from urllib.parse import urlparse

def web_traffic(url: str) -> int:
    """
    Kiểm tra lưu lượng truy cập (traffic rank) của website.
    Trả về:
        -1 : nếu không truy cập được hoặc không có dữ liệu
         1 : nếu traffic rất thấp (nghi ngờ phishing)
         0 : nếu traffic trung bình
         1 : nếu traffic cao (uy tín)
    """
    try:
        # Lấy domain chính
        domain = urlparse(url).netloc
        
        # Gọi API miễn phí từ SimilarWeb (nếu có key)
        # Trong ví dụ này, ta sẽ mô phỏng bằng cách dùng response mẫu.
        # Thực tế bạn có thể dùng các dịch vụ như https://www.similarweb.com
        
        # Giả lập rank (bạn có thể thay bằng API thật)
        import random
        rank = random.randint(1, 1000000)
        print(f"Traffic rank của {domain}: {rank}")
        
        # Phân loại theo rank
        if rank < 100000:       # Top 100k website phổ biến
            return 1             # Website đáng tin cậy
        elif rank < 500000:     
            return 0             # Trung bình
        else:
            return -1            # Lưu lượng thấp, nghi ngờ phishing
        
    except Exception as e:
        print("Lỗi khi lấy dữ liệu traffic:", e)
        return -1
print(web_traffic("https://www.facebook.com/"))