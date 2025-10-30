import os
import json
import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# =========================
# Constants & Helpers
# =========================
CONFIG_FILE = "config.json"
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")

CATEGORIES = [
    "weapons",
    "attachments",
    "quick_use",
    "materials",
    "benches",
    "keys",
]

DISPLAY_TITLES = {
    "weapons": "Weapons",
    "attachments": "Attachments",
    "quick_use": "Quick Use",
    "materials": "Materials",
    "benches": "Benches",
    "keys": "Keys",
}


def load_json_safely(path, fallback):
    try:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return fallback


def save_json_safely(path, data):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def normalize_name_from_filename(filename: str) -> str:
    base = os.path.splitext(os.path.basename(filename))[0]
    pretty = base.replace("_", " ").replace("-", " ").strip()
    return " ".join(w.capitalize() for w in pretty.split())


# =========================
# Compare Dialog
# =========================
class CompareDialog(ttk.Toplevel):
    """Dialog to compare existing vs. new entries."""
    def __init__(self, parent, existing, incoming):
        super().__init__(parent)
        self.title("Already Exists — Compare & Replace")
        self.geometry("760x360")
        self.transient(parent)
        self.grab_set()
        self.result = None
        self.apply_all_choice = None

        ttk.Label(
            self,
            text=f"“{existing.get('name','(no name)')}” already exists. Review differences:",
            bootstyle="inverse-secondary"
        ).pack(padx=12, pady=(12, 8), anchor="w")

        body = ttk.Frame(self, padding=12)
        body.pack(fill=BOTH, expand=True)

        def row(label, old, new):
            frame = ttk.Frame(body)
            frame.pack(fill=X, pady=6)
            ttk.Label(frame, text=label, width=10).pack(side=LEFT, padx=(0, 6))
            old_e = ttk.Entry(frame, state="readonly")
            old_e.insert(0, old or "")
            old_e.pack(side=LEFT, fill=X, expand=True, padx=(0, 6))
            new_e = ttk.Entry(frame, state="readonly")
            new_e.insert(0, new or "")
            new_e.pack(side=LEFT, fill=X, expand=True)
            if old != new:
                old_e.configure(bootstyle="danger")
                new_e.configure(bootstyle="success")

        row("Name", existing.get("name"), incoming.get("name"))
        row("Image", existing.get("image"), incoming.get("image"))
        row("Link", existing.get("link"), incoming.get("link"))

        btns = ttk.Frame(self, padding=10)
        btns.pack(fill=X)

        ttk.Button(btns, text="Replace", bootstyle="danger", command=self._replace).pack(side=RIGHT, padx=6)
        ttk.Button(btns, text="Skip", bootstyle="secondary", command=self._skip).pack(side=RIGHT, padx=6)
        ttk.Button(btns, text="Replace All", bootstyle="danger-outline", command=self._replace_all).pack(side=LEFT, padx=6)
        ttk.Button(btns, text="Skip All", bootstyle="secondary-outline", command=self._skip_all).pack(side=LEFT, padx=6)

        self.wait_window(self)

    def _replace(self):
        self.result = "replace"
        self.destroy()

    def _skip(self):
        self.result = "skip"
        self.destroy()

    def _replace_all(self):
        self.result = "replace"
        self.apply_all_choice = "replace_all"
        self.destroy()

    def _skip_all(self):
        self.result = "skip"
        self.apply_all_choice = "skip_all"
        self.destroy()


# =========================
# Inline Cell Editor
# =========================
class CellEditor:
    """Allow in-place editing of Treeview cells."""
    def __init__(self, tree):
        self.tree = tree
        self.entry = None
        self.iid = None
        self.col = None
        self.tree.bind("<Double-1>", self._on_double_click)

    def _on_double_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        iid = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)
        if not iid or not col:
            return
        x, y, w, h = self.tree.bbox(iid, col)
        val = self.tree.set(iid, col)
        self._destroy()
        self.entry = ttk.Entry(self.tree)
        self.entry.place(x=x, y=y, width=w, height=h)
        self.entry.insert(0, val)
        self.entry.focus()
        self.entry.bind("<Return>", lambda e: self._save(iid, col))
        self.entry.bind("<Escape>", lambda e: self._destroy())

    def _save(self, iid, col):
        if self.entry:
            self.tree.set(iid, col, self.entry.get())
        self._destroy()

    def _destroy(self):
        if self.entry:
            self.entry.destroy()
            self.entry = None


