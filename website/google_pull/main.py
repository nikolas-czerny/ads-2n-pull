# Google Ads Transparency Center pull endpoint
from __future__ import annotations

import csv
import io
import json
import re
from datetime import datetime

from flask import jsonify, request, Response

from . import google_auth

try:
    from google.cloud import bigquery
except Exception:
    bigquery = None


ALLOWED_COUNTRY_RE = re.compile(r"^[A-Z]{2}$")


def parse_csv_list(value):
    if isinstance(value, list):
        return [str(x).strip() for x in value if str(x).strip()]

    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]

    return []


def validate_date(value, field_name):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except Exception:
        raise ValueError(f"{field_name} must be YYYY-MM-DD")


def validate_payload(data):
    if not isinstance(data, dict):
        raise ValueError("Request body must be JSON.")

    competitors = parse_csv_list(data.get("competitors"))
    countries = [x.upper() for x in parse_csv_list(data.get("countries"))]

    if not competitors:
        raise ValueError("At least one competitor is required.")

    if not countries:
        raise ValueError("At least one country is required.")

    if len(competitors) > 50:
        raise ValueError("Too many competitors. Max 50 for one pull.")

    if len(countries) > 60:
        raise ValueError("Too many countries. Max 60 for one pull.")

    for country in countries:
        if not ALLOWED_COUNTRY_RE.match(country):
            raise ValueError(f"Invalid country code: {country}")

    date_from = validate_date(data.get("date_from"), "date_from")
    date_to = validate_date(data.get("date_to"), "date_to")

    if date_from > date_to:
        raise ValueError("date_from cannot be after date_to.")

    output_format = data.get("output_format", "json")
    if output_format not in ["json", "csv", "excel"]:
        raise ValueError("Invalid output_format.")

    fields = data.get("fields") or ["summary", "surface_summary", "details"]

    return {
        "competitors": competitors,
        "countries": countries,
        "date_from": date_from.isoformat(),
        "date_to": date_to.isoformat(),
        "output_format": output_format,
        "fields": fields,
        "ad_status": data.get("ad_status", "ALL"),
    }


@google_auth.post("/pull")
def google_ads_pull():
    try:
        payload = validate_payload(request.get_json(force=True))

        if payload["output_format"] == "csv":
            rows = run_google_ads_csv_query(payload)

            filename = (
                f"google_ads_"
                f"{payload['date_from']}_to_{payload['date_to']}.csv"
            )

            return make_csv_response(rows, filename)

        data = run_google_ads_query(payload)

        return jsonify({
            "ok": True,
            "input": payload,
            "counts": {
                "summary_rows": len(data["summary"]),
                "surface_summary_rows": len(data["surface_summary"]),
                "detail_rows": len(data["details"]),
            },
            "data": data,
        })

    except ValueError as e:
        return jsonify({
            "ok": False,
            "error": str(e),
        }), 400

    except Exception as e:
        return jsonify({
            "ok": False,
            "error": "Google Ads pull failed.",
            "detail": str(e),
        }), 500


