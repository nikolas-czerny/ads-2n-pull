from __future__ import annotations

import csv
import io
import os
import re
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse, parse_qs

import os
import random
import time
from urllib.parse import urljoin, urlparse, parse_qs

import requests
from flask import jsonify, request, Response

from . import linkedin_blueprint


LINKEDIN_API_BASE = "https://api.linkedin.com"

GENERIC_COMPANY_WORDS = {
    "systems", "system", "technology", "technologies", "group", "company",
    "solutions", "global", "international", "inc", "ltd", "limited",
    "gmbh", "bv", "b", "v", "se", "sro", "s", "r", "o", "plc", "llc",
    "corp", "corporation", "ag", "sa", "oy", "ab", "as", "co", "the",
}

LINKEDIN_MAX_PAGES = int(os.getenv("LINKEDIN_MAX_PAGES", "2"))
LINKEDIN_DELAY_SECONDS = float(os.getenv("LINKEDIN_DELAY_SECONDS", "4.0"))
LINKEDIN_429_SLEEP_SECONDS = int(os.getenv("LINKEDIN_429_SLEEP_SECONDS", "70"))
LINKEDIN_MAX_RETRIES = int(os.getenv("LINKEDIN_MAX_RETRIES", "3"))

def linkedin_get_json(url, headers, params):
    for attempt in range(LINKEDIN_MAX_RETRIES + 1):
        res = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=30,
        )

        if res.status_code == 429:
            if attempt >= LINKEDIN_MAX_RETRIES:
                raise RuntimeError(
                    f"LinkedIn API failed after retries: {res.status_code} {res.text[:1000]}"
                )

            sleep_for = LINKEDIN_429_SLEEP_SECONDS + random.uniform(0, 5)
            print(f"LinkedIn 429 rate limit. Sleeping {sleep_for:.1f}s before retry...")
            time.sleep(sleep_for)
            continue

        if not res.ok:
            raise RuntimeError(
                f"LinkedIn API failed: {res.status_code} {res.text[:1000]}"
            )

        return res.json()

    raise RuntimeError("LinkedIn API failed unexpectedly.")

def parse_csv_list(value):
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]
    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]
    return []


def ms_to_date(value):
    if not value:
        return ""
    try:
        return datetime.fromtimestamp(int(value) / 1000, tz=timezone.utc).date().isoformat()
    except Exception:
        return ""


def validate_payload(data):
    if not isinstance(data, dict):
        raise ValueError("Request body must be JSON.")

    competitors = parse_csv_list(data.get("competitors"))
    countries = [x.upper() for x in parse_csv_list(data.get("countries"))]

    if not competitors:
        raise ValueError("At least one competitor is required.")

    if not countries:
        raise ValueError("At least one country is required.")

    output_format = data.get("output_format", "json")
    match_mode = data.get("match_mode", "likely_competitor_only")

    if match_mode not in ["likely_competitor_only", "all_matches", "keyword_mentions_only"]:
        raise ValueError("Invalid match_mode.")

    return {
        "competitors": competitors,
        "countries": countries,
        "date_from": data.get("date_from"),
        "date_to": data.get("date_to"),
        "output_format": output_format,
        "fields": data.get("fields") or ["summary", "details"],
        "match_mode": match_mode,

        # Token comes from frontend input. Env fallback is intentionally not required.
        "token": data.get("token") or data.get("access_token") or "",
    }


def extract_country_percentages(ad_stats):
    rows = []

    for item in ad_stats.get("impressionsDistributionByCountry") or []:
        country_urn = item.get("country", "")
        country = country_urn.split(":")[-1] if country_urn else ""
        rows.append({
            "country": country,
            "impression_percentage": item.get("impressionPercentage"),
        })

    return rows


def normalize_match_text(value):
    value = str(value or "").lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def competitor_tokens(competitor):
    normalized = normalize_match_text(competitor)
    tokens = normalized.split()

    important = []
    for token in tokens:
        if token in GENERIC_COMPANY_WORDS:
            continue

        # keep short brand tokens like 2n, but ignore very generic 1-char leftovers
        if len(token) < 2:
            continue

        important.append(token)

    return important


def contains_competitor_name(text, competitor):
    normalized_text = normalize_match_text(text)
    normalized_competitor = normalize_match_text(competitor)

    if not normalized_text or not normalized_competitor:
        return False

    # Phrase match with word boundaries, not raw substring. Avoid matching "IT" inside "security".
    if f" {normalized_competitor} " in f" {normalized_text} ":
        return True

    text_tokens = set(normalized_text.split())
    tokens = competitor_tokens(competitor)

    if not tokens:
        return False

    # One-word brands: Hikvision, Dahua, Paxton, 2N
    if len(tokens) == 1:
        return tokens[0] in text_tokens

    # Multi-word brands: Salto Systems -> require all non-generic tokens.
    # This is flexible enough for "Salto Systems Ltd" but stricter than random keyword mentions.
    return all(token in text_tokens for token in tokens)