# =========================
# Multi-Import Window
# =========================
class MultiImportWindow(ttk.Toplevel):
    """Batch import by selecting multiple image files."""
    def __init__(self, parent, initial_dir=".", on_import=None, title_suffix=""):
        super().__init__(parent)
        self.title(f"Add Multiple Entries — {title_suffix}")
        self.geometry("1000x600")
        self.transient(parent)
        self.grab_set()
        self.initial_dir = initial_dir
        self.on_import = on_import

        ttk.Button(self, text="📁 Select Images", bootstyle="info-outline",
                   command=self._select_files).pack(pady=10)

        self.table = ttk.Treeview(self, columns=("name", "image", "link"), show="headings", bootstyle="dark")
        for col, w in zip(("name", "image", "link"), (220, 550, 220)):
            self.table.heading(col, text=col.capitalize())
            self.table.column(col, width=w, anchor="w")
        self.table.pack(fill=BOTH, expand=True, padx=10, pady=10)

        ttk.Button(self, text="✅ Import All", bootstyle="success", command=self._import_all).pack(pady=(0, 10))
        self.editor = CellEditor(self.table)

    def _select_files(self):
        files = filedialog.askopenfilenames(
            initialdir=self.initial_dir,
            title="Select images",
            filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.webp")]
        )
        if not files:
            return
        self.initial_dir = os.path.dirname(files[0])
        for f in files:
            name = normalize_name_from_filename(os.path.basename(f))
            self.table.insert("", "end", values=(name, f, ""))

    def _import_all(self):
        rows = []
        for iid in self.table.get_children():
            name, image, link = self.table.item(iid, "values")
            if not name or not image:
                continue
            rows.append({"name": name, "image": image, "link": link})
        if self.on_import:
            self.on_import(rows)
        self.destroy()


