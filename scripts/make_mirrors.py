import os
import argparse
import urllib.request
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed

SOURCES = [
    "https://raw.githubusercontent.com/megaworld12345/cxua-proxy/refs/heads/main/all.txt",
    "https://raw.githubusercontent.com/megaworld12345/cxua-proxy/refs/heads/main/Russia.txt",
]

MIN_BYTES = 50


def mirror_variants(url: str) -> list:
    variants = []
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
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "cxua-proxy-mirrors/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False
            data = resp.read(MIN_BYTES + 1)
            return len(data) >= MIN_BYTES
    except Exception:
        return False


def build_mirrors(sources: list, timeout: float) -> str:
    tasks = []
    for src in sources:
        for v in mirror_variants(src):
            tasks.append((src, v))

    results = {src: [] for src in sources}

    print(f"Cheking {len(tasks)} URL(timeout={timeout}s)...", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        future_map = {pool.submit(check_url, v, timeout): (src, v) for src, v in tasks}
        for fut in as_completed(future_map):
            src, v = future_map[fut]
            try:
                ok = fut.result()
            except Exception:
                ok = False
            status = "ok" if ok else "fail"
            print(f"  [{status}] {v}", flush=True)
            if ok and v != src:
                results[src].append(v)

    lines = []
    for src in sources:
        lines.append(src)
        order = mirror_variants(src)
        for v in order:
            if v in results[src]:
                lines.append("    " + v)
        if not results[src]:
            lines.append("    # No mirrors found")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "Mirrors.txt"))
    ap.add_argument("--timeout", type=float, default=5.0)
    args = ap.parse_args()
    text = build_mirrors(SOURCES, args.timeout)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Ready: {args.out}")
    print(text)


if __name__ == "__main__":
    main()
