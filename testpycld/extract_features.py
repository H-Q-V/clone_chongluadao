import re
import time
import ssl
import socket
import whois
import requests
from urllib.parse import urlparse, urljoin
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# ---------- helper ----------
def domain_of(url):
    try:
        hostname = urlparse(url).hostname or ""
        if hostname.startswith("www."):
            return hostname[4:]
        return hostname
    except:
        return ""

def is_ip_host(hostname):
    # simple IPv4 check
    if not hostname:
        return False
    return bool(re.match(r'^\d{1,3}(\.\d{1,3}){3}$', hostname))

# ---------- SFH ----------
def extract_sfh(driver, base_domain):
    forms = driver.find_elements("tag name", "form")
    if not forms:
        return 1
    risky = 0
    total = 0
    for f in forms:
        total += 1
        action = (f.get_attribute("action") or "").strip()
        if action == "":
            risky += 1
            continue
        # ✅ sửa ở đây:
        dom = domain_of(urljoin(driver.current_url, action))
        if dom == "" or dom != base_domain:
            risky += 1
    if risky == 0:
        return 1
    if risky == total:
        return -1
    return 0


# ---------- popup ----------
def detect_popup(driver, wait_seconds=3):
    driver.execute_script("""
        if (!window.__popupDetector) {
            window.__popupDetector = { opened: false };
            (function(origOpen){
                window.open = function(){
                    window.__popupDetector.opened = true;
                    return origOpen.apply(this, arguments);
                };
            })(window.open);
        }
    """)
    initial = set(driver.window_handles)
    time.sleep(wait_seconds)
    final = set(driver.window_handles)
    if len(final) > len(initial):
        return -1
    try:
        opened = driver.execute_script("return window.__popupDetector && window.__popupDetector.opened")
        if opened:
            return -1
    except:
        pass
    return 1

