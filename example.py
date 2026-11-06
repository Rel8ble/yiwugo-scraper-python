"""Export Yiwu market wholesale products from Yiwugo to CSV and compare price tiers.

Usage:
  python example.py --term "hair clip" --term "phone case" --max 50
  python example.py --from-json sample-output.json
"""
import argparse
import csv
import json
import os
import sys

COLUMNS = ["searchTerm", "productName", "priceMin", "priceMax", "currency", "moq", "moqUnit",
           "shopName", "yearsOnYiwugo", "market", "floor", "boothNumber", "productUrl"]
CNY_PER_USD = 7.1  # rough; set your own rate


def fetch(args):
    from apify_client import ApifyClient

    client = ApifyClient(os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>"))
    run_input = {
        "searchTerms": args.term,
        "maxResultsPerSearch": args.max,
        "onlyWithPrice": True,
    }
    if args.max_moq:
        run_input["maxMoq"] = args.max_moq
    run = client.actor("rel8ble/yiwugo-scraper").call(run_input=run_input)
    return list(client.dataset(run["defaultDatasetId"]).iterate_items())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--term", action="append", default=[], help="English product keyword, repeatable")
    p.add_argument("--max", type=int, default=50, help="products per keyword")
    p.add_argument("--max-moq", type=int, help="skip products with a higher minimum order")
    p.add_argument("--from-json", help="read saved results instead of calling the actor")
    args = p.parse_args()

    if args.from_json:
        with open(args.from_json, encoding="utf-8") as f:
            rows = json.load(f)
    else:
        if not args.term:
            p.error("give --term or --from-json")
        rows = fetch(args)

    with open("yiwugo_products.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} products -> yiwugo_products.csv")

    # Smallest opening order: first-tier unit price (the price at the MOQ) x MOQ.
    priced = [r for r in rows if r.get("priceMax") and r.get("moq")]
    priced.sort(key=lambda r: r["priceMax"] * r["moq"])
    print(f"\nSmallest opening orders ({len(priced)} priced products):")
    for r in priced[:8]:
        cny = r["priceMax"] * r["moq"]
        print(f"  CN¥ {cny:>9,.2f} (~${cny / CNY_PER_USD:,.2f})  {r['moq']} {r.get('moqUnit')}  "
              f"{r['shopName']}: {r['productName'][:60]}")

    # How much the top volume tier saves per unit versus the first tier.
    print("\nVolume discounts (first tier -> top tier):")
    for r in rows:
        tiers = r.get("priceTiers") or []
        if len(tiers) < 2:
            continue
        first, last = tiers[0], tiers[-1]
        cut = (first["price"] - last["price"]) / first["price"] * 100
        print(f"  -{cut:4.1f}%  {first['price']} -> {last['price']} CNY at {last['minQuantity']:,} "
              f"{last.get('unit')}  {r['shopName']}")


if __name__ == "__main__":
    main()