# =========================
# Category Manager
# =========================
class CategoryManager:
    """One tab for one category."""
    def __init__(self, parent, key, config):
        self.key = key
        self.title = DISPLAY_TITLES[key]
        self.config = config
        self.path = config.setdefault("paths", {}).get(key, "")
        self.img_dir = config.setdefault("images_dir", {}).get(key, ".")
        self.session = []
        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *_: self._filter())

        self._build(parent)

    def _build(self, parent):
        frame = ttk.Frame(parent, padding=10)
        self.frame = frame

        # Controls
        bar = ttk.Frame(frame)
        bar.pack(fill=X)
        ttk.Button(bar, text="⚙️ Settings", bootstyle="secondary-outline", command=self._open_settings).pack(side=LEFT)
        ttk.Button(bar, text="💾 Save", bootstyle="success", command=self._save).pack(side=LEFT, padx=5)
        ttk.Entry(bar, textvariable=self.filter_var, width=30).pack(side=RIGHT)
        ttk.Label(bar, text="Search:", bootstyle="secondary").pack(side=RIGHT, padx=5)

        # Left form
        form = ttk.Labelframe(frame, text=f"Add Single Entry — {self.title}", padding=10, bootstyle="secondary")
        form.pack(side=LEFT, fill=Y, padx=(0, 10))

        self.name_var = tk.StringVar()
        self.img_var = tk.StringVar()
        self.link_var = tk.StringVar()

        ttk.Label(form, text="Name").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.name_var, width=32).grid(row=0, column=1)
        ttk.Label(form, text="Image").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.img_var, width=32).grid(row=1, column=1)
        ttk.Button(form, text="Browse", bootstyle="info-outline", command=self._browse_image).grid(row=1, column=2, padx=5)
        ttk.Label(form, text="Link").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(form, textvariable=self.link_var, width=32).grid(row=2, column=1)
        ttk.Button(form, text="➕ Add", bootstyle="primary", command=self._add).grid(row=3, column=1, pady=10)

        # Right table
        right = ttk.Frame(frame)
        right.pack(side=LEFT, fill=BOTH, expand=True)
        ttk.Button(right, text="📂 Add Multiple (Select Images)", bootstyle="info-outline",
                   command=self._multi_import).pack(anchor="w")

        self.table = ttk.Treeview(right, columns=("name", "image", "link"), show="headings", bootstyle="dark")
        for col, w in zip(("name", "image", "link"), (220, 550, 220)):
            self.table.heading(col, text=col.capitalize())
            self.table.column(col, width=w, anchor="w")
        self.table.pack(fill=BOTH, expand=True, pady=(5, 0))

        ttk.Scrollbar(self.table, orient="vertical", command=self.table.yview).pack(side=RIGHT, fill=Y)
        self.editor = CellEditor(self.table)

    def _browse_image(self):
        initdir = self.img_dir if os.path.isdir(self.img_dir) else "."
        f = filedialog.askopenfilename(initialdir=initdir, title="Select Image",
                                       filetypes=[("Images", "*.png;*.jpg;*.jpeg;*.webp")])
        if f:
            self.img_var.set(f)
            if not self.name_var.get().strip():
                self.name_var.set(normalize_name_from_filename(os.path.basename(f)))

    def _add(self):
        name, image, link = self.name_var.get().strip(), self.img_var.get().strip(), self.link_var.get().strip()
        if not name or not image:
            messagebox.showwarning("Missing Info", "Name and Image are required.")
            return
        self.session.append({"name": name, "image": image, "link": link})
        self.table.insert("", "end", values=(name, image, link))
        self.name_var.set("")
        self.img_var.set("")
        self.link_var.set("")

    def _multi_import(self):
        MultiImportWindow(self.frame, initial_dir=self.img_dir, on_import=self._add_rows, title_suffix=self.title)

    def _add_rows(self, rows):
        self.session.extend(rows)
        for r in rows:
            self.table.insert("", "end", values=(r["name"], r["image"], r.get("link", "")))

    def _open_settings(self):
        win = ttk.Toplevel(self.frame)
        win.title(f"Settings — {self.title}")
        win.geometry("900x240")
        frm = ttk.Frame(win, padding=10)
        frm.pack(fill=BOTH, expand=True)

        ttk.Label(frm, text=f"{self.title} JSON File").grid(row=0, column=0, sticky="w", pady=5)
        e_path = ttk.Entry(frm, width=80)
        e_path.insert(0, self.path)
        e_path.grid(row=0, column=1)
        ttk.Button(frm, text="Browse", bootstyle="info-outline", command=lambda: self._pick_json_file(e_path)).grid(row=0, column=2, padx=5)

        ttk.Label(frm, text="Images Folder").grid(row=1, column=0, sticky="w", pady=5)
        e_dir = ttk.Entry(frm, width=80)
        e_dir.insert(0, self.img_dir)
        e_dir.grid(row=1, column=1)
        ttk.Button(frm, text="Browse", bootstyle="info-outline", command=lambda: self._pick_folder(e_dir)).grid(row=1, column=2, padx=5)

        def save():
            self.path, self.img_dir = e_path.get().strip(), e_dir.get().strip()
            self.config["paths"][self.key] = self.path
            self.config["images_dir"][self.key] = self.img_dir
            save_json_safely(CONFIG_FILE, self.config)
            messagebox.showinfo("Saved", "✅ Settings saved.")
            win.destroy()

        ttk.Button(win, text="Save", bootstyle="success", command=save).pack(pady=10)

    def _pick_json_file(self, entry):
        path = filedialog.askopenfilename(
            title="Select JSON file to update or create new",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        if not path:
            path = filedialog.asksaveasfilename(
                title="Create new JSON file",
                defaultextension=".json",
                filetypes=[("JSON Files", "*.json")]
            )
        if path:
            entry.delete(0, "end")
            entry.insert(0, path)

    def _pick_folder(self, entry):
        p = filedialog.askdirectory()
        if p:
            entry.delete(0, "end")
            entry.insert(0, p)

    def _filter(self):
        term = self.filter_var.get().lower().strip()
        for iid in self.table.get_children():
            self.table.delete(iid)
        for r in self.session:
            if not term or term in r["name"].lower():
                self.table.insert("", "end", values=(r["name"], r["image"], r["link"]))

    def _save(self):
        if not self.path:
            messagebox.showwarning("Missing Path", f"Please set {self.title} JSON file in Settings.")
            return
        existing = load_json_safely(self.path, [])
        if not isinstance(existing, list):
            existing = []
        existing_by_name = {e["name"].lower(): e for e in existing if isinstance(e, dict)}
        added, replaced, skipped = 0, 0, 0
        global_choice = None
        for row in self.session:
            name = row["name"].lower()
            if name in existing_by_name:
                if global_choice == "replace_all":
                    existing_by_name[name] = row
                    replaced += 1
                    continue
                elif global_choice == "skip_all":
                    skipped += 1
                    continue
                dlg = CompareDialog(self.frame, existing_by_name[name], row)
                if dlg.apply_all_choice:
                    global_choice = dlg.apply_all_choice
                if dlg.result == "replace":
                    existing_by_name[name] = row
                    replaced += 1
                else:
                    skipped += 1
            else:
                existing_by_name[name] = row
                added += 1
        save_json_safely(self.path, list(existing_by_name.values()))
        messagebox.showinfo("Saved", f"✅ {self.title} saved.\nAdded: {added}\nReplaced: {replaced}\nSkipped: {skipped}")


# =========================
# Main App
# =========================
class GameDataSuite:
    def __init__(self, root):
        self.root = root
        self.root.title("Game Data Entry Suite — Dark Flat UI")
        self.root.geometry("1280x820")
        ttk.Style("darkly")
        self.config = load_json_safely(CONFIG_FILE, {"paths": {}, "images_dir": {}})

        ttk.Label(root, text="Game Data Entry Suite", font=("Segoe UI", 16, "bold")).pack(pady=10)
        nb = ttk.Notebook(root, bootstyle="dark")
        nb.pack(fill=BOTH, expand=True, padx=10, pady=10)

        for key in CATEGORIES:
            mgr = CategoryManager(nb, key, self.config)
            nb.add(mgr.frame, text=DISPLAY_TITLES[key])


if __name__ == "__main__":
    root = ttk.Window(themename="darkly")
    GameDataSuite(root)
    root.mainloop()
