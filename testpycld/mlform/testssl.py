import ssl
import socket
from urllib.parse import urlparse
from datetime import datetime, timezone
from typing import Dict, Any, Tuple, Optional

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

# print(check_ssl_certificate("https://congsv.vinhuni.edu.vn"))
# hoặc
print(check_ssl_certificate("https://www.facebook.com/"))