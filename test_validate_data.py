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


if __name__ == "__main__":
    unittest.main()
