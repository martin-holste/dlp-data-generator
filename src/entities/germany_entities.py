import string

from src.entities.base import EntityFactory


class GermanyEntityFactory(EntityFactory):
    """Factory for Germany-specific identity documents and numbers."""

    def supported_types(self) -> list[str]:
        return [
            "personalausweis",
            "steuer_id",
            "sozialversicherungsnummer",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "personalausweis": self._personalausweis,
            "steuer_id": self._steuer_id,
            "sozialversicherungsnummer": self._sozialversicherungsnummer,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _personalausweis(self) -> str:
        """Generate a 10-character German ID card (Personalausweis) number.

        Format: LNNNNNNNND where L is an uppercase letter, N are digits,
        and the last digit is a check digit.
        The newer format uses alphanumeric characters: a mix of uppercase letters
        and digits for 10 characters total.
        """
        charset = string.ascii_uppercase + string.digits
        # Generate 9 random alphanumeric characters
        chars = [self.fake.random.choice(charset) for _ in range(9)]

        # Compute check digit using the standard German ID algorithm
        # Weights cycle: 7, 3, 1
        weights = [7, 3, 1]
        total = 0
        for i, ch in enumerate(chars):
            if ch.isdigit():
                value = int(ch)
            else:
                value = ord(ch) - ord("A") + 10
            total += value * weights[i % 3]

        check = total % 10
        chars.append(str(check))
        return "".join(chars)

    def _steuer_id(self) -> str:
        """Generate an 11-digit German tax identification number (Steuerliche Identifikationsnummer).

        Rules:
        - 11 digits total, first digit is not 0
        - Among the first 10 digits, exactly one digit appears twice and one digit
          does not appear at all (from 0-9). The remaining 8 digits each appear once.
        - The 11th digit is a check digit.

        We simplify by generating digits that satisfy the structural constraint,
        then computing the check digit.
        """
        # Build first 10 digits: one digit appears twice, one digit is absent
        available = list(range(0, 10))
        self.fake.random.shuffle(available)

        # The digit that will be absent
        absent = available.pop()
        # The digit that will appear twice (pick from remaining)
        doubled = self.fake.random.choice(available)

        # Build the pool: each of the 9 remaining digits once, plus the doubled digit once more
        pool = list(available) + [doubled]
        self.fake.random.shuffle(pool)

        # Ensure first digit is not 0
        while pool[0] == 0:
            self.fake.random.shuffle(pool)

        # Compute check digit using the official algorithm (modifiziertes Verfahren nach ISO 7064)
        product = 10
        for digit in pool:
            total = (digit + product) % 10
            if total == 0:
                total = 10
            product = (total * 2) % 11

        check = (11 - product) % 10
        pool.append(check)
        return "".join(str(d) for d in pool)

    def _sozialversicherungsnummer(self) -> str:
        """Generate a 12-character German social insurance number (Sozialversicherungsnummer).

        Format: DDMMYYXLNNNP
        - DD: day of birth (01-28 for safety)
        - MM: month of birth (01-12)
        - YY: year of birth (2 digits)
        - X: first letter of birth name (uppercase)
        - L: area code letter (00-99 encoded, we use 2 digits)
        - NNN: 3-digit serial number (odd for male, even for female)
        - P: check digit

        Actual format: BBDDMMYY A ZZ NNN P (12 chars total, no spaces)
        More accurately: area(2) + DDMMYY(6) + initial(1) + serial(2) + check(1) = 12

        Standard form: 12 characters = 2-digit area + DDMMYY + birth-name-initial + 2-digit-order + check
        """
        area = self.fake.random.randint(2, 79)
        day = self.fake.random.randint(1, 28)
        month = self.fake.random.randint(1, 12)
        year = self.fake.random.randint(0, 99)
        initial = self.fake.random.choice(string.ascii_uppercase)
        order = self.fake.random.randint(0, 49)

        base = f"{area:02d}{day:02d}{month:02d}{year:02d}{initial}{order:02d}"

        # Check digit calculation using the standard letter->number mapping
        # Letters are mapped: A=01, B=02, ..., Z=26 (two-digit contribution each)
        # Each position has an alternating weight of 1 or 2 (odd/even positions)
        # Cross sums of products are summed, check digit = sum mod 10

        letter_values = {chr(ord("A") + i): i + 1 for i in range(26)}

        expanded_digits = []
        for ch in base:
            if ch.isdigit():
                expanded_digits.append(int(ch))
            else:
                val = letter_values[ch]
                expanded_digits.append(val // 10)
                expanded_digits.append(val % 10)

        # Apply alternating weights (positions are 1-based, odd=1 even=2... but
        # the standard uses series weights on the expanded digit string)
        weights_cycle = [2, 1, 2, 5, 7, 1, 2, 1, 2, 1, 2, 1]
        # We need to handle the variable length from letter expansion
        # Use the simpler standard approach: weight pattern for the 12-position base
        # Actually, compute cross-sum products with alternating 1,2 weights
        total = 0
        for i, d in enumerate(expanded_digits):
            weight = 2 if i % 2 == 0 else 1
            product = d * weight
            # Cross sum of product
            total += product // 10 + product % 10

        check = total % 10
        return f"{base}{check}"
