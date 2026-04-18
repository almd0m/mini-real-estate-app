"""Funkcije za validaciju oglasa."""

from __future__ import annotations

import re
from typing import Any

from utils import (
    AD_TYPE_OPTIONS,
    NUMERIC_FIELDS,
    PROPERTY_TYPE_OPTIONS,
    TEXT_FIELDS,
    get_field_label,
    normalize_ad_data,
    normalize_text,
    safe_float,
)


def validate_required_fields(ad_data: dict[str, Any]) -> tuple[bool, str]:
    """Provjerava da li su sva polja popunjena."""
    normalized = normalize_ad_data(ad_data)

    for field_name, value in normalized.items():
        if value == "":
            return False, f"Polje '{get_field_label(field_name)}' ne smije biti prazno."

    return True, ""


def validate_id_format(ad_id: Any) -> tuple[bool, str]:
    """Provjerava da li je ID u očekivanom formatu."""
    normalized_id = normalize_text(ad_id)
    if not normalized_id.isdigit():
        return False, "Polje 'ID' mora sadržati brojčanu vrijednost."
    return True, ""


def validate_city_field(city: Any) -> tuple[bool, str]:
    """Provjerava da li grad izgleda kao tekstualna vrijednost."""
    normalized_city = normalize_text(city)
    if not any(character.isalpha() for character in normalized_city):
        return False, "Polje 'Grad' mora sadržati tekstualnu vrijednost."
    if not re.fullmatch(r"[A-Za-zÀ-ÿČĆŽŠĐčćžšđ0-9 .'-]+", normalized_city):
        return False, "Polje 'Grad' sadrži nedozvoljene karaktere."
    return True, ""


def validate_type_field(ad_type: Any) -> tuple[bool, str]:
    """Provjerava da li tip oglasa izgleda kao tekstualna vrijednost."""
    normalized_type = normalize_text(ad_type)
    if normalized_type not in AD_TYPE_OPTIONS:
        return False, "Polje 'Tip oglasa' mora biti Prodaja ili Izdavanje."
    return True, ""


def validate_property_type_field(property_type: Any) -> tuple[bool, str]:
    """Provjerava da li je tip nekretnine iz dozvoljene liste."""
    normalized_property_type = normalize_text(property_type)
    if normalized_property_type not in PROPERTY_TYPE_OPTIONS:
        return False, "Polje 'Tip nekretnine' nije izabrano ispravno."
    return True, ""


def validate_contact_field(contact: Any) -> tuple[bool, str]:
    """Provjerava da li kontakt vlasnika sadrži broj telefona."""
    normalized_contact = normalize_text(contact)
    if not re.fullmatch(r"[0-9 +()/-]+", normalized_contact):
        return False, "Polje 'Kontakt vlasnika' mora sadržati broj telefona."
    digits_only = re.sub(r"\D", "", normalized_contact)
    if len(digits_only) < 6:
        return False, "Polje 'Kontakt vlasnika' mora sadržati ispravan broj telefona."
    return True, ""


def validate_positive_number(value: Any, field_name: str) -> tuple[bool, str]:
    """Provjerava da li je vrijednost pozitivan broj."""
    numeric_value = safe_float(value)
    if numeric_value is None:
        return False, f"Polje '{get_field_label(field_name)}' mora biti broj."
    if numeric_value <= 0:
        return False, f"Polje '{get_field_label(field_name)}' mora biti pozitivan broj."
    return True, ""

def validate_numeric_fields(ad_data: dict[str, Any]) -> tuple[bool, str]:
    """Provjerava sva numerička polja oglasa."""
    normalized = normalize_ad_data(ad_data)

    for field_name in NUMERIC_FIELDS:
        is_valid, message = validate_positive_number(normalized[field_name], field_name)
        if not is_valid:
            return False, message

    return True, ""


def validate_text_fields(ad_data: dict[str, Any]) -> tuple[bool, str]:
    """Provjerava da li su definisana tekstualna polja validna."""
    normalized = normalize_ad_data(ad_data)
    validators = {
        "tip_oglasa": validate_type_field,
        "tip_nekretnine": validate_property_type_field,
        "grad": validate_city_field,
    }

    for field_name in TEXT_FIELDS:
        is_valid, message = validators[field_name](normalized[field_name])
        if not is_valid:
            return False, message

    is_valid, message = validate_contact_field(normalized["kontakt_vlasnika"])
    if not is_valid:
        return False, message

    return True, ""


def validate_id_uniqueness(
    ad_id: Any,
    existing_ads: list[dict[str, Any]],
    current_id: str | None = None,
) -> tuple[bool, str]:
    """Provjerava da li je ID jedinstven, uz izuzetak trenutnog ID-a kod izmjene."""
    normalized_id = normalize_text(ad_id)
    current_id = normalize_text(current_id)

    for ad in existing_ads:
        existing_id = normalize_text(ad.get("id", ""))
        if existing_id == normalized_id and existing_id != current_id:
            return False, "Polje 'ID' mora biti jedinstveno."

    return True, ""


def validate_ad_data(
    ad_data: dict[str, Any],
    existing_ads: list[dict[str, Any]] | None = None,
    current_id: str | None = None,
) -> tuple[bool, str]:
    """Pokreće kompletnu validaciju oglasa i vraća rezultat sa porukom."""
    if existing_ads is None:
        existing_ads = []

    validators = [
        validate_required_fields,
        lambda data: validate_id_format(data.get("id", "")),
        validate_text_fields,
        validate_numeric_fields,
    ]

    for validator in validators:
        is_valid, message = validator(ad_data)
        if not is_valid:
            return is_valid, message

    is_unique, message = validate_id_uniqueness(
        ad_data.get("id", ""),
        existing_ads,
        current_id=current_id,
    )
    if not is_unique:
        return False, message

    return True, "Podaci su ispravni."
