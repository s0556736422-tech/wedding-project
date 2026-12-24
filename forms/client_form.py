"""טופס נפרד לניהול לקוחות."""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from forms.form_utils import (
    empty_to_none,
    format_result,
    parse_int,
    run_action,
)
from models.wedding_system import WeddingSystem


class ClientForm(ttk.Frame):
    """מציג פעולות לקוח בהתאם לתפקיד המשתמש."""

    def __init__(
        self,
        master: tk.Misc,
        system: WeddingSystem,
        role: str,
        status_callback: Callable[[str], None],
    ) -> None:
        """יוצר טופס לקוח ומגדיר את השדות והפעולות."""
        super().__init__(master)
        self.system = system
        self.role = role
        self.status_callback = status_callback
        self.entries: dict[str, ttk.Entry] = {}
        self._build()

    def _build(self) -> None:
        """בונה את שדות הטופס ואת הכפתורים המותרים."""
        ttk.Label(self, text="ניהול לקוחות", font=("Arial", 14)).grid(
            row=0, column=0, columnspan=2, pady=10
        )
        fields = [
            ("client_id", "מזהה לקוח"),
            ("partner1_name", "שם בן הזוג הראשון"),
            ("partner2_name", "שם בן הזוג השני"),
            ("phone", "טלפון"),
            ("email", "אימייל"),
            ("address", "כתובת"),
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
        if self.role == "מנהל":
            ttk.Button(button_frame, text="הוספה", command=self._add).grid(
                row=0, column=0, padx=3
            )
            ttk.Button(button_frame, text="עדכון", command=self._update).grid(
                row=0, column=1, padx=3
            )
            ttk.Button(button_frame, text="מחיקה", command=self._delete).grid(
                row=0, column=2, padx=3
            )
        ttk.Button(button_frame, text="הצגה", command=self._show).grid(
            row=0, column=3, padx=3
        )
        ttk.Button(button_frame, text="ניקוי", command=self._clear).grid(
            row=0, column=4, padx=3
        )

        self.output = tk.Text(self, width=70, height=14)
        self.output.grid(row=8, column=0, columnspan=2, padx=5, pady=5)

    def _read_id(self) -> int:
        """קורא וממיר את מזהה הלקוח."""
        return parse_int(self.entries["client_id"].get(), "מזהה לקוח")

    def _read_optional(self, key: str) -> Optional[str]:
        """קורא שדה אופציונלי ומחזיר None אם הוא ריק."""
        return empty_to_none(self.entries[key].get())

    def _set_output(self, value: object) -> None:
        """מציג תוצאה בטקסט של הטופס."""
        self.output.delete("1.0", tk.END)
        self.output.insert("1.0", format_result(value))

    def _add(self) -> None:
        """מוסיף לקוח חדש למערכת."""
        result = run_action(
            lambda: self.system.add_client(
                self.entries["partner1_name"].get(),
                self.entries["partner2_name"].get(),
                self.entries["phone"].get(),
                self.entries["email"].get(),
                self.entries["address"].get(),
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result.show_details())

    def _update(self) -> None:
        """מעדכן לקוח קיים לפי מזהה."""
        result = run_action(
            lambda: self.system.update_client(
                self._read_id(),
                self._read_optional("partner1_name"),
                self._read_optional("partner2_name"),
                self._read_optional("phone"),
                self._read_optional("email"),
                self._read_optional("address"),
            ),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result.show_details())

    def _delete(self) -> None:
        """מוחק לקוח קיים לפי מזהה."""
        result = run_action(
            lambda: self.system.delete_client(self._read_id()),
            self.status_callback,
        )
        if result is None:
            return
        self._set_output({"deleted_client_id": self._read_id()})

    def _show(self) -> None:
        """מציג את פרטי לקוח קיים לפי מזהה."""
        result = run_action(
            lambda: self.system.get_client(self._read_id()).show_details(),
            self.status_callback,
        )
        if result is not None:
            self._set_output(result)

    def _clear(self) -> None:
        """מנקה את כל שדות הקלט והתוצאה."""
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.output.delete("1.0", tk.END)
