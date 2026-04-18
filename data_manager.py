"""Funkcije za rad sa CSV bazom oglasa."""

from __future__ import annotations

import csv
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from utils import (
    AD_TYPE_OPTIONS,
    CSV_COLUMNS,
    CSV_FILE_NAME,
    PROPERTY_TYPE_OPTIONS,
    generate_new_id,
    normalize_ad_data,
    normalize_text,
    safe_float,
)
from validators import validate_ad_data

LEGACY_CSV_COLUMNS = [
    "id",
    "tip_oglasa",
    "grad",
    "kvadratura",
    "cijena",
    "kontakt_vlasnika",
]


def get_csv_path(file_name: str = CSV_FILE_NAME) -> Path:
    """Vraća putanju do CSV fajla."""
    return Path(file_name)


def ensure_csv_exists(file_name: str = CSV_FILE_NAME) -> Path:
    """Kreira CSV fajl sa zaglavljem ako ne postoji ili je prazan."""
    csv_path = get_csv_path(file_name)

    if not csv_path.exists() or csv_path.stat().st_size == 0:
        with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
            writer.writeheader()

    return csv_path


def validate_csv_header(file_name: str = CSV_FILE_NAME) -> tuple[bool, str]:
    """Provjerava da li CSV fajl ima očekivano zaglavlje."""
    csv_path = ensure_csv_exists(file_name)

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)
        header = next(reader, [])

    if header == CSV_COLUMNS or header == LEGACY_CSV_COLUMNS:
        return True, ""

    return False, "CSV fajl nema ispravno zaglavlje kolona."


def build_migrated_ad(row: dict[str, Any]) -> dict[str, str]:
    """Pretvara stari zapis u novi format sa odvojenim tipom oglasa i tipom nekretnine."""
    normalized_row = {key: normalize_text(value) for key, value in row.items()}
    old_type_value = normalized_row.get("tip_oglasa", "")

    ad_type = "Prodaja"
    property_type = PROPERTY_TYPE_OPTIONS[0]

    if old_type_value in AD_TYPE_OPTIONS:
        ad_type = old_type_value
    elif old_type_value in PROPERTY_TYPE_OPTIONS:
        property_type = old_type_value

    return normalize_ad_data(
        {
            "id": normalized_row.get("id", ""),
            "tip_oglasa": ad_type,
            "tip_nekretnine": normalize_text(normalized_row.get("tip_nekretnine", property_type)) or property_type,
            "grad": normalized_row.get("grad", ""),
            "kvadratura": normalized_row.get("kvadratura", ""),
            "cijena": normalized_row.get("cijena", ""),
            "kontakt_vlasnika": normalized_row.get("kontakt_vlasnika", ""),
        }
    )


def migrate_legacy_csv_if_needed(file_name: str = CSV_FILE_NAME) -> None:
    """Migrira stari CSV format u novi ako nedostaje kolona tip_nekretnine."""
    csv_path = ensure_csv_exists(file_name)

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = reader.fieldnames or []
        if fieldnames != LEGACY_CSV_COLUMNS:
            return
        migrated_ads = [build_migrated_ad(row) for row in reader if row]

    write_all_ads(migrated_ads, file_name, skip_header_validation=True)


def load_all_ads(file_name: str = CSV_FILE_NAME) -> list[dict[str, str]]:
    """Učitava sve oglase iz CSV fajla na bezbjedan način."""
    csv_path = ensure_csv_exists(file_name)
    header_valid, _ = validate_csv_header(file_name)
    if not header_valid:
        raise ValueError("CSV fajl nema ispravno zaglavlje kolona.")
    migrate_legacy_csv_if_needed(file_name)

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            return []

        ads: list[dict[str, str]] = []
        for row in reader:
            if not row:
                continue
            if all(normalize_text(value) == "" for value in row.values()):
                continue
            ads.append(normalize_ad_data(row))

    return ads


