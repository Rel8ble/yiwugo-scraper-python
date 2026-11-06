# Yiwugo scraper in Python: export Yiwu market wholesale products, MOQ and price tiers to CSV

Yiwugo (义乌购) scraper API example in Python and Node: get Yiwu International Trade Mart wholesale products, CNY price tiers, MOQ, stock, and the shop, market, floor and booth behind each one, through the [Yiwugo Scraper on Apify](https://apify.com/rel8ble/yiwugo-scraper).

I built this actor; it's a paid tool on Apify ($0.80 per 1,000 results, read from the Apify API on 2026-11-06). This repo is the free example code.

## Quick start

```bash
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>
python example.py --term "hair clip" --term "phone case" --max 50 --max-moq 100
```

This writes `yiwugo_products.csv`, lists the smallest opening orders (first-tier price times MOQ, in CNY and rough USD) and shows how much each product's volume tiers cut the unit price. To try it for free on the saved rows:

```bash
python example.py --from-json sample-output.json
```

## Python

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("rel8ble/yiwugo-scraper").call(run_input={
    "searchTerms": ["hair clip"],
    "maxResultsPerSearch": 50,
    "maxMoq": 100,
})
for p in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(p["shopName"], p.get("priceText"), p.get("moqText"), p.get("market"), p.get("boothNumber"))
```

## Node

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/yiwugo-scraper').call({
    searchTerms: ['hair clip'],
    maxResultsPerSearch: 50,
    uniqueSuppliers: true,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, 'suppliers');
```

## Input

| Field | What it does |
|---|---|
| `searchTerms` | English product keywords or en.yiwugo.com search / shop URLs |
| `maxResultsPerSearch` | Products per keyword (default 50, 0 = everything, 60 per page) |
| `scrapeDetails` | Reads product pages for price tiers, stock, weight, variants, market and booth. Default on |
| `skipAds` | Drops the paid placements at the top of each search. Default on |
| `uniqueSuppliers` | One row per shop: a supplier list instead of a product list |
| `onlyWithPrice` | Keeps only products with a listed price |
| `maxMoq`, `maxPrice` | Upper limits on minimum order and lowest unit price (CNY) |
| `minYearsOnYiwugo` | Keeps only shops that have been on Yiwugo at least this long |

## Output

`sample-output.json` holds 12 real rows from one `hair clip` search on 2026-10-29, cut down to a set of columns. The full row has more: all images, attributes, variants, the Chinese product URL, and the shop's published business contact fields.

```json
{
  "productName": "double love sweet hollow out barrettes women's high-grade updo hair clip shark clip ...",
  "priceText": "CN¥ 0.95 ~ 1.15",
  "moq": 1200,
  "moqUnit": "piece",
  "priceTiers": [
    { "minQuantity": 1200, "price": 1.15, "unit": "piece" },
    { "minQuantity": 6000, "price": 1.05, "unit": "piece" },
    { "minQuantity": 12000, "price": 0.95, "unit": "piece" }
  ],
  "shopName": "Yingmin Accessory Firm",
  "yearsOnYiwugo": 15,
  "market": "International Trade Mart (District 1)",
  "floor": "2 F",
  "boothNumber": "3575"
}
```

## Limits

- Prices are in Chinese yuan as the shops list them, before shipping, export and agent fees. The USD figure in `example.py` uses a fixed rough rate.
- First-tier price times MOQ is a rough opening-order size, not a quote. Ask the shop before you rely on it.
- Product names are Yiwugo's machine English and can read oddly.
- Some products have no listed price; `onlyWithPrice` skips them.

## Price

$0.80 per 1,000 results, product pages included, no start fee, read from the Apify API on 2026-11-06. Prices can change; the [store page](https://apify.com/rel8ble/yiwugo-scraper) has the current one.

Need a custom scraper or a ready dataset? Hire me on Fiverr: https://www.fiverr.com/rel8ble

MIT licensed. Not affiliated with Yiwugo or Yiwu China Commodity City.
