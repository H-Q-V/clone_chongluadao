# Gộp tất cả các module trích xuất features thành 1 file duy nhất

import re
import time
import ssl
import socket
import requests
import whois
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import tldextract

# ---------- age_of_domain.py ----------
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

# ---------- check_request_url.py ----------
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

# ---------- check_url_of_anchor.py ----------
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

# ---------- having_ip_address.py ----------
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

# ---------- popupwindown.py ----------
def detect_popup_static(url: str, soup: Optional[BeautifulSoup] = None, timeout: float = 6.0) -> int:
    """
    Static heuristics to detect popups:
      - tìm window.open(...) trong script
      - tìm target="_blank" trên <a> hoặc rel="noopener noreferrer" + JS handlers
      - tìm các lớp/thuộc tính modal/popup: 'popup', 'modal', 'lightbox'
    Trả: -1 (có popup), 1 (không), 0 (không xác định)
    """
    try:
        if soup is None:
            headers = {"User-Agent": "Mozilla/5.0 (compatible; Bot/0.1)"}
            r = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
            r.raise_for_status()
            soup = BeautifulSoup(r.text, "html.parser")
        # 1) tìm window.open trong script
        scripts = soup.find_all("script")
        combined_js = " ".join((s.get_text() or "") for s in scripts)
        if re.search(r"window\.open\s*\(", combined_js, re.I):
            return -1

        # 2) tìm attribute target="_blank" (mở tab/ cửa sổ) - nhiều trang normal dùng target blank tho vẫn ok
        # treat many occurrences as suspicious if excessive
        anchors = soup.find_all("a", href=True)
        if anchors:
            target_blank_count = sum(1 for a in anchors if a.get("target", "").lower() == "_blank")
            if target_blank_count > max(5, len(anchors) * 0.2):  # heuristic: >20% links open new window
                return -1

        # 3) tìm class/id với từ khóa popup/modal/lightbox
        text_attrs = " ".join(filter(None, [s.get("class") and " ".join(s.get("class")) or "" for s in soup.find_all(True)]))
        if re.search(r"\b(popup|modal|lightbox|dialog|overlay)\b", text_attrs, re.I):
            # presence alone not decisive; return suspicious
            return -1

        # 4) tìm sự kiện onclick gọi window.open hoặc mở popup
        onclick_all = " ".join(a.get("onclick","") for a in soup.find_all(True) if a.get("onclick"))
        if re.search(r"window\.open\s*\(", onclick_all, re.I):
            return -1

        # 5) tìm "openPopup" hoặc tên thư viện popup
        if re.search(r"\b(openPopup|showModal|fancybox|magnificPopup|iziModal|bootstrapModal)\b", combined_js, re.I):
            return -1

        return 1
    except requests.RequestException:
        return 0
    except Exception:
        return 0

def detect_popup_dynamic(driver, wait_seconds: float = 3.0) -> int:
    """
    Dynamic popup detection using Selenium webdriver.
    - driver: selenium webdriver (Chrome/Firefox) already navigated to the page OR will navigate.
    - method: inject JS to override window.open and observe window handles
    Returns:
      -1 if popup detected,
       1 if not detected within wait_seconds,
       0 on error
    Usage:
      driver.get(url)
      result = detect_popup_dynamic(driver, wait_seconds=3)
    """
    try:
        # ensure driver is attached and page loaded
        try:
            current_handles = set(driver.window_handles)
        except Exception:
            # driver invalid
            return 0

        # inject detector: override window.open and set flag
        driver.execute_script("""
            if (!window.__popupDetector) {
                window.__popupDetector = { opened: false, alerts: [] };
                (function(origOpen){
                    window.open = function(){
                        window.__popupDetector.opened = true;
                        return origOpen.apply(this, arguments);
                    };
                })(window.open);
                // override alert/confirm/prompt to record calls (but still show)
                (function(origAlert, origConfirm, origPrompt){
                    window.alert = function(msg){
                        try { window.__popupDetector.alerts.push(String(msg)); } catch(e) {}
                        return origAlert.apply(this, arguments);
                    };
                    window.confirm = function(msg){
                        try { window.__popupDetector.alerts.push(String(msg)); } catch(e) {}
                        return origConfirm.apply(this, arguments);
                    };
                    window.prompt = function(msg, d){
                        try { window.__popupDetector.alerts.push(String(msg)); } catch(e) {}
                        return origPrompt.apply(this, arguments);
                    };
                })(window.alert, window.confirm, window.prompt);
            }
        """)

        # wait for potential popup activity
        time.sleep(wait_seconds)

        # check window handles increase
        new_handles = set(driver.window_handles)
        if len(new_handles) > len(current_handles):
            return -1

        # check JS flag
        try:
            opened_flag = driver.execute_script("return window.__popupDetector && window.__popupDetector.opened;")
            if opened_flag:
                return -1
            alerts = driver.execute_script("return window.__popupDetector && window.__popupDetector.alerts || []")
            if alerts and len(alerts) > 0:
                # presence of many alerts/dialogs may indicate popup-like behavior
                return -1
        except Exception:
            # if cross-origin or script not allowed, ignore
            pass

        return 1
    except Exception:
        return 0

