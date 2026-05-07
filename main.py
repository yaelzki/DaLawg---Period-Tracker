import json, os
import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta

DB_FILE = "period_tracker_data.json"

# ── Palette ──────────────────────────────
BG      = "#FFF5F8"
CARD    = "#FFFFFF"
ROSE    = "#F06292"
ROSE2   = "#F48FB1"
ROSE3   = "#FCE4EC"
TEXT    = "#4A2040"
MUTED   = "#B07090"
BORDER  = "#F8BBD0"
WHITE   = "#FFFFFF"

FH   = ("Georgia", 20, "bold")
FB   = ("Helvetica", 10, "bold")
FN   = ("Helvetica", 10)
FS   = ("Helvetica", 9)
FT   = ("Georgia", 13, "bold")


# ══════════ DATA ═══════════════════════════

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE) as f: return json.load(f)
    return {}

def save_db(db):
    with open(DB_FILE, "w") as f: json.dump(db, f, indent=4)

def get_user(db, name):
    if name not in db:
        db[name] = {"username": name, "cycles": [], "symptoms": [], "avg": 28}
    return db[name]

def recalc_avg(user):
    r = user["cycles"]
    if len(r) < 2: return
    gaps = [(datetime.strptime(r[i],"%Y-%m-%d")-datetime.strptime(r[i-1],"%Y-%m-%d")).days
            for i in range(1,len(r))]
    user["avg"] = round(sum(gaps)/len(gaps))


# ══════════ WIDGETS ════════════════════════

def card(parent, **kw):
    return tk.Frame(parent, bg=CARD, relief="flat",
                    highlightthickness=1, highlightbackground=BORDER, **kw)

def lbl(parent, text, font=FN, fg=TEXT, bg=None, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg,
                    bg=bg or parent["bg"], **kw)

def pill_btn(parent, text, cmd, color=ROSE, fg=WHITE, w=16):
    b = tk.Button(parent, text=text, command=cmd, font=FB,
                  bg=color, fg=fg, relief="flat", bd=0,
                  padx=12, pady=7, cursor="hand2", width=w)
    b.bind("<Enter>", lambda e: b.config(bg=ROSE2))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b

def entry(parent, width=24, **kw):
    return tk.Entry(parent, font=FN, bg=ROSE3, fg=TEXT,
                    relief="flat", bd=0, insertbackground=ROSE,
                    highlightthickness=1, highlightbackground=BORDER,
                    highlightcolor=ROSE, width=width, **kw)

def sep(parent):
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", pady=10)


# ══════════ LOGIN ══════════════════════════

class Login(tk.Frame):
    def __init__(self, root, on_login):
        super().__init__(root, bg=BG)
        self.on_login = on_login
        self.pack(fill="both", expand=True)

        tk.Frame(self, bg=BG, height=70).pack()

        lbl(self, "🌸", font=("Helvetica",52), bg=BG).pack()
        lbl(self, "DaLawg", font=FH, fg=ROSE, bg=BG).pack(pady=(6,2))
        lbl(self, "Your private cycle companion.", font=("Georgia",10,"italic"),
            fg=MUTED, bg=BG).pack()

        tk.Frame(self, bg=BG, height=28).pack()

        c = card(self, padx=32, pady=28)
        c.pack(ipadx=10)

        lbl(c, "What's your name?", font=("Georgia",11,"italic"), fg=MUTED, bg=CARD).pack(pady=(0,10))

        self.var = tk.StringVar()
        e = entry(c, width=26)
        e.config(textvariable=self.var)
        e.pack(pady=(0,16))
        e.bind("<Return>", lambda _: self._go())
        e.focus()

        pill_btn(c, "let's go  →", self._go, w=20).pack()

    def _go(self):
        n = self.var.get().strip()
        if not n: messagebox.showwarning("oops","Please enter your name 🌸"); return
        self.on_login(n)


# ══════════ MAIN APP ═══════════════════════

