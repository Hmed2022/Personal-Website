"""
Fill gaps with Google Maps results via SerpApi
----------------------------------------------
Run AFTER tnMosq.py. Reads tn_mosques.csv, searches Google Maps around every area
where mosques already exist, adds the ones that are missing, and merges duplicates
with the same rules as tnMosq.py.

Keeps only name, coordinates, type and Google place_id (no reviews, ratings or
photos). Every Google row is tagged source = "google".

Outputs (next to this file; all three are kept out of git, see .gitignore):
  tn_raw_google.csv                every Google result kept
  tn_mosques_with_google.csv       merged dataset
  serpapi_cache/                   saved responses, so re-runs don't cost searches

Setup:
  1. Get an API key at serpapi.com
  2. Set it as the environment variable SERPAPI_KEY (don't paste it into this file:
     the file is in git, the variable isn't). In a terminal:  export SERPAPI_KEY=...
  3. Start with MAX_SEARCHES small (e.g. 50) to check results, then raise it

Changes from the first version:
  - governorates come from the outline file (tm.local_governorates), like the other sources,
    instead of "nearest OSM mosque within 10 km"
  - only places whose Google category is a mosque are kept (not "place of worship",
    Islamic centres, shrines, or name-only matches); churches and synagogues are excluded
  - the before/after count compares against the open data merged the same way, so
    "+N" is only what Google added
  - the key is read from the environment only
"""
import os, json, hashlib

import tnMosq as tm          # same folder: reuses the merge + analysis code
import pandas as pd
import requests
from tqdm import tqdm

SERPAPI_KEY = os.environ.get("SERPAPI_KEY", "")
MAX_SEARCHES = 50            # hard budget per run (each page = 1 search)
CELL_DEG = 0.08              # grid cell size (~8-9 km)
ZOOM = 14                    # map zoom used for each search
QUERIES = ["mosquée", "جامع"]  # French + Arabic catch different listings
MAX_PAGES = 3                # 20 results per page; dense cells get more pages
CACHE_DIR = "serpapi_cache"

MOSQUE_TYPE_WORDS = ("mosqu", "مسجد", "جامع")   # Google category must say mosque
OTHER_FAITH_WORDS = tm.OTHER_FAITHS + ("église", "eglise", "synagogue", "كنيسة", "كنيس", "chapelle", "ghriba", "غريبة")