def write_all_ads(
    ads: list[dict[str, Any]],
    file_name: str = CSV_FILE_NAME,
    skip_header_validation: bool = False,
) -> None:
    """Upisuje kompletnu listu oglasa u CSV fajl."""
    csv_path = ensure_csv_exists(file_name)
    if not skip_header_validation:
        header_valid, message = validate_csv_header(file_name)
        if not header_valid:
            raise ValueError(message)

    with NamedTemporaryFile("w", newline="", encoding="utf-8", delete=False, dir=csv_path.parent) as temp_file:
        temp_path = Path(temp_file.name)
        writer = csv.DictWriter(temp_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for ad in ads:
            writer.writerow(normalize_ad_data(ad))

    os.replace(temp_path, csv_path)


def get_next_ad_id(file_name: str = CSV_FILE_NAME) -> str:
    """Vraća sljedeći slobodan ID oglasa."""
    return generate_new_id(load_all_ads(file_name))


def get_ad_by_id(ad_id: Any, file_name: str = CSV_FILE_NAME) -> dict[str, str] | None:
    """Vraća jedan oglas po ID-u ili None ako ne postoji."""
    target_id = normalize_text(ad_id)
    for ad in load_all_ads(file_name):
        if normalize_text(ad.get("id", "")) == target_id:
            return ad
    return None


def add_ad(ad_data: dict[str, Any], file_name: str = CSV_FILE_NAME) -> tuple[bool, str]:
    """Dodaje novi oglas nakon validacije."""
    existing_ads = load_all_ads(file_name)
    normalized_ad = normalize_ad_data(ad_data)

    is_valid, message = validate_ad_data(normalized_ad, existing_ads)
    if not is_valid:
        return False, message

    updated_ads = existing_ads + [normalized_ad]
    write_all_ads(updated_ads, file_name)
    return True, "Oglas je uspješno dodat."


def delete_ad_by_id(ad_id: Any, file_name: str = CSV_FILE_NAME) -> tuple[bool, str]:
    """Briše oglas po ID-u."""
    existing_ads = load_all_ads(file_name)
    target_id = normalize_text(ad_id)

    filtered_ads = [ad for ad in existing_ads if normalize_text(ad.get("id", "")) != target_id]

    if len(filtered_ads) == len(existing_ads):
        return False, "Oglas sa zadatim ID-jem nije pronađen."

    write_all_ads(filtered_ads, file_name)
    return True, "Oglas je uspješno obrisan."


def update_ad_by_id(
    ad_id: Any,
    updated_data: dict[str, Any],
    file_name: str = CSV_FILE_NAME,
) -> tuple[bool, str]:
    """Ažurira oglas po ID-u nakon validacije."""
    existing_ads = load_all_ads(file_name)
    target_id = normalize_text(ad_id)
    replacement_ad = normalize_ad_data(updated_data)
    if get_ad_by_id(target_id, file_name) is None:
        return False, "Oglas sa zadatim ID-jem nije pronađen."

    is_valid, message = validate_ad_data(
        replacement_ad,
        existing_ads,
        current_id=target_id,
    )
    if not is_valid:
        return False, message

    updated_ads: list[dict[str, str]] = []
    for ad in existing_ads:
        if normalize_text(ad.get("id", "")) == target_id:
            updated_ads.append(replacement_ad)
        else:
            updated_ads.append(ad)

    write_all_ads(updated_ads, file_name)
    return True, "Oglas je uspješno ažuriran."


def filter_ads_by_city(city: str, file_name: str = CSV_FILE_NAME) -> list[dict[str, str]]:
    """Filtrira oglase po gradu."""
    return filter_ads(city=city, file_name=file_name)


def filter_ads_by_type(ad_type: str, file_name: str = CSV_FILE_NAME) -> list[dict[str, str]]:
    """Filtrira oglase po tipu oglasa."""
    return filter_ads(ad_type=ad_type, file_name=file_name)


def filter_ads(
    city: str = "",
    ad_type: str = "",
    file_name: str = CSV_FILE_NAME,
) -> list[dict[str, str]]:
    """Kombinovano filtrira oglase po gradu i tipu oglasa."""
    normalized_city = normalize_text(city).lower()
    normalized_type = normalize_text(ad_type).lower()

    ads = load_all_ads(file_name)
    filtered_ads: list[dict[str, str]] = []

    for ad in ads:
        city_matches = normalized_city == "" or normalize_text(ad.get("grad", "")).lower() == normalized_city
        type_matches = (
            normalized_type == ""
            or normalize_text(ad.get("tip_oglasa", "")).lower() == normalized_type
        )

        if city_matches and type_matches:
            filtered_ads.append(ad)

    return filtered_ads


def sort_ads(ads: list[dict[str, str]], sort_option: str = "") -> list[dict[str, str]]:
    """Sortira oglase po izabranoj opciji bez izmjene originalne liste."""
    normalized_option = normalize_text(sort_option)
    if normalized_option == "":
        return list(ads)

    sort_config = {
        "Cijena rastuće": ("cijena", False),
        "Cijena opadajuće": ("cijena", True),
        "Kvadratura rastuće": ("kvadratura", False),
        "Kvadratura opadajuće": ("kvadratura", True),
    }

    config = sort_config.get(normalized_option)
    if config is None:
        return list(ads)

    field_name, reverse_order = config

    def sort_key(ad: dict[str, str]) -> tuple[bool, float]:
        numeric_value = safe_float(ad.get(field_name, ""))
        if numeric_value is None:
            fallback_value = float("inf") if not reverse_order else float("-inf")
            return True, fallback_value
        return False, numeric_value

    return sorted(ads, key=sort_key, reverse=reverse_order)