def classify_linkedin_match(ad):
    competitor = ad.get("competitor_input", "")
    advertiser_name = ad.get("advertiser_name", "")
    ad_payer = ad.get("ad_payer", "")

    if contains_competitor_name(advertiser_name, competitor):
        ad["match_type"] = "advertiser_name_contains"
        ad["is_likely_competitor_ad"] = True
        ad["include_in_competitor_report"] = True

    elif contains_competitor_name(ad_payer, competitor):
        ad["match_type"] = "ad_payer_contains"
        ad["is_likely_competitor_ad"] = True
        ad["include_in_competitor_report"] = True

    else:
        ad["match_type"] = "keyword_match_only"
        ad["is_likely_competitor_ad"] = False
        ad["include_in_competitor_report"] = False

    if ad["is_likely_competitor_ad"]:
        ad["data_warning"] = "Included because advertiser_name or ad_payer contains the searched company name."
    else:
        ad["data_warning"] = "Excluded by default: keyword appeared somewhere in the LinkedIn result, but advertiser_name/ad_payer did not match the searched company."

    return ad


def to_int(value):
    try:
        return int(value or 0)
    except Exception:
        return 0


def flatten_linkedin_ad(element, competitor_input):
    details = element.get("details") or {}
    advertiser = details.get("advertiser") or {}
    stats = details.get("adStatistics") or {}
    total_impressions = stats.get("totalImpressions") or {}

    ad = {
        "source": "LinkedIn",
        "competitor_input": competitor_input,
        "ad_url": element.get("adUrl", ""),
        "is_restricted": element.get("isRestricted"),
        "advertiser_name": advertiser.get("advertiserName", ""),
        "ad_payer": advertiser.get("adPayer", ""),
        "advertiser_url": advertiser.get("advertiserUrl", ""),
        "first_impression_at": ms_to_date(stats.get("firstImpressionAt")),
        "latest_impression_at": ms_to_date(stats.get("latestImpressionAt")),
        "impressions_from": total_impressions.get("from", ""),
        "impressions_to": total_impressions.get("to", ""),
        "metric_note": "LinkedIn: estimated impressions range, not unique reach.",
        "raw": element,
    }

    return classify_linkedin_match(ad)


def linkedin_headers(token):
    return {
        "Authorization": f"Bearer {token}",
        "LinkedIn-Version": "202503",
        "X-RestLi-Protocol-Version": "2.0.0",
    }


def fetch_linkedin_ads_for_competitor(token, competitor, max_pages=None, count=25):
    headers = linkedin_headers(token)
    all_ads = []

    if max_pages is None:
        max_pages = LINKEDIN_MAX_PAGES

    count = min(int(count), 25)

    params = {
        "q": "criteria",
        "keyword": competitor,
        "count": count,
        "start": 0,
    }

    for page_index in range(max_pages):
        data = linkedin_get_json(
            f"{LINKEDIN_API_BASE}/rest/adLibrary",
            headers=headers,
            params=params,
        )

        for element in data.get("elements", []):
            all_ads.append(flatten_linkedin_ad(element, competitor))

        next_link = None

        for link in (data.get("paging") or {}).get("links", []):
            if link.get("rel") == "next":
                next_link = link.get("href")
                break

        if not next_link:
            break

        next_url = urljoin(LINKEDIN_API_BASE, next_link)
        parsed = urlparse(next_url)
        parsed_params = parse_qs(parsed.query)

        params = {
            key: values[0]
            for key, values in parsed_params.items()
            if values
        }

        params["count"] = min(int(params.get("count", count)), 25)

        # Important: do not hammer LinkedIn between pages
        time.sleep(LINKEDIN_DELAY_SECONDS + random.uniform(0, 1.5))

    return all_ads


def filter_ads_by_countries(ads, countries):
    if not countries:
        return ads

    wanted = set(countries)
    filtered = []

    for ad in ads:
        stats = (ad.get("raw") or {}).get("details", {}).get("adStatistics", {})
        country_rows = extract_country_percentages(stats)
        matched_countries = [row["country"] for row in country_rows if row["country"] in wanted]

        if matched_countries:
            ad["matched_countries"] = ", ".join(matched_countries)
            filtered.append(ad)

    return filtered


