import unittest
from pipeline import (
    validate_email,
    validate_date,
    normalize_contact,
    merge_contacts
)


class TestPipeline(unittest.TestCase):

    def test_valid_email(self):
        self.assertIsNone(
            validate_email("john@acme.com")
        )

    def test_missing_email(self):
        self.assertEqual(
            validate_email(""),
            "missing_email"
        )

    def test_invalid_email(self):
        self.assertEqual(
            validate_email("sara@@globex.io"),
            "invalid_email"
        )

    def test_missing_domain_extension(self):
        self.assertEqual(
            validate_email("tom@gmail"),
            "invalid_email"
        )

    def test_valid_date(self):
        self.assertIsNone(
            validate_date("2026-11-01")
        )

    def test_invalid_date(self):
        self.assertEqual(
            validate_date("not-a-date"),
            "invalid_date"
        )

    def test_impossible_date(self):
        self.assertEqual(
            validate_date("2026-02-30"),
            "invalid_date"
        )

    def test_normalization(self):
        row = {
            "id": " 1 ",
            "full_name": " john SMITH ",
            "email": " John@Acme.com ",
            "company": " Acme Inc ",
            "updated_at": " 2026-11-01 "
        }

        expected = {
            "id": "1",
            "full_name": "John Smith",
            "email": "john@acme.com",
            "company": "Acme Inc",
            "updated_at": "2026-11-01"
        }

        self.assertEqual(
            normalize_contact(row),
            expected
        )

    def test_merge_latest_record(self):
        records = [
            {
                "full_name": "Ali Raza",
                "email": "ali@initech.co",
                "domain": "initech.co",
                "company": "Initech",
                "updated_at": "2026-09-30"
            },
            {
                "full_name": "Ali Raza",
                "email": "ali@initech.co",
                "domain": "initech.co",
                "company": "Initech LLC",
                "updated_at": "2026-12-01"
            }
        ]

        result = merge_contacts(records)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["company"],
            "Initech LLC"
        )

    def test_merge_missing_field(self):
        records = [
            {
                "full_name": "John Smith",
                "email": "john@acme.com",
                "domain": "acme.com",
                "company": "Acme Inc",
                "updated_at": "2026-11-01"
            },
            {
                "full_name": "John Smith",
                "email": "john@acme.com",
                "domain": "acme.com",
                "company": "",
                "updated_at": "2026-11-20"
            }
        ]

        result = merge_contacts(records)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["company"],
            "Acme Inc"
        )
        self.assertEqual(
            result[0]["updated_at"],
            "2026-11-20"
        )


if __name__ == "__main__":
    unittest.main()