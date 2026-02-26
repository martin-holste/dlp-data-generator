import string

from src.entities.base import EntityFactory


class UKEntityFactory(EntityFactory):
    """Factory for UK-specific identity documents and numbers."""

    # Prefix pairs that are not valid for NINOs
    _NINO_INVALID_PREFIXES = {"BG", "GB", "NK", "KN", "TN", "NT", "ZZ"}

    # Letters that are never used as the first character of a NINO prefix
    _NINO_INVALID_FIRST = set("DFIQUV")

    # Letters that are never used as the second character of a NINO prefix
    _NINO_INVALID_SECOND = set("DFIQUVO")

    # Valid suffix letters for NINO
    _NINO_SUFFIXES = "ABCD"

    def supported_types(self) -> list[str]:
        return [
            "nino",
            "nhs_number",
            "uk_passport",
            "uk_driving_licence",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "nino": self._nino,
            "nhs_number": self._nhs_number,
            "uk_passport": self._uk_passport,
            "uk_driving_licence": self._uk_driving_licence,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _nino(self) -> str:
        """Generate a UK National Insurance Number in format LLNNNNNNL.

        Two prefix letters (avoiding invalid combinations), six digits, one suffix letter.
        """
        valid_first = [c for c in string.ascii_uppercase if c not in self._NINO_INVALID_FIRST]
        valid_second = [c for c in string.ascii_uppercase if c not in self._NINO_INVALID_SECOND]

        while True:
            first = self.fake.random.choice(valid_first)
            second = self.fake.random.choice(valid_second)
            prefix = first + second
            if prefix not in self._NINO_INVALID_PREFIXES:
                break

        digits = "".join(str(self.fake.random.randint(0, 9)) for _ in range(6))
        suffix = self.fake.random.choice(self._NINO_SUFFIXES)
        return f"{prefix}{digits}{suffix}"

    def _nhs_number(self) -> str:
        """Generate a 10-digit NHS number with a valid check digit (modulus 11).

        The first 9 digits are random, and the 10th is a check digit calculated
        using the modulus 11 algorithm. If the check digit is 10, regenerate.
        """
        while True:
            digits = [self.fake.random.randint(0, 9) for _ in range(9)]

            # Modulus 11 check digit calculation
            # Multiply each of the first 9 digits by (11 - position), where position is 1-based
            total = sum(d * (11 - i) for i, d in enumerate(digits, start=1))
            remainder = total % 11
            check = 11 - remainder

            if check == 11:
                check = 0
            if check == 10:
                # Invalid check digit, regenerate
                continue

            digits.append(check)
            return "".join(str(d) for d in digits)

    def _uk_passport(self) -> str:
        """Generate a 9-digit UK passport number."""
        number = self.fake.random.randint(100000000, 999999999)
        return str(number)

    def _uk_driving_licence(self) -> str:
        """Generate a 16-character UK driving licence number.

        Format: SSSSS YMMDD Y9999
        - 5 chars: first 5 of surname (padded with 9s if shorter)
        - 1 digit: decade digit of birth year
        - 1 digit: month (with bit 5 set for female, we randomly choose)
        - 2 digits: day of birth
        - 1 digit: year digit of birth year
        - 2 digits: serial/tie-breaker
        - 2 chars: random letters
        - 1 digit: check digit
        Total: 16 characters
        """
        # Generate a surname and take the first 5 letters, uppercased, padded with 9
        surname = self.fake.last_name().upper()
        surname_part = surname[:5].ljust(5, "9")
        # Replace any non-alpha chars
        surname_part = "".join(
            c if c in string.ascii_uppercase else "9" for c in surname_part
        )

        # Generate a birth date
        dob = self.fake.date_of_birth(minimum_age=17, maximum_age=80)
        year_decade = (dob.year % 100) // 10
        year_unit = dob.year % 10
        month = dob.month
        # Randomly assign female flag (adds 50 to month)
        is_female = self.fake.random.choice([True, False])
        if is_female:
            month += 50
        day = dob.day

        serial = self.fake.random.randint(0, 99)
        random_letters = (
            self.fake.random.choice(string.ascii_uppercase)
            + self.fake.random.choice(string.ascii_uppercase)
        )
        check_digit = self.fake.random.randint(0, 9)

        licence = (
            f"{surname_part}"
            f"{year_decade}"
            f"{month:02d}"
            f"{day:02d}"
            f"{year_unit}"
            f"{serial:02d}"
            f"{random_letters}"
            f"{check_digit}"
        )
        return licence
