import os
import sys
import argparse
import urllib.request
from urllib.parse import urlparse

    "https://raw.githubusercontent.com/megaworld12345/cxua-proxy/refs/heads/main/all.txt",
    "https://raw.githubusercontent.com/megaworld12345/cxua-proxy/refs/heads/main/Russia.txt",
]

MIN_BYTES = 50

def mirror_variants(url: str) -> list:
    """Возвращает список URL: оригинал + зеркала (в порядке приоритета)."""
    variants = [url]

    if "raw.githubusercontent.com" in url:
        p = urlparse(url)
        parts = p.path.strip("/").split("/")

        if len(parts) >= 6 and parts[2] == "refs" and parts[3] == "heads":
            user, repo, branch = parts[0], parts[1], parts[4]
            path = "/".join(parts[5:])
        elif len(parts) >= 4:
            user, repo, branch = parts[0], parts[1], parts[2]
            path = "/".join(parts[3:])
        else:
            user = repo = branch = path = None

        if user and repo and branch and path:
            variants += [
                f"https://cdn.jsdelivr.net/gh/{user}/{repo}@{branch}/{path}",
                f"https://gcore.jsdelivr.net/gh/{user}/{repo}@{branch}/{path}",
                f"https://cdn.statically.io/gh/{user}/{repo}/{branch}/{path}",
                f"https://raw.gitmirror.com/{user}/{repo}/{branch}/{path}",
                f"https://ghproxy.net/{url}",
                f"https://gh-proxy.com/{url}",
                f"https://mirror.ghproxy.com/{url}",
            ]
    return variants

def check_url(url: str, timeout: float) -> bool:
    """True, если URL отвечает 200 и отдаёт достаточно байт."""
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "cxua-proxy-mirrors/1.0"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False
            data = resp.read(MIN_BYTES + 1)
            return len(data) >= MIN_BYTES
    except Exception:
        return False

def build_mirrors(sources: list, timeout: float) -> str:
    lines = []
    for src in sources:
        lines.append(src)
        ok = 0
        for variant in mirror_variants(src):
            if variant == src:
                continue
            if check_url(variant, timeout):
                lines.append("    " + variant)
                ok += 1
        if ok == 0:
            lines.append("    # зеркал не найдено :( ")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "Mirrors.txt"))
    ap.add_argument("--timeout", type=float, default=8.0)
    args = ap.parse_args()

    print(f"Проверяю зеркала для {len(SOURCES)} ссылок (timeout={args.timeout}s)...", flush=True)
    text = build_mirrors(SOURCES, args.timeout)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"Готово: {args.out}")
    print(text)


if __name__ == "__main__":
    main()