class App(tk.Frame):
    def __init__(self, root, db, user):
        super().__init__(root, bg=BG)
        self.db, self.user = db, user
        self.pack(fill="both", expand=True)
        self._build()

    def _build(self):
        # ── sidebar ──────────────────────────
        sb = tk.Frame(self, bg=ROSE3, width=170, padx=14, pady=22)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        lbl(sb, "🌸", font=("Helvetica",28), bg=ROSE3).pack()
        lbl(sb, "DaLawg", font=("Georgia",13,"bold"), fg=ROSE, bg=ROSE3).pack(pady=(2,2))
        lbl(sb, f"hi, {self.user['username']} ♡",
            font=("Georgia",9,"italic"), fg=MUTED, bg=ROSE3).pack(pady=(0,20))

        nav = [
            ("🏠  home",        self._home),
            ("➕  add period",   self._add_period),
            ("💊  symptoms",     self._symptoms),
            ("🔮  predictions",  self._predictions),
            ("📋  history",      self._history),
        ]
        for txt, cmd in nav:
            b = tk.Button(sb, text=txt, command=cmd, font=FN,
                          bg=ROSE3, fg=TEXT, relief="flat", bd=0,
                          anchor="w", padx=10, pady=8, cursor="hand2", width=15)
            b.pack(fill="x", pady=1)
            b.bind("<Enter>", lambda e,x=b: x.config(bg=ROSE2, fg=WHITE))
            b.bind("<Leave>", lambda e,x=b: x.config(bg=ROSE3, fg=TEXT))

        # ── content ───────────────────────────
        self.area = tk.Frame(self, bg=BG, padx=28, pady=22)
        self.area.pack(side="left", fill="both", expand=True)
        self._home()

    def _clear(self):
        for w in self.area.winfo_children(): w.destroy()

    def _page_title(self, t):
        lbl(self.area, t, font=FH, fg=ROSE, bg=BG).pack(anchor="w")
        tk.Frame(self.area, bg=BORDER, height=1).pack(fill="x", pady=(4,16))

    # ── HOME ─────────────────────────────────
    def _home(self):
        self._clear()
        self._page_title("home ♡")

        cycles  = self.user["cycles"]
        avg     = self.user["avg"]

        # stat pills
        row = tk.Frame(self.area, bg=BG)
        row.pack(fill="x", pady=(0,16))
        for icon, val, sub in [
            ("🗓", str(len(cycles)), "cycles logged"),
            ("🔁", f"{avg}d",        "avg cycle"),
            ("💊", str(len(self.user["symptoms"])), "logs"),
        ]:
            c = card(row, padx=14, pady=12)
            c.pack(side="left", expand=True, fill="x", padx=5)
            lbl(c, icon, font=("Helvetica",22), bg=CARD).pack()
            lbl(c, val,  font=("Georgia",16,"bold"), fg=ROSE, bg=CARD).pack()
            lbl(c, sub,  font=FS, fg=MUTED, bg=CARD).pack()

        # next period highlight
        if cycles:
            last = datetime.strptime(cycles[-1], "%Y-%m-%d")
            nxt  = last + timedelta(days=avg)
            ov   = nxt - timedelta(days=14)
            days = (nxt - datetime.today()).days

            big = tk.Frame(self.area, bg=ROSE, padx=20, pady=16)
            big.pack(fill="x", pady=4)
            lbl(big, "next period", font=FB, fg=WHITE, bg=ROSE).pack(anchor="w")
            lbl(big, nxt.strftime("%B %d, %Y"), font=("Georgia",22,"bold"), fg=WHITE, bg=ROSE).pack(anchor="w")
            status = f"⏳ {days} day(s) away" if days > 0 else ("🔔 expected today!" if days==0 else f"⚠️ {abs(days)} day(s) overdue")
            lbl(big, status, font=FN, fg=WHITE, bg=ROSE).pack(anchor="w", pady=(4,0))
            lbl(big, f"🥚 ovulation around {ov.strftime('%b %d')}", font=FN, fg=WHITE, bg=ROSE).pack(anchor="w")
        else:
            c = card(self.area, padx=18, pady=14)
            c.pack(fill="x", pady=4)
            lbl(c, "no records yet 🌷", font=FT, fg=MUTED, bg=CARD).pack()
            lbl(c, "add your first period date to get started!", font=FN, fg=MUTED, bg=CARD).pack()

    # ── ADD PERIOD ───────────────────────────
    def _add_period(self):
        self._clear()
        self._page_title("➕ add period date")

        c = card(self.area, padx=22, pady=20)
        c.pack(anchor="w", ipadx=6)

        lbl(c, "period start date", font=FB, fg=MUTED, bg=CARD).pack(anchor="w")
        lbl(c, "format: YYYY-MM-DD", font=FS, fg=MUTED, bg=CARD).pack(anchor="w", pady=(0,8))
        self._cyc = entry(c, width=22); self._cyc.pack(anchor="w", pady=(0,14)); self._cyc.focus()
        pill_btn(c, "save 🌸", self._save_cycle, w=14).pack(anchor="w")

    def _save_cycle(self):
        d = self._cyc.get().strip()
        try: datetime.strptime(d, "%Y-%m-%d")
        except ValueError: messagebox.showerror("oops","use YYYY-MM-DD format"); return
        if d in self.user["cycles"]: messagebox.showwarning("duplicate","already saved ♡"); return
        self.user["cycles"].append(d); self.user["cycles"].sort()
        recalc_avg(self.user); save_db(self.db)
        messagebox.showinfo("saved 🌸", f"{d} saved!"); self._home()

    # ── SYMPTOMS ─────────────────────────────
    def _symptoms(self):
        self._clear()
        self._page_title("💊 log symptoms")

        c = card(self.area, padx=22, pady=20)
        c.pack(anchor="w", ipadx=6)

        self._sfields = {}
        for ltext, key, hint in [
            ("date",       "date",     "YYYY-MM-DD"),
            ("symptoms",   "sym",      "cramps, fatigue…"),
            ("mood",       "mood",     "happy, tired…"),
            ("notes",      "notes",    "anything else?"),
        ]:
            lbl(c, ltext, font=FB, fg=MUTED, bg=CARD).pack(anchor="w", pady=(8,2))
            e = entry(c, width=30)
            e.insert(0, hint); e.config(fg=MUTED)
            e.bind("<FocusIn>",  lambda ev, en=e, h=hint: en.delete(0,"end") or en.config(fg=TEXT) if en.get()==h else None)
            e.bind("<FocusOut>", lambda ev, en=e, h=hint: (en.insert(0,h) or en.config(fg=MUTED)) if not en.get() else None)
            e.pack(anchor="w")
            self._sfields[key] = e

        tk.Frame(c, bg=CARD, height=10).pack()
        pill_btn(c, "save 🌸", self._save_symptoms, w=14).pack(anchor="w")

    def _save_symptoms(self):
        get = lambda k: self._sfields[k].get().strip()
        date = get("date")
        hints = {"date":"YYYY-MM-DD","sym":"cramps, fatigue…","mood":"happy, tired…","notes":"anything else?"}
        try: datetime.strptime(date, "%Y-%m-%d")
        except ValueError: messagebox.showerror("oops","use YYYY-MM-DD format"); return
        self.user["symptoms"].append({
            "date":     date,
            "symptoms": "" if get("sym")   == hints["sym"]   else get("sym"),
            "mood":     "" if get("mood")  == hints["mood"]  else get("mood"),
            "notes":    "" if get("notes") == hints["notes"] else get("notes"),
        })
        save_db(self.db)
        messagebox.showinfo("saved 🌸", "symptoms logged!"); self._home()

    # ── PREDICTIONS ──────────────────────────
    def _predictions(self):
        self._clear()
        self._page_title("🔮 predictions")

        if not self.user["cycles"]:
            lbl(self.area, "no records yet — add a period date first 🌷", font=FN, fg=MUTED, bg=BG).pack(anchor="w"); return

        avg  = self.user["avg"]
        last = datetime.strptime(self.user["cycles"][-1], "%Y-%m-%d")
        nxt  = last + timedelta(days=avg)
        ov   = nxt - timedelta(days=14)

        rows = [
            ("📅", "last period",      last.strftime("%B %d, %Y")),
            ("🔁", "avg cycle length", f"{avg} days"),
            ("🩸", "next period",      nxt.strftime("%B %d, %Y")),
            ("🥚", "ovulation",        ov.strftime("%B %d, %Y")),
            ("📆", "fertile window",   f"{(ov-timedelta(2)).strftime('%b %d')} – {(ov+timedelta(2)).strftime('%b %d, %Y')}"),
        ]
        for icon, title, val in rows:
            c = card(self.area, padx=16, pady=10)
            c.pack(fill="x", pady=4)
            inner = tk.Frame(c, bg=CARD); inner.pack(anchor="w")
            lbl(inner, icon, font=("Helvetica",18), bg=CARD).pack(side="left", padx=(0,10))
            right = tk.Frame(inner, bg=CARD); right.pack(side="left")
            lbl(right, title, font=FS, fg=MUTED, bg=CARD).pack(anchor="w")
            lbl(right, val,   font=FT, fg=ROSE,  bg=CARD).pack(anchor="w")

    # ── HISTORY ──────────────────────────────
    def _history(self):
        self._clear()
        self._page_title("📋 history")

        lbl(self.area, "period records", font=FB, fg=MUTED, bg=BG).pack(anchor="w", pady=(0,6))

        cycles = self.user["cycles"]
        if cycles:
            box = tk.Frame(self.area, bg=BG); box.pack(anchor="w")
            self._listbox = tk.Listbox(box, font=FN, bg=CARD, fg=TEXT,
                                       selectbackground=ROSE2, selectforeground=WHITE,
                                       relief="flat", highlightthickness=1,
                                       highlightbackground=BORDER, width=26, height=6, bd=0)
            for i, d in enumerate(cycles, 1):
                self._listbox.insert("end", f"  {i}.  {d}")
            self._listbox.pack(side="left")
            sb = tk.Scrollbar(box, command=self._listbox.yview)
            self._listbox.config(yscrollcommand=sb.set); sb.pack(side="left", fill="y")

            pill_btn(self.area, "🗑 delete selected", self._delete_cycle, color="#E57373", w=18).pack(anchor="w", pady=8)
        else:
            lbl(self.area, "no records yet 🌷", font=FN, fg=MUTED, bg=BG).pack(anchor="w")

        sep(self.area)
        lbl(self.area, "symptom log", font=FB, fg=MUTED, bg=BG).pack(anchor="w", pady=(0,6))

        if self.user["symptoms"]:
            for e in self.user["symptoms"]:
                c = card(self.area, padx=14, pady=8)
                c.pack(fill="x", pady=3)
                lbl(c, e["date"], font=FB, fg=ROSE, bg=CARD).pack(anchor="w")
                details = f"🩺 {e['symptoms'] or '—'}   😊 {e['mood'] or '—'}   📝 {e['notes'] or '—'}"
                lbl(c, details, font=FS, fg=MUTED, bg=CARD).pack(anchor="w")
        else:
            lbl(self.area, "no symptoms logged yet 🌷", font=FN, fg=MUTED, bg=BG).pack(anchor="w")

    def _delete_cycle(self):
        sel = self._listbox.curselection()
        if not sel: messagebox.showwarning("select","please select a record first"); return
        idx = sel[0]
        date = self.user["cycles"][idx]
        self.user["cycles"].pop(idx)
        recalc_avg(self.user); save_db(self.db)
        messagebox.showinfo("deleted",f"'{date}' removed 🌸")
        self._history()


# ══════════ ENTRY ══════════════════════════

def main():
    db   = load_db()
    root = tk.Tk()
    root.title("🌸 Period Tracker")
    root.geometry("760x510")
    root.minsize(680, 460)
    root.configure(bg=BG)
    root.resizable(True, True)

    def on_login(name):
        for w in root.winfo_children(): w.destroy()
        user = get_user(db, name); save_db(db)
        App(root, db, user)

    Login(root, on_login)
    root.mainloop()

if __name__ == "__main__":
    main()