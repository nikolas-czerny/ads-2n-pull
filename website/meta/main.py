import os
import csv
import io

import requests
from flask import jsonify, request, Response

from . import meta

META_ADS_ARCHIVE_URL = os.getenv(
    "META_ADS_ARCHIVE_URL",
    "https://graph.facebook.com/v19.0/ads_archive"
)

META_REQUIRED_FIELDS = [
    "id",
    "page_name",
]

META_ALLOWED_FIELDS = {
    "id",
    "page_name",
    "page_id",
    "ad_creative_bodies",
    "ad_creative_link_titles",
    "ad_creative_link_captions",
    "ad_snapshot_url",
    "ad_delivery_start_time",
    "ad_delivery_stop_time",
    "impressions",
    "spend",
    "currency",
    "publisher_platforms",
    "demographic_distribution",
    "region_distribution",
    "languages",
    "bylines",
}


def build_meta_fields(selected_fields):
    selected_fields = selected_fields or []

    output = []

    for field in META_REQUIRED_FIELDS:
        output.append(field)

    for field in selected_fields:
        if field in META_ALLOWED_FIELDS:
            output.append(field)

    return list(dict.fromkeys(output))

DEFAULT_META_FIELDS = [
    "id",
    "page_id",
    "page_name",
    "ad_snapshot_url",
    "ad_delivery_start_time",
    "ad_delivery_stop_time",
    "publisher_platforms",

    # exposure metrics when available
    "impressions",
    "eu_total_reach",
]


@meta.post("/get_data")
def get_data():
    payload = request.get_json(force=True) or {}

    token = payload.get("access_token") or payload.get("token")
    competitors = payload.get("competitors") or []
    countries = payload.get("countries") or []
    date_from = payload.get("date_from")
    date_to = payload.get("date_to")
    ad_status = payload.get("ad_status", "ALL")
    fields = build_meta_fields(payload.get("fields") or [])
    output_format = payload.get("output_format", "json")

    if not token:
        return jsonify({"ok": False, "error": "Missing Meta token."}), 400

    if not competitors:
        return jsonify({"ok": False, "error": "Missing competitors."}), 400

    if not countries:
        return jsonify({"ok": False, "error": "Missing countries."}), 400

    all_rows = []

    for competitor in competitors:
        for country in countries:
            try:
                rows = pull_data(
                    token=token,
                    search_term=competitor,
                    country=country,
                    date_from=date_from,
                    date_to=date_to,
                    ad_status=ad_status,
                    fields=fields,
                )

                for row in rows:
                    row["source"] = "Meta"
                    row["competitor"] = competitor
                    row["country"] = country
                    row["ad_status_requested"] = ad_status

                all_rows.extend(rows)

            except Exception as e:
                all_rows.append({
                    "source": "Meta",
                    "competitor": competitor,
                    "country": country,
                    "error": str(e),
                })

    summary = build_meta_summary(all_rows)
    annotate_meta_rows(all_rows, summary)

    return jsonify({
        "ok": True,
        "counts": {
            "detail_rows": len(all_rows),
        },
        "data": {
            "details": all_rows,
        },
    })


def pull_data(token, search_term, country, date_from, date_to, ad_status, fields):
    meta_fields = fields
    if isinstance(meta_fields, list):
        meta_fields = ",".join(meta_fields)
    params = {
        "search_terms": search_term,
        "ad_reached_countries": f"['{country}']",
        "ad_delivery_date_min": date_from,
        "ad_delivery_date_max": date_to,
        "ad_active_status": ad_status,
        "ad_type": "ALL",
        "fields": meta_fields,
        "limit": 100,
        "access_token": token,
    }

    results = []
    after = None

    while True:
        if after:
            params["after"] = after

        response = requests.get(META_ADS_ARCHIVE_URL, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()
        batch = data.get("data", [])
        results.extend(batch)

        after = data.get("paging", {}).get("cursors", {}).get("after")
        if not after or not batch:
            break

    return results

def to_int(value):
    if value is None or value == "":
        return 0

    try:
        return int(value)
    except Exception:
        return 0


def get_metric_bound(row, field_name, bound_name):
    value = row.get(field_name)

    if isinstance(value, dict):
        return to_int(
            value.get(bound_name)
            or value.get(f"{bound_name}_bound")
            or value.get(f"{bound_name}Bound")
        )

    return 0


def build_meta_summary(rows):
    summary = {}

    for row in rows:
        if row.get("error"):
            continue

        key = (
            row.get("competitor", ""),
            row.get("country", ""),
            row.get("page_name", ""),
        )

        if key not in summary:
            summary[key] = {
                "source": "Meta",
                "competitor": row.get("competitor", ""),
                "country": row.get("country", ""),
                "page_name": row.get("page_name", ""),

                "total_ads": 0,
                "estimated_impressions_from": 0,
                "estimated_impressions_to": 0,
                "estimated_reach": 0,

                "metric_note": "Meta: reach/impressions are available only when returned by the Ad Library API.",
            }

        summary[key]["total_ads"] += 1

        summary[key]["estimated_impressions_from"] += get_metric_bound(row, "impressions", "lower_bound")
        summary[key]["estimated_impressions_to"] += get_metric_bound(row, "impressions", "upper_bound")

        summary[key]["estimated_reach"] += to_int(row.get("eu_total_reach"))

    return list(summary.values())


def annotate_meta_rows(rows, summary_rows):
    lookup = {
        (
            item.get("competitor", ""),
            item.get("country", ""),
            item.get("page_name", ""),
        ): item
        for item in summary_rows
    }

    for row in rows:
        key = (
            row.get("competitor", ""),
            row.get("country", ""),
            row.get("page_name", ""),
        )

        summary = lookup.get(key, {})

        row["total_ads_for_group"] = summary.get("total_ads", "")
        row["group_estimated_impressions_from"] = summary.get("estimated_impressions_from", "")
        row["group_estimated_impressions_to"] = summary.get("estimated_impressions_to", "")
        row["group_estimated_reach"] = summary.get("estimated_reach", "")
        row["metric_note"] = summary.get(
            "metric_note",
            "Meta: reach/impressions are available only when returned by the Ad Library API."
        )


def make_meta_csv_response(rows, filename="meta_ads_export.csv"):
    output = io.StringIO()

    fieldnames = [
        "source",
        "competitor",
        "country",
        "page_id",
        "page_name",
        "id",
        "ad_snapshot_url",
        "ad_delivery_start_time",
        "ad_delivery_stop_time",
        "publisher_platforms",

        "impressions",
        "eu_total_reach",

        "total_ads_for_group",
        "group_estimated_impressions_from",
        "group_estimated_impressions_to",
        "group_estimated_reach",
        "metric_note",

        "ad_status_requested",
        "error",
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()

    for row in rows:
        clean_row = {}

        for key in fieldnames:
            value = row.get(key, "")

            if isinstance(value, (dict, list)):
                value = str(value)

            if value is None:
                value = ""

            clean_row[key] = value

        writer.writerow(clean_row)

    csv_data = output.getvalue()
    output.close()

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )