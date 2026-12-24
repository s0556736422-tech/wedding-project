"""טופס נפרד לניהול אנשי מקצוע."""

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


class ProfessionalForm(ttk.Frame):
    """מציג פעולות איש מקצוע בהתאם לתפקיד המשתמש."""

    def __init__(
        self,
        master: tk.Misc,
        system: WeddingSystem,
        role: str,
        status_callback: Callable[[str], None],
    ) -> None:
        """יוצר טופס איש מקצוע ומגדיר את השדות והפעולות."""
        super().__init__(master)
        self.system = system
        self.role = role
        self.status_callback = status_callback
        self.entries: dict[str, ttk.Entry] = {}
        self._build()

    def _build(self) -> None:
        """בונה את שדות הטופס ואת הכפתורים המותרים."""
        ttk.Label(self, text="ניהול אנשי מקצוע", font=("Arial", 14)).grid(
            row=0, column=0, columnspan=2, pady=10
        )
        fields = [
            ("professional_id", "מזהה איש מקצוע"),
            ("name", "שם"),
            ("domain", "תחום"),
            ("phone", "טלפון"),
            ("service_price", "מחיר"),
            ("wedding_id", "מזהה חתונה"),
        ]
        for row, (key, label) in enumerate(fields, start=1):
            ttk.Label(self, text=label).grid(
                row=row, column=0, sticky="e", padx=5, pady=3
            )
            entry = ttk.Entry(self, width=35)
            entry.grid(row=row, column=1, sticky="w", padx=5, pady=3)
            self.entries[key] = entry

        button_frame = ttk.Frame(self)
        button_frame.grid(row=7, column=0, columnspan=2, pady=10)
        column = 0
        if self.role == "מנהל":
            for text, command in [
                ("הוספה", self._add),
                ("עדכון", self._update),
                ("מחיקה", self._delete),
            ]:
                ttk.Button(button_frame, text=text, command=command).grid(
                    row=0, column=column, padx=3
                )
                column += 1
        for text, command in [
            ("הצגה", self._show),
            ("שיוך לחתונה", self._assign),
        ]:
            ttk.Button(button_frame, text=text, command=command).grid(
                row=0, column=column, padx=3
            )
            column += 1

        self.output = tk.Text(self, width=70, height=14)
        self.output.grid(row=8, column=0, columnspan=2, padx=5, pady=5)

    def _read_id(self, key: str) -> int:
        """קורא וממיר מזהה טופס למספר שלם."""
        return parse_int(self.entries[key].get(), key)

    def _read_optional(self, key: str) -> Optional[str]:
        """קורא שדה טקסט אופציונלי."""
        return empty_to_none(self.entries[key].get())

    def _read_optional_float(self, key: str) -> Optional[float]:
        """קורא מחיר אופציונלי."""
        value = empty_to_none(self.entries[key].get())
        return parse_float(value, key) if value is not None else None

    def _set_output(self, value: object) -> None:
        """מציג תוצאה בטקסט של הטופס."""
        self.output.delete("1.0", tk.END)
        self.output.insert("1.0", format_result(value))

    def _add(self) -> None:
        """מוסיף איש מקצוע חדש."""
        result = run_action(
            lambda: self.system.add_professional(
                self.entries["name"].get(),
                self.entries["domain"].get(),
                self.entries["phone"].get(),
                parse_float(self.entries["service_price"].get(), "מחיר"),
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result.show_details())

    def _update(self) -> None:
        """מעדכן איש מקצוע קיים."""
        result = run_action(
            lambda: self.system.update_professional(
                self._read_id("professional_id"),
                self._read_optional("name"),
                self._read_optional("domain"),
                self._read_optional("phone"),
                self._read_optional_float("service_price"),
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result.show_details())

    def _delete(self) -> None:
        """מוחק איש מקצוע קיים."""
        result = run_action(
            lambda: self.system.delete_professional(
                self._read_id("professional_id")
            ),
            self.status_callback,
        )
        if result is None:
            return
        self._set_output({"deleted_professional_id": self._read_id("professional_id")})

    def _show(self) -> None:
        """מציג איש מקצוע לפי מזהה."""
        result = run_action(
            lambda: self.system.get_professional(
                self._read_id("professional_id")
            ).show_details(),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result)

    def _assign(self) -> None:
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
