import string

from src.entities.base import EntityFactory


class USEntityFactory(EntityFactory):
    """Factory for US-specific identity documents and numbers."""

    # State driver's license format patterns
    # Each state has a specific format; we cover a representative set
    _DL_FORMATS = {
        "AL": ("D#######", "Alabama"),
        "AK": ("#######", "Alaska"),
        "AZ": ("L########", "Arizona"),
        "AR": ("#########", "Arkansas"),
        "CA": ("L#######", "California"),
        "CO": ("##-###-####", "Colorado"),
        "CT": ("#########", "Connecticut"),
        "DE": ("#######", "Delaware"),
        "FL": ("L###-###-##-###-#", "Florida"),
        "GA": ("#########", "Georgia"),
        "HI": ("H########", "Hawaii"),
        "ID": ("LL######L", "Idaho"),
        "IL": ("L###-####-####", "Illinois"),
        "IN": ("####-##-####", "Indiana"),
        "IA": ("###LL####", "Iowa"),
        "KS": ("L##-##-####", "Kansas"),
        "KY": ("L##-###-###", "Kentucky"),
        "LA": ("########", "Louisiana"),
        "ME": ("#######", "Maine"),
        "MD": ("L-###-###-###-###", "Maryland"),
        "MA": ("S#########", "Massachusetts"),
        "MI": ("L-###-###-###-###", "Michigan"),
        "MN": ("L############", "Minnesota"),
        "MS": ("###-##-####", "Mississippi"),
        "MO": ("L#########", "Missouri"),
        "MT": ("#############", "Montana"),
        "NE": ("L########", "Nebraska"),
        "NV": ("############", "Nevada"),
        "NH": ("##LLL#####", "New Hampshire"),
        "NJ": ("L####-#####-#####", "New Jersey"),
        "NM": ("#########", "New Mexico"),
        "NY": ("###-###-###", "New York"),
        "NC": ("############", "North Carolina"),
        "ND": ("LLL-##-####", "North Dakota"),
        "OH": ("LL######", "Ohio"),
        "OK": ("L#########", "Oklahoma"),
        "OR": ("#######", "Oregon"),
        "PA": ("########", "Pennsylvania"),
        "RI": ("#######", "Rhode Island"),
        "SC": ("###-##-####", "South Carolina"),
        "SD": ("########", "South Dakota"),
        "TN": ("#########", "Tennessee"),
        "TX": ("########", "Texas"),
        "UT": ("####-#####", "Utah"),
        "VT": ("#######L", "Vermont"),
        "VA": ("L##-##-####", "Virginia"),
        "WA": ("LLLLL#L###L", "Washington"),
        "WV": ("L######", "West Virginia"),
        "WI": ("L###-####-####-##", "Wisconsin"),
        "WY": ("#########", "Wyoming"),
    }

    def supported_types(self) -> list[str]:
        return [
            "ssn",
            "ein",
            "itin",
            "us_drivers_license",
            "us_passport",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "ssn": self._ssn,
            "ein": self._ein,
            "itin": self._itin,
            "us_drivers_license": self._us_drivers_license,
            "us_passport": self._us_passport,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _ssn(self) -> str:
        """Generate SSN in NNN-NN-NNNN format.

        Area number (first 3 digits): 001-899, excluding 666.
        Group number (middle 2 digits): 01-99.
        Serial number (last 4 digits): 0001-9999.
        """
        while True:
            area = self.fake.random.randint(1, 899)
            if area != 666:
                break
        group = self.fake.random.randint(1, 99)
        serial = self.fake.random.randint(1, 9999)
        return f"{area:03d}-{group:02d}-{serial:04d}"

    def _ein(self) -> str:
        """Generate EIN in NN-NNNNNNN format."""
        prefix = self.fake.random.randint(10, 99)
        serial = self.fake.random.randint(0, 9999999)
        return f"{prefix:02d}-{serial:07d}"

    def _itin(self) -> str:
        """Generate ITIN in 9NN-NN-NNNN format.

        First digit is always 9. Second digit is 7 or 8.
        """
        second_digit = self.fake.random.choice([7, 8])
        third_digit = self.fake.random.randint(0, 9)
        group = self.fake.random.randint(0, 99)
        serial = self.fake.random.randint(0, 9999)
        return f"9{second_digit}{third_digit}-{group:02d}-{serial:04d}"

    def _us_drivers_license(self) -> str:
        """Generate a state-appropriate US driver's license number."""
        state_code = self.fake.random.choice(list(self._DL_FORMATS.keys()))
        pattern, _ = self._DL_FORMATS[state_code]
        license_num = self._expand_dl_pattern(pattern)
        return f"{state_code}-{license_num}"

    def _expand_dl_pattern(self, pattern: str) -> str:
        """Expand a driver's license pattern where # = digit, L = uppercase letter,
        D = digit 1-9, S = letter S, and other chars are literal."""
        result = []
        for ch in pattern:
            if ch == "#":
                result.append(str(self.fake.random.randint(0, 9)))
            elif ch == "L":
                result.append(self.fake.random.choice(string.ascii_uppercase))
            elif ch == "D":
                result.append(str(self.fake.random.randint(1, 9)))
            elif ch == "S":
                result.append("S")
            else:
                result.append(ch)
        return "".join(result)

    def _us_passport(self) -> str:
        """Generate a 9-digit US passport number."""
        number = self.fake.random.randint(100000000, 999999999)
        return str(number)
