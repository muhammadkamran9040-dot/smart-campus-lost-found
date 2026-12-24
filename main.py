"""Smart Campus Lost and Found Management System (Tkinter GUI)."""
import tkinter as tk
from tkinter import ttk, messagebox

from database import Database

CATEGORIES = ["Electronics", "Books", "ID / Cards", "Keys", "Clothing", "Bags", "Other"]


class App:
    def __init__(self, root):
        self.db = Database()
        root.title("Smart Campus Lost and Found")
        root.geometry("900x560")

        form = ttk.LabelFrame(root, text="Report an item", padding=10)
        form.pack(fill="x", padx=10, pady=5)
        self.type = ttk.Combobox(form, values=["Lost", "Found"], state="readonly")
        self.category = ttk.Combobox(form, values=CATEGORIES, state="readonly")
        self.name, self.location, self.description, self.contact = (
            ttk.Entry(form) for _ in range(4))
        fields = [("Type", self.type), ("Item name", self.name),
                  ("Category", self.category), ("Location", self.location),
                  ("Description", self.description), ("Contact", self.contact)]
        for i, (label, widget) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i // 2, column=i % 2 * 2, sticky="w", padx=5)
            widget.grid(row=i // 2, column=i % 2 * 2 + 1, sticky="ew", padx=5, pady=3)
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)
        ttk.Button(form, text="Submit report", command=self.submit).grid(row=3, column=3, sticky="e")

        bar = ttk.Frame(root)
        bar.pack(fill="x", padx=10)
        self.keyword = ttk.Entry(bar)
        self.keyword.pack(side="left", fill="x", expand=True)
        for text, command in [("Search", self.refresh), ("Find matches", self.show_matches),
                              ("Mark returned", self.returned), ("Delete", self.delete)]:
            ttk.Button(bar, text=text, command=command).pack(side="left", padx=3)

        columns = ("id", "type", "name", "category", "location", "contact", "date", "status")
        self.table = ttk.Treeview(root, columns=columns, show="headings")
        for column in columns:
            self.table.heading(column, text=column.title())
            self.table.column(column, width=40 if column == "id" else 110)
        self.table.pack(fill="both", expand=True, padx=10, pady=10)
        self.refresh()

    def submit(self):
        values = [w.get().strip() for w in (self.type, self.name, self.category,
                  self.location, self.description, self.contact)]
        type_, name, category, location, _, contact = values
        if not all([type_, name, category, location, contact]):
            messagebox.showwarning("Missing details", "Please fill in all fields (description is optional).")
            return
        item_id = self.db.add(*values)
        for entry in (self.name, self.location, self.description, self.contact):
            entry.delete(0, "end")
        self.refresh()
        found = len(self.db.matches(item_id))
        messagebox.showinfo("Saved", f"Report #{item_id} saved. Possible matches: {found}")

    def refresh(self):
        self.table.delete(*self.table.get_children())
        for row in self.db.search(self.keyword.get().strip()):
            self.table.insert("", "end", values=[row[c] for c in self.table["columns"]])

    def selected_id(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showwarning("No selection", "Select an item in the table first.")
            return None
        return int(self.table.item(selection[0])["values"][0])

    def show_matches(self):
        item_id = self.selected_id()
        if item_id is None:
            return
        lines = [f"#{r['id']} {r['name']} at {r['location']} ({score}%) - {r['contact']}"
                 for score, r in self.db.matches(item_id)]
        messagebox.showinfo("Possible matches", "\n".join(lines) or "No matches yet.")

    def returned(self):
        item_id = self.selected_id()
        if item_id is not None:
            self.db.mark_returned(item_id)
            self.refresh()

    def delete(self):
        item_id = self.selected_id()
        if item_id is not None and messagebox.askyesno("Confirm", f"Delete report #{item_id}?"):
            self.db.delete(item_id)
            self.refresh()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
