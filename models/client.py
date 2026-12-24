"""מחלקת לקוח לניהול פרטי הזוג והחתונה המקושרת."""

from dataclasses import dataclass
from typing import Optional, TYPE_CHECKING

from exceptions import ValidationError
from validation import validate_email, validate_phone, validate_required

if TYPE_CHECKING:
    from .wedding import Wedding


@dataclass
class Client:
    """מייצגת לקוח ולשותף הזוג את פרטי הקשר והחתונה."""

    client_id: int
    partner1_name: str
    partner2_name: str
    phone: str
    email: str
    address: str = ""
    wedding: Optional["Wedding"] = None

    def __post_init__(self) -> None:
        """מאמת את פרטי הלקוח מיד עם יצירתו."""
        self._validate_details()

    def _validate_details(self) -> None:
        """מאמת את כל שדות הלקוח הנדרשים."""
        validate_required(self.partner1_name, "שם בן הזוג הראשון")
        validate_required(self.partner2_name, "שם בן הזוג השני")
        validate_required(self.phone, "מספר טלפון")
        validate_phone(self.phone)
        validate_required(self.email, "כתובת אימייל")
        validate_email(self.email)

    def add_wedding(self, wedding: "Wedding") -> None:
        """מקשרת חתונה ללקוח."""
        self.wedding = wedding

    def update_details(
        self,
        partner1_name: Optional[str] = None,
        partner2_name: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        address: Optional[str] = None,
    ) -> None:
        """מעדכן רק את פרטי הלקוח שהועברו ומאמת את התוצאה."""
        old_values = (
            self.partner1_name,
            self.partner2_name,
            self.phone,
            self.email,
            self.address,
        )
        if partner1_name is not None:
            self.partner1_name = partner1_name
        if partner2_name is not None:
            self.partner2_name = partner2_name
        if phone is not None:
            self.phone = phone
        if email is not None:
            self.email = email
        if address is not None:
            self.address = address
        try:
            self._validate_details()
        except ValidationError:
            (
                self.partner1_name,
                self.partner2_name,
                self.phone,
                self.email,
                self.address,
            ) = old_values
            raise

    def show_details(self) -> dict:
        """מחזיר מילון עם פרטי הלקוח והחתונה המקושרת."""
        return {
            "client_id": self.client_id,
            "partner1_name": self.partner1_name,
            "partner2_name": self.partner2_name,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "wedding_id": self.wedding.wedding_id if self.wedding else None,
        }