def cell_centres(df):
    """Grid cells that already contain at least one known mosque, busiest first."""
    cells = ((df.lat // CELL_DEG).astype(int).astype(str) + "_" +
             (df.lon // CELL_DEG).astype(int).astype(str))
    counts = cells.value_counts()
    out = []
    for key, n in counts.items():
        i, j = map(int, key.split("_"))
        out.append(((i + 0.5) * CELL_DEG, (j + 0.5) * CELL_DEG, n))
    return out


def serp(params):
    os.makedirs(CACHE_DIR, exist_ok=True)
    key = hashlib.md5(json.dumps(params, sort_keys=True).encode()).hexdigest()
    path = os.path.join(CACHE_DIR, key + ".json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f), True
    r = requests.get("https://serpapi.com/search.json",
                     params={**params, "api_key": SERPAPI_KEY}, timeout=60)
    r.raise_for_status()
    data = r.json()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    return data, False


def is_mosque(item):
    """Only places Google itself categorises as a mosque. Not generic places of worship,
    Islamic centres, shrines or schools, and not places that merely have "mosque" in their name."""
    cats = " ".join([str(item.get("type") or "")] + [str(t) for t in (item.get("types") or [])]).lower()
    if any(w in cats for w in OTHER_FAITH_WORDS):
        return False
    return any(w in cats for w in MOSQUE_TYPE_WORDS)


def fetch_google(df):
    rows, used = {}, 0
    cells = cell_centres(df)
    print(f"{len(cells)} grid cells with known mosques; budget {MAX_SEARCHES} searches")
    bar = tqdm(total=MAX_SEARCHES, desc="SerpApi searches")
    for lat, lon, _ in cells:
        for q in QUERIES:
            for page in range(MAX_PAGES):
                if used >= MAX_SEARCHES:
                    bar.close()
                    return pd.DataFrame(rows.values()), used
                params = {"engine": "google_maps", "type": "search", "q": q, "hl": "fr",
                          "ll": f"@{lat:.5f},{lon:.5f},{ZOOM}z", "start": page * 20}
                try:
                    data, cached = serp(params)
                except requests.HTTPError as e:
                    tqdm.write(f"  SerpApi error: {e}")
                    bar.close()
                    return pd.DataFrame(rows.values()), used
                if not cached:
                    used += 1
                    bar.update(1)
                results = data.get("local_results") or []
                for it in results:
                    g = it.get("gps_coordinates") or {}
                    pid = it.get("place_id") or it.get("data_id")
                    if not pid or "latitude" not in g or not is_mosque(it):
                        continue
                    name = it.get("title")
                    arabic = bool(name) and any("؀" <= c <= "ۿ" for c in name)
                    rows[pid] = {
                        "source": "google", "source_id": pid, "match_type": "category",
                        "name": name,
                        "name_ar": name if arabic else None,
                        "name_fr": None if arabic else name,
                        "lat": g["latitude"], "lon": g["longitude"],
                        "category": it.get("type"),
                        "url": f"https://www.google.com/maps/place/?q=place_id:{pid}",
                    }
                if len(results) < 20:   # no more pages here
                    break
    bar.close()
    return pd.DataFrame(rows.values()), used


DERIVED = ["mosque_id", "target_bearing", "deviation_deg", "orientation_reliable", "nearest_m",
           "nearest_name", "sources", "n_sources", "n_records", "member_ids"]


def main():
    if not SERPAPI_KEY:
        raise SystemExit("Set your SerpApi key first:  export SERPAPI_KEY=...  (then run again)")
    base = pd.read_csv("tn_mosques.csv", encoding="utf-8-sig")
    g, used = fetch_google(base)
    print(f"  {used} new searches used, {len(g)} Google mosques kept")
    if g.empty:
        return
    # governorate from the outline file, like the other sources; drops anything outside Tunisia
    g = tm.assign_governorate(g, tm.local_governorates(), base)
    g.to_csv("tn_raw_google.csv", index=False, encoding="utf-8-sig")

    # merge with the existing dataset (remember which open sources each mosque had)
    prev_sources = dict(zip(base.source_id.astype(str), base.sources))
    base = base.drop(columns=DERIVED, errors="ignore")
    tm.SOURCE_RANK["google"] = 3          # open data wins when both have the mosque

    # the open data merged on its own with the same rules: the fair "before" number
    before, _ = tm.merge_duplicates(base.copy())

    df, groups = tm.merge_duplicates(pd.concat([base, g], ignore_index=True))

    def all_sources(member_ids):
        out = set()
        for m in str(member_ids).split("|"):
            src, sid = m.split(":", 1)
            out |= {"google"} if src == "google" else set(str(prev_sources.get(sid, src)).split("|"))
        return "|".join(sorted(out, key=lambda x: {"osm": 0, "overture": 1, "foursquare": 2}.get(x, 3)))

    df["sources"] = df.member_ids.map(all_sources)
    df["n_sources"] = df.sources.str.count(r"\|") + 1
    df = tm.add_nearest(tm.add_orientation(df))
    df.insert(0, "mosque_id", range(1, len(df) + 1))
    df.to_csv("tn_mosques_with_google.csv", index=False, encoding="utf-8-sig")

    only_google = df.sources.eq("google").sum()
    print(f"\nOpen data: {len(before)}  →  with Google: {len(df)}  "
          f"(+{len(df) - len(before)}; {only_google} found only on Google)")
    print(df.groupby("governorate").size().sort_values(ascending=False).to_string())


if __name__ == "__main__":
    main()
