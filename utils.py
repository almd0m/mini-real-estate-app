"""Pomoćne funkcije i konstante za data sloj aplikacije."""

from __future__ import annotations

from typing import Any

CSV_FILE_NAME = "oglasi.csv"
CSV_COLUMNS = [
    "id",
    "tip_oglasa",
    "tip_nekretnine",
    "grad",
    "kvadratura",
    "cijena",
    "kontakt_vlasnika",
]

AD_TYPE_OPTIONS = ["Prodaja", "Izdavanje"]
PROPERTY_TYPE_OPTIONS = ["Stan", "Kuća", "Plac", "Poslovni prostor"]

TEXT_FIELDS = ["tip_oglasa", "tip_nekretnine", "grad"]
NUMERIC_FIELDS = ["kvadratura", "cijena"]
FIELD_LABELS = {
    "id": "ID",
    "tip_oglasa": "Tip oglasa",
    "tip_nekretnine": "Tip nekretnine",
    "grad": "Grad",
    "kvadratura": "Kvadratura",
    "cijena": "Cijena",
    "kontakt_vlasnika": "Kontakt vlasnika",
}


def normalize_text(value: Any) -> str:
    """Vraća tekstualnu vrijednost bez vodećih i završnih razmaka."""
    if value is None:
        return ""
    return str(value).strip()


def get_field_label(field_name: str) -> str:
    """Vraća korisnički naziv polja za poruke validacije."""
    return FIELD_LABELS.get(field_name, field_name)


def normalize_ad_data(ad_data: dict[str, Any]) -> dict[str, str]:
    """Vraća oglas sa svim očekivanim kolonama i normalizovanim vrijednostima."""
    normalized: dict[str, str] = {}
    for column in CSV_COLUMNS:
        normalized[column] = normalize_text(ad_data.get(column, ""))
    return normalized


def safe_float(value: Any) -> float | None:
    """Pokušava pretvoriti vrijednost u float. Vraća None ako nije moguće."""
    try:
        return float(normalize_text(value))
    except (TypeError, ValueError):
        return None


def generate_new_id(ads: list[dict[str, str]]) -> str:
    """Generiše novi jedinstveni ID na osnovu postojećih numeričkih ID vrijednosti."""
    highest_id = 0

    for ad in ads:
        current_id = normalize_text(ad.get("id", ""))
        if current_id.isdigit():
            highest_id = max(highest_id, int(current_id))

    return str(highest_id + 1)
