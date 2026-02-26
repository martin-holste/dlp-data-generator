import string

from src.entities.base import EntityFactory


class IndiaEntityFactory(EntityFactory):
    """Factory for India-specific identity documents and numbers."""

    def supported_types(self) -> list[str]:
        return [
            "aadhaar",
            "pan",
            "voter_id",
            "indian_passport",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "aadhaar": self._aadhaar,
            "pan": self._pan,
            "voter_id": self._voter_id,
            "indian_passport": self._indian_passport,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _aadhaar(self) -> str:
        """Generate a 12-digit Aadhaar number.

        The first digit cannot be 0 or 1.
        Formatted as NNNN NNNN NNNN for readability (but returned without spaces
        to keep it as a pure value).
        """
        first_digit = self.fake.random.randint(2, 9)
        remaining = "".join(str(self.fake.random.randint(0, 9)) for _ in range(11))
        return f"{first_digit}{remaining}"

    def _pan(self) -> str:
        """Generate an Indian PAN (Permanent Account Number).

        Format: LLLLLNNNNL
        - First 3 letters: alphabetic series (AAA-ZZZ)
        - 4th letter: holder type (C=Company, P=Person, H=HUF, F=Firm, A=AOP, T=Trust, etc.)
          We use common types.
        - 5th letter: first letter of surname/name
        - 4 digits: sequential number (0001-9999)
        - 1 letter: alphabetic check character
        """
        first_three = "".join(
            self.fake.random.choice(string.ascii_uppercase) for _ in range(3)
        )
        # Fourth character: holder type
        holder_types = "PCFHATBLJG"
        fourth = self.fake.random.choice(holder_types)
        # Fifth character: first letter of surname
        fifth = self.fake.random.choice(string.ascii_uppercase)
        # Four digits
        digits = self.fake.random.randint(1, 9999)
        # Check letter
        check = self.fake.random.choice(string.ascii_uppercase)

        return f"{first_three}{fourth}{fifth}{digits:04d}{check}"

    def _voter_id(self) -> str:
        """Generate an Indian Voter ID (EPIC number).

        Format: 3 uppercase letters + 7 digits
        The 3-letter prefix typically represents the state/district.
        """
        prefix = "".join(
            self.fake.random.choice(string.ascii_uppercase) for _ in range(3)
        )
        number = self.fake.random.randint(1000000, 9999999)
        return f"{prefix}{number}"

    def _indian_passport(self) -> str:
        """Generate an Indian passport number.

        Format: 1 uppercase letter + 7 digits
        The letter indicates the passport office (A-Z).
        """
        letter = self.fake.random.choice(string.ascii_uppercase)
        number = self.fake.random.randint(1000000, 9999999)
        return f"{letter}{number}"
