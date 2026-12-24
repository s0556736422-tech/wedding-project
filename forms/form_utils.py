"""פונקציות עזר משותפות לטפסי המערכת."""

import json
from typing import Callable, Optional

from exceptions import (
    AvailabilityError,
    BudgetError,
    NotFoundError,
    ValidationError,
)


def parse_int(value: str, field_name: str) -> int:
    """ממיר טקסט למספר שלם או זורק שגיאת קלט."""
    try:
        return int(value.strip())
    except (AttributeError, ValueError) as error:
        raise ValidationError(f"{field_name} חייב להיות מספר שלם.") from error


def parse_float(value: str, field_name: str) -> float:
    """ממיר טקסט למספר עשרוני או זורק שגיאת קלט."""
    try:
        return float(value.strip())
    except (AttributeError, ValueError) as error:
        raise ValidationError(f"{field_name} חייב להיות מספר.") from error


def empty_to_none(value: str) -> Optional[str]:
    """מחזיר None עבור טקסט ריק ומסיר רווחים מהתחלה ומהסוף."""
    stripped = value.strip()
    return stripped if stripped else None


def format_result(value: object) -> str:
    """ממיר תוצאה למחרוזת JSON ברורה בעברית."""
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def run_action(
    action: Callable[[], object],
    status_callback: Callable[[str], None],
) -> object:
    """מריץ פעולה, מציג הצלחה או שגיאת תחום ומחזיר תוצאה."""
    try:
        result = action()
        status_callback("הפעולה בוצעה בהצלחה.")
        return result
    except (
        ValidationError,
        NotFoundError,
        AvailabilityError,
        BudgetError,
    ) as error:
        status_callback(f"שגיאה: {error}")
        return None
