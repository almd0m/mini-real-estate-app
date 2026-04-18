"""Ulazna tačka aplikacije."""

from __future__ import annotations

import traceback
import tkinter.messagebox as messagebox

from gui import create_app


def main() -> None:
    """Pokreće GUI aplikaciju."""
    app = None
    try:
        app = create_app()
        app.mainloop()
    except Exception as error:
        traceback.print_exc()
        try:
            messagebox.showerror(
                "Greška pri pokretanju",
                f"Aplikacija nije mogla da se pokrene:\n\n{error}",
            )
        except Exception:
            pass
    finally:
        if app is not None:
            try:
                app.destroy()
            except Exception:
                pass


if __name__ == "__main__":
    main()
