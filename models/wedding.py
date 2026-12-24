"""מחלקת חתונה לניהול תאריך, תקציב ואנשי מקצוע."""

from dataclasses import dataclass, field
from datetime import date as Date
from typing import Optional, TYPE_CHECKING

from exceptions import AvailabilityError, BudgetError, NotFoundError, ValidationError
from validation import (
    validate_future_date,
    validate_positive_integer,
    validate_positive_number,
    validate_required,
)

if TYPE_CHECKING:
    from .client import Client
    from .professional import Professional


@dataclass
class Wedding:
    """מייצגת חתונה ואת רשימת אנשי המקצוע המשויכים אליה."""

    wedding_id: int
    wedding_date: Date
    location: str
    guest_count: int
    budget: float
    client: "Client"
    professionals: list["Professional"] = field(default_factory=list)

    def __post_init__(self) -> None:
        """מאמת את פרטי החתונה ומקשר אותה ללקוח."""
        self.wedding_date = validate_future_date(self.wedding_date)
        validate_required(self.location, "מיקום החתונה")
        validate_positive_integer(self.guest_count, "מספר מוזמנים")
        validate_positive_number(self.budget, "תקציב")
        self.client.add_wedding(self)

    @property
    def date(self) -> Date:
        """מחזיר את תאריך החתונה בפורמט תאריך."""
        return self.wedding_date

    def add_professional(self, professional: "Professional") -> None:
        """מוסיף איש מקצוע לאחר בדיקות זמינות, כפילות וחריגת תקציב."""
        if any(
            item.professional_id == professional.professional_id
            for item in self.professionals
        ):
            raise ValidationError("איש המקצוע כבר משויך לחתונה.")
        if not professional.is_available(self.wedding_date, exclude_wedding=self):
            raise AvailabilityError(
                "איש המקצוע משויך כבר לחתונה אחרת באותו תאריך."
            )
        self.professionals.append(professional)
        if self.calculate_cost() > self.budget:
            self.professionals.pop()
            raise BudgetError("שיוך איש המקצוע גורם לחריגה מתקציב החתונה.")
        professional.weddings.append(self)

    def remove_professional(self, professional_id: int) -> None:
        """מסיר איש מקצוע מהחתונה ומעדכן את רשימת החתונות שלו."""
        for professional in self.professionals:
            if professional.professional_id == professional_id:
                self.professionals.remove(professional)
                if self in professional.weddings:
                    professional.weddings.remove(self)
                return
        raise NotFoundError(f"איש מקצוע עם מזהה {professional_id} אינו משויך לחתונה.")

    def calculate_cost(self) -> float:
        """מחשב את סכום מחירי אנשי המקצוע המשויכים לחתונה."""
        return sum(professional.service_price for professional in self.professionals)

    def check_budget_overrun(self) -> bool:
        """בודק האם סך מחירי אנשי המקצוע עולה על תקציב החתונה."""
        return self.calculate_cost() > self.budget

    def update_details(
        self,
        wedding_date: Optional[Date | str] = None,
        location: Optional[str] = None,
        guest_count: Optional[int] = None,
        budget: Optional[float] = None,
    ) -> None:
        """מעדכן פרטי חתונה ומבטיח שלא ייווצרו קלט או חריגה לא תקינים."""
        new_date = (
            validate_future_date(wedding_date)
            if wedding_date is not None
            else self.wedding_date
        )
        new_location = location if location is not None else self.location
        new_guest_count = (
            guest_count if guest_count is not None else self.guest_count
        )
        new_budget = budget if budget is not None else self.budget

        validate_required(new_location, "מיקום החתונה")
        validate_positive_integer(new_guest_count, "מספר מוזמנים")
        validate_positive_number(new_budget, "תקציב")
        if new_date != self.wedding_date:
            for professional in self.professionals:
                if not professional.is_available(new_date, exclude_wedding=self):
                    raise AvailabilityError(
                        "איש מקצוע משויך כבר לחתונה אחרת בתאריך החדש."
                    )
        if self.calculate_cost() > new_budget:
            raise BudgetError("התקציב החדש נמוך מעלות אנשי המקצוע הקיימים.")

        self.wedding_date = new_date
        self.location = new_location
        self.guest_count = new_guest_count
        self.budget = new_budget

    def show_details(self) -> dict:
        """מחזיר מילון עם פרטי החתונה, הלקוח ואנשי המקצוע."""
        return {
            "wedding_id": self.wedding_id,
            "wedding_date": self.wedding_date.isoformat(),
            "location": self.location,
            "guest_count": self.guest_count,
            "budget": self.budget,
            "client_id": self.client.client_id,
            "professionals": [
                professional.show_details() for professional in self.professionals
            ],
            "professionals_cost": self.calculate_cost(),
            "budget_overrun": self.check_budget_overrun(),
        }
