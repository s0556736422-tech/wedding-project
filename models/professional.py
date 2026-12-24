"""מחלקת איש מקצוע לניהול פרטים, זמינות ושיוכים לחתונות."""

from dataclasses import dataclass, field
from datetime import date
from typing import Iterable, Optional, TYPE_CHECKING

from exceptions import NotFoundError, ValidationError
from validation import validate_phone, validate_positive_number, validate_required

if TYPE_CHECKING:
    from .wedding import Wedding


@dataclass
class Professional:
    """מייצגת איש מקצוע ואת רשימת החתונות אליהן הוא משויך."""

    professional_id: int
    name: str
    domain: str
    phone: str
    service_price: float
    weddings: list["Wedding"] = field(default_factory=list)

    def __post_init__(self) -> None:
        """מאמת את פרטי איש המקצוע מיד עם יצירתו."""
        self._validate_details()

    def _validate_details(self) -> None:
        """מאמת את שם איש המקצוע, התחום, הטלפון והמחיר."""
        validate_required(self.name, "שם איש המקצוע")
        validate_required(self.domain, "תחום המקצוע")
        validate_phone(self.phone)
        validate_positive_number(self.service_price, "מחיר השירות")

    def update_details(
        self,
        name: Optional[str] = None,
        domain: Optional[str] = None,
        phone: Optional[str] = None,
        service_price: Optional[float] = None,
    ) -> None:
        """מעדכן את פרטי איש המקצוע ומחזיר את המצב הקודם במקרה של שגיאה."""
        old_values = (self.name, self.domain, self.phone, self.service_price)
        if name is not None:
            self.name = name
        if domain is not None:
            self.domain = domain
        if phone is not None:
            self.phone = phone
        if service_price is not None:
            self.service_price = service_price
        try:
            self._validate_details()
        except ValidationError:
            self.name, self.domain, self.phone, self.service_price = old_values
            raise

    def show_details(self) -> dict:
        """מחזיר מילון עם פרטי איש המקצוע ומזהי החתונות המשויכות."""
        return {
            "professional_id": self.professional_id,
            "name": self.name,
            "domain": self.domain,
            "phone": self.phone,
            "service_price": self.service_price,
            "wedding_ids": [wedding.wedding_id for wedding in self.weddings],
        }

    @staticmethod
    def show_by_id(
        professionals: Iterable["Professional"], professional_id: int
    ) -> dict:
        """מחזיר את פרטי איש המקצוע לפי מזהה או זורק שגיאת אי-קיום."""
        for professional in professionals:
            if professional.professional_id == professional_id:
                return professional.show_details()
        raise NotFoundError(f"איש מקצוע עם מזהה {professional_id} אינו קיים.")

    def is_available(
        self, wedding_date: date, exclude_wedding: Optional["Wedding"] = None
    ) -> bool:
        """בודק שאיש המקצוע אינו משויך לחתונה אחרת באותו תאריך."""
        return all(
            wedding.date != wedding_date or wedding is exclude_wedding
            for wedding in self.weddings
        )

    def assign_to_wedding(self, wedding: "Wedding") -> None:
        """משייך את איש המקצוע לחתונה לאחר בדיקות הזמינות והתקציב."""
        wedding.add_professional(self)
