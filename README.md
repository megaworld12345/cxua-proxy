<div align="center">

# cxua-proxy

**Free VPN subscription links — VLESS (Reality / XHTTP / WS / gRPC) & Hysteria2**

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Auto-Update](https://img.shields.io/badge/Auto--Update-every%201%20hour-brightgreen.svg)](#)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)](#)
[![Made with ❤️](https://img.shields.io/badge/Made%20with-%E2%9D%A4%EF%B8%8F-red.svg)](#)

</div>

> [!IMPORTANT]
> **Last update (UTC):** 2026-12-30 22:30 UTC  
> **Last update (MSK):** 2026-12-31 01:30 MSK

### Live status

| Metric | Value |
|---|---|
| Total alive servers | **40** |
| VLESS servers | **30** |
| Hysteria2 servers | **10** |
| Russia-tagged servers | **10** |
| Average ping (all) | **1363** ms |
| Average ping (VLESS) | **1417** ms |
| Average ping (Hysteria2) | **1198** ms |
| Best protocol right now | **Hysteria2** |
| Connection quality | **🔴 Poor** |

> **Recommendation:** Use **Hysteria2** right now — average ping **1198 ms** vs VLESS **1417 ms**.

### 📱 Mobile devices (from `all.txt`)

| Metric | Value |
|---|---|
| Mobile-friendly servers | **40** |
| Average mobile ping | **1363** ms |
| Mobile connection quality | **🔴 Poor** |
| Best protocol for mobile right now | **Hysteria2** |

> **Mobile recommendation:** Use **Hysteria2** on mobile right now — average ping **1198 ms** vs VLESS **1417 ms**.

#### Top 5 mobile servers

| # | Ping (ms) | Protocol | Link |
|---|---|---|---|
| 1 | 389 | VLESS | vless://652c1a22-1b2a-42f0-8b01-16de5ca99da3@142.202.48.18:52014?flow=xtls-rprx-vision&fp=random&pbk=JUkCK2CiHZ92Em3r49FEwQ8HXflDOnPXYWnrSmDG22s&security=reality&sid=d4b7e8c1a9f2b3e5&sni=cloudflare.com#4Sarina-449a095079 |
| 2 | 606 | Hysteria2 | `hysteria2://capadm541bb988%3AfWmRfOcUWJW7wS1SGhbAI1wv@89.163.239.238:8444?insecure=1&obfs=salamander&obfs-password=3EVwb0oCVHdstdqF&sni=vpn.local#%F0%9F%87%A9%F0%9F%87%AADE_136%7C598KB%2Fs%7CR002-260618%20%5B9af286a1b6e6%5D` |
| 3 | 614 | VLESS | vless://652c1a22-1b2a-42f0-8b01-16de5ca99da3@64.204.147.34:52014?encryption=none&flow=xtls-rprx-vision&security=reality&sni=cloudflare.com&fp=chrome&pbk=JUkCK2CiHZ92Em3r49FEwQ8HXflDOnPXYWnrSmDG22s&sid=d4b7e8c1a9f2b3e5&type=tcp&headerType=none#4Kian-d37f080cf0 |
| 4 | 615 | Hysteria2 | `hysteria2://kZcIGgZ56NMs0lhYOyHoBdhTmTZoibQU@172.239.240.66:47751?insecure=1&obfs=salamander&obfs-password=wyoOcudctAvHXATWFq6_2dNYgOD3htWY&sni=api.push.apple.com#NL` |
| 5 | 622 | Hysteria2 | `hysteria2://b652305a-0c63-4527-8cb3-0ea582076124@23.81.37.216:2443?security=tls&insecure=0&sni=wa.freeguard.org#4Mohsen-fc6916cddb` |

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
