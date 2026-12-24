"""שגיאות ייעודיות עבור מערכת ניהול החתונות."""


class ValidationError(ValueError):
    """מציינת קלט שאינו עומד בכללי האימות."""


class NotFoundError(LookupError):
    """מציינת שמזהה מבוקש אינו קיים במערכת."""


class AvailabilityError(RuntimeError):
    """מציינת שאיש מקצוע אינו זמין בתאריך המבוקש."""


class BudgetError(RuntimeError):
    """מציינת שהפעולה גורמת לחריגה מתקציב החתונה."""
