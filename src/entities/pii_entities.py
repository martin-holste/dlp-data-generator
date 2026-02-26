import string

from src.entities.base import EntityFactory


class PIIEntityFactory(EntityFactory):
    """Factory for common PII entities: names, emails, phones, addresses, etc."""

    def supported_types(self) -> list[str]:
        return [
            "person_name",
            "email",
            "phone_number",
            "address",
            "date_of_birth",
            "ip_address",
            "username",
            "password",
        ]

    def generate(self, entity_type: str) -> str:
        generators = {
            "person_name": self._person_name,
            "email": self._email,
            "phone_number": self._phone_number,
            "address": self._address,
            "date_of_birth": self._date_of_birth,
            "ip_address": self._ip_address,
            "username": self._username,
            "password": self._password,
        }
        generator = generators.get(entity_type)
        if generator is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return generator()

    def _person_name(self) -> str:
        return self.fake.name()

    def _email(self) -> str:
        return self.fake.email()

    def _phone_number(self) -> str:
        return self.fake.phone_number()

    def _address(self) -> str:
        return self.fake.address().replace("\n", ", ")

    def _date_of_birth(self) -> str:
        dob = self.fake.date_of_birth(minimum_age=18, maximum_age=90)
        formats = [
            "%m/%d/%Y",
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%B %d, %Y",
            "%d %b %Y",
            "%m-%d-%Y",
        ]
        fmt = self.fake.random.choice(formats)
        return dob.strftime(fmt)

    def _ip_address(self) -> str:
        return self.fake.ipv4()

    def _username(self) -> str:
        return self.fake.user_name()

    def _password(self) -> str:
        length = self.fake.random.randint(10, 18)
        lower = string.ascii_lowercase
        upper = string.ascii_uppercase
        digits = string.digits
        special = "!@#$%^&*_+-="

        # Guarantee at least one of each category
        chars = [
            self.fake.random.choice(upper),
            self.fake.random.choice(lower),
            self.fake.random.choice(digits),
            self.fake.random.choice(special),
        ]

        all_chars = lower + upper + digits + special
        for _ in range(length - len(chars)):
            chars.append(self.fake.random.choice(all_chars))

        self.fake.random.shuffle(chars)
        return "".join(chars)
