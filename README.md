# Musinsa K-Fashion Product & Ranking API (MCP Ready)

Extract structured product data from **Musinsa (무신사)** — Korea's largest fashion marketplace — including KRW & approximate USD prices, discount rates, brands, ratings, review counts, stock status, and direct URLs.

## Features
- Search by Korean or English keyword (e.g., `hoodie`, `바람막이`, `leather bag`)
- Sort by popularity, newest, lowest/highest price, highest discount, or review count
- Outputs clean JSON ready for AI agents (Claude, ChatGPT, Cursor) via Apify MCP
- Lightweight Python HTTP runtime (no slow headless browser required)

## Example Output
```json
{
  "goodsNo": 3891234,
  "name": "Essential Heavyweight Hoodie",
  "brand": "MUSINSA STANDARD",
  "priceKrw": 49900,
  "normalPriceKrw": 59900,
  "priceUsdApprox": 35.64,
  "discountRatePct": 17,
  "reviewCount": 4210,
  "reviewScore": 4.9,
  "isSoldOut": false,
  "imageUrl": "https://image.msscdn.net/...",
  "productUrl": "https://www.musinsa.com/products/3891234"
}
```

## Notes for Deployment
- If Musinsa rate-limits datacenter IPs on Apify Cloud, enable Apify Residential Proxy (`apifyProxyCountry: "KR"`) in your `httpx.AsyncClient(proxy=...)` configuration.
- Suggested Apify Store pricing: **Pay-per-result ($0.99 – $1.49 / 1,000 products)**.
