"""בדיקות יחידה לכל פונקציית test המתוארת בתכנון."""

from datetime import date, timedelta
import unittest

from exceptions import (
    AvailabilityError,
    BudgetError,
    NotFoundError,
    ValidationError,
)
from models.client import Client
from models.professional import Professional
from models.wedding import Wedding
from models.wedding_system import WeddingSystem


def future_date(days: int = 30) -> date:
    """מחזיר תאריך עתידי לבדיקות."""
    return date.today() + timedelta(days=days)


class WeddingSystemTests(unittest.TestCase):
    """בודק פעולות חיוביות ושליליות עבור כל פונקציית test."""

    def setUp(self) -> None:
        """יוצר מערכת נקייה לכל בדיקה."""
        self.system = WeddingSystem()

    def test_client_constructor(self) -> None:
        """בודק בניית לקוח תקין ודחיית קלט לא תקין."""
        client = Client(1, "דני", "רחל", "0501234567", "dani@example.com")
        self.assertEqual(client.partner1_name, "דני")
        with self.assertRaises(ValidationError):
            Client(2, "דני", "רחל", "bad-phone", "dani@example.com")

    def test_add_wedding_to_client(self) -> None:
        """בודק קישור חתונה ללקוח ודחיית לקוח חסר."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        self.assertEqual(client.wedding, wedding)
        with self.assertRaises(NotFoundError):
            self.system.add_wedding(999, future_date(), "אולם", 100, 5000)

    def test_show_client_details(self) -> None:
        """בודק הצגת לקוח קיים ודחיית לקוח חסר."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        self.assertEqual(
            self.system.get_client(client.client_id).show_details()["email"],
            "dani@example.com",
        )
        with self.assertRaises(NotFoundError):
            self.system.get_client(999)

    def test_update_client_details(self) -> None:
        """בודק עדכון לקוח תקין ודחיית עדכון לא תקין."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        self.system.update_client(client.client_id, phone="0527654321")
        self.assertEqual(client.phone, "0527654321")
        with self.assertRaises(ValidationError):
            self.system.update_client(client.client_id, email="bad-email")

    def test_wedding_constructor(self) -> None:
        """בודק בניית חתונה תקינה ודחיית קלט לא תקין."""
        client = Client(1, "דני", "רחל", "0501234567", "dani@example.com")
        wedding = Wedding(1, future_date(), "אולם", 100, 5000, client)
        self.assertEqual(wedding.location, "אולם")
        with self.assertRaises(ValidationError):
            Wedding(2, future_date(), "אולם", 0, 5000, client)

    def test_add_professional_to_wedding(self) -> None:
        """בודק הוספת איש מקצוע ודחיית הוספה כפולה או תאריך תפוס."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        self.system.add_professional_to_wedding(
            professional.professional_id, wedding.wedding_id
        )
        self.assertIn(professional, wedding.professionals)
        second_client = self.system.add_client(
            "משה", "שרה", "0521234567", "moshe@example.com"
        )
        second_wedding = self.system.add_wedding(
            second_client.client_id,
            future_date(),
            "אולם שני",
            120,
            6000,
        )
        with self.assertRaises(AvailabilityError):
            self.system.add_professional_to_wedding(
                professional.professional_id, second_wedding.wedding_id
            )

    def test_remove_professional_from_wedding(self) -> None:
        """בודק הסרת איש מקצוע ודחיית מזהה שאינו משויך."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        self.system.add_professional_to_wedding(
            professional.professional_id, wedding.wedding_id
        )
        self.system.remove_professional_from_wedding(
            professional.professional_id, wedding.wedding_id
        )
        self.assertNotIn(professional, wedding.professionals)
        with self.assertRaises(NotFoundError):
            wedding.remove_professional(professional.professional_id)

    def test_calculate_professionals_cost(self) -> None:
        """בודק חישוב עלות ולתת אפס כשאין אנשי מקצוע."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        self.assertEqual(wedding.calculate_cost(), 0)
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        self.system.add_professional_to_wedding(
            professional.professional_id, wedding.wedding_id
        )
        self.assertEqual(wedding.calculate_cost(), 1000)

    def test_show_wedding_details(self) -> None:
        """בודק הצגת חתונה קיימת ודחיית חתונה חסרה."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        self.assertEqual(wedding.show_details()["location"], "אולם")
        with self.assertRaises(NotFoundError):
            self.system.get_wedding(999)

    def test_professional_constructor(self) -> None:
        """בודק בניית איש מקצוע תקין ודחיית מחיר לא תקין."""
        professional = Professional(1, "יוסי", "צלם", "0501111111", 1000)
        self.assertEqual(professional.name, "יוסי")
        with self.assertRaises(ValidationError):
            Professional(2, "יוסי", "צלם", "0501111111", 0)

    def test_update_professional_details(self) -> None:
        """בודק עדכון איש מקצוע תקין ודחיית קלט לא תקין."""
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        self.system.update_professional(
            professional.professional_id, service_price=1200
        )
        self.assertEqual(professional.service_price, 1200)
        with self.assertRaises(ValidationError):
            self.system.update_professional(
                professional.professional_id, phone="bad-phone"
            )

    def test_show_professional_by_id(self) -> None:
        """בודק הצגה לפי מזהה ודחיית מזהה חסר."""
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        details = Professional.show_by_id(
            self.system.professionals.values(),
            professional.professional_id,
        )
        self.assertEqual(details["name"], "יוסי")
        with self.assertRaises(NotFoundError):
            Professional.show_by_id(
                self.system.professionals.values(), 999
            )

    def test_assign_professional_to_wedding(self) -> None:
        """בודק שיוך תקין ודחיית תאריך תפוס."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        professional.assign_to_wedding(wedding)
        self.assertIn(wedding, professional.weddings)
        second_client = self.system.add_client(
            "משה", "שרה", "0521234567", "moshe@example.com"
        )
        second_wedding = self.system.add_wedding(
            second_client.client_id,
            future_date(),
            "אולם שני",
            120,
            6000,
        )
        with self.assertRaises(AvailabilityError):
            professional.assign_to_wedding(second_wedding)

    def test_delete_client(self) -> None:
        """בודק מחיקת לקוח קיים ודחיית לקוח חסר."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        self.system.delete_client(client.client_id)
        self.assertNotIn(client.client_id, self.system.clients)
        with self.assertRaises(NotFoundError):
            self.system.delete_client(client.client_id)

    def test_delete_wedding(self) -> None:
        """בודק מחיקת חתונה קיימת ודחיית חתונה חסרה."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        self.system.delete_wedding(wedding.wedding_id)
        self.assertNotIn(wedding.wedding_id, self.system.weddings)
        with self.assertRaises(NotFoundError):
            self.system.delete_wedding(wedding.wedding_id)

    def test_delete_professional(self) -> None:
        """בודק מחיקת איש מקצוע קיים ודחיית איש מקצוע חסר."""
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        self.system.delete_professional(professional.professional_id)
        self.assertNotIn(professional.professional_id, self.system.professionals)
        with self.assertRaises(NotFoundError):
            self.system.delete_professional(professional.professional_id)

    def test_update_wedding_details(self) -> None:
        """בודק עדכון חתונה תקין ודחיית קלט לא תקין."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        self.system.update_wedding(wedding.wedding_id, location="אולם חדש")
        self.assertEqual(wedding.location, "אולם חדש")
        with self.assertRaises(ValidationError):
            self.system.update_wedding(wedding.wedding_id, guest_count=0)

    def test_show_all_system_data(self) -> None:
        """בודק הצגת כל הנתונים במצב מלא ובמצב ריק."""
        self.assertEqual(self.system.show_all(), {
            "clients": [],
            "weddings": [],
            "professionals": [],
        })
        self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        self.assertEqual(len(self.system.show_all()["clients"]), 1)

    def test_show_clients_and_weddings(self) -> None:
        """בודק הצגת לקוחות וחתונות במצב מלא ובמצב ריק."""
        self.assertEqual(
            self.system.show_clients_and_weddings(),
            {"clients": [], "weddings": []},
        )
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        self.assertEqual(
            len(self.system.show_clients_and_weddings()["weddings"]), 1
        )

    def test_check_professional_availability(self) -> None:
        """בודק זמינות איש מקצוע בתאריך פנוי ותפוס."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding_date = future_date()
        wedding = self.system.add_wedding(
            client.client_id, wedding_date, "אולם", 100, 5000
        )
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        self.system.add_professional_to_wedding(
            professional.professional_id, wedding.wedding_id
        )
        self.assertFalse(
            self.system.check_professional_availability(
                professional.professional_id, wedding_date
            )
        )
        self.assertTrue(
            self.system.check_professional_availability(
                professional.professional_id, future_date(31)
            )
        )

    def test_check_budget_overrun(self) -> None:
        """בודק שאין חריגה ואז זיהוי חריגה לאחר שינוי מחיר."""
        client = self.system.add_client(
            "דני", "רחל", "0501234567", "dani@example.com"
        )
        wedding = self.system.add_wedding(
            client.client_id, future_date(), "אולם", 100, 5000
        )
        professional = self.system.add_professional(
            "יוסי", "צלם", "0501111111", 1000
        )
        self.system.add_professional_to_wedding(
            professional.professional_id, wedding.wedding_id
        )
        self.assertFalse(self.system.check_budget_overrun(wedding.wedding_id))
        self.system.update_professional(
            professional.professional_id, service_price=6000
        )
        self.assertTrue(self.system.check_budget_overrun(wedding.wedding_id))


if __name__ == "__main__":
    unittest.main()
