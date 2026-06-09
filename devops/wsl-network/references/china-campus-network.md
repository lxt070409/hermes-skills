# Chinese Campus Network Specifics (NJU)

> Collected findings from WSL2 on NJU (Nanjing University) campus network.

## Network Topology

```
WSL2 (172.26.32.219) 
  → Gateway (172.26.32.1)
    → NJU campus network
      → China Education Network (CERNET)
```

- **WSL subnet**: `172.26.32.0/20`
- **Gateway IP**: `172.26.32.1` (Windows host on WSL virtual switch)
- **DNS server (auto-generated)**: `10.255.255.254` (WSL DNS proxy)
- **Search domain**: `nju.edu.cn`
- **Latency to 8.8.8.8**: ~70ms (IP-level ping works)
- **WSL DNS proxy**: Port 80/443 connection refused; port 53 unconfirmed

## Search Engine Availability (Tested May 2026)

| Engine | Accessible? | Notes |
|--------|------------|-------|
| **Bing (cn.bing.com)** | ✅ Yes | Fast, reliable — best choice from this network |
| Baidu | ✅ Yes | User prefers NOT to use (expressed preference) |
| Sogou | Untested | Likely works on CERNET |
| 360 Search | Untested | Likely works on CERNET |
| Google | ❌ No | `curl` returns empty/blank; no HTTP response received |
| DuckDuckGo | ❌ No | TCP connection times out (10s+); IPv4: 185.45.6.103 unreachable |
| Google (direct IP) | ❌ | Even `--resolve` with Google IPs may fail |

## DNS Behavior

- **Python `socket.gethostbyname('google.com')`** → resolves ✅ (returns `142.250.192.142`)
- **`getent hosts google.com`** → resolves ✅
- **`curl https://google.com`** → empty output ❌ (blocked at network level, not DNS)
- **`curl https://cn.bing.com`** → 97KB response ✅ (fully accessible)
- **`nslookup` / `host`** → not installed by default in WSL

**Key insight**: DNS resolution is NOT the bottleneck on this network — the auto-generated `10.255.255.254` proxy forwards to NJU's internal DNS, which can resolve public domains. The blocking happens at the HTTP/TCP layer for specific destinations.

## Recommended DNS Configuration

If DNS were to fail:

```bash
# In /etc/wsl.conf
[network]
generateResolvConf = false

# In /etc/resolv.conf
nameserver 114.114.114.114
nameserver 223.5.5.5
```

114.114.114.114 is the fastest DNS responder in mainland China (operated by China Telecom/UNICOM).
223.5.5.5 is Alibaba DNS (good fallback).

## Web Search Fallback Order

For this user on NJU network:

1. **cn.bing.com** — preferred Chinese-language search engine
2. **Ask user** — if Bing fails, ask what engine they want to use
3. **Proxy** — if the user has a proxy, configure http_proxy/https_proxy

Do NOT default to Baidu — the user explicitly prefers alternatives.
