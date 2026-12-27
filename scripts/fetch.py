#!/usr/bin/env python3
"""
Собирает VLESS и Hysteria конфиги из источников,
проверяет TCP-пинг, берёт по 10 рабочих с каждого источника,
переименовывает теги в proxy-1, proxy-2, ...
Пишет all.txt, vless.txt, hysteria.txt, Russia.txt и README.md
"""
import re
import sys
import time
import socket
import random
import statistics
import concurrent.futures as cf
from datetime import datetime, timezone

import requests

SOURCES = [
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/BLACK_VLESS_RUS_mobile.txt",
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/WHITE-CIDR-RU-all.txt",
    "https://raw.githubusercontent.com/kort0881/vpn-vless-configs-russia/refs/heads/main/data/githubmirror/ru-sni/vless.txt",
    "https://raw.githubusercontent.com/kort0881/vpn-vless-configs-russia/refs/heads/main/data/githubmirror/clean/hysteria2.txt",
]

HEADER = "# profile-title: cxua-proxy\n# profile-update-interval: 1\n"
PER_SOURCE = 10
PING_TIMEOUT = 8.0
TOTAL_TIMEOUT = 60 * 8

URI_RE = re.compile(r"^(vless|hysteria2|hysteria|hy2)://[^#]+#?", re.I)
HOSTPORT_RE = re.compile(
    r"^(?:vless|hysteria2|hysteria|hy2)://[^@]+@(?:\[[^\]]+\]|[^:/?#]+):(\d+)", re.I
)
HOST_RE = re.compile(
    r"^(?:vless|hysteria2|hysteria|hy2)://[^@]+@(\[[^\]]+\]|[^:/?#]+)", re.I
)


def log(msg):
    print(f"[{datetime.now(timezone.utc).strftime('%H:%M:%S')}] {msg}", flush=True)


def fetch_source(url):
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200:
            log(f"  ! {url} -> HTTP {r.status_code}")
            return []
        lines = [ln.strip() for ln in r.text.splitlines()
                 if ln.strip() and not ln.strip().startswith("#")]
        log(f"  + {url.split('/')[-1]}: {len(lines)} строк")
        return lines
    except Exception as e:
        log(f"  ! {url} -> {e}")
        return []


def normalize(line):
    if not URI_RE.match(line):
        return None
    return line.split()[0]


def extract_host_port(line):
    m = HOSTPORT_RE.match(line)
    if not m:
        return None, None
    h = HOST_RE.match(line).group(1)
    if h.startswith("[") and h.endswith("]"):
        h = h[1:-1]
    return h, int(m.group(1))


def tcp_ping(host, port):
    """Возвращает ping в мс или None."""
    try:
        t0 = time.perf_counter()
        with socket.create_connection((host, port), timeout=PING_TIMEOUT):
            return (time.perf_counter() - t0) * 1000
    except Exception:
        return None


def check_one(uri):
    host, port = extract_host_port(uri)
    if not host or not port:
        return None
    return tcp_ping(host, port)


def filter_alive(uris):
    """Возвращает список (uri, ping_ms) только для живых."""
    if not uris:
        return []
    alive = []
    with cf.ThreadPoolExecutor(max_workers=40) as ex:
        futs = {ex.submit(check_one, u): u for u in uris}
        for fut in cf.as_completed(futs):
            u = futs[fut]
            try:
                p = fut.result()
                if p is not None:
                    alive.append((u, p))
            except Exception:
                pass
    return alive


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
    return low.startswith("hysteria2://") or low.startswith("hy2://") or low.startswith("hysteria://")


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

### Live status

_Last update: **{updated}**_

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


def build_readme(selected_with_ping, vless_all, hy_all, ru_all):
    def avg(pairs):
        vals = [p for _, p in pairs]
        return statistics.mean(vals) if vals else None

    all_avg = avg(selected_with_ping)
    vless_pairs = [(u, p) for u, p in selected_with_ping if is_vless(u)]
    hy_pairs = [(u, p) for u, p in selected_with_ping if is_hysteria(u)]
    vless_avg = avg(vless_pairs)
    hy_avg = avg(hy_pairs)

    # выбор лучшего протокола: меньше средний пинг + больше живых
    if vless_avg is not None and hy_avg is not None:
        best_proto = "VLESS" if vless_avg <= hy_avg else "Hysteria2"
    elif vless_avg is not None:
        best_proto = "VLESS"
    elif hy_avg is not None:
        best_proto = "Hysteria2"
    else:
        best_proto = "—"

    # качество соединения
    if all_avg is None:
        quality = "❌ No alive servers"
    elif all_avg < 150:
        quality = "🟢 Excellent"
    elif all_avg < 300:
        quality = "🟡 Good"
    elif all_avg < 600:
        quality = "🟠 Fair"
    else:
        quality = "🔴 Poor"

    # рекомендация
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

    return README_TEMPLATE.format(
        updated=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        total=len(selected_with_ping),
        vless_n=len(vless_all),
        hy_n=len(hy_all),
        ru_n=len(ru_all),
        avg_all=fmt_ms(all_avg),
        avg_vless=fmt_ms(vless_avg),
        avg_hy=fmt_ms(hy_avg),
        best_proto=best_proto,
        quality=quality,
        recommendation=recommendation,
    )


# ------------------------- MAIN -------------------------
def main():
    start = time.time()
    log("Старт: загрузка источников")

    per_source_results = []
    for url in SOURCES:
        raw = fetch_source(url)
        uris = [u for u in (normalize(x) for x in raw) if u]
        per_source_results.append((url, uris))

    log(f"Всего сырых URI: {sum(len(u) for _, u in per_source_results)}")

    selected = []  # list[(uri, ping_ms)]
    seen = set()

    for url, uris in per_source_results:
        random.shuffle(uris)
        picked = []
        chunk = 40
        for i in range(0, len(uris), chunk):
            batch = uris[i:i + chunk]
            alive = filter_alive(batch)
            for u, p in alive:
                key = u.split("#")[0]
                if key in seen:
                    continue
                seen.add(key)
                picked.append((u, p))
                if len(picked) >= PER_SOURCE:
                    break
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

    readme = build_readme(selected, vless_all, hy_all, ru_all)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    log("  💾 README.md")

    log("Готово")


if __name__ == "__main__":
    sys.exit(main())
