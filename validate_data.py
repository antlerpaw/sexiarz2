"""Validation for records used to generate demot pages (pex i senis)."""
import re


_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_FIELDS = ("n", "season", "slug", "title", "punch", "icon")


def validate_demots(records):
    """Return validated records or raise ValueError with record locations."""
    if not isinstance(records, list):
        raise ValueError("demots: expected a list of records")

    errors = []
    slugs = {}
    ids = {}
    for index, record in enumerate(records):
        label = f"record[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{label}: expected an object")
            continue

        ident = record.get("n")
        if isinstance(ident, int) and not isinstance(ident, bool):
            label = f"record n={ident} (index {index})"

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

        title = record.get("title")
        if isinstance(title, str) and not title.strip():
            errors.append(f"{label}: title must not be empty")

        slug = record.get("slug")
        if isinstance(slug, str):
            if not _SLUG.fullmatch(slug) or slug in (".", ".."):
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

    if errors:
        raise ValueError("Invalid demot data:\n- " + "\n- ".join(errors))
    return records
