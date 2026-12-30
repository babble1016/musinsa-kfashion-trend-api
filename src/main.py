import asyncio
import httpx
from apify import Actor

MUSINSA_API_V2 = "https://api.musinsa.com/api2/dp/v2/plp/goods"
MUSINSA_API_V1 = "https://api.musinsa.com/api2/dp/v1/plp/goods"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Referer": "https://www.musinsa.com/",
}


async def fetch_musinsa_page(
    client: httpx.AsyncClient,
    endpoint: str,
    keyword: str,
    category: str,
    page: int,
    size: int,
    sort_code: str,
) -> tuple[list[dict], dict]:
    params: dict = {
        "gf": "A",
        "sortCode": sort_code,
        "page": page,
        "size": size,
    }
    if keyword:
        params["caller"] = "SEARCH"
        params["keyword"] = keyword
    else:
        params["caller"] = "CATEGORY"
        params["category"] = category or "001"

    resp = await client.get(endpoint, params=params, headers=HEADERS, timeout=20.0)
    resp.raise_for_status()
    payload = resp.json()
    data = payload.get("data") or {}
    return data.get("list") or [], data.get("pagination") or {}


def normalize_item(item: dict, usd_rate: float) -> dict:
    final_krw = item.get("finalPrice") or item.get("price") or 0
    normal_krw = item.get("normalPrice") or final_krw
    sale_rate = item.get("saleRate") or 0
    raw_score = item.get("reviewScore") or 0
    score_5 = round(raw_score / 20, 2) if raw_score > 5 else raw_score

    return {
        "goodsNo": item.get("goodsNo"),
        "name": item.get("goodsName"),
        "brand": item.get("brandName"),
        "brandId": item.get("brand"),
        "priceKrw": final_krw,
        "normalPriceKrw": normal_krw,
        "priceUsdApprox": round(final_krw / usd_rate, 2) if usd_rate > 0 else None,
        "discountRatePct": sale_rate,
        "reviewCount": item.get("reviewCount") or 0,
        "reviewScoreRaw": raw_score,
        "reviewScore5": score_5,
        "isSoldOut": bool(item.get("isSoldOut", False)),
        "imageUrl": item.get("thumbnail"),
        "productUrl": item.get("goodsLinkUrl") or (
            f"https://www.musinsa.com/products/{item.get('goodsNo')}" if item.get("goodsNo") else None
        ),
    }


async def main() -> None:
    async with Actor:
        actor_input = await Actor.get_input() or {}
        keyword = str(actor_input.get("keyword", "hoodie")).strip()
        category = str(actor_input.get("category", "001")).strip()
        max_items = max(1, min(int(actor_input.get("maxItems", 20)), 100))
        sort_code = str(actor_input.get("sort", "POPULAR")).strip()
        if sort_code == "POPULAR_CATEGORY":
            sort_code = "POPULAR"
        usd_rate = float(actor_input.get("usdRate", 1400))

        Actor.log.info(
            f"Musinsa v3 start: maxItems={max_items}, keyword='{keyword}', category='{category}', sort='{sort_code}'"
        )

        results: list[dict] = []
        page_size = min(max_items, 60)

        async with httpx.AsyncClient(follow_redirects=True) as client:
            for endpoint in (MUSINSA_API_V2, MUSINSA_API_V1):
                page = 1
                results = []
                while len(results) < max_items:
                    raw_items, pagination = await fetch_musinsa_page(
                        client, endpoint, keyword, category, page, page_size, sort_code
                    )
                    Actor.log.info(
                        f"GET {endpoint} page={page} -> items={len(raw_items)}, pagination={pagination}"
                    )
                    if not raw_items:
                        break
                    for raw in raw_items:
                        results.append(normalize_item(raw, usd_rate))
                        if len(results) >= max_items:
                            break
                    if not pagination.get("hasNext", False):
                        break
                    page += 1
                if results:
                    break

        if not results:
            Actor.log.warning("0 items returned from both v2 and v1 endpoints.")
            return

        await Actor.push_data(results)
        Actor.log.info(f"Done. Pushed {len(results)} products.")


if __name__ == "__main__":
    asyncio.run(main())
