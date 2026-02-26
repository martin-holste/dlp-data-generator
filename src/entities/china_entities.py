import string

from src.entities.base import EntityFactory


class ChinaEntityFactory(EntityFactory):
    """Factory for China-specific identity documents and numbers."""

    # Representative valid region codes (province-level administrative divisions)
    _REGION_CODES = [
        "110000",  # Beijing
        "120000",  # Tianjin
        "130000",  # Hebei
        "140000",  # Shanxi
        "150000",  # Inner Mongolia
        "210000",  # Liaoning
        "220000",  # Jilin
        "230000",  # Heilongjiang
        "310000",  # Shanghai
        "320000",  # Jiangsu
        "330000",  # Zhejiang
        "340000",  # Anhui
        "350000",  # Fujian
        "360000",  # Jiangxi
        "370000",  # Shandong
        "410000",  # Henan
        "420000",  # Hubei
        "430000",  # Hunan
        "440000",  # Guangdong
        "450000",  # Guangxi
        "460000",  # Hainan
        "500000",  # Chongqing
        "510000",  # Sichuan
        "520000",  # Guizhou
        "530000",  # Yunnan
        "540000",  # Tibet
        "610000",  # Shaanxi
        "620000",  # Gansu
        "630000",  # Qinghai
        "640000",  # Ningxia
        "650000",  # Xinjiang
        "710000",  # Taiwan (reserved)
        "810000",  # Hong Kong
        "820000",  # Macau
    ]

    # More specific district-level region codes for realism
    _DISTRICT_CODES = [
        "110101",  # Beijing Dongcheng
        "110105",  # Beijing Chaoyang
        "120101",  # Tianjin Heping
        "310101",  # Shanghai Huangpu
        "310104",  # Shanghai Xuhui
        "320102",  # Nanjing Xuanwu
        "330102",  # Hangzhou Shangcheng
        "440103",  # Guangzhou Liwan
        "440305",  # Shenzhen Nanshan
        "500101",  # Chongqing Wanzhou
        "510104",  # Chengdu Jinniu
        "420102",  # Wuhan Jiangan
        "430104",  # Changsha Yuelu
        "610102",  # Xi'an Xincheng
        "350102",  # Fuzhou Gulou
        "370102",  # Jinan Lixia
    ]

    def supported_types(self) -> list[str]:
        return [
            "resident_id",
            "chinese_passport",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "resident_id": self._resident_id,
            "chinese_passport": self._chinese_passport,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _resident_id(self) -> str:
        """Generate an 18-character Chinese Resident Identity Card number.

        Structure:
        - 6 digits: administrative region code
        - 8 digits: date of birth (YYYYMMDD)
        - 3 digits: sequence code (odd for male, even for female)
        - 1 character: check digit (0-9 or X)

        Check digit algorithm (ISO 7064 MOD 11-2):
        Weights for positions 1-17: [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        Sum = sum(digit[i] * weight[i])
        Check value lookup: (12 - (Sum mod 11)) mod 11 -> map 10 to 'X'
        """
        region = self.fake.random.choice(self._DISTRICT_CODES)

        # Date of birth
        dob = self.fake.date_of_birth(minimum_age=18, maximum_age=80)
        dob_str = dob.strftime("%Y%m%d")

        # Sequence code (001-999)
        sequence = self.fake.random.randint(1, 999)

        # Build first 17 digits
        first_17 = f"{region}{dob_str}{sequence:03d}"

        # Compute check digit
        weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
        check_map = "10X98765432"

        total = sum(int(first_17[i]) * weights[i] for i in range(17))
        check_index = total % 11
        check_char = check_map[check_index]

        return f"{first_17}{check_char}"

    def _chinese_passport(self) -> str:
        """Generate a Chinese passport number.

        Formats:
        - Regular passport: E + 8 digits (e-passport) or G + 8 digits (older format)
        """
        prefix = self.fake.random.choice(["E", "G"])
        number = self.fake.random.randint(10000000, 99999999)
        return f"{prefix}{number}"
