"""נקודת כניסה לטופס הראשי של מערכת ניהול החתונות."""

import tkinter as tk

from forms.main_form import MainForm


def main() -> None:
    """מפעיל את חלון Tkinter הראשי."""
    root = tk.Tk()
    root.title("מערכת ניהול חתונות")
    root.geometry("1100x750")
    main_form = MainForm(root)
    main_form.pack(fill="both", expand=True)
    root.mainloop()


if __name__ == "__main__":
    main()
