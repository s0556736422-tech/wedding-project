"""טופס נפרד לניהול חתונות ואנשי מקצוע."""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from forms.form_utils import (
    empty_to_none,
    format_result,
    parse_float,
    parse_int,
    run_action,
)
from models.wedding_system import WeddingSystem


class WeddingForm(ttk.Frame):
    """מציג פעולות חתונה בהתאם לתפקיד המשתמש."""

    def __init__(
        self,
        master: tk.Misc,
        system: WeddingSystem,
        role: str,
        status_callback: Callable[[str], None],
    ) -> None:
        """יוצר טופס חתונה ומגדיר את השדות והפעולות."""
        super().__init__(master)
        self.system = system
        self.role = role
        self.status_callback = status_callback
        self.entries: dict[str, ttk.Entry] = {}
        self._build()

    def _build(self) -> None:
        """בונה את שדות הטופס ואת הכפתורים המותרים."""
        ttk.Label(self, text="ניהול חתונות", font=("Arial", 14)).grid(
            row=0, column=0, columnspan=2, pady=10
        )
        fields = [
            ("wedding_id", "מזהה חתונה"),
            ("client_id", "מזהה לקוח"),
            ("wedding_date", "תאריך YYYY-MM-DD"),
            ("location", "מיקום"),
            ("guest_count", "מספר מוזמנים"),
            ("budget", "תקציב"),
            ("professional_id", "מזהה איש מקצוע"),
        ]
        for row, (key, label) in enumerate(fields, start=1):
            ttk.Label(self, text=label).grid(
                row=row, column=0, sticky="e", padx=5, pady=3
            )
            entry = ttk.Entry(self, width=35)
            entry.grid(row=row, column=1, sticky="w", padx=5, pady=3)
            self.entries[key] = entry

        button_frame = ttk.Frame(self)
        button_frame.grid(row=8, column=0, columnspan=2, pady=10)
        column = 0
        if self.role == "מנהל":
            for text, command in [
                ("הוספת חתונה", self._add),
                ("עדכון חתונה", self._update),
                ("מחיקת חתונה", self._delete),
            ]:
                ttk.Button(button_frame, text=text, command=command).grid(
                    row=0, column=column, padx=2
                )
                column += 1
        else:
            ttk.Button(button_frame, text="עדכון חתונה", command=self._update).grid(
                row=0, column=column, padx=2
            )
            column += 1

        for text, command in [
            ("הוספת איש מקצוע", self._add_professional),
            ("הסרת איש מקצוע", self._remove_professional),
            ("בדיקת זמינות", self._check_availability),
            ("עלות אנשי מקצוע", self._show_cost),
            ("בדיקת תקציב", self._check_budget),
            ("הצגה", self._show),
        ]:
            ttk.Button(button_frame, text=text, command=command).grid(
                row=0, column=column, padx=2
            )
            column += 1

        self.output = tk.Text(self, width=80, height=16)
        self.output.grid(row=9, column=0, columnspan=2, padx=5, pady=5)

    def _read_id(self, key: str) -> int:
        """קורא וממיר מזהה טופס למספר שלם."""
        return parse_int(self.entries[key].get(), key)

    def _read_optional_int(self, key: str) -> Optional[int]:
        """קורא מספר שלם אופציונלי."""
        value = empty_to_none(self.entries[key].get())
        return parse_int(value, key) if value is not None else None

    def _read_optional_float(self, key: str) -> Optional[float]:
        """קורא מספר עשרוני אופציונלי."""
        value = empty_to_none(self.entries[key].get())
        return parse_float(value, key) if value is not None else None

    def _set_output(self, value: object) -> None:
        """מציג תוצאה בטקסט של הטופס."""
        self.output.delete("1.0", tk.END)
        self.output.insert("1.0", format_result(value))

    def _add(self) -> None:
        """מוסיף חתונה חדשה ומקשר אותה ללקוח."""
        result = run_action(
            lambda: self.system.add_wedding(
                self._read_id("client_id"),
                self.entries["wedding_date"].get(),
                self.entries["location"].get(),
                self._read_optional_int("guest_count"),
                self._read_optional_float("budget"),
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result.show_details())

    def _update(self) -> None:
        """מעדכן חתונה קיימת לפי מזהה."""
        result = run_action(
            lambda: self.system.update_wedding(
                self._read_id("wedding_id"),
                empty_to_none(self.entries["wedding_date"].get()),
                self._read_optional("location"),
                self._read_optional_int("guest_count"),
                self._read_optional_float("budget"),
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result.show_details())

    def _read_optional(self, key: str) -> Optional[str]:
        """קורא שדה טקסט אופציונלי."""
        return empty_to_none(self.entries[key].get())

    def _delete(self) -> None:
        """מוחק חתונה קיימת לפי מזהה."""
        result = run_action(
            lambda: self.system.delete_wedding(self._read_id("wedding_id")),
            self.status_callback,
        )
        if result is None:
            return
        self._set_output({"deleted_wedding_id": self._read_id("wedding_id")})

    def _show(self) -> None:
        """מציג את פרטי חתונה קיימת."""
        result = run_action(
            lambda: self.system.get_wedding(
                self._read_id("wedding_id")
            ).show_details(),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result)

    def _add_professional(self) -> None:
        """משייך איש מקצוע לחתונה."""
        result = run_action(
            lambda: self.system.add_professional_to_wedding(
                self._read_id("professional_id"),
                self._read_id("wedding_id"),
            ),
            self.status_callback,
        )
        if result is None:
            return
        self._set_output({"professional_assigned": True})

    def _remove_professional(self) -> None:
        """מסיר איש מקצוע מחתונה."""
        result = run_action(
            lambda: self.system.remove_professional_from_wedding(
                self._read_id("professional_id"),
                self._read_id("wedding_id"),
            ),
            self.status_callback,
        )
        if result is None:
            return
        self._set_output({"professional_removed": True})

    def _check_availability(self) -> None:
        """בודק זמינות איש מקצוע בתאריך שנבחר."""
        result = run_action(
            lambda: self.system.check_professional_availability(
                self._read_id("professional_id"),
                self.entries["wedding_date"].get(),
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output({"available": result})

    def _show_cost(self) -> None:
        """מציג את העלות הכוללת של אנשי המקצוע בחתונה."""
        result = run_action(
            lambda: self.system.calculate_professionals_cost(
                self._read_id("wedding_id")
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output({"professionals_cost": result})

    def _check_budget(self) -> None:
        """בודק האם יש חריגה מתקציב החתונה."""
        result = run_action(
            lambda: self.system.check_budget_overrun(
                self._read_id("wedding_id")
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output({"budget_overrun": result})
