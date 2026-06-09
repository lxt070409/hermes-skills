# Bing Web Search (Restricted-Network Environment)

For environments where Google and DuckDuckGo are blocked (e.g., NJU campus network), use Bing (cn.bing.com) via curl as the primary web search engine.

## Standard Search Pattern

```bash
curl -sL --connect-timeout 10 --max-time 20 \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  "https://cn.bing.com/search?q=<URL_ENCODED_QUERY>" \
  -o /tmp/bing_result.html
```

## HTML Parsing (Extract Results)

Bing search results are in `<li class="b_algo">` elements. Extract titles and snippets:

```python
import re, html as h

with open('/tmp/bing_result.html', 'r', encoding='utf-8', errors='replace') as f:
    text = f.read()

items = re.findall(r'<li class="b_algo"[^>]*>.*?</li>', text, re.DOTALL)
for item in items[:10]:
    # Title
    title_m = re.search(r'<h2[^>]*>.*?<a[^>]*>(.*?)</a>', item, re.DOTALL)
    title = h.unescape(re.sub(r'<[^>]+>', '', title_m.group(1))).strip()
    # Snippet
    snippet_m = re.search(r'<p class="b_lineclamp2">(.*?)</p>', item, re.DOTALL)
    snippet = h.unescape(re.sub(r'<[^>]+>', '', snippet_m.group(1))).strip()
```

## Pitfalls

- **Bing splits on single Chinese characters** — searching for "绝区零 挽昼" may return dictionary results for "绝" instead of game content. Use full query context or phrase matching to mitigate.
- **User-Agent header is required** — Bing returns a stripped/empty page without it.
- **Output may be large (90K+)** — save to file and parse, don't try to read inline.
- **Some results may be hidden** — Bing may display "部分搜索结果未予显示" due to local legal requirements. Check for this message in the HTML.
- **Google and DDG are blocked** on this network — do not attempt them. Bing (cn.bing.com) works reliably.
