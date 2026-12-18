#!/usr/bin/env python3
"""
Synthetic healthcare claims data generator.

Generates realistic but ENTIRELY SYNTHETIC data (no real patient data):
  - data/raw/members.csv    (~2,000 members)
  - data/raw/providers.csv  (~150 providers)
  - data/raw/claims.csv     (~50,000 claims over 24 months, Jan 2024 - Dec 2025)

Fixed seed (42) so the dataset is fully reproducible.

Run:  python generate_data.py
Requires: Faker  (pip install -r requirements.txt)
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

from faker import Faker

SEED = 42
random.seed(SEED)
Faker.seed(SEED)
fake = Faker("en_US")

OUT_DIR = Path(__file__).parent / "data" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

N_MEMBERS = 2000
N_PROVIDERS = 150
N_CLAIMS = 50000

STATES = ["MN", "MN", "MN", "WI", "IA", "IL", "ND", "SD", "TX", "CA", "NY", "FL"]
PLAN_TYPES = ["PPO", "HMO", "HDHP", "EPO"]
PLAN_WEIGHTS = [0.40, 0.25, 0.20, 0.15]

SPECIALTIES = [
    "Family Medicine", "Internal Medicine", "Pediatrics", "Cardiology",
    "Orthopedics", "Dermatology", "OB/GYN", "Psychiatry",
    "Radiology", "Emergency Medicine", "Physical Therapy", "Ophthalmology",
]

# Small realistic ICD-10 set: (code, typical specialty)
DIAGNOSES = [
    ("I10", "Internal Medicine"),   # Essential hypertension
    ("E11.9", "Internal Medicine"), # Type 2 diabetes w/o complications
    ("E78.5", "Internal Medicine"), # Hyperlipidemia
    ("J06.9", "Family Medicine"),   # Acute upper respiratory infection
    ("M54.5", "Orthopedics"),       # Low back pain
    ("M25.561", "Orthopedics"),     # Pain in right knee
    ("L30.9", "Dermatology"),       # Dermatitis, unspecified
    ("F41.1", "Psychiatry"),        # Generalized anxiety disorder
    ("F32.9", "Psychiatry"),        # Major depressive disorder, single episode
    ("I25.10", "Cardiology"),       # Atherosclerotic heart disease
    ("R07.9", "Cardiology"),        # Chest pain, unspecified
    ("Z00.00", "Family Medicine"),  # General adult medical exam
    ("J45.909", "Family Medicine"), # Asthma, unspecified
    ("K21.9", "Internal Medicine"), # GERD
    ("H52.13", "Ophthalmology"),    # Myopia, bilateral
    ("Z34.90", "OB/GYN"),           # Supervision of normal pregnancy
    ("N39.0", "Family Medicine"),   # Urinary tract infection
    ("S83.91XA", "Emergency Medicine"),  # Sprain of right knee, initial
    ("R05.9", "Family Medicine"),   # Cough
    ("M79.671", "Physical Therapy"),# Pain in right foot
    ("Z12.31", "Radiology"),        # Screening mammogram
    ("R51.9", "Internal Medicine"), # Headache
]

MEDICAL_PROCEDURES = [
    "99213", "99214", "99203", "99204", "93000", "97110", "97161",
    "77067", "71046", "36415", "80053", "85025", "90834", "92014",
]
PHARMACY_PROCEDURES = ["NDC-0010", "NDC-0025", "NDC-0042", "NDC-0077", "NDC-0091"]

DENIAL_REASONS = [
    "Missing Authorization",
    "Coding Error",
    "Eligibility",
    "Duplicate Claim",
    "Timely Filing",
]
DENIAL_WEIGHTS = [0.30, 0.25, 0.18, 0.15, 0.12]


def daterange_random(start: date, end: date) -> date:
    return start + timedelta(days=random.randint(0, (end - start).days))


def gen_members() -> list[dict]:
    members = []
    for i in range(1, N_MEMBERS + 1):
        birth_year = random.choices(
            [random.randint(2015, 2023), random.randint(1990, 2014),
             random.randint(1975, 1989), random.randint(1960, 1974),
             random.randint(1940, 1959)],
            weights=[0.08, 0.30, 0.27, 0.22, 0.13],
        )[0]
        enroll_start = random.choices(
            [date(2024, 1, 1), date(2024, 7, 1), date(2025, 1, 1)],
            weights=[0.70, 0.10, 0.20],
        )[0]
        # ~12% disenroll before the end of the window
        if random.random() < 0.12:
            enroll_end = daterange_random(enroll_start + timedelta(days=90), date(2025, 12, 31))
        else:
            enroll_end = None
        members.append({
            "member_id": f"M{i:06d}",
            "gender": random.choice(["F", "M"]),
            "birth_year": birth_year,
            "state": random.choice(STATES),
            "plan_type": random.choices(PLAN_TYPES, weights=PLAN_WEIGHTS)[0],
            "enrollment_start": enroll_start.isoformat(),
            "enrollment_end": enroll_end.isoformat() if enroll_end else "",
        })
    return members


def gen_providers() -> list[dict]:
    providers = []
    for i in range(1, N_PROVIDERS + 1):
        providers.append({
            "provider_id": f"P{i:05d}",
            "provider_name": fake.company() + " " + random.choice(
                ["Clinic", "Medical Group", "Health Center", "Associates", "Care"]),
            "specialty": random.choice(SPECIALTIES),
            "state": random.choice(STATES),
            "network_status": random.choices(
                ["In-Network", "Out-of-Network"], weights=[0.85, 0.15])[0],
        })
    return providers


def gen_claims(members: list[dict], providers: list[dict]) -> list[dict]:
    claims = []
    window_start, window_end = date(2024, 1, 1), date(2025, 12, 31)
    # Weight members so a minority are high utilizers
    member_weights = [random.choices([1, 3, 8], weights=[0.80, 0.15, 0.05])[0]
                      for _ in members]
    prov_by_specialty: dict[str, list[dict]] = {}
    for p in providers:
        prov_by_specialty.setdefault(p["specialty"], []).append(p)

    for i in range(1, N_CLAIMS + 1):
        member = random.choices(members, weights=member_weights)[0]
        claim_type = random.choices(["Medical", "Pharmacy"], weights=[0.75, 0.25])[0]
        service_date = daterange_random(window_start, window_end)

        if claim_type == "Pharmacy":
            provider = random.choice(providers)
            diagnosis = random.choice(DIAGNOSES)[0]
            procedure = random.choice(PHARMACY_PROCEDURES)
            billed = round(random.lognormvariate(4.4, 0.8), 2)      # median ~ $81
        else:
            diagnosis, specialty = random.choice(DIAGNOSES)
            pool = prov_by_specialty.get(specialty, providers)
            provider = random.choice(pool) if random.random() < 0.8 else random.choice(providers)
            procedure = random.choice(MEDICAL_PROCEDURES)
            billed = round(random.lognormvariate(5.8, 0.9), 2)      # median ~ $330

        billed = max(billed, 5.0)
        allowed = round(billed * random.uniform(0.55, 0.85), 2)

        # Denial probability ~10% overall; higher out-of-network
        p_denied = 0.16 if provider["network_status"] == "Out-of-Network" else 0.09
        r = random.random()
        if r < p_denied:
            status, denial_reason = "Denied", random.choices(
                DENIAL_REASONS, weights=DENIAL_WEIGHTS)[0]
            paid = 0.00
        elif r < p_denied + 0.04:
            status, denial_reason, paid = "Pending", "", 0.00
        else:
            status, denial_reason = "Paid", ""
            paid = round(allowed * random.uniform(0.75, 0.95), 2)

        claims.append({
            "claim_id": f"C{i:07d}",
            "member_id": member["member_id"],
            "provider_id": provider["provider_id"],
            "service_date": service_date.isoformat(),
            "claim_type": claim_type,
            "diagnosis_code": diagnosis,
            "procedure_code": procedure,
            "billed_amount": f"{billed:.2f}",
            "allowed_amount": f"{allowed:.2f}",
            "paid_amount": f"{paid:.2f}",
            "claim_status": status,
            "denial_reason": denial_reason,
        })
    return claims


def write_csv(name: str, rows: list[dict]) -> None:
    path = OUT_DIR / name
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{path}: {len(rows):,} rows")


def main() -> None:
    members = gen_members()
    providers = gen_providers()
    claims = gen_claims(members, providers)
    write_csv("members.csv", members)
    write_csv("providers.csv", providers)
    write_csv("claims.csv", claims)
    denied = sum(1 for c in claims if c["claim_status"] == "Denied")
    print(f"Denial rate: {denied / len(claims):.1%} ({denied:,} denied of {len(claims):,})")


if __name__ == "__main__":
    main()
