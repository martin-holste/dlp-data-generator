"""Financial / SOX / GLBA entity factory for generating realistic synthetic financial data."""

from src.entities.base import EntityFactory
from faker import Faker


# ISO 3166-1 alpha-2 country codes with valid SWIFT location codes
SWIFT_COUNTRIES = [
    "DE", "GB", "FR", "NL", "CH", "AT", "BE", "IT", "ES", "SE",
    "NO", "DK", "FI", "IE", "LU", "PT", "AU", "JP", "SG", "HK",
]

# IBAN formats: country code -> (total length, bank/branch format description)
IBAN_SPECS = {
    "DE": {"length": 22, "bban_digits": 18},  # 8-digit bank code + 10-digit account
    "GB": {"length": 22, "bban_alpha": 4, "bban_digits": 14},  # 4-letter bank + 14 digits
    "FR": {"length": 27, "bban_digits": 23},  # 5-digit bank + 5-digit branch + 11-digit acct + 2 check
    "NL": {"length": 18, "bban_alpha": 4, "bban_digits": 10},  # 4-letter bank + 10-digit account
    "CH": {"length": 21, "bban_digits": 17},  # 5-digit bank + 12-digit account
    "AT": {"length": 20, "bban_digits": 16},  # 5-digit bank + 11-digit account
    "ES": {"length": 24, "bban_digits": 20},  # 4 bank + 4 branch + 2 check + 10 acct
    "IT": {"length": 27, "bban_alpha": 1, "bban_digits": 22},  # 1 check letter + 5 bank + 5 branch + 12 acct
    "BE": {"length": 16, "bban_digits": 12},  # 3 bank + 7 account + 2 check
    "LU": {"length": 20, "bban_alpha": 0, "bban_digits": 16},  # 3 bank + 13 account
}


def _iban_check_digits(country_code: str, bban: str) -> str:
    """Compute the two IBAN check digits using mod-97 (ISO 7064)."""
    # Move country code + "00" to end, replace letters with numbers (A=10 .. Z=35)
    rearranged = bban + country_code + "00"
    numeric_str = ""
    for ch in rearranged:
        if ch.isdigit():
            numeric_str += ch
        else:
            numeric_str += str(ord(ch.upper()) - ord("A") + 10)
    remainder = int(numeric_str) % 97
    check = 98 - remainder
    return f"{check:02d}"


def _valid_routing_check(eight_digits: list[int]) -> int:
    """Compute the ABA routing number check digit.
    Weights cycle: 3, 7, 1, 3, 7, 1, 3, 7 for positions 1-8.
    Check digit = (10 - (sum mod 10)) mod 10."""
    weights = [3, 7, 1, 3, 7, 1, 3, 7]
    total = sum(d * w for d, w in zip(eight_digits, weights))
    return (10 - (total % 10)) % 10


