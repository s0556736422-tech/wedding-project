"""טופס ראשי עם בחירת תפקיד וטאבים נפרדים."""

import tkinter as tk
from tkinter import ttk
from typing import Optional

from forms.client_form import ClientForm
from forms.form_utils import format_result, run_action
from forms.professional_form import ProfessionalForm
from forms.wedding_form import WeddingForm
from models.wedding_system import WeddingSystem


class MainForm(ttk.Frame):
    """מציג את הטופס הראשי ומנהל הרשאות לפי תפקיד."""

    def __init__(
        self,
        master: tk.Misc,
        system: Optional[WeddingSystem] = None,
    ) -> None:
        """יוצר טופס ראשי ומאתחל מערכת נתונים."""
        super().__init__(master)
        self.system = system or WeddingSystem()
        self.role = "מנהל"
        self._build()

    def _build(self) -> None:
        """בונה את אזור התפקיד, התצוגה והטאבים."""
        header = ttk.Frame(self)
        header.pack(fill="x", padx=10, pady=5)
        ttk.Label(header, text="תפקיד").pack(side="left", padx=5)
        self.role_combo = ttk.Combobox(
            header,
            values=("מנהל", "עובד אמרגנות"),
            state="readonly",
        )
        self.role_combo.set(self.role)
        self.role_combo.pack(side="left", padx=5)
        self.role_combo.bind("<<ComboboxSelected>>", self._switch_role)

        ttk.Button(header, text="הצגת נתונים", command=self._show_data).pack(
            side="left", padx=5
        )
        self.status_label = ttk.Label(header, text="")
        self.status_label.pack(side="left", padx=10)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)
        self._create_tabs()

        self.output = tk.Text(self, width=100, height=12)
        self.output.pack(fill="x", padx=10, pady=5)

    def _switch_role(self, event: tk.Event) -> None:
        """מחליף תפקיד ומבנה מחדש את הטאבים והרשאותיהם."""
        self.role = self.role_combo.get()
        self._create_tabs()
        self._show_status(f"התפקיד השתנה ל: {self.role}")

    def _create_tabs(self) -> None:
        """יוצר טאבים נפרדים ללקוח, חתונה ואיש מקצוע."""
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        self.notebook.add(
            ClientForm(self.notebook, self.system, self.role, self._show_status),
            text="לקוח",
        )
        self.notebook.add(
            WeddingForm(self.notebook, self.system, self.role, self._show_status),
            text="חתונה",
        )
        self.notebook.add(
            ProfessionalForm(
                self.notebook, self.system, self.role, self._show_status
            ),
            text="איש מקצוע",
        )

    def _show_status(self, message: str) -> None:
        """מציג הודעת מצב בשורה העליונה."""
        self.status_label.configure(text=message)

    def _show_data(self) -> None:
        """מציג את כל הנתונים למנהל או לקוחות וחתונות לעובד."""
        action = (
            self.system.show_all
            if self.role == "מנהל"
            else self.system.show_clients_and_weddings
        )
        result = run_action(action, self._show_status)
        if result is not None:
            self.output.delete("1.0", tk.END)
            self.output.insert("1.0", format_result(result))
