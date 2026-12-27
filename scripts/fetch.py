import os
import re
import sys
import json
import time
import random
import shutil
import statistics
import subprocess
import tempfile
import urllib.parse
import concurrent.futures as cf
from datetime import datetime, timezone, timedelta

import requests

SOURCES = [
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/BLACK_VLESS_RUS_mobile.txt",
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/WHITE-CIDR-RU-all.txt",
    "https://raw.githubusercontent.com/kort0881/vpn-vless-configs-russia/refs/heads/main/data/githubmirror/ru-sni/vless.txt",
    "https://raw.githubusercontent.com/kort0881/vpn-vless-configs-russia/refs/heads/main/data/githubmirror/clean/hysteria2.txt",
]

HEADER = "# profile-title: cxua-proxy\n# profile-update-interval: 1\n"
PER_SOURCE = 10
MAX_CHECK_PER_SOURCE = 120
CHECK_TIMEOUT = 8
TOTAL_TIMEOUT = 60 * 6
SINGBOX_BIN = "sing-box"
TEST_URL = "https://www.cloudflare.com/cdn-cgi/trace"

URI_RE = re.compile(r"^(vless|hysteria2|hysteria|hy2)://[^#]+#?", re.I)


def log(msg):
    print(f"[{datetime.now(timezone.utc).strftime('%H:%M:%S')} UTC] {msg}", flush=True)


# ------------------------- SING-BOX -------------------------
def ensure_singbox():
    if shutil.which(SINGBOX_BIN):
        log(f"sing-box: {shutil.which(SINGBOX_BIN)}")
        return
    log("Скачиваем sing-box...")
    ver = requests.get(
        "https://api.github.com/repos/SagerNet/sing-box/releases/latest", timeout=20
    ).json()["tag_name"].lstrip("v")
    url = (
        f"https://github.com/SagerNet/sing-box/releases/download/v{ver}/"
        f"sing-box-{ver}-linux-amd64.tar.gz"
    )
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as f:
        f.write(r.content)
        tar = f.name
    subprocess.run(["tar", "-xzf", tar, "-C", "/tmp"], check=True)
    os.unlink(tar)
    bin_path = f"/tmp/sing-box-{ver}-linux-amd64/sing-box"
    os.chmod(bin_path, 0o755)
    shutil.copy(bin_path, "/usr/local/bin/sing-box")
    log(f"sing-box установлен: {ver}")


# ------------------------- URI -> sing-box outbound -------------------------
def parse_uri(u: str):
    p = urllib.parse.urlparse(u)
    q = urllib.parse.parse_qs(p.query)
    return p, q


def uri_to_outbound(u: str):
    low = u.lower()
    try:
        p, q = parse_uri(u)
    except Exception:
        return None

    def g(k, default=None):
        v = q.get(k)
        return v[0] if v else default

    if low.startswith("vless://"):
        sec = (g("security", "") or "").lower()
        typ = (g("type", "tcp") or "tcp").lower()
        ob = {
            "type": "vless",
            "tag": "proxy",
            "server": p.hostname,
            "server_port": p.port,
            "uuid": urllib.parse.unquote(p.username or ""),
        }
        if g("flow"):
            ob["flow"] = g("flow")
        if sec == "reality":
            ob["tls"] = {
                "enabled": True,
                "server_name": g("sni") or p.hostname,
                "utls": {"enabled": True, "fingerprint": g("fp", "chrome")},
                "reality": {
                    "enabled": True,
                    "public_key": g("pbk"),
                    "short_id": g("sid", ""),
                },
            }
        elif sec == "tls":
            ob["tls"] = {
                "enabled": True,
                "server_name": g("sni") or p.hostname,
                "utls": {"enabled": True, "fingerprint": g("fp", "chrome")},
            }
        if typ == "ws":
            ob["transport"] = {
                "type": "ws",
                "path": g("path", "/"),
                "headers": {"Host": g("host") or g("sni") or p.hostname},
            }
        elif typ == "grpc":
            ob["transport"] = {
                "type": "grpc",
                "service_name": g("serviceName", ""),
            }
        elif typ == "httpupgrade":
            ob["transport"] = {
                "type": "httpupgrade",
                "path": g("path", "/"),
                "host": g("host") or g("sni") or p.hostname,
            }
        return ob

    if low.startswith(("hysteria2://", "hy2://")):
        ob = {
            "type": "hysteria2",
            "tag": "proxy",
            "server": p.hostname,
            "server_port": p.port,
            "password": urllib.parse.unquote(p.username or ""),
            "tls": {
                "enabled": True,
                "server_name": g("sni") or p.hostname,
                "insecure": g("insecure", "0") in ("1", "true", "True"),
            },
        }
        if g("obfs"):
            ob["obfs"] = {
                "type": g("obfs"),
                "password": g("obfs-password", ""),
            }
        return ob

    return None


