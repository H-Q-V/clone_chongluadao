# popup_detection.py
import re
import time
from typing import Optional
from bs4 import BeautifulSoup
import requests

# Static detection: phân tích HTML / script text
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


# Dynamic detection: dùng Selenium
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


# TEST CODE - Chạy khi file được execute trực tiếp
if __name__ == "__main__":
    print("=" * 60)
    print("TEST POPUP DETECTION")
    print("=" * 60)
    
    # Danh sách URL để test
    test_urls = [
        "https://elearning.vinhuni.edu.vn",
        "https://facebook.com",
        "https://prismafinance.com"
    ]
    
    print("\n🔍 Test Static Detection:\n")
    for url in test_urls:
        print(f"Testing: {url}")
        result = detect_popup_static(url)
        
        if result == -1:
            status = "🔴 POPUP DETECTED (Đáng ngờ)"
        elif result == 1:
            status = "🟢 NO POPUP (An toàn)"
        else:
            status = "⚪ UNKNOWN (Lỗi kết nối)"
        
        print(f"  → Kết quả: {status}")
        print()
    
    # Test với URL tùy chỉnh
    print("\n" + "=" * 60)
    custom_url = input("Nhập URL để test (hoặc Enter để skip): ").strip()
    if custom_url:
        print(f"\nTesting custom URL: {custom_url}")
        result = detect_popup_static(custom_url)
        
        if result == -1:
            print("  → 🔴 POPUP DETECTED (Đáng ngờ)")
        elif result == 1:
            print("  → 🟢 NO POPUP (An toàn)")
        else:
            print("  → ⚪ UNKNOWN (Lỗi kết nối)")
    
    print("\n" + "=" * 60)
    print("TEST COMPLETED")
    print("=" * 60)
