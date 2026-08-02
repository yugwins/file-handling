"""
File Manager Studio
--------------------
A clean, single-file desktop GUI for basic file CRUD operations
(Create, Read, Update, Delete) built with Python's built-in Tkinter.

Why this project is a good portfolio piece:
- No external dependencies (pure standard library: tkinter, pathlib, os)
- Demonstrates GUI event handling, state management, and file I/O
- Uses a single consistent design system (colors, fonts, spacing)
  instead of ad-hoc styling scattered across the code

Run with:  python file_manager_app.py
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

# ----------------------------------------------------------------------
# Design system — every widget pulls its colors/fonts from here so the
# whole app stays visually consistent instead of using random colors.
# ----------------------------------------------------------------------
class Theme:
    BG = "#1a1b26"          # app background
    SURFACE = "#22243a"      # cards / panels
    SURFACE_ALT = "#2b2d47"  # hovered / secondary surface
    BORDER = "#363a5c"

    TEXT_PRIMARY = "#e8e9f3"
    TEXT_MUTED = "#8b8fb8"

    ACCENT = "#7c6cf6"        # primary brand color (buttons, active nav)
    ACCENT_HOVER = "#8f80ff"
    ACCENT_TEXT = "#ffffff"

    SUCCESS = "#3ecf8e"
    DANGER = "#f0546a"

    FONT_FAMILY = "Segoe UI"
    FONT_TITLE = (FONT_FAMILY, 18, "bold")
    FONT_SUBTITLE = (FONT_FAMILY, 10)
    FONT_LABEL = (FONT_FAMILY, 10, "bold")
    FONT_BODY = (FONT_FAMILY, 10)
    FONT_MONO = ("Consolas", 10)


# ----------------------------------------------------------------------
# Reusable styled widgets
# ----------------------------------------------------------------------
class PrimaryButton(tk.Button):
    """Accent-colored call-to-action button with hover feedback."""

    def __init__(self, parent, text, command, danger=False, **kwargs):
        bg = Theme.DANGER if danger else Theme.ACCENT
        hover = "#ff6b81" if danger else Theme.ACCENT_HOVER
        super().__init__(
            parent, text=text, command=command,
            bg=bg, fg=Theme.ACCENT_TEXT,
            activebackground=hover, activeforeground=Theme.ACCENT_TEXT,
            font=Theme.FONT_LABEL, relief="flat", bd=0,
            padx=18, pady=9, cursor="hand2", **kwargs
        )
        self._bg, self._hover = bg, hover
        self.bind("<Enter>", lambda e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))


class NavButton(tk.Button):
    """Sidebar navigation item."""

    def __init__(self, parent, text, command, **kwargs):
        super().__init__(
            parent, text=text, command=command,
            bg=Theme.SURFACE, fg=Theme.TEXT_MUTED,
            activebackground=Theme.SURFACE_ALT, activeforeground=Theme.TEXT_PRIMARY,
            font=Theme.FONT_LABEL, relief="flat", bd=0,
            anchor="w", padx=18, pady=12, cursor="hand2", **kwargs
        )

    def set_active(self, active: bool):
        if active:
            self.config(bg=Theme.SURFACE_ALT, fg=Theme.TEXT_PRIMARY)
        else:
            self.config(bg=Theme.SURFACE, fg=Theme.TEXT_MUTED)


class FieldLabel(tk.Label):
    def __init__(self, parent, text, **kwargs):
        super().__init__(parent, text=text, bg=Theme.SURFACE,
                          fg=Theme.TEXT_MUTED, font=Theme.FONT_LABEL, **kwargs)


class StyledEntry(tk.Entry):
    def __init__(self, parent, **kwargs):
        super().__init__(
            parent, bg=Theme.SURFACE_ALT, fg=Theme.TEXT_PRIMARY,
            insertbackground=Theme.TEXT_PRIMARY, relief="flat",
            font=Theme.FONT_BODY, bd=0, highlightthickness=1,
            highlightbackground=Theme.BORDER, highlightcolor=Theme.ACCENT,
            **kwargs
        )


class StyledText(tk.Text):
    def __init__(self, parent, **kwargs):
        super().__init__(
            parent, bg=Theme.SURFACE_ALT, fg=Theme.TEXT_PRIMARY,
            insertbackground=Theme.TEXT_PRIMARY, relief="flat",
            font=Theme.FONT_MONO, bd=0, wrap="word",
            highlightthickness=1, highlightbackground=Theme.BORDER,
            highlightcolor=Theme.ACCENT, padx=10, pady=10, **kwargs
        )


# ----------------------------------------------------------------------
# Main application
# ----------------------------------------------------------------------
class FileManagerApp(tk.Tk):
    PAGES = ("Create", "Read", "Update", "Delete")

    def __init__(self):
        super().__init__()
        self.title("File Manager Studio")
        self.geometry("880x560")
        self.minsize(760, 480)
        self.configure(bg=Theme.BG)

        self.nav_buttons = {}
        self.pages = {}
        self.status_var = tk.StringVar(value="Ready")

        self._build_layout()
        self._build_pages()
        self.show_page("Create")

    # ---------------- layout scaffolding ----------------
    def _build_layout(self):
        # Sidebar
        sidebar = tk.Frame(self, bg=Theme.SURFACE, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=Theme.SURFACE)
        brand.pack(fill="x", pady=(28, 20), padx=18)
        tk.Label(brand, text="\U0001F4C1", bg=Theme.SURFACE, fg=Theme.ACCENT,
                  font=(Theme.FONT_FAMILY, 22)).pack(anchor="w")
        tk.Label(brand, text="File Manager", bg=Theme.SURFACE, fg=Theme.TEXT_PRIMARY,
                  font=(Theme.FONT_FAMILY, 14, "bold")).pack(anchor="w", pady=(6, 0))
        tk.Label(brand, text="Studio", bg=Theme.SURFACE, fg=Theme.TEXT_MUTED,
                  font=Theme.FONT_SUBTITLE).pack(anchor="w")

        for name in self.PAGES:
            btn = NavButton(sidebar, f"  {name}", command=lambda n=name: self.show_page(n))
            btn.pack(fill="x")
            self.nav_buttons[name] = btn

        # Main content area
        main = tk.Frame(self, bg=Theme.BG)
        main.pack(side="left", fill="both", expand=True)

        self.content_container = tk.Frame(main, bg=Theme.BG)
        self.content_container.pack(fill="both", expand=True, padx=28, pady=(28, 8))

        # Status bar
        status_bar = tk.Frame(main, bg=Theme.SURFACE, height=34)
        status_bar.pack(fill="x", side="bottom")
        self.status_label = tk.Label(
            status_bar, textvariable=self.status_var, bg=Theme.SURFACE,
            fg=Theme.TEXT_MUTED, font=Theme.FONT_SUBTITLE, anchor="w"
        )
        self.status_label.pack(fill="both", padx=16, pady=6)

    def _build_pages(self):
        self.pages["Create"] = CreatePage(self.content_container, self)
        self.pages["Read"] = ReadPage(self.content_container, self)
        self.pages["Update"] = UpdatePage(self.content_container, self)
        self.pages["Delete"] = DeletePage(self.content_container, self)
        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    def show_page(self, name):
        for n, btn in self.nav_buttons.items():
            btn.set_active(n == name)
        self.pages[name].tkraise()
        self.set_status(f"{name} mode")

    # ---------------- shared helpers ----------------
    def set_status(self, message, kind="info"):
        color = {
            "info": Theme.TEXT_MUTED,
            "success": Theme.SUCCESS,
            "error": Theme.DANGER,
        }.get(kind, Theme.TEXT_MUTED)
        self.status_label.config(fg=color)
        self.status_var.set(message)


class BasePage(tk.Frame):
    """Common chrome (title + card) shared by every page."""

    def __init__(self, parent, app, title, subtitle):
        super().__init__(parent, bg=Theme.BG)
        self.app = app

        tk.Label(self, text=title, bg=Theme.BG, fg=Theme.TEXT_PRIMARY,
                  font=Theme.FONT_TITLE).pack(anchor="w")
        tk.Label(self, text=subtitle, bg=Theme.BG, fg=Theme.TEXT_MUTED,
                  font=Theme.FONT_SUBTITLE).pack(anchor="w", pady=(2, 18))

        self.card = tk.Frame(self, bg=Theme.SURFACE)
        self.card.pack(fill="both", expand=True)
        self.card.grid_columnconfigure(0, weight=1)

    def pad(self, widget, **kwargs):
        widget.pack(fill="x", padx=24, pady=kwargs.pop("pady", (14, 4)), **kwargs)
        return widget


# ----------------------------------------------------------------------
# Create
# ----------------------------------------------------------------------
class CreatePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Create a File", "Write a brand new file to disk")

        self.pad(FieldLabel(self.card, "FILE NAME"), pady=(20, 4))
        self.name_entry = StyledEntry(self.card)
        self.pad(self.name_entry, ipady=8)

        self.pad(FieldLabel(self.card, "FILE CONTENT"), pady=(16, 4))
        self.content_text = StyledText(self.card, height=10)
        self.content_text.pack(fill="both", expand=True, padx=24, pady=(4, 4))

        btn_row = tk.Frame(self.card, bg=Theme.SURFACE)
        btn_row.pack(fill="x", padx=24, pady=18)
        PrimaryButton(btn_row, "Create File", self.create_file).pack(side="left")

    def create_file(self):
        name = self.name_entry.get().strip()
        if not name:
            self.app.set_status("Please enter a file name", "error")
            return
        path = Path(name)
        try:
            if path.exists():
                self.app.set_status(f"'{name}' already exists", "error")
                return
            with open(path, "w") as fs:
                fs.write(self.content_text.get("1.0", "end-1c"))
            self.app.set_status(f"Created '{name}' successfully", "success")
            self.name_entry.delete(0, "end")
            self.content_text.delete("1.0", "end")
        except Exception as err:
            self.app.set_status(f"Error: {err}", "error")


# ----------------------------------------------------------------------
# Read
# ----------------------------------------------------------------------
class ReadPage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Read a File", "View the contents of an existing file")

        self.pad(FieldLabel(self.card, "FILE NAME"), pady=(20, 4))
        row = tk.Frame(self.card, bg=Theme.SURFACE)
        row.pack(fill="x", padx=24, pady=(4, 4))
        self.name_entry = StyledEntry(row)
        self.name_entry.pack(side="left", fill="x", expand=True, ipady=8)
        PrimaryButton(row, "Read", self.read_file).pack(side="left", padx=(10, 0))

        self.pad(FieldLabel(self.card, "OUTPUT"), pady=(16, 4))
        self.output_text = StyledText(self.card, height=10, state="disabled")
        self.output_text.pack(fill="both", expand=True, padx=24, pady=(4, 20))

    def read_file(self):
        name = self.name_entry.get().strip()
        if not name:
            self.app.set_status("Please enter a file name", "error")
            return
        path = Path(name)
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", "end")
        try:
            if not path.exists():
                self.app.set_status(f"'{name}' does not exist", "error")
            else:
                with open(path, "r") as fs:
                    self.output_text.insert("1.0", fs.read())
                self.app.set_status(f"Loaded '{name}'", "success")
        except Exception as err:
            self.app.set_status(f"Error: {err}", "error")
        finally:
            self.output_text.config(state="disabled")


# ----------------------------------------------------------------------
# Update
# ----------------------------------------------------------------------
class UpdatePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Update a File", "Rename, append to, or overwrite a file")

        self.pad(FieldLabel(self.card, "FILE NAME"), pady=(20, 4))
        self.name_entry = StyledEntry(self.card)
        self.pad(self.name_entry, ipady=8)

        self.pad(FieldLabel(self.card, "ACTION"), pady=(16, 4))
        self.mode = tk.StringVar(value="rename")
        modes = tk.Frame(self.card, bg=Theme.SURFACE)
        modes.pack(fill="x", padx=24, pady=(0, 4))
        for label, value in (("Rename", "rename"), ("Append", "append"), ("Overwrite", "overwrite")):
            tk.Radiobutton(
                modes, text=label, value=value, variable=self.mode,
                command=self.refresh_fields, bg=Theme.SURFACE, fg=Theme.TEXT_PRIMARY,
                selectcolor=Theme.SURFACE_ALT, activebackground=Theme.SURFACE,
                activeforeground=Theme.TEXT_PRIMARY, font=Theme.FONT_BODY,
                highlightthickness=0, bd=0
            ).pack(side="left", padx=(0, 18))

        # Dynamic field area
        self.dynamic_frame = tk.Frame(self.card, bg=Theme.SURFACE)
        self.dynamic_frame.pack(fill="both", expand=True, padx=24, pady=(8, 4))

        self.new_name_entry = None
        self.data_text = None
        self.refresh_fields()

        btn_row = tk.Frame(self.card, bg=Theme.SURFACE)
        btn_row.pack(fill="x", padx=24, pady=18)
        PrimaryButton(btn_row, "Apply", self.apply_update).pack(side="left")

    def refresh_fields(self):
        for widget in self.dynamic_frame.winfo_children():
            widget.destroy()
        self.new_name_entry = None
        self.data_text = None

        mode = self.mode.get()
        if mode == "rename":
            tk.Label(self.dynamic_frame, text="NEW FILE NAME", bg=Theme.SURFACE,
                      fg=Theme.TEXT_MUTED, font=Theme.FONT_LABEL).pack(anchor="w", pady=(4, 4))
            self.new_name_entry = StyledEntry(self.dynamic_frame)
            self.new_name_entry.pack(fill="x", ipady=8)
        else:
            label = "TEXT TO APPEND" if mode == "append" else "NEW CONTENT (OVERWRITES FILE)"
            tk.Label(self.dynamic_frame, text=label, bg=Theme.SURFACE,
                      fg=Theme.TEXT_MUTED, font=Theme.FONT_LABEL).pack(anchor="w", pady=(4, 4))
            self.data_text = StyledText(self.dynamic_frame, height=7)
            self.data_text.pack(fill="both", expand=True)

    def apply_update(self):
        name = self.name_entry.get().strip()
        if not name:
            self.app.set_status("Please enter a file name", "error")
            return
        path = Path(name)
        if not path.exists():
            self.app.set_status(f"'{name}' does not exist", "error")
            return

        mode = self.mode.get()
        try:
            if mode == "rename":
                new_name = self.new_name_entry.get().strip()
                if not new_name:
                    self.app.set_status("Please enter a new file name", "error")
                    return
                if Path(new_name).exists():
                    self.app.set_status(f"'{new_name}' already exists", "error")
                    return
                path.rename(Path(new_name))
                self.app.set_status(f"Renamed '{name}' to '{new_name}'", "success")
                self.name_entry.delete(0, "end")
            elif mode == "append":
                data = self.data_text.get("1.0", "end-1c")
                with open(path, "a") as fs:
                    fs.write(data)
                self.app.set_status(f"Appended data to '{name}'", "success")
                self.data_text.delete("1.0", "end")
            elif mode == "overwrite":
                data = self.data_text.get("1.0", "end-1c")
                with open(path, "w") as fs:
                    fs.write(data)
                self.app.set_status(f"Overwrote '{name}'", "success")
                self.data_text.delete("1.0", "end")
        except Exception as err:
            self.app.set_status(f"Error: {err}", "error")


# ----------------------------------------------------------------------
# Delete
# ----------------------------------------------------------------------
class DeletePage(BasePage):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Delete a File", "Permanently remove a file from disk")

        self.pad(FieldLabel(self.card, "FILE NAME"), pady=(20, 4))
        row = tk.Frame(self.card, bg=Theme.SURFACE)
        row.pack(fill="x", padx=24, pady=(4, 4))
        self.name_entry = StyledEntry(row)
        self.name_entry.pack(side="left", fill="x", expand=True, ipady=8)
        PrimaryButton(row, "Delete", self.delete_file, danger=True).pack(side="left", padx=(10, 0))

        tk.Label(self.card, text="This action cannot be undone.", bg=Theme.SURFACE,
                  fg=Theme.TEXT_MUTED, font=Theme.FONT_SUBTITLE).pack(anchor="w", padx=24, pady=(8, 0))

    def delete_file(self):
        name = self.name_entry.get().strip()
        if not name:
            self.app.set_status("Please enter a file name", "error")
            return
        path = Path(name)
        if not path.exists():
            self.app.set_status(f"'{name}' does not exist", "error")
            return
        confirmed = messagebox.askyesno("Confirm delete", f"Delete '{name}'? This cannot be undone.")
        if not confirmed:
            self.app.set_status("Delete cancelled")
            return
        try:
            os.remove(path)
            self.app.set_status(f"Deleted '{name}' successfully", "success")
            self.name_entry.delete(0, "end")
        except Exception as err:
            self.app.set_status(f"Error: {err}", "error")


if __name__ == "__main__":
    app = FileManagerApp()
    app.mainloop()