# ------------------------- ПРОВЕРКА -------------------------
def check_uri(u: str, port: int):
    ob = uri_to_outbound(u)
    if not ob:
        return False, None

    cfg = {
        "log": {"level": "error"},
        "inbounds": [{
            "type": "socks",
            "listen": "127.0.0.1",
            "listen_port": port,
        }],
        "outbounds": [ob],
    }
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg, f)
        cfg_path = f.name

    proc = subprocess.Popen(
        [SINGBOX_BIN, "run", "-c", cfg_path],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(1.2)
        t0 = time.perf_counter()
        r = subprocess.run(
            [
                "curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
                "--max-time", str(CHECK_TIMEOUT),
                "--socks5-hostname", f"127.0.0.1:{port}",
                TEST_URL,
            ],
            capture_output=True, text=True,
        )
        ping = (time.perf_counter() - t0) * 1000
        ok = r.stdout.strip() == "200"
        return ok, (ping if ok else None)
    except Exception:
        return False, None
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()
        try:
            os.unlink(cfg_path)
        except Exception:
            pass


def check_many(uris, start_port=20000):
    if not uris:
        return []
    results = []
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        futs = {}
        for i, u in enumerate(uris):
            futs[ex.submit(check_uri, u, start_port + i)] = u
        for fut in cf.as_completed(futs):
            u = futs[fut]
            try:
                ok, ping = fut.result()
                if ok:
                    results.append((u, ping))
            except Exception:
                pass
    return results


# ------------------------- ФИЛЬТР -------------------------
def validate_uri(u: str) -> bool:
    low = u.lower()
    try:
        p, q = parse_uri(u)
    except Exception:
        return False

    if low.startswith("vless://"):
        if not p.username or not p.hostname or not p.port:
            return False
        sec = (q.get("security", [""])[0]).lower()
        typ = (q.get("type", ["tcp"])[0]).lower()
        if sec == "reality":
            if not q.get("pbk") or not q.get("sni"):
                return False
        elif sec == "tls":
            if typ == "ws" and not q.get("path"):
                return False
        elif sec == "none":
            return False
        else:
            return False
        return True

    if low.startswith(("hysteria2://", "hy2://", "hysteria://")):
        if not p.hostname or not p.port:
            return False
        if not (q.get("sni") or q.get("peer")):
            return False
        return True

    return False


def normalize(line):
    if not URI_RE.match(line):
        return None
    u = line.split()[0]
    if not validate_uri(u):
        return None
    return u


# ------------------------- ФАЙЛЫ -------------------------
def set_tag(uri, tag):
    base = uri.split("#", 1)[0]
    return f"{base}#{tag}"


def build_fragment(lines):
    out = [HEADER.rstrip("\n")]
    for i, u in enumerate(lines, 1):
        out.append(set_tag(u, f"proxy-{i}"))
    return "\n".join(out) + "\n"


def is_vless(u):
    return u.lower().startswith("vless://")


def is_hysteria(u):
    low = u.lower()
    return low.startswith(("hysteria2://", "hy2://", "hysteria://"))


RU_HINTS = ("russia", "rus", "moscow", "spb", "msk", "siberia", "m9", "рф", "🇷🇺")


def is_russia(u):
    low = u.lower()
    if any(h in low for h in RU_HINTS):
        return True
    if re.search(r"\bru\b|\.ru\b|\.su\b", low):
        return True
    return False


# ------------------------- README -------------------------
README_TEMPLATE = """<div align="center">

# cxua-proxy

**Free VPN subscription links — VLESS (Reality / XHTTP / WS / gRPC) & Hysteria2**

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Auto-Update](https://img.shields.io/badge/Auto--Update-every%201%20hour-brightgreen.svg)](#)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)](#)
[![Made with ❤️](https://img.shields.io/badge/Made%20with-%E2%9D%A4%EF%B8%8F-red.svg)](#)

</div>

> [!IMPORTANT]
> **Last update (UTC):** {updated_utc}  
> **Last update (MSK):** {updated_msk}

### Live status

| Metric | Value |
|---|---|
| Total alive servers | **{total}** |
| VLESS servers | **{vless_n}** |
| Hysteria2 servers | **{hy_n}** |
| Russia-tagged servers | **{ru_n}** |
| Average ping (all) | **{avg_all}** ms |
| Average ping (VLESS) | **{avg_vless}** ms |
| Average ping (Hysteria2) | **{avg_hy}** ms |
| Best protocol right now | **{best_proto}** |
| Connection quality | **{quality}** |

> **Recommendation:** {recommendation}

### 📱 Mobile devices (from `all.txt`)

| Metric | Value |
|---|---|
| Mobile-friendly servers | **{m_total}** |
| Average mobile ping | **{m_avg}** ms |
| Mobile connection quality | **{m_quality}** |
| Best protocol for mobile right now | **{m_best_proto}** |

> **Mobile recommendation:** {m_recommendation}

#### Top 5 mobile servers

| # | Ping (ms) | Protocol | Link |
|---|---|---|---|
{mobile_top_rows}

### Subscription URLs

| File | Description |
|---|---|
| [`all.txt`](all.txt) | All alive servers (VLESS + Hysteria2) |
| [`vless.txt`](vless.txt) | VLESS only |
| [`hysteria.txt`](hysteria.txt) | Hysteria2 only |
| [`Russia.txt`](Russia.txt) | Russia-tagged servers |

Main subscription URL:

```
https://raw.githubusercontent.com/megaworld12345/cxua-proxy/refs/heads/main/all.txt
```

### Quick start

**v2rayN (Windows / Linux / macOS)**

1. **Servers → Subscription → Subscription settings**
2. Add the URL above
3. **Servers → Subscription → Update**
4. Select a node and connect

**Nekoray / sing-box (Windows / Linux)**

1. **Profiles → Add profile → Subscription**
2. Paste the URL
3. Update and connect

**Hiddify (Android / iOS / Desktop)**

1. **New profile → Add from URL**
2. Paste the subscription URL
3. Connect

**Streisand (iOS)**

1. **Add configuration → Subscription**
2. Paste the URL
3. Update and connect

### Supported protocols

| Transport | Security | Supported |
|---|---|---|
| TCP | Reality + Vision | ✅ |
| XHTTP | Reality | ✅ |
| WebSocket | TLS | ✅ |
| gRPC | Reality / TLS | ✅ |
| Hysteria2 (QUIC/UDP) | TLS | ✅ |

### License

This project is licensed under the **GNU Affero General Public License v3.0** (AGPL-3.0). See [LICENSE](LICENSE) for details.

### Contributing

Pull requests are welcome. If you have working free nodes or improvements to the tooling — feel free to open a PR.

### Star history

If this repo helps you — give it a ⭐.
"""


def fmt_ms(x):
    return f"{x:.0f}" if x is not None else "—"


def proto_of(u):
    return "VLESS" if is_vless(u) else ("Hysteria2" if is_hysteria(u) else "Other")


def short_name(u):
    tag = u.split("#", 1)[-1] if "#" in u else ""
    tag = urllib.parse.unquote(tag).replace("|", "/").strip()
    if len(tag) > 48:
        tag = tag[:45] + "..."
    return tag or urllib.parse.urlparse(u).hostname or "unknown"


def build_readme(selected, vless_all, hy_all, ru_all):
    def avg(pairs):
        vals = [p for _, p in pairs if p is not None]
        return statistics.mean(vals) if vals else None

    all_avg = avg(selected)
    vless_pairs = [(u, p) for u, p in selected if is_vless(u)]
    hy_pairs = [(u, p) for u, p in selected if is_hysteria(u)]
    vless_avg = avg(vless_pairs)
    hy_avg = avg(hy_pairs)

    if vless_avg is not None and hy_avg is not None:
        best_proto = "VLESS" if vless_avg <= hy_avg else "Hysteria2"
    elif vless_avg is not None:
        best_proto = "VLESS"
    elif hy_avg is not None:
        best_proto = "Hysteria2"
    else:
        best_proto = "—"

    def quality_of(v):
        if v is None:
            return "❌ No alive servers"
        if v < 200:
            return "🟢 Excellent"
        if v < 400:
            return "🟡 Good"
        if v < 800:
            return "🟠 Fair"
        return "🔴 Poor"

    quality = quality_of(all_avg)

    if best_proto == "—":
        recommendation = "No working servers found in this update."
    elif best_proto == "VLESS":
        recommendation = (
            f"Use **VLESS** right now — average ping **{fmt_ms(vless_avg)} ms** "
            f"vs Hysteria2 **{fmt_ms(hy_avg)} ms**."
        )
    else:
        recommendation = (
            f"Use **Hysteria2** right now — average ping **{fmt_ms(hy_avg)} ms** "
            f"vs VLESS **{fmt_ms(vless_avg)} ms**."
        )

    # --- mobile: только из уже проверенных selected (all.txt) ---
    mobile_pool = [(u, p) for u, p in selected if p is not None]
    mobile_sorted = sorted(mobile_pool, key=lambda x: x[1])[:5]

    m_vless = [(u, p) for u, p in mobile_pool if is_vless(u)]
    m_hy = [(u, p) for u, p in mobile_pool if is_hysteria(u)]
    m_vless_avg = avg(m_vless)
    m_hy_avg = avg(m_hy)

    if m_vless_avg is not None and m_hy_avg is not None:
        m_best_proto = "VLESS" if m_vless_avg <= m_hy_avg else "Hysteria2"
    elif m_vless_avg is not None:
        m_best_proto = "VLESS"
    elif m_hy_avg is not None:
        m_best_proto = "Hysteria2"
    else:
        m_best_proto = "—"

    if m_best_proto == "—":
        m_recommendation = "No working mobile servers found in this update."
    elif m_best_proto == "VLESS":
        m_recommendation = (
            f"Use **VLESS** on mobile right now — average ping **{fmt_ms(m_vless_avg)} ms** "
            f"vs Hysteria2 **{fmt_ms(m_hy_avg)} ms**."
        )
    else:
        m_recommendation = (
            f"Use **Hysteria2** on mobile right now — average ping **{fmt_ms(m_hy_avg)} ms** "
            f"vs VLESS **{fmt_ms(m_vless_avg)} ms**."
        )

    rows = []
    for i, (u, p) in enumerate(mobile_sorted, 1):
        link = u if u.lower().startswith("vless://") else f"`{u}`"
        rows.append(f"| {i} | {p:.0f} | {proto_of(u)} | {link} |")
    mobile_top_rows = "\n".join(rows) if rows else "| — | — | — | No data |"

    now_utc = datetime.now(timezone.utc)
    now_msk = now_utc.astimezone(timezone(timedelta(hours=3)))

    return README_TEMPLATE.format(
        updated_utc=now_utc.strftime("%Y-%m-%d %H:%M UTC"),
        updated_msk=now_msk.strftime("%Y-%m-%d %H:%M MSK"),
        total=len(selected),
        vless_n=len(vless_all),
        hy_n=len(hy_all),
        ru_n=len(ru_all),
        avg_all=fmt_ms(all_avg),
        avg_vless=fmt_ms(vless_avg),
        avg_hy=fmt_ms(hy_avg),
        best_proto=best_proto,
        quality=quality,
        recommendation=recommendation,
        m_total=len(mobile_pool),
        m_avg=fmt_ms(all_avg),
        m_quality=quality,
        m_best_proto=m_best_proto,
        m_recommendation=m_recommendation,
        mobile_top_rows=mobile_top_rows,
    )


# ------------------------- MAIN -------------------------
def main():
    start = time.time()
    ensure_singbox()

    log("Старт: загрузка источников")
    per_source_results = []
    for url in SOURCES:
        try:
            r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code != 200:
                log(f"  ! {url} -> HTTP {r.status_code}")
                per_source_results.append((url, []))
                continue
            raw = [ln.strip() for ln in r.text.splitlines()
                   if ln.strip() and not ln.strip().startswith("#")]
            uris = [u for u in (normalize(x) for x in raw) if u]
            log(f"  + {url.split('/')[-1]}: {len(raw)} строк, валидных {len(uris)}")
            per_source_results.append((url, uris))
        except Exception as e:
            log(f"  ! {url} -> {e}")
            per_source_results.append((url, []))

    selected = []
    seen = set()

    for url, uris in per_source_results:
        random.shuffle(uris)
        uris = uris[:MAX_CHECK_PER_SOURCE]
        picked = []
        chunk = 12
        for i in range(0, len(uris), chunk):
            batch = uris[i:i + chunk]
            alive = check_many(batch, start_port=20000 + i)
            for u, p in alive:
                key = u.split("#")[0]
                if key in seen:
                    continue
                seen.add(key)
                picked.append((u, p))
                if len(picked) >= PER_SOURCE:
                    break
            log(f"    {url.split('/')[-1]}: проверено {min(i+chunk,len(uris))}/{len(uris)}, живых {len(picked)}")
            if len(picked) >= PER_SOURCE:
                break
            if time.time() - start > TOTAL_TIMEOUT:
                log("  ! общий таймаут — прекращаем перебор")
                break
        log(f"  -> выбрано {len(picked)} с {url.split('/')[-1]}")
        selected.extend(picked)

    log(f"Итого рабочих URI: {len(selected)}")

    vless_all = [u for u, _ in selected if is_vless(u)]
    hy_all = [u for u, _ in selected if is_hysteria(u)]
    ru_all = [u for u, _ in selected if is_russia(u)]

    files = {
        "all.txt": build_fragment([u for u, _ in selected]),
        "vless.txt": build_fragment(vless_all),
        "hysteria.txt": build_fragment(hy_all),
        "Russia.txt": build_fragment(ru_all),
    }
    for name, content in files.items():
        with open(name, "w", encoding="utf-8") as f:
            f.write(content)
        log(f"  💾 {name}: {content.count(chr(10)) - 2} серверов")

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(build_readme(selected, vless_all, hy_all, ru_all))
    log("  💾 README.md")
    log("Готово")


if __name__ == "__main__":
    sys.exit(main())
