import unittest

from validate_data import validate_demots


def record(**overrides):
    value = {"n": 1, "season": 1, "slug": "s1-1", "title": "Róża", "punch": "Żart", "icon": "🌹"}
    value.update(overrides)
    return value


class ValidateDemotsTests(unittest.TestCase):
    def test_accepts_valid_records_and_returns_original_list(self):
        records = [record(), record(n=2, slug="s1-2")]
        self.assertIs(validate_demots(records), records)

    def test_rejects_non_list_and_non_object_records(self):
        with self.assertRaisesRegex(ValueError, "expected a list"):
            validate_demots({})
        with self.assertRaisesRegex(ValueError, r"record\[0\]: expected an object"):
            validate_demots([None])

    def test_reports_missing_fields_bad_types_and_empty_title_by_record(self):
        invalid = {"n": "one", "season": True, "slug": 3, "title": "  ", "icon": 9}
        with self.assertRaises(ValueError) as caught:
            validate_demots([invalid])
        message = str(caught.exception)
        for part in ("record[0]", "missing required field(s): punch", "n must be an integer",
                     "season must be an integer", "slug must be a string", "title must not be empty",
                     "icon must be a string"):
            self.assertIn(part, message)

    def test_rejects_duplicate_slugs_and_ids_with_both_record_references(self):
        with self.assertRaises(ValueError) as caught:
            validate_demots([record(), record(n=1, slug="s1-1")])
        message = str(caught.exception)
        self.assertIn("record n=1 (index 1): duplicate slug 's1-1'", message)
        self.assertIn("duplicate id/n 1", message)

    def test_rejects_path_like_or_noncanonical_slugs(self):
        for slug in ("../escape", "/absolute", "a\\b", "a//b", "Upper", "two--hyphens"):
            with self.subTest(slug=slug), self.assertRaisesRegex(ValueError, "unsafe slug/path"):
                validate_demots([record(slug=slug)])

    def test_reports_empty_punch_and_icon(self):
        with self.assertRaises(ValueError) as caught:
            validate_demots([record(punch=" \n", icon="\t")])
        message = str(caught.exception)
        self.assertIn("record n=1 (index 0): punch must not be empty", message)
        self.assertIn("record n=1 (index 0): icon must not be empty", message)

    def test_rejects_boolean_and_nonpositive_identifiers(self):
        with self.assertRaises(ValueError) as caught:
            validate_demots([record(n=True, season=0)])
        message = str(caught.exception)
        self.assertIn("record[0]: n must be an integer", message)
        self.assertIn("record[0]: season must be greater than zero", message)

    def test_checks_absolute_http_urls_when_url_fields_are_present(self):
        for url in ("/image.png", "javascript:alert(1)", "https://", "https://example.com/a b", "",
                    "https://user:secret@example.com/image.png", "https://example.com:99999/a",
                    "https://example.com:bad/a", "https://example.com/" + "x" * 2048):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, r"image_url must be an absolute http\(s\) URL"):
                validate_demots([record(image_url=url)])

    def test_accepts_optional_absolute_http_urls(self):
        records = [record(url="https://example.com/demot/1", image="http://cdn.example.org/a.png")]
        self.assertIs(validate_demots(records), records)

    def test_accepts_valid_explicit_ports_and_query_strings(self):
        records = [record(url="https://example.com:443/demot/1?view=full#top")]
        self.assertIs(validate_demots(records), records)

    def test_reports_missing_collection_ids_and_out_of_range_ids(self):
        with self.assertRaises(ValueError) as caught:
            validate_demots([record(n=1), record(n=3, slug="s1-3")])
        message = str(caught.exception)
        self.assertIn("collection: missing id/n 2", message)
        self.assertIn("collection: id/n 3 is outside expected range 1..2", message)

    def test_rejects_out_of_order_collection(self):
        with self.assertRaisesRegex(ValueError, "records must be ordered by id/n"):
            validate_demots([record(n=2, slug="s1-2"), record(n=1)])


if __name__ == "__main__":
    unittest.main()
