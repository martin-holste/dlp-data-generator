import string

from src.entities.base import EntityFactory


class JapanEntityFactory(EntityFactory):
    """Factory for Japan-specific identity documents and numbers."""

    def supported_types(self) -> list[str]:
        return [
            "my_number",
            "japanese_passport",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "my_number": self._my_number,
            "japanese_passport": self._japanese_passport,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _my_number(self) -> str:
        """Generate a 12-digit Japanese Individual Number (My Number).

        The first 11 digits are random (first digit non-zero), and the 12th
        digit is a check digit computed as follows:
        - For positions 1..11 (from right, 1-indexed), compute Pn and Qn:
          Qn = (n + 1) if n <= 6, else (n - 5)
        - Check digit = remainder of sum(Pn * Qn) / 11
          If remainder <= 1, check digit = 0
          Otherwise, check digit = 11 - remainder
        """
        digits = [self.fake.random.randint(1, 9)]  # first digit non-zero
        for _ in range(10):
            digits.append(self.fake.random.randint(0, 9))

        # Compute check digit
        # digits[0] is the leftmost (P11 in right-to-left indexing)
        # Position n from the right: digits[10] is n=1, digits[9] is n=2, ..., digits[0] is n=11
        total = 0
        for i, d in enumerate(digits):
            n = 11 - i  # position from right (1-based)
            if n <= 6:
                q = n + 1
            else:
                q = n - 5
            total += d * q

        remainder = total % 11
        if remainder <= 1:
            check = 0
        else:
            check = 11 - remainder

        digits.append(check)
        return "".join(str(d) for d in digits)

    def _japanese_passport(self) -> str:
        """Generate a Japanese passport number: 2 uppercase letters + 7 digits."""
        letters = (
            self.fake.random.choice(string.ascii_uppercase)
            + self.fake.random.choice(string.ascii_uppercase)
        )
        number = self.fake.random.randint(1000000, 9999999)
        return f"{letters}{number}"
