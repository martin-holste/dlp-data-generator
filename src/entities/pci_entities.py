"""PCI-DSS entity factory for generating realistic synthetic payment card data."""

from src.entities.base import EntityFactory
from faker import Faker


def _luhn_check_digit(digits: list[int]) -> int:
    """Compute the Luhn check digit for a sequence of digits.
    The check digit is appended to make the full number pass the Luhn test."""
    # Process from rightmost digit (which will be the check digit position).
    # Double every second digit from the right of the payload.
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 0:
            # These are at odd positions from the right in the final number
            # (since check digit will be at position 0), so they get doubled.
            doubled = d * 2
            total += doubled - 9 if doubled > 9 else doubled
        else:
            total += d
    return (10 - (total % 10)) % 10


class PciEntityFactory(EntityFactory):
    """Factory for generating synthetic PCI-DSS payment card entities."""

    CARD_TYPES = ["Visa", "Mastercard", "Amex", "Discover"]

    def supported_types(self) -> list[str]:
        return [
            "credit_card_number",
            "cvv",
            "card_expiry",
            "cardholder_name",
            "card_type",
            "merchant_id",
            "transaction_id",
            "transaction_amount",
        ]

    def generate(self, entity_type: str) -> str:
        method = getattr(self, f"_generate_{entity_type}", None)
        if method is None:
            raise ValueError(f"Unsupported entity type: {entity_type}")
        return method()

    def _pick_card_type(self) -> str:
        return self.fake.random.choice(self.CARD_TYPES)

    def _generate_card_number_for_type(self, card_type: str) -> tuple[str, str]:
        """Generate a Luhn-valid card number for the given type.
        Returns (card_number, card_type)."""
        if card_type == "Visa":
            prefix = [4]
            total_length = 16
        elif card_type == "Mastercard":
            second_digit = self.fake.random.randint(1, 5)
            prefix = [5, second_digit]
            total_length = 16
        elif card_type == "Amex":
            second_digit = self.fake.random.choice([4, 7])
            prefix = [3, second_digit]
            total_length = 15
        elif card_type == "Discover":
            if self.fake.random.random() < 0.5:
                prefix = [6, 0, 1, 1]
            else:
                prefix = [6, 5]
            total_length = 16
        else:
            raise ValueError(f"Unknown card type: {card_type}")

        # Fill remaining digits (excluding check digit)
        remaining_count = total_length - len(prefix) - 1
        body = prefix + [self.fake.random.randint(0, 9) for _ in range(remaining_count)]
        check = _luhn_check_digit(body)
        all_digits = body + [check]
        return "".join(str(d) for d in all_digits), card_type

    def _generate_credit_card_number(self) -> str:
        card_type = self._pick_card_type()
        number, _ = self._generate_card_number_for_type(card_type)
        return number

    def _generate_cvv(self) -> str:
        # Amex uses 4-digit CVV, others use 3-digit.
        # Since we don't track state between calls, randomly pick with
        # the same distribution as card types (25% Amex = 4 digits).
        card_type = self._pick_card_type()
        if card_type == "Amex":
            return f"{self.fake.random.randint(0, 9999):04d}"
        return f"{self.fake.random.randint(0, 999):03d}"

    def _generate_card_expiry(self) -> str:
        # Generate future expiry dates: 1-60 months from now
        import datetime
        today = datetime.date.today()
        months_ahead = self.fake.random.randint(1, 60)
        future_month = today.month + months_ahead
        future_year = today.year + (future_month - 1) // 12
        future_month = ((future_month - 1) % 12) + 1
        yy = future_year % 100
        return f"{future_month:02d}/{yy:02d}"

    def _generate_cardholder_name(self) -> str:
        first = self.fake.first_name()
        last = self.fake.last_name()
        return f"{first} {last}".upper()

    def _generate_card_type(self) -> str:
        return self._pick_card_type()

    def _generate_merchant_id(self) -> str:
        chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        suffix = "".join(self.fake.random.choice(chars) for _ in range(10))
        return f"MID-{suffix}"

    def _generate_transaction_id(self) -> str:
        chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        suffix = "".join(self.fake.random.choice(chars) for _ in range(12))
        return f"TXN-{suffix}"

    def _generate_transaction_amount(self) -> str:
        # Transaction amounts: $0.01 to $99,999.99
        amount = self.fake.random.uniform(0.01, 99_999.99)
        return f"${amount:,.2f}"
