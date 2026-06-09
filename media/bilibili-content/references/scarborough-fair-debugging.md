# Session Debugging: 520 Scarborough Fair Piano Cover

Session date: 2026-05-21

## Search Query

Used `keyword = "520限定斯卡布罗集市 钢琴翻弹"` — note the full Chinese title with spaces.

The response structure had multiple result sections, but the `type` key was empty/missing for most. The video content appeared in the last section with the string type representation.

Key: if searching for `section.get("type")` returns empty strings, iterate through ALL sections and check each `data` array for known fields like `bvid`, `title`, `author`.

## Bilibili API quirks

- The search API endpoint accepts GET with URL params
- Chinese characters in the keyword must be URL-encoded before being placed in the URL
- When searching from WSL using Python `urllib`, the raw keyword in `f"https://api.bilibili.com/x/web-interface/search/all/v2?keyword={keyword}"` fails if the keyword contains unencoded spaces/unicode — use `urllib.parse.quote()` first
- The search response `numResults` shows total matches; paginate via `page` param

## Video Info

The found video was `BV13XLC6DEbG` by "看星星的erufu" — 214 views, 35 likes, 180 seconds duration. The description referenced 珂朵莉 and 威廉 (characters from *SukaSuka* / 末日时在做什么). The user sent it as a QQ card message from Bilibili's mini-program.
