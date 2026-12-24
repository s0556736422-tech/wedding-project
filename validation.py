"""פונקציות אימות משותפות לקלטי המערכת."""

from datetime import date, datetime
import re

from exceptions import ValidationError


def validate_required(value: str, field_name: str) -> None:
    """מוודא ששדה טקסט חובה אינו ריק."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{field_name} אינו יכול להיות ריק.")


def validate_phone(phone: str) -> None:
    """מוודא שמספר טלפון מכיל 9 או 10 ספרות ומותר בפורמט טלפון."""
    if not isinstance(phone, str) or not re.fullmatch(r"[0-9+\-\s]{7,15}", phone):
        raise ValidationError("מספר הטלפון אינו בפורמט תקין.")
    digits = re.sub(r"\D", "", phone)
    if len(digits) not in (9, 10):
        raise ValidationError("מספר הטלפון חייב להכיל 9 או 10 ספרות.")


def validate_email(email: str) -> None:
    """מוודא שהאימייל תואם לפורמט בסיסי תקין."""
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    if not isinstance(email, str) or not re.fullmatch(pattern, email):
        raise ValidationError("כתובת האימייל אינה בפורמט תקין.")


def validate_positive_number(value: float, field_name: str) -> None:
    """מוודא שהערך הוא מספר חיובי."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ValidationError(f"{field_name} חייב להיות מספר חיובי.")


def validate_positive_integer(value: int, field_name: str) -> None:
    """מוודא שהערך הוא מספר שלם חיובי."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValidationError(f"{field_name} חייב להיות מספר שלם חיובי.")


def parse_date(value: date | str) -> date:
    """ממיר תאריך מטקסט בפורמט YYYY-MM-DD או מחזיר אובייקט תאריך."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        raise ValidationError("תאריך החתונה אינו בפורמט תקין.")
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError as error:
        raise ValidationError("תאריך החתונה חייב להיות בפורמט YYYY-MM-DD.") from error


def validate_future_date(value: date | str) -> date:
    """מוודא שהתאריך תקין ומייצג יום עתידי."""
    parsed_date = parse_date(value)
    if parsed_date <= date.today():
        raise ValidationError("תאריך החתונה חייב להיות עתידי.")
    return parsed_date
