"""מנהל המערכת המרכזי עבור לקוחות, חתונות ואנשי מקצוע."""

from datetime import date
from typing import Optional

from exceptions import NotFoundError
from models.client import Client
from models.professional import Professional
from models.wedding import Wedding
from validation import parse_date


class WeddingSystem:
    """מנהל אוספי נתונים, פעולות CRUD ובדיקות מערכת."""

    def __init__(self) -> None:
        """יוצר מערכת ריקה ומאתחל מזהים אוטומטיים."""
        self.clients: dict[int, Client] = {}
        self.weddings: dict[int, Wedding] = {}
        self.professionals: dict[int, Professional] = {}
        self._next_client_id = 1
        self._next_wedding_id = 1
        self._next_professional_id = 1

    def add_client(
        self,
        partner1_name: str,
        partner2_name: str,
        phone: str,
        email: str,
        address: str = "",
    ) -> Client:
        """יוצר לקוח חדש ומחזיר את האובייקט שנוסף."""
        client = Client(
            self._next_client_id,
            partner1_name,
            partner2_name,
            phone,
            email,
            address,
        )
        self.clients[client.client_id] = client
        self._next_client_id += 1
        return client

    def update_client(
        self,
        client_id: int,
        partner1_name: Optional[str] = None,
        partner2_name: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        address: Optional[str] = None,
    ) -> Client:
        """מעדכן לקוח קיים לפי מזהה ומחזיר אותו."""
        client = self.get_client(client_id)
        client.update_details(
            partner1_name, partner2_name, phone, email, address
        )
        return client

    def delete_client(self, client_id: int) -> None:
        """מוחק לקוח ואת החתונה המקושרת אליו אם קיימת."""
        client = self.get_client(client_id)
        if client.wedding:
            self.delete_wedding(client.wedding.wedding_id)
        del self.clients[client_id]

    def get_client(self, client_id: int) -> Client:
        """מחזיר לקוח לפי מזהה או זורק שגיאת אי-קיום."""
        try:
            return self.clients[client_id]
        except KeyError as error:
            raise NotFoundError(f"לקוח עם מזהה {client_id} אינו קיים.") from error

    def add_wedding(
        self,
        client_id: int,
        wedding_date: date | str,
        location: str,
        guest_count: int,
        budget: float,
    ) -> Wedding:
        """יוצר חתונה חדשה ומקשר אותה ללקוח קיים."""
        client = self.get_client(client_id)
        wedding = Wedding(
            self._next_wedding_id,
            wedding_date,
            location,
            guest_count,
            budget,
            client,
        )
        self.weddings[wedding.wedding_id] = wedding
        self._next_wedding_id += 1
        return wedding

    def update_wedding(
        self,
        wedding_id: int,
        wedding_date: Optional[date | str] = None,
        location: Optional[str] = None,
        guest_count: Optional[int] = None,
        budget: Optional[float] = None,
    ) -> Wedding:
        """מעדכן חתונה קיימת לפי מזהה ומחזיר אותה."""
        wedding = self.get_wedding(wedding_id)
        wedding.update_details(wedding_date, location, guest_count, budget)
        return wedding

    def delete_wedding(self, wedding_id: int) -> None:
        """מוחק חתונה ומנתק אותה מהלקוח ומהאנשי המקצוע."""
        wedding = self.get_wedding(wedding_id)
        wedding.client.wedding = None
        for professional in wedding.professionals:
            if wedding in professional.weddings:
                professional.weddings.remove(wedding)
        del self.weddings[wedding_id]

    def get_wedding(self, wedding_id: int) -> Wedding:
        """מחזיר חתונה לפי מזהה או זורק שגיאת אי-קיום."""
        try:
            return self.weddings[wedding_id]
        except KeyError as error:
            raise NotFoundError(f"חתונה עם מזהה {wedding_id} אינה קיימת.") from error

    def add_professional(
        self, name: str, domain: str, phone: str, service_price: float
    ) -> Professional:
        """יוצר איש מקצוע חדש ומחזיר את האובייקט שנוסף."""
        professional = Professional(
            self._next_professional_id,
            name,
            domain,
            phone,
            service_price,
        )
        self.professionals[professional.professional_id] = professional
        self._next_professional_id += 1
        return professional

    def update_professional(
        self,
        professional_id: int,
        name: Optional[str] = None,
        domain: Optional[str] = None,
        phone: Optional[str] = None,
        service_price: Optional[float] = None,
    ) -> Professional:
        """מעדכן איש מקצוע קיים ומחזיר אותו."""
        professional = self.get_professional(professional_id)
        professional.update_details(name, domain, phone, service_price)
        return professional

    def delete_professional(self, professional_id: int) -> None:
        """מוחק איש מקצוע ומנתק אותו מכל החתונות."""
        professional = self.get_professional(professional_id)
        for wedding in list(professional.weddings):
            wedding.remove_professional(professional_id)
        del self.professionals[professional_id]

    def get_professional(self, professional_id: int) -> Professional:
        """מחזיר איש מקצוע לפי מזהה או זורק שגיאת אי-קיום."""
        try:
            return self.professionals[professional_id]
        except KeyError as error:
            raise NotFoundError(
                f"איש מקצוע עם מזהה {professional_id} אינו קיים."
            ) from error

    def show_all(self) -> dict:
        """מחזיר את כל הנתונים במערכת לצורך כניסת מנהל."""
        return {
            "clients": [
                client.show_details() for client in self.clients.values()
            ],
            "weddings": [
                wedding.show_details() for wedding in self.weddings.values()
            ],
            "professionals": [
                professional.show_details()
                for professional in self.professionals.values()
            ],
        }

    def show_clients_and_weddings(self) -> dict:
        """מחזיר לקוחות וחתונות לצורך כניסת עובד אמרגנות."""
        return {
            "clients": [
                client.show_details() for client in self.clients.values()
            ],
            "weddings": [
                wedding.show_details() for wedding in self.weddings.values()
            ],
        }

    def check_professional_availability(
        self, professional_id: int, wedding_date: date | str
    ) -> bool:
        """בודק אם איש מקצוע זמין בתאריך מסוים."""
        professional = self.get_professional(professional_id)
        return professional.is_available(parse_date(wedding_date))

    def add_professional_to_wedding(
        self, professional_id: int, wedding_id: int
    ) -> None:
        """משייך איש מקצוע לחתונה לאחר בדיקות המערכת."""
        professional = self.get_professional(professional_id)
        wedding = self.get_wedding(wedding_id)
        professional.assign_to_wedding(wedding)

    def remove_professional_from_wedding(
        self, professional_id: int, wedding_id: int
    ) -> None:
        """מסיר איש מקצוע מחתונה לאחר בדיקות המזהים."""
        self.get_professional(professional_id)
        wedding = self.get_wedding(wedding_id)
        wedding.remove_professional(professional_id)

    def calculate_professionals_cost(self, wedding_id: int) -> float:
        """מחזיר את העלות הכוללת של אנשי המקצוע בחתונה."""
        return self.get_wedding(wedding_id).calculate_cost()

    def check_budget_overrun(self, wedding_id: int) -> bool:
        """מחזיר האם יש חריגה מתקציב החתונה."""
        return self.get_wedding(wedding_id).check_budget_overrun()