def run_google_ads_query(payload):
    if bigquery is None:
        raise RuntimeError(
            "google-cloud-bigquery is not installed. Run: python -m pip install google-cloud-bigquery"
        )

    client = bigquery.Client()

    sql = """
    WITH competitors AS (
      SELECT
        competitor,
        LOWER(competitor) AS term
      FROM UNNEST(@competitors) AS competitor
    ),
    countries AS (
      SELECT country
      FROM UNNEST(@countries) AS country
    ),
    base AS (
      SELECT
        'Google' AS source,
        CONCAT(
          CAST(EXTRACT(YEAR FROM @date_from) AS STRING),
          '_Q',
          CAST(EXTRACT(QUARTER FROM @date_from) AS STRING)
        ) AS quarter,
        c.competitor,
        r.region_code AS country,
        advertiser_id,
        advertiser_disclosed_name,
        advertiser_legal_name,
        advertiser_location,
        creative_id,
        creative_page_url,
        ad_format_type,
        topic,
        SAFE_CAST(r.first_shown AS DATE) AS first_shown,
        SAFE_CAST(r.last_shown AS DATE) AS last_shown,
        COALESCE(r.times_shown_lower_bound, 0) AS times_shown_lower_bound,
        COALESCE(r.times_shown_upper_bound, 0) AS times_shown_upper_bound,
        r.surface_serving_stats.surface_serving_stats AS surface_stats
      FROM `bigquery-public-data.google_ads_transparency_center.creative_stats`,
      UNNEST(region_stats) AS r
      JOIN competitors c
        ON LOWER(advertiser_disclosed_name) LIKE CONCAT('%', c.term, '%')
        OR LOWER(advertiser_legal_name) LIKE CONCAT('%', c.term, '%')
      JOIN countries co
        ON r.region_code = co.country
      WHERE SAFE_CAST(r.first_shown AS DATE) <= @date_to
      AND (
        SAFE_CAST(r.last_shown AS DATE) >= @date_from
        OR r.last_shown IS NULL
        OR r.last_shown = ''
      )
    ),
    summary AS (
  SELECT
    source,
    quarter,
    competitor,
    country,

    COUNT(DISTINCT creative_id) AS total_ads,
    COUNT(DISTINCT creative_id) AS unique_ads,

    COUNT(DISTINCT advertiser_id) AS advertiser_entities,

    SUM(times_shown_lower_bound) AS estimated_impressions_from,
    SUM(times_shown_upper_bound) AS estimated_impressions_to,

    SUM(times_shown_lower_bound) AS times_shown_lower_bound,
    SUM(times_shown_upper_bound) AS times_shown_upper_bound,

    MIN(first_shown) AS first_seen,
    MAX(last_shown) AS last_seen,

    'Google: estimated times shown / impressions range, not unique reach.' AS metric_note
  FROM base
  GROUP BY source, quarter, competitor, country
),
    surface_summary AS (
      SELECT
        b.source,
        b.quarter,
        b.competitor,
        b.country,
        s.surface,
        COUNT(DISTINCT b.creative_id) AS unique_ads,
        SUM(COALESCE(s.times_shown_lower_bound, 0)) AS surface_times_shown_lower_bound,
        SUM(COALESCE(s.times_shown_upper_bound, 0)) AS surface_times_shown_upper_bound
      FROM base b
      LEFT JOIN UNNEST(b.surface_stats) AS s
      ON TRUE
      GROUP BY b.source, b.quarter, b.competitor, b.country, s.surface
    )

    SELECT
      'summary' AS row_type,
      TO_JSON_STRING(summary) AS row_json
    FROM summary

    UNION ALL

    SELECT
      'surface_summary' AS row_type,
      TO_JSON_STRING(surface_summary) AS row_json
    FROM surface_summary

    UNION ALL

    SELECT
      'detail' AS row_type,
      TO_JSON_STRING(base) AS row_json
    FROM base
    LIMIT 5000
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ArrayQueryParameter("competitors", "STRING", payload["competitors"]),
            bigquery.ArrayQueryParameter("countries", "STRING", payload["countries"]),
            bigquery.ScalarQueryParameter("date_from", "DATE", payload["date_from"]),
            bigquery.ScalarQueryParameter("date_to", "DATE", payload["date_to"]),
        ]
    )

    query_job = client.query(sql, job_config=job_config)

    data = {
        "summary": [],
        "surface_summary": [],
        "details": [],
    }

    for row in query_job.result():
        parsed = json.loads(row["row_json"])

        if row["row_type"] == "summary":
            data["summary"].append(parsed)

        elif row["row_type"] == "surface_summary":
            data["surface_summary"].append(parsed)

        elif row["row_type"] == "detail":
            data["details"].append(parsed)

    return data

def run_google_ads_csv_query(payload):
    if bigquery is None:
        raise RuntimeError(
            "google-cloud-bigquery is not installed. Run: python -m pip install google-cloud-bigquery"
        )

    client = bigquery.Client()

    sql = """
    WITH competitors AS (
      SELECT
        competitor,
        LOWER(competitor) AS term
      FROM UNNEST(@competitors) AS competitor
    ),
    countries AS (
      SELECT country
      FROM UNNEST(@countries) AS country
    ),
    base AS (
      SELECT
        'Google' AS source,
        CONCAT(
          CAST(EXTRACT(YEAR FROM @date_from) AS STRING),
          '_Q',
          CAST(EXTRACT(QUARTER FROM @date_from) AS STRING)
        ) AS quarter,
        c.competitor,
        r.region_code AS country,
        advertiser_id,
        advertiser_disclosed_name,
        advertiser_legal_name,
        advertiser_location,
        creative_id,
        creative_page_url,
        ad_format_type,
        topic,
        SAFE_CAST(r.first_shown AS DATE) AS first_shown,
        SAFE_CAST(r.last_shown AS DATE) AS last_shown,
        COALESCE(r.times_shown_lower_bound, 0) AS times_shown_lower_bound,
        COALESCE(r.times_shown_upper_bound, 0) AS times_shown_upper_bound,
        r.surface_serving_stats.surface_serving_stats AS surface_stats
      FROM `bigquery-public-data.google_ads_transparency_center.creative_stats`,
      UNNEST(region_stats) AS r
      JOIN competitors c
        ON LOWER(advertiser_disclosed_name) LIKE CONCAT('%', c.term, '%')
        OR LOWER(advertiser_legal_name) LIKE CONCAT('%', c.term, '%')
      JOIN countries co
        ON r.region_code = co.country
      WHERE SAFE_CAST(r.first_shown AS DATE) <= @date_to
      AND (
        SAFE_CAST(r.last_shown AS DATE) >= @date_from
        OR r.last_shown IS NULL
        OR r.last_shown = ''
      )
    )

    SELECT
      b.source,
      b.quarter,
      b.competitor,
      b.country,
      b.advertiser_id,
      b.advertiser_disclosed_name,
      b.advertiser_legal_name,
      b.advertiser_location,
      b.creative_id,
      b.creative_page_url,
      b.ad_format_type,
      b.topic,
      b.first_shown,
      b.last_shown,
      b.times_shown_lower_bound,
      b.times_shown_upper_bound,
      s.surface,
      COALESCE(s.times_shown_lower_bound, 0) AS surface_times_shown_lower_bound,
      COALESCE(s.times_shown_upper_bound, 0) AS surface_times_shown_upper_bound
    FROM base b
    LEFT JOIN UNNEST(b.surface_stats) AS s
    ON TRUE
    ORDER BY
      b.competitor,
      b.country,
      b.first_shown DESC
    LIMIT 10000
    """

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ArrayQueryParameter("competitors", "STRING", payload["competitors"]),
            bigquery.ArrayQueryParameter("countries", "STRING", payload["countries"]),
            bigquery.ScalarQueryParameter("date_from", "DATE", payload["date_from"]),
            bigquery.ScalarQueryParameter("date_to", "DATE", payload["date_to"]),
        ]
    )

    query_job = client.query(sql, job_config=job_config)

    rows = []
    for row in query_job.result():
        rows.append(dict(row.items()))

    return rows

def make_csv_response(rows, filename="google_ads_export.csv"):
    output = io.StringIO()

    fieldnames = [
        "source",
        "quarter",
        "competitor",
        "country",
        "advertiser_id",
        "advertiser_disclosed_name",
        "advertiser_legal_name",
        "advertiser_location",
        "creative_id",
        "creative_page_url",
        "ad_format_type",
        "topic",
        "first_shown",
        "last_shown",
        "times_shown_lower_bound",
        "times_shown_upper_bound",
        "surface",
        "surface_times_shown_lower_bound",
        "surface_times_shown_upper_bound",
    ]

    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()

    for row in rows:
        clean_row = {}

        for key in fieldnames:
            value = row.get(key, "")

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