#!/usr/bin/env python3
import re
import sys
import time
import socket
import random
import urllib.parse
import concurrent.futures as cf
from datetime import datetime, timezone

import requests

# ------------------------- ИСТОЧНИКИ -------------------------
SOURCES = [
    # VLESS
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/BLACK_VLESS_RUS_mobile.txt",
    "https://raw.githubusercontent.com/igareck/vpn-configs-for-russia/refs/heads/main/WHITE-CIDR-RU-all.txt",
    "https://raw.githubusercontent.com/kort0881/vpn-vless-configs-russia/refs/heads/main/data/githubmirror/ru-sni/vless.txt",
    # Hysteria
    "https://raw.githubusercontent.com/kort0881/vpn-vless-configs-russia/refs/heads/main/data/githubmirror/clean/hysteria2.txt",
    # SS
    "https://raw.githubusercontent.com/kort0881/vpn-vless-configs-russia/refs/heads/main/data/githubmirror/ru-sni/ss.txt",
]

HEADER = (
    "# profile-title: cxua-proxy\n"
    "# profile-update-interval: 1\n"
)

PER_SOURCE = 10
PING_TIMEOUT = 6.0
TOTAL_TIMEOUT = 60 * 8

# ------------------------- РЕГЕКСЫ -------------------------
URI_RE = re.compile(r"^(vless|hysteria2|hysteria|hy2)://[^#]+#?", re.I)

HOSTPORT_RE = re.compile(
    r"^(?:vless|hysteria2|hysteria|hy2)://[^@]+@(?:\[[^\]]+\]|[^:/?#]+):(\d+)",
    re.I,
)

HOST_RE = re.compile(
    r"^(?:vless|hysteria2|hysteria|hy2)://[^@]+@(\[[^\]]+\]|[^:/?#]+)",
    re.I,
)


def log(msg: str):
    print(f"[{datetime.now(timezone.utc).strftime('%H:%M:%S')}] {msg}", flush=True)


# ------------------------- ЗАГРУЗКА -------------------------
def fetch_source(url: str) -> list[str]:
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


def normalize(line: str) -> str | None:
    """Оставляем только валидные URI vless/hysteria2."""
    if not URI_RE.match(line):
        return None
    return line.split()[0]


def extract_host_port(line: str):
    m = HOSTPORT_RE.match(line)
    if m:
        h = HOST_RE.match(line).group(1)
        if h.startswith("[") and h.endswith("]"):
            h = h[1:-1]
        return h, int(m.group(1))
    return None, None


# ------------------------- ПРОВЕРКА ПИНГА -------------------------
def tcp_ping(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=PING_TIMEOUT):
            return True
    except Exception:
        return False


def check_one(uri: str) -> bool:
    host, port = extract_host_port(uri)
    if not host or not port:
        return False
    return tcp_ping(host, port)


def filter_alive(uris: list[str]) -> list[str]:
    """Параллельно проверяет TCP-пинг, оставляет только доступные."""
    if not uris:
        return []
    alive = []
    with cf.ThreadPoolExecutor(max_workers=40) as ex:
        futs = {ex.submit(check_one, u): u for u in uris}
        for fut in cf.as_completed(futs):
            u = futs[fut]
            try:
                if fut.result():
                    alive.append(u)
            except Exception:
                pass
    return alive


# ------------------------- ИМЕНА ТЕГОВ -------------------------
def set_tag(uri: str, tag: str) -> str:
    """Заменяет тег в конце URI (после #) на proxy-N."""
    base = uri.split("#", 1)[0]
    return f"{base}#{tag}"


def build_fragment(lines: list[str]) -> str:
    """Добавляет шапку и переименовывает все теги в proxy-1, proxy-2..."""
    out = [HEADER.rstrip("\n")]
    for i, u in enumerate(lines, 1):
        out.append(set_tag(u, f"proxy-{i}"))
    return "\n".join(out) + "\n"


# ------------------------- КЛАССИФИКАЦИЯ -------------------------
def is_vless(u: str) -> bool:
    return u.lower().startswith("vless://")


def is_hysteria(u: str) -> bool:
    low = u.lower()
    return low.startswith("hysteria2://") or low.startswith("hy2://") or low.startswith("hysteria://")

RU_HINTS = ("russia", "rus", "moscow", "spb", "msk", "siberia", "m9", "рф", "🇷🇺")

def is_russia(u: str) -> bool:
    low = u.lower()
    if any(h in low for h in RU_HINTS):
        return True
    if re.search(r"\bru\b|\.ru\b|\.su\b", low):
        return True
    return False


# ------------------------- MAIN -------------------------
def main():
    start = time.time()
    log("Старт: загрузка источников")

    pool: list[str] = []
    per_source_results: list[tuple[str, list[str]]] = []

    for url in SOURCES:
        raw = fetch_source(url)
        uris = [u for u in (normalize(x) for x in raw) if u]
        per_source_results.append((url, uris))

    log(f"Всего сырых URI: {sum(len(u) for _, u in per_source_results)}")

    selected: list[str] = []
    seen = set()

    for url, uris in per_source_results:
        random.shuffle(uris)
        picked: list[str] = []
        chunk = 40
        for i in range(0, len(uris), chunk):
            batch = uris[i:i + chunk]
            alive = filter_alive(batch)
            for u in alive:
                key = u.split("#")[0]
                if key in seen:
                    continue
                seen.add(key)
                picked.append(u)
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

    vless_all = [u for u in selected if is_vless(u)]
    hy_all    = [u for u in selected if is_hysteria(u)]

    ru_all = [u for u in selected if is_russia(u)]

    files = {
        "all.txt":      build_fragment(selected),
        "vless.txt":    build_fragment(vless_all),
        "hysteria.txt": build_fragment(hy_all),
        "Russia.txt":   build_fragment(ru_all),
    }
    for name, content in files.items():
        with open(name, "w", encoding="utf-8") as f:
            f.write(content)
        log(f"  💾 {name}: {content.count(chr(10)) - 2} серверов")

    log("Готово")


if __name__ == "__main__":
    sys.exit(main())
