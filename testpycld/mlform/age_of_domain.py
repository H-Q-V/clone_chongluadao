import whois
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Optional
import tldextract

def age_of_domain(url: str) -> int:
    """
    Tính tuổi domain (theo ngày) dựa trên dữ liệu WHOIS.
    Trả về:
        1  : Domain > 1 năm → uy tín
        0  : Domain 6 tháng – 1 năm → trung bình
        -1 : Domain < 6 tháng hoặc không có thông tin → nghi ngờ
    """
    try:
        # Trích domain từ URL
        parsed = urlparse(url)
        full_domain = parsed.netloc or parsed.path
        
        # Sử dụng tldextract để lấy domain gốc (bỏ subdomain)
        extracted = tldextract.extract(full_domain)
        domain = f"{extracted.domain}.{extracted.suffix}"
        
        if not domain or domain == ".":
            print("⚠️ Không thể trích xuất domain từ URL")
            return -1

        print(f"🔍 Đang kiểm tra WHOIS cho domain: {domain}")
        if full_domain != domain:
            print(f"   (Đã chuyển từ subdomain: {full_domain})")

        # Lấy thông tin WHOIS
        info = whois.whois(domain)

        creation_date = info.creation_date
        expiration_date = info.expiration_date

        # Một số domain trả về list → lấy phần tử đầu
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
        if isinstance(expiration_date, list):
            expiration_date = expiration_date[0]

        # Nếu không có ngày tạo → nghi ngờ
        if not creation_date:
            print("⚠️ Không tìm thấy ngày tạo domain")
            return -1

        # Chuẩn hóa datetime để tránh lỗi naive/aware
        now = datetime.now(timezone.utc)
        
        # Nếu creation_date là naive (không có timezone), thêm UTC
        if creation_date.tzinfo is None:
            creation_date = creation_date.replace(tzinfo=timezone.utc)
        
        # Chuyển sang UTC nếu có timezone khác
        if creation_date.tzinfo is not None:
            creation_date = creation_date.astimezone(timezone.utc)

        # Tính tuổi domain (ngày)
        domain_age_days = (now - creation_date).days
        
        # Tính tuổi domain (năm)
        domain_age_years = domain_age_days / 365.25
        
        print(f"📅 Domain {domain} được tạo: {creation_date.strftime('%Y-%m-%d')}")
        print(f"📊 Tuổi domain: {domain_age_days} ngày (~{domain_age_years:.1f} năm)")
        
        if expiration_date:
            if isinstance(expiration_date, datetime):
                if expiration_date.tzinfo is None:
                    expiration_date = expiration_date.replace(tzinfo=timezone.utc)
                print(f"📆 Hết hạn: {expiration_date.strftime('%Y-%m-%d')}")

        # Phân loại
        if domain_age_days > 365:
            print(f"✅ Domain > 1 năm (Đáng tin cậy)")
            return 1
        elif domain_age_days > 180:
            print(f"⚠️ Domain 6-12 tháng (Trung bình)")
            return 0
        else:
            print(f"❌ Domain < 6 tháng (Nghi ngờ)")
            return -1

    except whois.exceptions.WhoisError as e:
        print(f"⚠️ Lỗi WHOIS: {e}")
        return -1
    except Exception as e:
        print(f"⚠️ Lỗi khi lấy WHOIS: {e}")
        return -1


# ----- TEST -----
if __name__ == "__main__":
    print("=" * 70)
    print("TEST DOMAIN AGE CHECKER")
    print("=" * 70)
    
    urls = [
        "https://www.facebook.com/",
    ]
    
    for u in urls:
        print(f"\n{'='*70}")
        print(f"URL: {u}")
        print("-" * 70)
        result = age_of_domain(u)
        print(f"\n🎯 Kết quả feature: {result}")
        
        if result == 1:
            print("   → ✅ DOMAIN CŨ (Đáng tin cậy)")
        elif result == 0:
            print("   → ⚠️ DOMAIN TRUNG BÌNH")
        else:
            print("   → ❌ DOMAIN MỚI HOẶC KHÔNG XÁC ĐỊNH (Nghi ngờ)")
    
    print(f"\n{'='*70}")
    
    # Test với URL tùy chỉnh
    custom_url = input("\nNhập URL để test (hoặc Enter để skip): ").strip()
    if custom_url:
        print(f"\n{'='*70}")
        result = age_of_domain(custom_url)
        print(f"\n🎯 Kết quả cuối cùng: {result}")
    
    print(f"\n{'='*70}")
    print("TEST COMPLETED")
    print("=" * 70)