class FinancialEntityFactory(EntityFactory):
    """Factory for generating synthetic financial / SOX / GLBA entities."""

    def supported_types(self) -> list[str]:
        return [
            "bank_account_number",
            "routing_number",
            "swift_code",
            "iban",
            "revenue_figure",
            "loan_amount",
            "interest_rate",
            "account_balance",
            "tax_id",
            "financial_statement_ref",
        ]

    def generate(self, entity_type: str) -> str:
        method = getattr(self, f"_generate_{entity_type}", None)
        if method is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return method()

    def _generate_bank_account_number(self) -> str:
        length = self.fake.random.randint(8, 12)
        digits = "".join(str(self.fake.random.randint(0, 9)) for _ in range(length))
        # Ensure it doesn't start with 0
        if digits[0] == "0":
            digits = str(self.fake.random.randint(1, 9)) + digits[1:]
        return digits

    def _generate_routing_number(self) -> str:
        # ABA routing numbers: first two digits indicate Federal Reserve district (01-12)
        # or other valid ranges (21-32 for thrifts, 61-72 for electronic, 80 for traveler's checks)
        first_two_options = list(range(1, 13)) + list(range(21, 33)) + list(range(61, 73))
        first_two = self.fake.random.choice(first_two_options)
        d1 = first_two // 10
        d2 = first_two % 10
        remaining = [self.fake.random.randint(0, 9) for _ in range(6)]
        eight_digits = [d1, d2] + remaining
        check = _valid_routing_check(eight_digits)
        return "".join(str(d) for d in eight_digits) + str(check)

    def _generate_swift_code(self) -> str:
        # SWIFT/BIC format: 4 bank letters + 2 country letters + 2 location alphanumeric + optional 3 branch
        bank_chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        location_chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        bank = "".join(self.fake.random.choice(bank_chars) for _ in range(4))
        country = self.fake.random.choice(SWIFT_COUNTRIES)
        location = "".join(self.fake.random.choice(location_chars) for _ in range(2))
        # 50% chance of including branch code
        if self.fake.random.random() < 0.5:
            branch = "".join(self.fake.random.choice(location_chars) for _ in range(3))
            return f"{bank}{country}{location}{branch}"
        return f"{bank}{country}{location}"

    def _generate_iban(self) -> str:
        country = self.fake.random.choice(list(IBAN_SPECS.keys()))
        spec = IBAN_SPECS[country]
        alpha_chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        bban_alpha_count = spec.get("bban_alpha", 0)
        bban_digit_count = spec.get("bban_digits", 0)

        alpha_part = "".join(self.fake.random.choice(alpha_chars) for _ in range(bban_alpha_count))
        digit_part = "".join(str(self.fake.random.randint(0, 9)) for _ in range(bban_digit_count))
        bban = alpha_part + digit_part

        check = _iban_check_digits(country, bban)
        iban = f"{country}{check}{bban}"

        # Format with spaces every 4 characters
        return " ".join(iban[i:i + 4] for i in range(0, len(iban), 4))

    def _generate_revenue_figure(self) -> str:
        # Revenue: typically large amounts, $100K to $999M
        dollars = self.fake.random.randint(100_000, 999_999_999)
        cents = self.fake.random.randint(0, 99)
        return f"${dollars:,.2f}" if cents == 0 else f"${dollars + cents / 100:,.2f}"

    def _generate_loan_amount(self) -> str:
        # Loans: $1K to $10M
        dollars = self.fake.random.randint(1_000, 10_000_000)
        return f"${dollars:,.2f}"

    def _generate_interest_rate(self) -> str:
        # Interest rates: 0.25% to 29.99%
        rate = self.fake.random.uniform(0.25, 29.99)
        return f"{rate:.2f}%"

    def _generate_account_balance(self) -> str:
        # Account balance: can be negative (overdraft) up to large positive
        is_negative = self.fake.random.random() < 0.05  # 5% chance of negative
        amount = self.fake.random.uniform(0.01, 5_000_000.00)
        if is_negative:
            amount = self.fake.random.uniform(0.01, 5_000.00)
            return f"-${amount:,.2f}"
        return f"${amount:,.2f}"

    def _generate_tax_id(self) -> str:
        # EIN format: XX-XXXXXXX
        # First two digits are valid EIN prefixes
        valid_prefixes = [
            10, 12, 13, 14, 15, 16, 20, 21, 22, 23, 24, 25, 26, 27,
            30, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44,
            45, 46, 47, 48, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59,
            60, 61, 62, 63, 64, 65, 66, 67, 68, 71, 72, 73, 74, 75,
            76, 77, 80, 81, 82, 83, 84, 85, 86, 87, 88, 90, 91, 92,
            93, 94, 95, 98, 99,
        ]
        prefix = self.fake.random.choice(valid_prefixes)
        suffix = self.fake.random.randint(0, 9999999)
        return f"{prefix:02d}-{suffix:07d}"

    def _generate_financial_statement_ref(self) -> str:
        year = self.fake.random.randint(2018, 2025)
        quarter = self.fake.random.choice(["Q1", "Q2", "Q3", "Q4"])
        seq = self.fake.random.randint(1, 9999)
        return f"FS-{year}-{quarter}-{seq:04d}"