def filter_ads_by_match_mode(ads, match_mode):
    if match_mode == "all_matches":
        return ads

    if match_mode == "keyword_mentions_only":
        return [ad for ad in ads if not ad.get("is_likely_competitor_ad")]

    # default: likely_competitor_only
    return [ad for ad in ads if ad.get("is_likely_competitor_ad")]


def build_summary(ads):
    summary = {}

    for ad in ads:
        key = (
            ad.get("competitor_input", ""),
            ad.get("advertiser_name", ""),
            ad.get("ad_payer", ""),
            ad.get("match_type", ""),
        )

        if key not in summary:
            summary[key] = {
                "source": "LinkedIn",
                "competitor_input": ad.get("competitor_input", ""),
                "advertiser_name": ad.get("advertiser_name", ""),
                "ad_payer": ad.get("ad_payer", ""),
                "match_type": ad.get("match_type", ""),
                "is_likely_competitor_ad": ad.get("is_likely_competitor_ad", False),
                "total_ads": 0,
                "estimated_impressions_from": 0,
                "estimated_impressions_to": 0,
                "metric_note": "LinkedIn: estimated impressions range, not unique reach.",
            }

        summary[key]["total_ads"] += 1
        summary[key]["estimated_impressions_from"] += to_int(ad.get("impressions_from"))
        summary[key]["estimated_impressions_to"] += to_int(ad.get("impressions_to"))

    return list(summary.values())


def make_csv_response(rows, filename="linkedin_ads_export.csv"):
    output = io.StringIO()

    fieldnames = [
        "source",
        "competitor_input",
        "match_type",
        "is_likely_competitor_ad",
        "include_in_competitor_report",
        "matched_countries",
        "advertiser_name",
        "ad_payer",
        "advertiser_url",
        "ad_url",
        "is_restricted",
        "first_impression_at",
        "latest_impression_at",
        "impressions_from",
        "impressions_to",
        "metric_note",
        "data_warning",
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()

    for row in rows:
        writer.writerow({key: "" if row.get(key) is None else row.get(key, "") for key in fieldnames})

    csv_data = output.getvalue()
    output.close()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


@linkedin_blueprint.post("/get_data")
def get_linkedin_data():
    try:
        payload = validate_payload(request.get_json(force=True))

        if not payload["token"]:
            raise ValueError("LinkedIn access token is missing. Paste it into the LinkedIn token input.")

        ads = []

        for index, competitor in enumerate(payload["competitors"]):
            print(f"LinkedIn pull {index + 1}/{len(payload['competitors'])}: {competitor}")

            ads.extend(
                fetch_linkedin_ads_for_competitor(
                    payload["token"],
                    competitor,
                    max_pages=LINKEDIN_MAX_PAGES,
                    count=25,
                )
            )

            # Pause between competitors too
            if index < len(payload["competitors"]) - 1:
                time.sleep(LINKEDIN_DELAY_SECONDS + random.uniform(0, 2))

        raw_keyword_matches_count = len(ads)

        ads = filter_ads_by_countries(ads, payload["countries"])

        after_country_filter_count = len(ads)
        likely_competitor_count = sum(1 for ad in ads if ad.get("is_likely_competitor_ad"))
        keyword_only_count = sum(1 for ad in ads if not ad.get("is_likely_competitor_ad"))

        ads = filter_ads_by_match_mode(ads, payload["match_mode"])
        summary = build_summary(ads)

        if payload["output_format"] == "csv":
            filename = f"linkedin_ads_{payload.get('date_from')}_to_{payload.get('date_to')}.csv"
            return make_csv_response(ads, filename)

        return jsonify({
            "ok": True,
            "input": {
                "competitors": payload["competitors"],
                "countries": payload["countries"],
                "date_from": payload["date_from"],
                "date_to": payload["date_to"],
                "output_format": payload["output_format"],
                "match_mode": payload["match_mode"],
            },
            "counts": {
                "raw_keyword_matches": raw_keyword_matches_count,
                "after_country_filter": after_country_filter_count,
                "likely_competitor_ads_before_match_mode": likely_competitor_count,
                "keyword_only_ads_before_match_mode": keyword_only_count,
                "detail_rows": len(ads),
                "summary_rows": len(summary),
            },
            "data": {
                "summary": summary,
                "details": ads,
            },
        })

    except ValueError as e:
        return jsonify({
            "ok": False,
            "error": str(e),
        }), 400

    except Exception as e:
        return jsonify({
            "ok": False,
            "error": "LinkedIn pull failed.",
            "detail": str(e),
        }), 500
