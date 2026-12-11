"""Prepare a validated, one-country-per-row table from frozen source responses."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

YEAR = 2019
SNAPSHOT_FILES = {
    "worldbank_gdp_2019.json",
    "worldbank_countries.json",
    "who_life_expectancy_2019.json",
}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_snapshots(root: Path) -> dict:
    """Detect modified or incomplete source snapshots before computing results."""
    raw = root / "data" / "raw"
    manifest = read_json(raw / "manifest.json")
    names = [item["file"] for item in manifest["files"]]
    if len(names) != len(SNAPSHOT_FILES) or set(names) != SNAPSHOT_FILES:
        raise ValueError("Manifest must list each required source snapshot exactly once")
    for item in manifest["files"]:
        path = raw / item["file"]
        content = path.read_bytes()
        if len(content) != item["bytes"]:
            raise ValueError(f"Snapshot byte count mismatch: {path.name}")
        digest = hashlib.sha256(content).hexdigest()
        if digest != item["sha256"]:
            raise ValueError(f"Snapshot checksum mismatch: {path.name}")
    return manifest


def require_unique(frame: pd.DataFrame, keys: list[str], source: str) -> None:
    if frame[keys].isna().any().any():
        raise ValueError(f"Missing merge key in {source}")
    duplicated = frame.duplicated(keys, keep=False)
    if duplicated.any():
        raise ValueError(f"Duplicate merge keys in {source}: {frame.loc[duplicated, keys]}")


def summarize_who_coverage(audit: pd.DataFrame) -> pd.DataFrame:
    """Use available WHO countries, not directory territories, as denominator."""
    eligible = audit.loc[audit["life_expectancy"].notna()].copy()
    summary = eligible.groupby("who_region", observed=True).agg(
        who_countries=("iso3", "size"),
        included_countries=("included", "sum"),
        median_available_life_expectancy=("life_expectancy", "median"),
    ).reset_index()
    summary["missing_gdp_countries"] = summary["who_countries"] - summary["included_countries"]
    summary["included_percent"] = 100 * summary["included_countries"] / summary["who_countries"]
    return summary


def prepare_data(root: Path, write: bool = True):
    """Return complete country pairs, the full inclusion audit, and audit counts.

    Regional aggregates are removed using explicit source dimensions, not by
    assuming that every three-letter code is a country. Missing values are
    documented and never filled with estimates from the other source.
    """
    manifest = verify_snapshots(root)
    raw = root / "data" / "raw"
    wb_payload = read_json(raw / "worldbank_gdp_2019.json")
    directory_payload = read_json(raw / "worldbank_countries.json")
    who_payload = read_json(raw / "who_life_expectancy_2019.json")
    for payload in (wb_payload, directory_payload):
        if int(payload[0]["pages"]) != 1:
            raise ValueError("World Bank snapshot is paginated but not complete")
        if int(payload[0]["total"]) != len(payload[1]):
            raise ValueError("World Bank response total does not match stored rows")
    if who_payload.get("@odata.nextLink"):
        raise ValueError("WHO snapshot has another page; download all pages first")
    if any(row["indicator"]["id"] != "NY.GDP.PCAP.PP.KD" for row in wb_payload[1]):
        raise ValueError("Unexpected World Bank GDP indicator")

    directory_records = []
    for row in directory_payload[1]:
        if row["region"]["id"] != "NA":
            directory_records.append({
                "iso3": row["id"],
                "country": row["name"].strip(),
                "wb_region": row["region"]["value"].strip(),
            })
    directory = pd.DataFrame(directory_records)
    require_unique(directory, ["iso3"], "World Bank country directory")

    gdp = pd.DataFrame([
        {"iso3": row["countryiso3code"], "year": int(row["date"]),
         "gdp_ppp_per_capita": row["value"], "gdp_record": True}
        for row in wb_payload[1]
    ])
    gdp = gdp[gdp["iso3"].isin(directory["iso3"])].copy()
    if set(gdp["year"]) != {YEAR}:
        raise ValueError("Unexpected GDP year")
    require_unique(gdp, ["iso3", "year"], "World Bank GDP")
    gdp["gdp_ppp_per_capita"] = pd.to_numeric(gdp["gdp_ppp_per_capita"], errors="raise")

    who_rows = [row for row in who_payload["value"]
                if row["SpatialDimType"] == "COUNTRY"
                and row["Dim1"] == "SEX_BTSX"
                and int(row["TimeDim"]) == YEAR]
    if any(row["IndicatorCode"] != "WHOSIS_000001" for row in who_rows):
        raise ValueError("Unexpected WHO indicator")
    if not who_rows:
        raise ValueError("WHO snapshot contains no selected country estimates")
    if any(row.get("TimeDimType") != "YEAR"
           or row.get("Dim2") is not None or row.get("Dim3") is not None
           for row in who_rows):
        raise ValueError("Unexpected WHO time or subgroup dimensions")
    who = pd.DataFrame([
        {"iso3": row["SpatialDim"], "year": int(row["TimeDim"]),
         "life_expectancy": row["NumericValue"],
         "who_lower": row["Low"], "who_upper": row["High"],
         "who_region": row["ParentLocation"], "who_record": True}
        for row in who_rows
    ])
    require_unique(who, ["iso3", "year"], "WHO both-sex country estimates")
    if not who["iso3"].isin(directory["iso3"]).all():
        raise ValueError("WHO country code absent from directory; review mapping")
    for column in ["life_expectancy", "who_lower", "who_upper"]:
        who[column] = pd.to_numeric(who[column], errors="raise")

    # Treat implausible nonmissing values as data errors requiring review.
    bad_gdp = gdp["gdp_ppp_per_capita"].notna() & (
        ~np.isfinite(gdp["gdp_ppp_per_capita"]) | (gdp["gdp_ppp_per_capita"] <= 0))
    bad_life = who["life_expectancy"].notna() & ~who["life_expectancy"].between(0, 120, inclusive="neither")
    if bad_gdp.any() or bad_life.any():
        raise ValueError("Implausible source values require manual review")
    bounded = who.dropna(subset=["life_expectancy", "who_lower", "who_upper"])
    if not ((bounded["who_lower"] <= bounded["life_expectancy"])
            & (bounded["life_expectancy"] <= bounded["who_upper"])).all():
        raise ValueError("WHO bounds do not contain the point estimate")

    universe = directory.assign(year=YEAR)
    audit = universe.merge(gdp, on=["iso3", "year"], how="left", validate="one_to_one")
    audit = audit.merge(who, on=["iso3", "year"], how="left", validate="one_to_one")
    has_gdp = audit["gdp_ppp_per_capita"].notna()
    has_who = audit["life_expectancy"].notna()
    audit["coverage_status"] = np.select(
        [has_gdp & has_who, ~has_gdp & has_who, has_gdp & ~has_who],
        ["included", "missing_gdp", "missing_who"], default="missing_both")
    audit["included"] = audit["coverage_status"].eq("included")
    audit = audit.sort_values("iso3").reset_index(drop=True)
    countries = audit.loc[audit["included"], [
        "iso3", "country", "year", "gdp_ppp_per_capita", "life_expectancy",
        "who_lower", "who_upper", "who_region", "wb_region",
    ]].copy()
    countries["log_gdp"] = np.log(countries["gdp_ppp_per_capita"])
    countries["gdp_quartile"] = pd.qcut(
        countries["gdp_ppp_per_capita"], 4,
        labels=["Q1 lowest GDP", "Q2", "Q3", "Q4 highest GDP"])
    countries = countries.reset_index(drop=True)
    quality = {
        "reference_year": YEAR,
        "retrieved_on": manifest["retrieved_on"],
        "wb_api_records_including_aggregates": len(wb_payload[1]),
        "directory_country_economy_entities": len(directory),
        "who_api_records_including_sexes_and_aggregates": len(who_payload["value"]),
        "who_both_sex_country_rows": len(who),
        "included_countries": len(countries),
        "coverage_counts": audit["coverage_status"].value_counts().to_dict(),
        "who_countries_without_gdp": audit.loc[
            audit["coverage_status"].eq("missing_gdp"), "country"].tolist(),
        "wb_last_updated": wb_payload[0].get("lastupdated"),
    }
    if write:
        output = root / "data" / "processed"
        output.mkdir(parents=True, exist_ok=True)
        countries.to_csv(output / "countries_2019.csv", index=False)
        audit.to_csv(output / "country_coverage_audit.csv", index=False)
        summarize_who_coverage(audit).to_csv(output / "who_coverage_by_region.csv", index=False)
        (output / "data_quality.json").write_text(json.dumps(quality, indent=2) + "\n")
    return countries, audit, quality
