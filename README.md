<div align="center">

# cxua-proxy

**Free VPN subscription links — VLESS (Reality / XHTTP / WS / gRPC)**

[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)
[![Auto-Update](https://img.shields.io/badge/Auto--Update-every%201%20hour-brightgreen.svg)](#)
[![Format](https://img.shields.io/badge/Format-vless%3A%2F%2F-blueviolet.svg)](#)
[![Protocols](https://img.shields.io/badge/Protocols-Reality%20%7C%20XHTTP%20%7C%20WS%20%7C%20gRPC-orange.svg)](#)
[![Clients](https://img.shields.io/badge/Clients-v2rayN%20%7C%20Nekoray%20%7C%20sing--box%20%7C%20Hiddify%20%7C%20Streisand-informational.svg)](#)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)](#)
[![Made with ❤️](https://img.shields.io/badge/Made%20with-%E2%9D%A4%EF%B8%8F-red.svg)](#)

</div>

### What is this?

`cxua-proxy` — a public repository of **free VPN subscription links** in `vless://` format. It is meant to be used as a **subscription URL** in any client that supports VLESS (v2rayN, Nekoray, sing-box, Hiddify, Streisand, etc.).

> ⚠️ **Disclaimer:** This project is for **educational and testing purposes only**. The author does not host any servers, does not guarantee uptime, and is not responsible for how you use these links. Use at your own risk and obey the laws of your country.

### Features

-  Free subscription links
-  VLESS with **Reality**, **XHTTP**, **WebSocket**, **gRPC**
-  **Auto-updated every 1 hour** (as new configs appear)
-  Works as a subscription URL — no manual import needed
-  Compatible with v2rayN, Nekoray, sing-box, Hiddify, Streisand

### Subscription URL
```
https://raw.githubusercontent.com/megaworld12345/cxua-proxy/refs/heads/main/all.txt
```
idk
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

### Repository structure

```
cxua-proxy/
├── all.txt         # all configs
├── README.md
└── LICENSE
```

### Supported protocols

| Transport | Security | Supported |
|---|---|---|
| TCP | Reality + Vision | ✅ |
| XHTTP | Reality | ✅ |
| WebSocket | TLS | ✅ |
| gRPC | Reality / TLS | ✅ |

### License

This project is licensed under the **GNU Affero General Public License v3.0** (AGPL-3.0). See [LICENSE](LICENSE) for details.

### Contributing

Pull requests are welcome. If you have working free nodes or improvements to the tooling — feel free to open a PR.

### Star history

If this repo helps you — give it a ⭐.
### Star history

如果这个仓库对你有帮助 — 请给个 ⭐。
