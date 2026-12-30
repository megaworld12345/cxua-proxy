<div align="center">

# cxua-proxy

**Free VPN subscription links — VLESS (Reality / XHTTP / WS / gRPC) & Hysteria2**

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Auto-Update](https://img.shields.io/badge/Auto--Update-every%201%20hour-brightgreen.svg)](#)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)](#)
[![Made with ❤️](https://img.shields.io/badge/Made%20with-%E2%9D%A4%EF%B8%8F-red.svg)](#)

</div>

> [!IMPORTANT]
> **Last update (UTC):** 2026-12-30 01:46 UTC  
> **Last update (MSK):** 2026-12-30 04:46 MSK

### Live status

| Metric | Value |
|---|---|
| Total alive servers | **40** |
| VLESS servers | **30** |
| Hysteria2 servers | **10** |
| Russia-tagged servers | **3** |
| Average ping (all) | **830** ms |
| Average ping (VLESS) | **935** ms |
| Average ping (Hysteria2) | **515** ms |
| Best protocol right now | **Hysteria2** |
| Connection quality | **🔴 Poor** |

> **Recommendation:** Use **Hysteria2** right now — average ping **515 ms** vs VLESS **935 ms**.

### 📱 Mobile devices (from `all.txt`)

| Metric | Value |
|---|---|
| Mobile-friendly servers | **40** |
| Average mobile ping | **830** ms |
| Mobile connection quality | **🔴 Poor** |
| Best protocol for mobile right now | **Hysteria2** |

> **Mobile recommendation:** Use **Hysteria2** on mobile right now — average ping **515 ms** vs VLESS **935 ms**.

#### Top 5 mobile servers

| # | Ping (ms) | Protocol | Link |
|---|---|---|---|
| 1 | 150 | VLESS | vless://652c1a22-1b2a-42f0-8b01-16de5ca99da3@178.93.212.232:52014?flow=xtls-rprx-vision&fp=chrome&host=cloudflare.com&path=%2F&pbk=JUkCK2CiHZ92Em3r49FEwQ8HXflDOnPXYWnrSmDG22s&security=reality&sid=d4b7e8c1a9f2b3e5&sni=cloudflare.com&type=tcp#4Kian-33180088d2 |
| 2 | 208 | VLESS | vless://652c1a22-1b2a-42f0-8b01-16de5ca99da3@151.245.168.2:52014?flow=xtls-rprx-vision&fp=chrome&pbk=JUkCK2CiHZ92Em3r49FEwQ8HXflDOnPXYWnrSmDG22s&security=reality&sid=d4b7e8c1a9f2b3e5&sni=cloudflare.com&type=tcp#4Jadi-0b11c0a78c |
| 3 | 267 | VLESS | vless://652c1a22-1b2a-42f0-8b01-16de5ca99da3@176.116.35.7:52014?flow=xtls-rprx-vision&fp=random&pbk=JUkCK2CiHZ92Em3r49FEwQ8HXflDOnPXYWnrSmDG22s&security=reality&sid=d4b7e8c1a9f2b3e5&sni=cloudflare.com&type=tcp#4Nika-f515cc5f46 |
| 4 | 392 | VLESS | vless://652c1a22-1b2a-42f0-8b01-16de5ca99da3@38.91.101.118:52014?flow=xtls-rprx-vision&security=reality&sni=cloudflare.com&fp=random&pbk=JUkCK2CiHZ92Em3r49FEwQ8HXflDOnPXYWnrSmDG22s&sid=d4b7e8c1a9f2b3e5#4Sarina-8d86b748d1 |
| 5 | 450 | Hysteria2 | `hysteria2://kZcIGgZ56NMs0lhYOyHoBdhTmTZoibQU@172.235.182.106:47751?insecure=1&obfs=salamander&obfs-password=wyoOcudctAvHXATWFq6_2dNYgOD3htWY&sni=api.push.apple.com#NL` |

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