# ---------- sfh.py ----------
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

# ---------- testssl.py ----------
def _parse_notAfter(s: str) -> Optional[datetime]:
    """
    Parse typical OpenSSL notAfter string like: 'Jun  1 12:00:00 2025 GMT'
    Try a few formats; return datetime (UTC) or None.
    """
    if not s:
        return None
    # common OpenSSL format
    formats = [
        "%b %d %H:%M:%S %Y %Z",   # e.g. 'Jun  1 12:00:00 2025 GMT'
        "%b %d %H:%M:%S %Y",      # without TZ
        "%Y-%m-%dT%H:%M:%SZ",     # ISO (rare)
        "%Y-%m-%d %H:%M:%S"       # fallback
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(s, fmt)
            # if format contained no TZ assume UTC
            return dt.replace(tzinfo=timezone.utc)
        except Exception:
            continue
    return None

def check_ssl_certificate(target: str, port: int = 443, timeout: float = 5.0) -> int:
    """
    Kiểm tra chứng chỉ SSL/TLS cho `target` (hostname or URL).
    Trả về:
        1: Chứng chỉ hợp lệ (valid)
        0: Không xác định được (uncertain)
        -1: Chứng chỉ không hợp lệ (invalid/expired/mismatch)
    """
    # normalize input: accept URL or hostname
    host = target
    try:
        p = urlparse(target)
        if p.scheme and p.hostname:
            host = p.hostname
        else:
            # if user passed something like 'example.com:8443'
            host = target.split("/")[0]
    except Exception:
        host = target

    result: Dict[str, Any] = {
        "host": host,
        "port": port,
        "ssl_feature": 0,
        "valid_chain": None,
        "matches_hostname": None,
        "expired": None,
        "notAfter": None,
        "notAfter_parsed": None,
        "issuer": None,
        "subject": None,
        "subjectAltNames": [],
        "self_signed": None,
        "error": None
    }

    # Step A: try a strict verification connection (will raise on invalid cert)
    try:
        ctx = ssl.create_default_context()  # uses system CA store
        ctx.check_hostname = True
        ctx.verify_mode = ssl.CERT_REQUIRED

        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                # If we reach here without exception, chain & hostname verified
                result["valid_chain"] = True
                # still extract cert info
                cert = ssock.getpeercert()
                result["notAfter"] = cert.get("notAfter")
                dt = _parse_notAfter(result["notAfter"])
                result["notAfter_parsed"] = dt.isoformat() if dt else None
                result["expired"] = (dt is not None and dt < datetime.now(timezone.utc))
                # SANs
                san = cert.get("subjectAltName", ()) or ()
                result["subjectAltNames"] = [v for (k, v) in san if k.lower() == "dns"]
                # CN
                cn = None
                for t in cert.get("subject", ()):
                    for k, v in t:
                        if k.lower() == "commonname":
                            cn = v
                result["subject"] = cn
                # issuer
                issuer = cert.get("issuer", ())
                # build a simple issuer string
                issuer_parts = []
                for part in issuer:
                    for k, v in part:
                        issuer_parts.append(f"{k}={v}")
                result["issuer"] = ", ".join(issuer_parts)
                result["matches_hostname"] = ssl.match_hostname if False else None
                # For match check we can do manual: use ssl.get_server_certificate not needed - trust verify succeeded
                result["matches_hostname"] = True
                result["self_signed"] = (result["issuer"] == ("CN=" + (cn or "")))
                result["ssl_feature"] = 1
                return result["ssl_feature"]  # Trả về số
    except Exception as e_verify:
        # verification failed (could be expired, mismatch, untrusted CA, etc.)
        result["valid_chain"] = False
        result["error"] = f"verify_error: {e_verify}"

    # Step B: even if verification failed, try to connect allowing unverified SSL to extract cert info
    try:
        ctx2 = ssl.create_default_context()
        ctx2.check_hostname = False
        ctx2.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx2.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                result["notAfter"] = cert.get("notAfter")
                dt = _parse_notAfter(result["notAfter"])
                result["notAfter_parsed"] = dt.isoformat() if dt else None
                result["expired"] = (dt is not None and dt < datetime.now(timezone.utc))
                san = cert.get("subjectAltName", ()) or ()
                result["subjectAltNames"] = [v for (k, v) in san if k.lower() == "dns"]
                cn = None
                for t in cert.get("subject", ()):
                    for k, v in t:
                        if k.lower() == "commonname":
                            cn = v
                result["subject"] = cn
                issuer = cert.get("issuer", ())
                issuer_parts = []
                for part in issuer:
                    for k, v in part:
                        issuer_parts.append(f"{k}={v}")
                result["issuer"] = ", ".join(issuer_parts)
                # match hostname: check SANs or CN
                hostname_n = host.lower()
                def _matches(name):
                    if not name:
                        return False
                    name_l = name.lower()
                    if name_l == hostname_n:
                        return True
                    if name_l.startswith("*.") and hostname_n.endswith(name_l[2:]):
                        return True
                    return False
                matched = False
                for n in result["subjectAltNames"]:
                    if _matches(n):
                        matched = True
                        break
                if not matched and cn:
                    matched = _matches(cn)
                result["matches_hostname"] = matched
                result["self_signed"] = (result["issuer"] is not None and cn is not None and result["issuer"].endswith(f"CN={cn}"))
    except Exception as e_unverified:
        # Could not retrieve certificate at all
        if result["error"]:
            result["error"] += f" | unverified_error: {e_unverified}"
        else:
            result["error"] = f"unverified_error: {e_unverified}"
        result["ssl_feature"] = 0
        return result["ssl_feature"]  # Trả về số

    # Step C: decide ssl_feature based on parsed info
    # If expired or hostname mismatch -> -1. If not expired and matches hostname -> 1.
    if result.get("expired") is True:
        result["ssl_feature"] = -1
    elif result.get("matches_hostname") is False:
        result["ssl_feature"] = -1
    elif result.get("valid_chain") is False:
        # chain invalid but not expired and hostname matches -> uncertain
        result["ssl_feature"] = 0
    else:
        # valid_chain might be None (not attempted), but if not expired and matches -> mark 1
        result["ssl_feature"] = 1

    return result["ssl_feature"]  # Trả về số
# ---------- url_length.py ----------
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

# ---------- web_traffic.py (từ trước) ----------
def web_traffic(url: str, timeout: float = 5.0) -> int:
    """
    Kiểm tra lưu lượng truy cập (traffic rank) của website.
    Sử dụng Tranco list (miễn phí) và Cloudflare Radar API.
    
    Trả về:
        -1 : nếu traffic rất thấp hoặc không tìm thấy (nghi ngờ phishing)
         0 : nếu không xác định được (lỗi kết nối)
         1 : nếu traffic cao/trung bình (website phổ biến, đáng tin cậy)
    """
    try:
        # Lấy domain chính
        parsed = urlparse(url)
        domain = parsed.netloc or parsed.path
        # Remove 'www.' prefix
        if domain.startswith('www.'):
            domain = domain[4:]
        
        if not domain:
            return -1
        
        print(f"🔍 Đang kiểm tra traffic cho: {domain}")
        
        # Phương pháp 1: Kiểm tra trong Tranco Top 1M (miễn phí)
        rank = check_tranco_rank(domain, timeout)
        if rank is not None:
            print(f"  📊 Tranco Rank: {rank:,}")
            
            # Phân loại theo rank
            if rank <= 100000:       # Top 100k
                print(f"  ✅ Traffic cao (Top 100k)")
                return 1
            elif rank <= 500000:     # Top 500k
                print(f"  ⚠️ Traffic trung bình (Top 500k)")
                return 1
            else:                    # >500k hoặc không có trong top 1M
                print(f"  ❌ Traffic thấp")
                return -1
        
        # Phương pháp 2: Kiểm tra có resolve được DNS không
        dns_ok = check_dns_exists(domain)
        if not dns_ok:
            print(f"  ❌ Domain không tồn tại hoặc không resolve được")
            return -1
        
        # Nếu domain tồn tại nhưng không có trong Tranco -> traffic thấp
        print(f"  ⚠️ Không tìm thấy trong Tranco Top 1M (traffic thấp)")
        return -1
        
    except Exception as e:
        print(f"  ⚠️ Lỗi khi kiểm tra traffic: {e}")
        return 0  # Không xác định được

def check_tranco_rank(domain: str, timeout: float = 5.0) -> Optional[int]:
    """
    Kiểm tra rank của domain trong Tranco Top 1M list.
    Trả về rank (số nguyên) hoặc None nếu không tìm thấy.
    """
    try:
        # Sử dụng Tranco API (miễn phí)
        # Docs: https://tranco-list.eu/
        api_url = f"https://tranco-list.eu/api/ranks/domain/{domain}"
        
        headers = {"User-Agent": "Mozilla/5.0 (compatible; PhishingDetector/1.0)"}
        response = requests.get(api_url, headers=headers, timeout=timeout)
        
        if response.status_code == 200:
            data = response.json()
            # API trả về list các rank theo ngày
            if data.get('ranks') and len(data['ranks']) > 0:
                # Lấy rank mới nhất
                latest_rank = data['ranks'][0]['rank']
                return int(latest_rank)
        elif response.status_code == 404:
            # Domain không có trong top 1M
            return None
        
        return None
        
    except requests.RequestException:
        return None
    except (KeyError, ValueError, IndexError):
        return None
    except Exception:
        return None

def check_dns_exists(domain: str) -> bool:
    """
    Kiểm tra xem domain có tồn tại (resolve được DNS) hay không.
    """
    try:
        import socket
        socket.gethostbyname(domain)
        return True
    except socket.gaierror:
        return False
    except Exception:
        return False

# ---------- Hàm tổng hợp để test tất cả features ----------
def extract_all_features(url: str) -> Dict[str, Any]:
    """
    Trích xuất tất cả features từ URL.
    Trả về dict chứa tất cả features.
    """
    features = {}
    
    try:
        print(f"🔍 Trích xuất features cho URL: {url}")
        print("=" * 70)
        
        # URL Length
        features['URL_Length'] = url_length(url)
        
        # Having IP Address
        features['having_IP_Address'] = having_ip_address(url)
        
        # Age of Domain
        features['age_of_domain'] = age_of_domain(url)
        
        # Web Traffic
        features['web_traffic'] = web_traffic(url)
        
        # SSL Certificate
        features['SSLfinal_State'] = check_ssl_certificate(url)  # Đã sửa: gọi trực tiếp vì hàm trả về số
        
        
        # SFH
        features['SFH'] = check_sfh(url)
        
        # Request URL
        features['Request_URL'] = check_request_url(url)
        
        # URL of Anchor
        features['URL_of_Anchor'] = check_url_of_anchor(url)
        
        # Popup Window (static)
        features['popUpWindow'] = detect_popup_static(url)
        
        # Các features khác (có thể thêm nếu cần)
        features['keywords'] = 1  # Placeholder
        features['special_chars'] = 1  # Placeholder
        features['special_chars_count'] = 0  # Placeholder
        features['url_len_raw'] = len(url)
        
        print("=" * 70)
        print("✅ Hoàn thành trích xuất features")
        
    except Exception as e:
        print(f"❌ Lỗi khi trích xuất features: {e}")
    
    return features

# ---------- TEST CODE ----------
if __name__ == "__main__":
    print("=" * 70)
    print("TEST ALL FEATURE EXTRACTORS")
    print("=" * 70)
    
    test_urls = [
        "https://www.facebook.com/",
    ]
    
    for url in test_urls:
        print(f"\n{'='*70}")
        print(f"Testing URL: {url}")
        print("-" * 70)
        
        features = extract_all_features(url)
        
        print("\n📊 Extracted Features:")
        for key, value in features.items():
            print(f"  {key}: {value}")
        
        print(f"\n🎯 Summary: {len(features)} features extracted")
    
    print(f"\n{'='*70}")
    print("TEST COMPLETED")
    print("=" * 70)