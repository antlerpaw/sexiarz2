"""Validation for records used to generate demot pages (pex i senis)."""
import re
from urllib.parse import urlsplit


_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_FIELDS = ("n", "season", "slug", "title", "punch", "icon")
_URL_FIELDS = ("url", "image", "image_url", "href", "link")


def _valid_url(value):
    """Accept safe absolute HTTP(S) URLs with a valid host and port."""
    if (not isinstance(value, str) or not value or len(value) > 2048
            or value != value.strip() or any(c.isspace() or ord(c) < 0x20 for c in value)):
        return False
    try:
        parsed = urlsplit(value)
        # Userinfo is unnecessary for generated public links and can disguise
        # the actual destination in rendered URLs (example.com@attacker.test).
        if parsed.scheme not in ("http", "https") or not parsed.netloc or not parsed.hostname:
            return False
        if parsed.username is not None or parsed.password is not None:
            return False
        port = parsed.port  # Access validates malformed and out-of-range ports.
        return port is None or 1 <= port <= 65535
    except ValueError:
        return False


def validate_demots(records):
    """Return validated records or raise ValueError with record locations.

    Validate each record and collection-wide identity/sequence invariants before
    the builder creates any output pages.
    """
    if not isinstance(records, list):
        raise ValueError("demots: expected a list of records")

    errors = []
    slugs = {}
    ids = {}
    valid_ids = []
    for index, record in enumerate(records):
        label = f"record[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{label}: expected an object")
            continue

        ident = record.get("n")
        if isinstance(ident, int) and not isinstance(ident, bool):
            label = f"record n={ident} (index {index})"
            valid_ids.append((ident, index))

        missing = [field for field in _FIELDS if field not in record]
        if missing:
            errors.append(f"{label}: missing required field(s): {', '.join(missing)}")

        for field in ("n", "season"):
            value = record.get(field)
            if field in record and (not isinstance(value, int) or isinstance(value, bool)):
                errors.append(f"{label}: {field} must be an integer")
        for field in ("slug", "title", "punch", "icon"):
            value = record.get(field)
            if field in record and not isinstance(value, str):
                errors.append(f"{label}: {field} must be a string")
            elif isinstance(value, str) and not value.strip():
                errors.append(f"{label}: {field} must not be empty")

        if isinstance(record.get("n"), int) and not isinstance(record.get("n"), bool) and record["n"] < 1:
            errors.append(f"{label}: n must be greater than zero")
        if isinstance(record.get("season"), int) and not isinstance(record.get("season"), bool) and record["season"] < 1:
            errors.append(f"{label}: season must be greater than zero")

        slug = record.get("slug")
        if isinstance(slug, str) and slug.strip():
            if not _SLUG.fullmatch(slug):
                errors.append(f"{label}: unsafe slug/path {slug!r}; use lowercase letters, digits, and single hyphens")
            if slug in slugs:
                errors.append(f"{label}: duplicate slug {slug!r} (first used by {slugs[slug]})")
            else:
                slugs[slug] = label

        if isinstance(ident, int) and not isinstance(ident, bool):
            if ident in ids:
                errors.append(f"{label}: duplicate id/n {ident} (first used by {ids[ident]})")
            else:
                ids[ident] = label

        for field in _URL_FIELDS:
            if field in record and not _valid_url(record[field]):
                errors.append(f"{label}: {field} must be an absolute http(s) URL")

    if valid_ids:
        seen_ids = {ident for ident, _ in valid_ids}
        expected_ids = set(range(1, len(records) + 1))
        for ident in sorted(expected_ids - seen_ids):
            errors.append(f"collection: missing id/n {ident}")
        for ident in sorted(seen_ids - expected_ids):
            errors.append(f"collection: id/n {ident} is outside expected range 1..{len(records)}")
        if len(valid_ids) == len(records) and [ident for ident, _ in valid_ids] != list(range(1, len(records) + 1)):
            errors.append("collection: records must be ordered by id/n from 1 through the record count")

    if errors:
        raise ValueError("Invalid demot data:\n- " + "\n- ".join(errors))
    return records