# ---------- SSL state ----------
def check_ssl_state(hostname, timeout=5):
    if not hostname:
        return -1
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((hostname, 443), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                if 'notAfter' not in cert:
                    return -1
                not_after = cert['notAfter']
                try:
                    expiry = datetime.strptime(not_after, '%b %d %H:%M:%S %Y %Z')
                except:
                    try:
                        expiry = datetime.fromisoformat(not_after)
                    except:
                        return -1
                if expiry < datetime.utcnow():
                    return -1
                # check SANs
                san = cert.get('subjectAltName', ())
                names = [v for (k,v) in san if k.lower()=='dns']
                cn = None
                for t in cert.get('subject', ()):
                    for k,v in t:
                        if k == 'commonName':
                            cn = v
                hostname_n = hostname.lower()
                def matches(h):
                    if not h:
                        return False
                    if h.lower() == hostname_n:
                        return True
                    if h.startswith('*.') and hostname_n.endswith(h[2:].lower()):
                        return True
                    return False
                for n in names:
                    if matches(n):
                        return 1
                if matches(cn):
                    return 1
                return -1
    except Exception:
        return -1

# ---------- Request_URL (resources) ----------
def compute_request_url_ratio(driver, base_url):
    base_domain = domain_of(base_url)
    elems = driver.find_elements("css selector", "img, script, link[rel='stylesheet'], iframe")
    total = 0
    external = 0
    for e in elems:
        total += 1
        src = e.get_attribute("src") or e.get_attribute("href") or ""
        src = src.strip()
        if src == "":
            continue
        try:
            src_abs = urljoin(base_url, src)
        except:
            src_abs = src
        dom = domain_of(src_abs)
        if dom != "" and dom != base_domain:
            external += 1
    if total == 0:
        return 1
    ratio = external / total
    if ratio < 0.22:
        return 1
    if ratio < 0.61:
        return 0
    return -1

# ---------- URL_of_Anchor ----------
def compute_anchor_ratio(driver, base_url):
    base_domain = domain_of(base_url)
    anchors = driver.find_elements("tag name", "a")
    total = 0
    external = 0
    for a in anchors:
        href = (a.get_attribute("href") or "").strip()
        if href == "" or href.startswith("javascript:") or href == "#":
            continue
        total += 1
        dom = domain_of(href)
        if dom != "" and dom != base_domain:
            external += 1
    if total == 0:
        return 1
    ratio = external / total
    if ratio < 0.31:
        return 1
    if ratio < 0.67:
        return 0
    return -1

# ---------- web_traffic (Alexa fallback) ----------
from xml.etree import ElementTree as ET
def estimate_web_traffic_alexa(domain, timeout=6):
    try:
        url = f"http://data.alexa.com/data?cli=10&url={domain}"
        r = requests.get(url, timeout=timeout)
        if r.status_code != 200:
            return -1
        root = ET.fromstring(r.content)
        rank_elem = root.find(".//REACH")
        if rank_elem is None or 'RANK' not in rank_elem.attrib:
            return -1
        rank = int(rank_elem.attrib['RANK'])
        if rank < 100000:
            return 1
        if rank < 1000000:
            return 0
        return -1
    except Exception:
        return -1

# ---------- age_of_domain ----------
def get_age_of_domain(domain):
    try:
        w = whois.whois(domain)
        creation_date = w.creation_date
        if isinstance(creation_date, list):
            creation_date = creation_date[0]
        if creation_date is None:
            return -1
        if isinstance(creation_date, str):
            try:
                creation_date = datetime.strptime(creation_date, "%Y-%m-%d")
            except:
                try:
                    creation_date = datetime.fromisoformat(creation_date)
                except:
                    return -1
        age_days = (datetime.utcnow() - creation_date).days
        if age_days >= 365:
            return 1
        if age_days >= 90:
            return 0
        return -1
    except Exception:
        return -1

# ---------- URL length, special chars, keywords, having_IP ----------
def url_length_feature(url):
    ln = len(url)
    if ln <= 75:
        return 1
    if ln <= 200:
        return 0
    return -1

def count_special_chars(url):
    matches = re.findall(r"[^a-zA-Z0-9:/?&=._\-]", url)
    return len(matches)

def special_chars_feature(url):
    c = count_special_chars(url)
    if c <= 3:
        return 1
    if c <= 10:
        return 0
    return -1

def keywords_feature(url):
    pattern = re.compile(r"(login|signin|verify|confirm|secure|account|update|bank|bonus|free|gift|prize|password|credential)", re.I)
    found = len(pattern.findall(url))
    if found == 0:
        return 1
    if found == 1:
        return 0
    return -1

# ---------- having_IP_Address ----------
def having_ip_feature(url):
    dom = domain_of(url)
    if is_ip_host(dom):
        return -1
    return 1

# ---------- main extractor (uses Selenium) ----------
def extract_features_from_url(url, headless=True, driver_path=None, wait=3):
    chrome_options = Options()
    chrome_options.add_argument("--headless=new" if headless else "--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    if driver_path:
        driver = webdriver.Chrome(executable_path=driver_path, options=chrome_options)
    else:
        driver = webdriver.Chrome(options=chrome_options)
    try:
        driver.set_page_load_timeout(15)
        driver.get(url)
        time.sleep(wait)
        base_domain = domain_of(url)
        features = {}
        features['SFH'] = extract_sfh(driver, base_domain)
        features['popUpWindow'] = detect_popup(driver)
        features['SSLfinal_State'] = check_ssl_state(base_domain)
        features['Request_URL'] = compute_request_url_ratio(driver, url)
        features['URL_of_Anchor'] = compute_anchor_ratio(driver, url)
        features['web_traffic'] = estimate_web_traffic_alexa(base_domain)
        features['URL_Length'] = url_length_feature(url)
        features['age_of_domain'] = get_age_of_domain(base_domain)
        features['having_IP_Address'] = having_ip_feature(url)
        features['special_chars'] = special_chars_feature(url)
        features['keywords'] = keywords_feature(url)
        # optional numeric features
        features['url_len_raw'] = len(url)
        features['special_chars_count'] = count_special_chars(url)
        return features
    finally:
        driver.quit()

# If run as script for quick test
if __name__ == "__main__":
    u = "http://example.com"
    print("Extracting:", u)
    print(extract_features_from_url(u))
