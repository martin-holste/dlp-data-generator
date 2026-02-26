import string

from src.entities.base import EntityFactory


class FranceEntityFactory(EntityFactory):
    """Factory for France-specific identity documents and numbers."""

    # Metropolitan department codes (01-95, excluding 20 which is split into 2A/2B)
    _METRO_DEPARTMENTS = [f"{i:02d}" for i in range(1, 96) if i != 20]
    # Corsica
    _CORSICA_DEPARTMENTS = ["2A", "2B"]
    # Overseas departments
    _DOM_DEPARTMENTS = ["971", "972", "973", "974", "976"]

    def supported_types(self) -> list[str]:
        return [
            "nir",
            "cni",
            "french_passport",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "nir": self._nir,
            "cni": self._cni,
            "french_passport": self._french_passport,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _nir(self) -> str:
        """Generate a French NIR (INSEE number) with 15 digits.

        Structure (13 digits + 2-digit key):
        - 1 digit: sex (1 = male, 2 = female)
        - 2 digits: year of birth (00-99)
        - 2 digits: month of birth (01-12)
        - 2 or 3 digits: department code
        - 3 digits: commune code (within department)
        - 3 digits: order number (001-999)
        - 2 digits: control key = 97 - (first 13 digits mod 97)

        For Corsica departments (2A, 2B), the letter is replaced for the modulus
        calculation: 2A -> replace A with 0, 2B -> replace B with 0, then subtract.
        """
        sex = self.fake.random.choice([1, 2])
        year = self.fake.random.randint(0, 99)
        month = self.fake.random.randint(1, 12)

        # Choose department type
        dept_type = self.fake.random.choice(["metro", "metro", "metro", "corsica", "dom"])

        if dept_type == "corsica":
            dept = self.fake.random.choice(self._CORSICA_DEPARTMENTS)
            commune = self.fake.random.randint(1, 999)
            order = self.fake.random.randint(1, 999)

            # Build the display string (13 chars)
            display_13 = f"{sex}{year:02d}{month:02d}{dept}{commune:03d}{order:03d}"

            # For key calculation, replace letter for numeric computation
            # 2A -> subtract 1000000 from numeric interpretation using replacement
            numeric_dept = dept.replace("A", "0").replace("B", "0")
            numeric_13_str = f"{sex}{year:02d}{month:02d}{numeric_dept}{commune:03d}{order:03d}"
            numeric_13 = int(numeric_13_str)
            # Adjust for Corsica: 2A uses offset of -1000000, 2B uses offset of -2000000
            # Actually the standard method: replace 2A with 19 and 2B with 18 in positions
            # More precisely: for 2A, numeric value = value with "2A" replaced by "19"
            # and for 2B, numeric value = value with "2B" replaced by "18"
            if dept == "2A":
                adjusted = f"{sex}{year:02d}{month:02d}19{commune:03d}{order:03d}"
            else:
                adjusted = f"{sex}{year:02d}{month:02d}18{commune:03d}{order:03d}"
            numeric_13 = int(adjusted)
            key = 97 - (numeric_13 % 97)
            return f"{display_13}{key:02d}"

        elif dept_type == "dom":
            dept = self.fake.random.choice(self._DOM_DEPARTMENTS)
            commune = self.fake.random.randint(1, 99)
            order = self.fake.random.randint(1, 999)
            # DOM: department is 3 digits, commune is 2 digits
            base_str = f"{sex}{year:02d}{month:02d}{dept}{commune:02d}{order:03d}"
            numeric_13 = int(base_str)
            key = 97 - (numeric_13 % 97)
            return f"{base_str}{key:02d}"

        else:
            dept = self.fake.random.choice(self._METRO_DEPARTMENTS)
            commune = self.fake.random.randint(1, 999)
            order = self.fake.random.randint(1, 999)
            base_str = f"{sex}{year:02d}{month:02d}{dept}{commune:03d}{order:03d}"
            numeric_13 = int(base_str)
            key = 97 - (numeric_13 % 97)
            return f"{base_str}{key:02d}"

    def _cni(self) -> str:
        """Generate a 12-digit French CNI (Carte Nationale d'Identite) number."""
        digits = "".join(str(self.fake.random.randint(0, 9)) for _ in range(12))
        return digits

    def _french_passport(self) -> str:
        """Generate a 9-character French passport number (2 digits + 2 letters + 5 digits)."""
        d1 = self.fake.random.randint(10, 99)
        letters = (
            self.fake.random.choice(string.ascii_uppercase)
            + self.fake.random.choice(string.ascii_uppercase)
        )
        d2 = self.fake.random.randint(10000, 99999)
        return f"{d1}{letters}{d2}"
