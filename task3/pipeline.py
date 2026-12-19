import csv
import re
import sys
from datetime import datetime


def validate_date(date):
    try:
        datetime.strptime(date, "%Y-%m-%d")

    except ValueError:
        return "invalid_date"

    return None


def validate_email(email):
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$"
    
    if not  email:
        return "missing_email"

    if not re.match (pattern, email):
        return "invalid_email"

    return None

def normalize_contact(row):
    return {
        "id": (row.get("id") or "").strip(),
        "full_name": (row.get("full_name") or "").strip().title(),
        "email": (row.get("email") or "").strip().lower(),
        "company": (row.get("company") or "").strip(),
        "updated_at": (row.get("updated_at") or "").strip()
    }

def merge_contacts(clean_records):

    clean_records.sort(
        key=lambda record: datetime.strptime(
            record["updated_at"], "%Y-%m-%d"
        ),
        reverse=True
    )

    unique_contacts = {}

    for record in clean_records:
        email = record["email"]

        if email not in unique_contacts:
            unique_contacts[email] = record.copy()

        else:
            existing = unique_contacts[email]

            for field in ["full_name", "company"]:
                if not existing[field]:
                    existing[field] = record[field]

    return list(unique_contacts.values())



def main():

    if len(sys.argv) != 2:
        print("Usage: python pipeline.py contacts.csv")
        sys.exit(1)

    input_file = sys.argv[1]

    clean_records = []
    rejected_record = []

    with open(input_file, "r", newline="", encoding="utf-8") as file:
        headers = next(csv.reader(file), [])

        for line in file:

            if not line.strip():
                continue

            try:
                row = next(csv.DictReader(
                    [line], fieldnames=headers, strict=True
                ))

            except csv.Error:
                rejected_record.append({
                    "id": line.split(",")[0].strip(),
                    "reason": "invalid_date"
                })
                continue
            contact = normalize_contact(row)

            contact_id = contact["id"]
            full_name = contact["full_name"]
            email = contact["email"]
            company = contact["company"]
            updated_at = contact["updated_at"]

            email_error = validate_email(email)
            date_error = validate_date(updated_at)

            if email_error:
                rejected_record.append({
                    "id": contact_id,
                    "reason": email_error
                })
                continue

            if date_error:
                rejected_record.append({
                    "id": contact_id,
                    "reason": date_error
                })
                continue

            
            if None in row or None in row.values():
                rejected_record.append({
                    "id": contact_id,
                    "reason": "invalid_date"
                })
                continue

            domain = email.split("@")[1]

            clean_records.append({
                "full_name": full_name,
                "email": email,
                "domain": domain,
                "company": company,
                "updated_at": updated_at
            })

    
    final_records = merge_contacts(clean_records)

    
    with open("clean.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "full_name",
                "email",
                "domain",
                "company",
                "updated_at"
            ]
        )

        writer.writeheader()
        writer.writerows(final_records)

    
    with open("rejected.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["id", "reason"]
        )

        writer.writeheader()
        writer.writerows(rejected_record)

    print("Pipeline completed successfully!")
    print("Total records:", len(clean_records) + len(rejected_record))
    print("Unique contacts:", len(final_records))
    print("Rejected records:", len(rejected_record))

if __name__ == "__main__":
    main()




