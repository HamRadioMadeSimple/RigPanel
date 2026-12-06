"""Macro Builder window."""
from .core import *  # noqa: F401,F403
from .radios import *  # noqa: F401,F403
from .worker import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403
from .waterfall import *  # noqa: F401,F403
from .freqlist import *  # noqa: F401,F403
from .minis import *  # noqa: F401,F403

# --------------------------------------------------------------------------
# FT-891 macro builder: make, clone, change and arrange macros
# --------------------------------------------------------------------------
class MacroBuilder(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title(f"{MACROS.rig} Edit Rig Settings")
        self.configure(bg=C["bg"])
        self.transient(app.root)
        self.resizable(True, True)              # drag a corner: longer tables show more rows (27m)
        self.work = app.macro_list()            # working copy; nothing changes until Save
        self.sel = None
        self.dirty = False

        body = tk.Frame(self, bg=C["bg"])
        body.pack(fill="both", expand=True, padx=8, pady=(8, 0))

        # --- left: the list of macros
        left = panel(body, padx=10, pady=8)
        left.pack(side="left", fill="y")
        label(left, "Rig Settings", size=11).pack(anchor="w", pady=(0, 6))
        self.lb = tk.Listbox(left, width=24, height=19, bg=C["field"], fg=C["fg"], font=(FONT.ui, 10, "bold"),
                             selectbackground=C["on"], selectforeground="#ffffff", activestyle="none",
                             highlightthickness=1, highlightbackground=C["btn_border"], relief="flat",
                             exportselection=False)
        self.lb.pack(fill="y", expand=True)
        self.lb.bind("<<ListboxSelect>>", lambda e: self._on_select())
        lb_btns = tk.Frame(left, bg=C["panel"])
        lb_btns.pack(fill="x", pady=(6, 0))
        for text, cmd, tip in (
                ("New", self.new, "Start a new, empty Rig Setting"),
                ("Clone", self.clone, "Copy the selected Rig Setting - then change a few values and rename it"),
                ("Delete", self.delete, "Delete the selected Rig Setting (Save to make it final)"),
                ("\u25b2", lambda: self.move(-1), "Move up - the order of the buttons in the main window"),
                ("\u25bc", lambda: self.move(1), "Move down - the order of the buttons in the main window")):
            b = FlatButton(lb_btns, text, command=cmd, font=(FONT.ui, 9, "bold"))
            b.config(padx=7)
            b.pack(side="left", padx=(0, 3))
            Tooltip(b, tip)
        tk.Label(left, text="Clone a Rig Setting, change a\nfew values, give it a new name.", bg=C["panel"],
                 fg=C["title"], font=(FONT.ui, 9, "bold"), justify="left").pack(anchor="w", pady=(6, 0))

        # --- right: the selected macro
        right = panel(body, padx=12, pady=8)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        head = tk.Frame(right, bg=C["panel"])
        head.pack(fill="x", pady=(0, 6))
        label(head, "Name:").pack(side="left")
        self.name_var = tk.StringVar()
        self.name_e = tk.Entry(head, textvariable=self.name_var, width=18, bg=C["field"], fg=C["fg"],
                               insertbackground=C["fg"], relief="flat", highlightthickness=1,
                               highlightbackground=C["btn_border"], highlightcolor=C["on"], font=(FONT.ui, 10, "bold"))
        self.name_e.pack(side="left", padx=(6, 12), ipady=2)
        self.btn_opts = opts = tk.Frame(head, bg=C["panel"])   # Row + Show as a button (not for Voice / Data / CW)
        opts.pack(side="left")
        self.kind_note = tk.Label(head, bg=C["panel"], fg=C["title"], font=(FONT.ui, 9, "bold"))
        label(opts, "Row:").pack(side="left")
        self.group_var = tk.StringVar()
        row_box = ttk.Combobox(opts, textvariable=self.group_var, values=MACROS.groups, width=10, state="readonly")
        row_box.pack(side="left", padx=(6, 12))
        Tooltip(row_box, "Which row of the main window the button goes in")
        Tooltip(self.name_e, "The button's name in the main window (Shift+V / Shift+D use Voice / Data)")
        self.show_var = tk.BooleanVar(value=True)
        show_cb = checkbox(opts, "Show as a button", self.show_var)
        show_cb.pack(side="left")
        Tooltip(show_cb, "Untick to keep this Rig Setting without a button in the main window")

        tools = tk.Frame(right, bg=C["panel"])
        tools.pack(fill="x", pady=(0, 6))
        b = self.dl_btn = FlatButton(tools, "Download from Rig", command=lambda: self.capture(False),
                                     font=(FONT.ui, 9, "bold"))
        b.pack(side="left")
        Tooltip(b, "Show what the radio has now in the green 'Radio now' column (amber = differs), then ask "
                   "whether to take the radio's values into this Rig Setting.\nRadio Menus: the group on screen")
        # ("Read this group" went 11-27l: Download from Rig reads the group on screen in Radio Menus)
        self.skip_hint = tk.Label(tools, text=f"{SKIP} = leave it alone", bg=C["panel"], fg=C["dim"],
                                  font=(FONT.ui, 8))
        self.skip_hint.pack(side="right")

        # One StringVar per setting, shared by both views, so a change in one shows in the other
        self.cells = {key: tk.StringVar(value=SKIP) for key in MACROS.all_items}
        for var in self.cells.values():
            var.trace_add("write", lambda *a: self._mark())
        if "PAMP" in self.cells and "ATT" in self.cells:   # Icom: one P.AMP/ATT key - never both on (11-26g)
            self.cells["PAMP"].trace_add("write", lambda *a: self._pamp_att("PAMP"))
            self.cells["ATT"].trace_add("write", lambda *a: self._pamp_att("ATT"))
        self.view = "common"
        if MACROS.sections:                     # FT-891: Common | All Menus
            self.view = app.cfg.get("rs_view", "common")
            vs = tk.Frame(right, bg=C["panel"])
            vs.pack(fill="x", pady=(0, 8))
            tk.Label(vs, text="VIEW", bg=C["panel"], fg=C["gold"], font=(FONT.ui, 10, "bold")).pack(side="left", padx=(0, 8))
            self.view_btns = {}
            for v, text in (("common", "My Defaults"), ("all", "Radio Menus")):     # 11-25d (was Common | All Menus)
                b = FlatButton(vs, f"  {text}  ", command=lambda v=v: self.set_view(v), font=(FONT.ui, 9, "bold"))
                b.pack(side="left", padx=(0, 3))
                Tooltip(b, "Everything you set for this Rig Setting: mode, filters, widths, TX and RECEIVE / FILTERS"
                        if v == "common" else "The radio's own menu items, by group - for the rare one not in My Defaults")
                self.view_btns[v] = b
            tk.Label(vs, text="My Defaults = what the Default Settings button puts back", bg=C["panel"], fg=C["dim"],
                     font=(FONT.ui, 8)).pack(side="left", padx=8)
        # 11-26c: amber note after Download from Rig (shown only then)
        self.dl_banner = tk.Label(right, text="", bg=C["bg"], fg=C["amber"], font=(FONT.ui, 10, "bold"),
                                  anchor="w", padx=10, pady=8, relief="solid", bd=1)
        # My Defaults scrolls, so nothing is cut off on a small screen (11-26c)
        self.common_f = tk.Frame(right, bg=C["panel"])
        self.c_canvas = tk.Canvas(self.common_f, bg=C["panel"], highlightthickness=0)
        c_sb = ttk.Scrollbar(self.common_f, orient="vertical", command=self.c_canvas.yview)
        self.c_canvas.configure(yscrollcommand=c_sb.set)
        c_sb.pack(side="right", fill="y")
        self.c_canvas.pack(side="left", fill="both", expand=True)
        c_inner = tk.Frame(self.c_canvas, bg=C["panel"])
        self.c_canvas.create_window(0, 0, window=c_inner, anchor="nw")
        self._grid_rows(c_inner, self._shown(MACROS.common), width=18, rx_blue=True)
        c_inner.bind("<Configure>", lambda e: self.c_canvas.configure(scrollregion=self.c_canvas.bbox("all")))
        for w in [c_inner, self.c_canvas] + list(c_inner.winfo_children()):
            self._wheel(w, self.c_canvas)
        self.all_f = tk.Frame(right, bg=C["panel"])
        if MACROS.sections:
            self._build_all_view(self.all_f)
        for v in (self.name_var, self.group_var, self.show_var):
            v.trace_add("write", lambda *a: (self._mark(), self._live_label()))
        self.name_var.trace_add("write", lambda *a: self._kind_hint())

        foot = tk.Frame(self, bg=C["bg"])
        foot.pack(fill="x", padx=8, pady=8)
        # 11-26a: Download from Rig -> change -> Save (RigPanel only) -> Upload to Rig (asks first)
        b = FlatButton(foot, "  Save  ", command=self.save, font=(FONT.ui, 10, "bold"), base=C["go"], base_fg=C["go_fg"])
        b.pack(side="left")
        Tooltip(b, "Save your new defaults. Voice / Data / CW of the mode the radio is in go on the radio at once")
        self.upload_btn = FlatButton(foot, "Upload to Rig", command=self.upload, font=(FONT.ui, 10, "bold"),
                                     base=C["tx"], base_fg="#ffffff")
        self.upload_btn.pack(side="left", padx=(8, 0))
        Tooltip(self.upload_btn, "Save, then send this Rig Setting to the radio (asks first). Only what differs is sent")
        self.take_btn = FlatButton(foot, "Take radio's values", command=self.take_radio, font=(FONT.ui, 10, "bold"),
                                   base=C["amber"], base_fg="#000000")
        Tooltip(self.take_btn, "Copy every amber Radio now value into this Rig Setting and save (RigPanel only)")
        self.keep_btn = FlatButton(foot, "Ignore Rig", command=self.keep_mine, font=(FONT.ui, 10, "bold"),
                                   base="#1f6fd6", base_fg="#ffffff")
        Tooltip(self.keep_btn, "Ignore the radio's values - your settings stay as they are (any edits still need Save)")
        self.status = tk.Label(foot, text="Pick a Rig Setting on the left.", bg=C["bg"], fg=C["dim"], font=(FONT.ui, 10, "bold"))
        self.status.pack(side="left", padx=8)
        b = FlatButton(foot, "Close", command=self.close, font=(FONT.ui, 9, "bold"))
        b.pack(side="right")
        Tooltip(b, "Close the editor (asks Save new settings? if you have unsaved changes)")
        self.protocol("WM_DELETE_WINDOW", self.close)

        self._loading = False
        self.set_view(self.view)
        # 11-26a: open on the Rig Setting of the mode the radio is in (Voice / Data / CW)
        here = app.KIND_NAMES.get(memory_kind(app.mode)) if app.mode else None
        start = next((i for i, m in enumerate(self.work) if here and m["name"].strip().lower() == here.lower()), 0)
        self._refresh_list(start)
        if here and self._sel_name() == here:
            self.say(f"The radio is in {here} - editing your {here.upper()} settings.", C["voice"])
        self._warn_pamp()                       # after the hello, so it isn't covered (11-26h)
        self.update_idletasks()
        self.minsize(self.winfo_reqwidth(), self.winfo_reqheight())    # never smaller than it opens
        geom = app.cfg.get("rs_geom")
        if geom:
            try:
                self.geometry(geom)
            except tk.TclError:
                pass

    @staticmethod
    def _shown(keys):
        """IC-7300 (and added Icom radios): a width row per filter instead of the one Width row (11-16b)."""
        return [k for k in keys if not (k == "WIDTH" and "WIDTH1" in MACROS.all_items)]

    # ---- the two views ----
    def _combo(self, master, key, width):
        numeric = key.startswith("WIDTH") or (key in MACROS.menu and not isinstance(MACROS.menu[key][2], dict))
        cb = ttk.Combobox(master, textvariable=self.cells[key], values=macro_choices(key, self.app),
                          width=width, state="normal" if numeric else "readonly")
        cb.base_state = "normal" if numeric else "readonly"
        return cb

    def _grid_rows(self, master, keys, width, rx_blue=False):
        """My Defaults: Setting | this Rig Setting | Radio now (green = same, amber = differs; click to copy)."""
        self.c_radio_lbls, self.c_radio_vals, self.c_name_lbls, self.c_combos = {}, {}, {}, {}
        for col, text in ((0, "Setting"), (1, "This Rig Setting"), (2, "Radio now - click to copy")):
            tk.Label(master, text=text, bg=C["panel"], fg=C["dim"], font=(FONT.ui, 8, "bold"),
                     anchor="w").grid(row=0, column=col, sticky="w", padx=(12, 0) if col else 0)
        for row, key in enumerate(keys, start=1):
            # the RECEIVE / FILTERS items in blue, quick to find (11-25c)
            fg = C["voice"] if rx_blue and key in RX_KEYS else C["fg"]
            nl = tk.Label(master, text=item_label(key), bg=C["panel"], fg=fg, font=(FONT.ui, 9, "bold"), anchor="w")
            nl.grid(row=row, column=0, sticky="w", pady=1)
            nl.base_fg = fg
            self.c_name_lbls[key] = nl
            cb = self._combo(master, key, width)
            cb.grid(row=row, column=1, padx=(12, 0), pady=1)
            self.c_combos[key] = cb
            rl = tk.Label(master, text="", width=14, anchor="w", bg=C["panel"], fg=C["green"],
                          font=(FONT.mono, 9, "bold"), cursor="hand2")
            rl.grid(row=row, column=2, sticky="w", padx=(12, 0))
            rl.bind("<Button-1>", lambda e, k=key: self._copy_common(k))
            self.c_radio_lbls[key] = rl

    def _build_all_view(self, f):
        # 11-25d: Radio Menus shows only the menu groups - Mode, widths and RECEIVE / FILTERS are in My Defaults
        g = tk.Frame(f, bg=C["panel"])
        g.pack(fill="x")
        tk.Label(g, text="MENU GROUP", bg=C["panel"], fg=C["gold"], font=(FONT.ui, 10, "bold")).pack(side="left")
        self.sec_var = tk.StringVar()
        self.sec_box = ttk.Combobox(g, textvariable=self.sec_var, width=20, state="readonly")
        self.sec_box.pack(side="left", padx=8)
        self.sec_box.bind("<<ComboboxSelected>>", lambda e: self.show_section())
        tk.Label(g, text="(n) = settings used in this group", bg=C["panel"], fg=C["dim"],
                 font=(FONT.ui, 8)).pack(side="left")

        head = tk.Frame(f, bg=C["panel"])
        head.pack(fill="x", pady=(6, 2))
        for text, w in (("Setting", 27), ("This Rig Setting", 17), ("Radio now - click to copy", 22)):
            tk.Label(head, text=text, width=w, anchor="w", bg=C["panel"], fg=C["dim"],
                     font=(FONT.ui, 8, "bold")).pack(side="left")

        box = tk.Frame(f, bg=C["panel"])
        box.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(box, bg=C["panel"], highlightthickness=0, width=560, height=330)
        sb = ttk.Scrollbar(box, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.sec_frames, self.name_lbls, self.radio_lbls = {}, {}, {}
        self.mine_codes = set(MACROS.common or ())
        for num, _name in MACROS.sections:
            fr = tk.Frame(self.canvas, bg=C["panel"])
            codes = section_codes(num)
            for row, code in enumerate(codes):
                nl = tk.Label(fr, text=item_label(code), width=27, anchor="w", bg=C["panel"], fg=C["fg"],
                              font=(FONT.ui, 9, "bold"))
                nl.grid(row=row, column=0, sticky="w", pady=1)
                if code in MACROS.locked:
                    tk.Label(fr, text="read only" if code in MACROS.readonly else "locked (CAT link)", width=17, anchor="w",
                             bg=C["panel"], fg=C["dim"], font=(FONT.ui, 9)).grid(row=row, column=1, sticky="w")
                elif code in self.mine_codes:     # 11-27l: on My Defaults - shown here, set there (gold)
                    nl.config(fg=C["gold"])
                    cb = self._combo(fr, code, 15)
                    cb.config(state="disabled")
                    cb.grid(row=row, column=1, sticky="w", padx=(0, 8), pady=1)
                    self._wheel(cb)
                    for w in (nl, cb):
                        Tooltip(w, "A My Defaults setting - change it on My Defaults")
                else:
                    cb = self._combo(fr, code, 15)
                    cb.grid(row=row, column=1, sticky="w", padx=(0, 8), pady=1)
                    self._wheel(cb)
                    self.name_lbls[code] = nl
                rl = tk.Label(fr, text="", width=20, anchor="w", bg=C["panel"], fg=C["green"],
                              font=(FONT.mono, 9, "bold"), cursor="hand2")
                rl.grid(row=row, column=2, sticky="w")
                rl.bind("<Button-1>", lambda e, c=code: self._copy_radio(c))
                self.radio_lbls[code] = rl
                for w in (nl, rl):
                    self._wheel(w)
            self._wheel(fr)
            self.sec_frames[num] = fr
        self.sec_win = self.canvas.create_window(0, 0, window=self.sec_frames[MACROS.sections[0][0]], anchor="nw")
        self._wheel(self.canvas)
        self.radio_vals = {}
        sec = self.app.cfg.get(f"rs_section_{MACROS.rig}", MACROS.sections[0][0] if MACROS.rig != "FT-891" else "16")
        self.cur_sec = sec if sec in self.sec_frames else MACROS.sections[0][0]
        for var in self.cells.values():
            var.trace_add("write", lambda *a: self._show_used())

    def _wheel(self, w, canvas=None):
        """Mouse wheel scrolls the list (and never spins a dropdown's value by accident)."""
        def scroll(e):
            cv = canvas or self.canvas
            if e.num == 4 or getattr(e, "delta", 0) > 0:
                cv.yview_scroll(-2, "units")
            else:
                cv.yview_scroll(2, "units")
            return "break"
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            w.bind(ev, scroll)

    def set_view(self, v):
        if not MACROS.sections:
            v = "common"
        self.view = v
        if hasattr(self, "take_btn"):
            self._hide_take()                   # a Download's Take / Ignore belongs to the view it was made in
        self.common_f.pack_forget()
        self.all_f.pack_forget()
        (self.all_f if v == "all" else self.common_f).pack(fill="both", expand=True)
        if MACROS.sections:
            for k, b in self.view_btns.items():
                b.set_on(k == v)
            self.app.cfg["rs_view"] = v
            if v == "all":
                self.show_section(self.cur_sec)

    def _sec_title(self, num, name):
        base = sec_title(num, name)
        n = sum(1 for c in section_codes(num) if c in self.cells
                and self.cells[c].get() not in ("", SKIP))
        return base + (f"  ({n})" if n else "")

    def _show_used(self):
        """Group counts in the dropdown, and blue names for settings this Rig Setting uses."""
        if not MACROS.sections or not hasattr(self, "sec_box"):
            return
        titles = [self._sec_title(n, name) for n, name in MACROS.sections]
        self.sec_box.config(values=titles)
        for (num, _), t in zip(MACROS.sections, titles):
            if num == self.cur_sec and self.sec_var.get() != t:
                self.sec_var.set(t)
        for code, nl in self.name_lbls.items():
            nl.config(fg=C["on"] if self.cells[code].get() not in ("", SKIP) else C["fg"])

    def show_section(self, num=None):
        if num is None:
            i = self.sec_box.current()
            num = MACROS.sections[i][0] if i >= 0 else self.cur_sec
        if num != self.cur_sec and hasattr(self, "take_btn"):
            self._hide_take()
        self.cur_sec = num
        self.app.cfg[f"rs_section_{MACROS.rig}"] = num
        self.canvas.itemconfig(self.sec_win, window=self.sec_frames[num])
        self.sec_frames[num].update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(0)
        self._show_used()
        if self.app.connected and not any(c in self.radio_vals for c in section_codes(num)):
            self.read_section(quiet=True)

    def read_section(self, quiet=False):
        """Read the shown group from the radio into the 'Radio now' column (the Rig Setting is not changed)."""
        if not self.app.connected:
            return self.say("Not connected to the radio.", C["amber"])
        codes = section_codes(self.cur_sec)
        for c in codes:
            self.radio_lbls[c].config(text="...", fg=C["dim"])
        if not quiet:
            self.say(f"Reading group {self.cur_sec} from the radio...")
        self.app.worker.submit(lambda w: w.capture_macro(("radio", self.cur_sec), codes))

    def _copy_radio(self, code):
        if code in self.mine_codes:
            return self.say(f"{item_label(code)} is a My Defaults setting - change it on My Defaults.", C["amber"])
        if code in MACROS.locked:
            return self.say(f"{item_label(code)} is not changed by RigPanel.", C["amber"])
        v = self.radio_vals.get(code)
        if v is None:
            return self.say("Read the group from the radio first.", C["amber"])
        self.cells[code].set(v)
        self.say(f"{item_label(code)} = {v} copied into this Rig Setting.", C["green"])

    # ---- helpers ----
    def say(self, text, color=None):
        self.status.config(text=text, fg=color or C["dim"])

    @staticmethod
    def _on(v):
        return v not in ("", SKIP, "OFF")

    def _pamp_att(self, key):
        """IC-7300: ATT on turns the preamp off, P.AMP1/2 turns ATT off - the radio can't have both (11-26g)."""
        if self._loading:
            return
        other = "ATT" if key == "PAMP" else "PAMP"
        if self._on(self.cells[key].get()) and self._on(self.cells[other].get()):
            self.cells[other].set("OFF")
            self.say("IC-7300: ATT on turns the preamp off" if key == "ATT" else
                     "IC-7300: the preamp on turns ATT off", C["amber"])

    def _pamp_att_both(self):
        return "PAMP" in self.cells and "ATT" in self.cells and \
            self._on(self.cells["PAMP"].get()) and self._on(self.cells["ATT"].get())

    def _mark(self):
        self._recolor_common()
        if not self._loading:
            self.dirty = True

    def _list_text(self, m):
        tag = "" if m.get("group") == "Operating" else "   \u00b7 antenna"
        return f"{m['name']}{tag}{'' if m.get('show', True) else '   (hidden)'}"

    def _live_label(self):
        """Keep the list entry in step while you type a name or change the row."""
        if self._loading or self.sel is None or self.sel >= self.lb.size():
            return
        m = {"name": self.name_var.get().strip() or "(no name)", "group": self.group_var.get(),
             "show": bool(self.show_var.get())}
        self.lb.delete(self.sel)
        self.lb.insert(self.sel, self._list_text(m))
        self.lb.itemconfig(self.sel, fg=C["voice"] if m["group"] == "Antenna" else C["fg"])
        self.lb.selection_set(self.sel)

    def _refresh_list(self, select):
        self.lb.delete(0, "end")
        for m in self.work:
            self.lb.insert("end", self._list_text(m))
            # 11-26a: Voice / Data / CW in the stored-frequency colours (blue / green / red); others plain
            kind = {"voice": C["voice"], "data": C["freq"], "cw": C["red"]}.get(m["name"].strip().lower())
            self.lb.itemconfig("end", fg=kind or C["fg"])
        if self.work:
            select = max(0, min(select, len(self.work) - 1))
            self.lb.selection_clear(0, "end")
            self.lb.selection_set(select)
            self.lb.see(select)
            self._load(select)

    def _kind_hint(self):
        """Voice / Data / CW run from the MODE row's button of the same name - say so instead of Row / Show."""
        n = self.name_var.get().strip().lower()
        kind = next((k for k in ("Voice", "Data", "CW") if k.lower() == n), None)
        if kind:
            self.btn_opts.pack_forget()
            self.kind_note.config(text=f"Runs from the {kind} button on the MODE row")
            self.kind_note.pack(side="left")
        else:
            self.kind_note.pack_forget()
            self.btn_opts.pack(side="left")

    def _load(self, i):
        self._loading = True
        self.sel = i
        m = self.work[i]
        if hasattr(self, "take_btn"):
            self._hide_take()                   # a Download's Take / Keep belongs to the Rig Setting it was made for
        self.name_var.set(m["name"])
        if hasattr(self, "upload_btn"):
            self.upload_btn.configure(text=f"Upload {m['name']} to Rig")
        self.group_var.set(m.get("group", "Operating"))
        self.show_var.set(m.get("show", True))
        for key, var in self.cells.items():
            var.set(m["items"].get(key) or SKIP)
        it = m["items"]
        if "WIDTH1" in self.cells and it.get("WIDTH") not in (None, "", SKIP):
            # an older Rig Setting: its one Width belongs to its starting filter (FIL1 if it had none)
            n = str(it.get("FILTER") or "FIL1")[-1]
            if self.cells[f"WIDTH{n}"].get() in ("", SKIP):
                self.cells[f"WIDTH{n}"].set(str(it["WIDTH"]))
            self.cells["WIDTH"].set(SKIP)
        for key in self._data_only():           # rows this kind never sets (11-26h, 11-27d)
            self.cells[key].set(SKIP)
        self._kind_choices()
        self._loading = False
        self._recolor_common()
        self._warn_pamp()

    def _warn_pamp(self):
        if self._pamp_att_both():               # saved before 26g: tell them, Save asks them to pick one
            self.say("P.AMP and ATT are both on - the IC-7300 can't do both. Set one to OFF and Save.", C["red"])
            return True
        return False

    def _commit(self):
        """Form -> working list. Returns an error message, or None if it's fine."""
        if self.sel is None or self.sel >= len(self.work):
            return None
        name = self.name_var.get().strip()
        if not name:
            return "Give the Rig Setting a name."
        if any(i != self.sel and m["name"].lower() == name.lower() for i, m in enumerate(self.work)):
            return f"There's already a Rig Setting called '{name}'."
        items = {}
        for key, var in self.cells.items():
            v = var.get().strip()
            if not v or v == SKIP:
                continue
            try:
                if key in MACROS.menu:
                    menu_encode(key, v)
                elif key.startswith("WIDTH") and not v.isdigit():
                    raise ValueError("Width: enter a number of Hz, e.g. 2400")
            except ValueError as e:
                return str(e)
            items[key] = v
        self.work[self.sel] = {"name": name, "group": self.group_var.get() or "Operating",
                               "show": bool(self.show_var.get()), "items": items}
        return None

    def _on_select(self):
        cur = self.lb.curselection()
        if not cur or cur[0] == self.sel:
            return
        err = self._commit()
        if err:
            self.lb.selection_clear(0, "end")
            self.lb.selection_set(self.sel)
            self.say(err, C["red"])
            return
        new = cur[0]
        self._refresh_list(new)
        if not self._warn_pamp():
            self.say(f"Editing '{self.work[new]['name']}'.")

    def _unique(self, base):
        names = {m["name"].lower() for m in self.work}
        if base.lower() not in names:
            return base
        n = 2
        while f"{base} {n}".lower() in names:
            n += 1
        return f"{base} {n}"

    # ---- list buttons ----
    def new(self):
        err = self._commit()
        if err:
            return self.say(err, C["red"])
        self.work.append({"name": self._unique("New Setting"), "group": "Operating", "show": True, "items": {}})
        self.dirty = True
        self._refresh_list(len(self.work) - 1)
        self.name_e.focus_set()
        self.name_e.select_range(0, "end")
        self.say("New Rig Setting: name it, pick values (or Download from Rig), then Save.")

    def clone(self):
        err = self._commit()
        if err:
            return self.say(err, C["red"])
        src = self.work[self.sel]
        copy = {"name": self._unique(f"{src['name']} copy"), "group": src.get("group", "Operating"),
                "show": True, "items": dict(src["items"])}
        self.work.insert(self.sel + 1, copy)
        self.dirty = True
        self._refresh_list(self.sel + 1)
        self.name_e.focus_set()
        self.name_e.select_range(0, "end")
        self.say(f"Cloned '{src['name']}' - rename it, change what you need, then Save.", C["green"])

    def delete(self):
        if not self.work:
            return
        name = self.work[self.sel]["name"]
        del self.work[self.sel]
        self.dirty = True
        self.sel = None
        self._refresh_list(max(0, (self.lb.curselection() or (0,))[0] - 1))
        self.say(f"Deleted '{name}' - Save to keep the change, or Close without saving to undo it.", C["amber"])

    def move(self, d):
        err = self._commit()
        if err:
            return self.say(err, C["red"])
        i, j = self.sel, self.sel + d
        if 0 <= j < len(self.work):
            self.work[i], self.work[j] = self.work[j], self.work[i]
            self.dirty = True
            self._refresh_list(j)

    # ---- form buttons ----
    def capture(self, everything):
        if self.view == "all":                  # Radio Menus: the group on screen, amber = differs, Take / Ignore
            self._group_dl = self.cur_sec
            return self.read_section()
        if not self.app.connected:
            return self.say("Not connected to the radio.", C["amber"])
        if not everything:                      # My Defaults (11-26b): show the radio first, then ask
            app, name = self.app, self._sel_name() or ""
            kind = next((k for k, n in app.KIND_NAMES.items() if n.lower() == name.strip().lower()), None)
            here = memory_kind(app.mode) if app.mode else None
            if kind is not None and here is not None and kind != here and not messagebox.askyesno(
                    "Download from Rig",
                    f"The radio is in {app.KIND_NAMES.get(here, here)} now, so it would show your "
                    f"{app.KIND_NAMES.get(here, here).upper()} settings, not {name.upper()}.\n\n"
                    f"Best: switch the radio to {name} first (the {name} button), then Download.\n\n"
                    f"Download anyway?", parent=self):
                return self.say(f"Switch the radio to {name} first, then Download from Rig.", C["amber"])
            keys = [k for k in self._shown(MACROS.common) if k not in ("WIDTH1", "WIDTH2", "WIDTH3")]
            keys += [k for k in ("FILTER", "WIDTH") if k not in keys]
            for lbl in self.c_radio_lbls.values():
                lbl.config(text="...", fg=C["dim"])
            self.say("Reading the radio...")
            return self.app.worker.submit(lambda w: w.capture_macro(("common", self.sel), keys))
        if not self.app.connected:
            return self.say("Not connected to the radio.", C["amber"])
        keys = [k for k in (MACROS.common if everything else MACROS.all_items)
                if everything or self.cells[k].get() not in ("", SKIP)]
        if any(k in ("WIDTH1", "WIDTH2", "WIDTH3") for k in keys):    # the radio shows the width of the filter in use
            keys = [k for k in keys if k not in ("WIDTH1", "WIDTH2", "WIDTH3")]
            keys += [k for k in ("FILTER", "WIDTH") if k not in keys]
        if not keys:
            return self.say("This Rig Setting has no settings yet - use 'Read all settings'.", C["amber"])
        self.say("Reading the radio...")
        if self.view == "all":
            self.read_section(quiet=True)       # the green "Radio now" column of the group on screen too
        self.app.worker.submit(lambda w: w.capture_macro(self.sel, keys))

    def fill(self, tag, vals):
        if isinstance(tag, tuple) and tag[0] == "radio":
            diffs = []
            for code in section_codes(tag[1]):
                v = vals.get(code)
                if v is not None:
                    self.radio_vals[code] = v
                mine = self.cells[code].get() if code in self.cells else ""
                differs = (v is not None and mine not in ("", SKIP) and code not in MACROS.locked
                           and not self._same(code, mine, v))
                if differs and code not in self.mine_codes:
                    diffs.append(code)
                self.radio_lbls[code].config(text=v if v is not None else "no answer",
                                             fg=C["amber"] if differs else C["green"] if v is not None else C["dim"])
            title = sec_title(tag[1], dict(MACROS.sections)[tag[1]])
            if getattr(self, "_group_dl", None) != tag[1] or tag[1] != self.cur_sec:
                return self.say(f"Group {title}: {len(vals)} setting(s) read. Click a green value to copy it.", C["green"])
            self._group_dl = None               # 11-27l: Download from Rig in a group -> Take / Ignore here too
            if not diffs:
                self._hide_take()
                return self.say(f"Group {title}: the radio matches your {(self._sel_name() or 'this').upper()} "
                                f"settings - nothing to take.", C["green"])
            self.dl_vals, self.dl_diffs = dict(vals), diffs
            self._show_take(f"\u26a0  Group {title}: amber = different from your {self._sel_name() or 'this'} settings.")
            return self.say("Or click one value to take just that one.", C["dim"])
        if isinstance(tag, tuple) and tag[0] == "common":
            return self._show_common(tag[1], vals)
        if tag != self.sel:
            return
        vals = dict(vals)
        if "WIDTH1" in self.cells and "WIDTH" in vals:      # the width read is that of the filter in use
            n = str(vals.get("FILTER") or self.cells["FILTER"].get() or "FIL1")[-1]
            vals[f"WIDTH{n if n in '123' else '1'}"] = vals.pop("WIDTH")
        for key, v in vals.items():
            cur = self.cells[key].get()
            if key == "MODE" and cur == SSB_BY_BAND and v in ("LSB", "USB"):
                continue                     # keep 'by band' rather than pinning one sideband
            self.cells[key].set(v)
        where = ""
        if MACROS.sections and vals:            # say where the values went (they may be in other groups)
            parts = ["top rows"] if any(k not in MACROS.menu for k in vals) else []
            groups = [sec_title(n, name) for n, name in MACROS.sections
                      if any(MACROS.section_of(k) == n for k in vals if k in MACROS.menu)]
            if groups:
                parts.append(("group " if len(groups) == 1 else "groups ") + ", ".join(groups))
            if self.view == "common":
                where = ""
            else:
                where = ": " + " and ".join(parts)
        self.say(f"Filled {len(vals)} setting(s) from the radio{where} - check them, then Save.", C["green"])

    def _same(self, key, mine, radio):
        return mine == radio or (key == "MODE" and mine == SSB_BY_BAND and radio in ("LSB", "USB"))

    def _show_common(self, sel, vals):
        """Download from Rig on My Defaults: the radio's values in the green column (amber where they differ from
        this Rig Setting), then ask before anything in RigPanel changes."""
        if sel != self.sel:
            return
        vals = dict(vals)
        if "WIDTH1" in self.cells and "WIDTH" in vals:      # the width read is that of the filter in use
            n = str(vals.get("FILTER") or "FIL1")[-1]
            vals[f"WIDTH{n if n in '123' else '1'}"] = vals.pop("WIDTH")
        self.c_radio_vals = vals
        self.dl_vals = vals
        diffs = []
        data_only = self._data_only()
        for key, lbl in self.c_radio_lbls.items():
            v = vals.get(key)
            if key in data_only:
                lbl.config(text=self._grey_text(key), fg=C["dim"])
                continue
            if v is None:
                lbl.config(text="", fg=C["dim"])
                continue
            same = self._same(key, self.cells[key].get(), v) or (self._is_kind() and key in ("MODE",) + self._leave())
            lbl.config(text=v, fg=C["green"] if same else C["amber"])
            if not same:
                diffs.append(key)
        self.dl_diffs = diffs
        name = self._sel_name() or "this"
        if not diffs:
            self._hide_take()
            return self.say(f"The radio matches your {name.upper()} settings - nothing to take.", C["green"])
        self._show_take(f"\u26a0  Radio now is shown on the right. Amber = different from your {name} settings.")
        self.say("Or click one value to take just that one.", C["dim"])

    def _show_take(self, text):
        self.dl_banner.config(text=text)
        if not self.dl_banner.winfo_ismapped():
            self.dl_banner.pack(fill="x", pady=(0, 6), before=self.common_f if self.view != "all" else self.all_f)
        if not self.take_btn.winfo_ismapped():
            self.take_btn.pack(side="left", padx=(8, 0), before=self.status)
            self.keep_btn.pack(side="left", padx=(6, 0), before=self.status)

    def _hide_take(self):
        for w in (self.dl_banner, self.take_btn, self.keep_btn):
            w.pack_forget()

    def take_radio(self):
        name = self._sel_name() or "this"
        vals = getattr(self, "dl_vals", {})
        diffs = [k for k in getattr(self, "dl_diffs", []) if vals.get(k) is not None]
        for key in diffs:
            self.cells[key].set(vals[key])
        self._hide_take()
        if self.save(apply=False):                  # the values came from the radio - nothing to send
            self._recolor_common()
            for key in diffs:
                if key in self.radio_lbls:
                    self.radio_lbls[key].config(fg=C["green"])
            blanks = self._blanks()
            if blanks:
                self.say(f"{len(diffs)} taken and saved - pick a value for the {len(blanks)} row(s) in red "
                         f"(the radio doesn't report them).", C["amber"])
            else:
                self.say(f"Your {name} settings now match the radio ({len(diffs)} taken) and are saved.", C["green"])

    def keep_mine(self):
        self._hide_take()
        self.say("Ignored the rig's values - nothing changed." + (" You have edits - Save to keep them." if self.dirty else ""),
                 C["amber"] if self.dirty else C["dim"])

    def _is_kind(self):
        """Voice / Data / CW: their Mode is chosen by their MODE-row button, never taken from the radio."""
        n = (self._sel_name() or "").strip().lower()
        return n in {k.lower() for k in self.app.KIND_NAMES.values()}

    def _kind_key(self):
        n = (self._sel_name() or "").strip().lower()
        return next((k for k, v in self.app.KIND_NAMES.items() if v.lower() == n), None)

    def _data_only(self):
        """Rows this Voice / Data / CW setting never stores or sends, shown greyed: in Voice / CW Data's audio rows
        (11-26h), in Data ATT (the main-screen button, 11-27d)."""
        kind = self._kind_key()
        keys = DATA_ONLY if kind in ("voice", "cw") else ()
        return tuple(k for k in keys + KIND_FREE.get(kind, ()) if k in self.cells)

    @staticmethod
    def _grey_text(key):
        if key in DATA_ONLY:
            return "set in Data"
        if key in VOICE_ONLY:
            return "Voice only"
        return "CW only" if key in CW_ONLY else "main screen"

    def _leave(self):
        return KIND_LEAVE + self._data_only()

    def _blanks(self):
        """Voice / Data / CW: My Defaults rows still without a value (11-26d)."""
        if not self._is_kind():
            return []
        return [k for k in getattr(self, "c_combos", {}) if k not in self._leave() and self.cells[k].get() in ("", SKIP)]

    def _kind_choices(self):
        """Voice / Data / CW have a real value in every My Defaults row - no "leave it alone" (11-26d)."""
        kind = self._is_kind()
        if hasattr(self, "skip_hint"):
            self.skip_hint.config(text="Every row needs a value" if kind else f"{SKIP} = leave it alone")
        data_only = self._data_only()
        for key, cb in getattr(self, "c_combos", {}).items():
            vals = list(macro_choices(key, self.app))
            cb.configure(values=[v for v in vals if v != SKIP] if kind and key not in self._leave() else vals,
                         state="disabled" if key in data_only else cb.base_state)
            if key in data_only:
                self.c_name_lbls[key].config(fg=C["dim"])

    def _recolor_common(self):
        blanks = set(self._blanks())
        data_only = self._data_only()
        for key, nl in getattr(self, "c_name_lbls", {}).items():   # red = still needs a value
            nl.config(fg=C["red"] if key in blanks else C["dim"] if key in data_only else nl.base_fg)
            rl = self.c_radio_lbls[key]
            if key in blanks and self.c_radio_vals.get(key) is None:
                rl.config(text="pick a value", fg=C["red"])
            elif rl.cget("text") == "pick a value":
                rl.config(text="")
        for key, lbl in getattr(self, "c_radio_lbls", {}).items():
            if key in data_only:
                lbl.config(text=self._grey_text(key), fg=C["dim"])
                continue
            v = self.c_radio_vals.get(key)
            if v is not None:
                same = self._same(key, self.cells[key].get(), v) or (self._is_kind() and key in ("MODE",) + self._leave())
                lbl.config(fg=C["green"] if same else C["amber"])

    def _copy_common(self, key):
        if key in self._data_only():
            return self.say(f"{item_label(key)} is part of your Data settings - set it in Data." if key in DATA_ONLY
                            else f"{item_label(key)}: use the main-screen button - {self._sel_name()} leaves it alone.", C["dim"])
        v = self.c_radio_vals.get(key)
        if v is None:
            return self.say("Click Download from Rig first.", C["amber"])
        self.cells[key].set(v)
        self.c_radio_lbls[key].config(fg=C["green"])
        self.say(f"{item_label(key)} = {v} copied into this Rig Setting - Save to keep it.", C["green"])

    def _sel_name(self):
        return self.work[self.sel]["name"] if self.sel is not None and self.sel < len(self.work) else None

    def save(self, apply=True):
        """Save in RigPanel. 11-27c: Saving the Voice / Data / CW setting of the mode the radio is in also puts it on
        the radio (only what differs) - your new defaults take effect at once. Other Rig Settings: Upload to Rig."""
        err = self._commit()
        if not err and self._pamp_att_both():
            err = "P.AMP and ATT can't both be on (IC-7300) - set one to OFF, then Save."
        if err:
            self.say(err, C["red"])
            messagebox.showwarning("Not saved", f"Not saved.\n\n{err}", parent=self)   # can't be missed (11-27b)
            return False
        self.app.save_macro_list(self.work)
        self.dirty = False
        self._refresh_list(self.sel or 0)
        name = self._sel_name()
        blanks = self._blanks()
        app = self.app
        kind = self._kind_key()
        here = memory_kind(app.mode) if app.mode else None
        if apply and kind is not None and kind == here and app.connected:
            try:
                n = len(app._only_changed(name, app._macro_steps(name)))
            except ValueError:
                n = 0
            if n:
                app.run_macro(name, only_changed=True)     # empty rows are simply not sent (11-27f)
                msg = f"Saved - your new {name} defaults are going on the radio ({n} setting(s))."
            else:
                msg = f"Saved - the radio already has your new {name} defaults."
            if blanks:
                msg += f" Still empty: {', '.join(item_label(k) for k in blanks[:2])}" + \
                       (f" and {len(blanks) - 2} more" if len(blanks) > 2 else "") + "."
            self.say(msg, C["amber"] if blanks else C["green"])
            return True
        if blanks:
            self.say(f"Saved - {len(blanks)} row(s) in red still need a value (Download from Rig fills them).", C["amber"])
        elif kind is not None and kind != here:
            self.say(f"Saved. The radio is in {app.KIND_NAMES.get(here, app.mode or '?')} - your {name} defaults go on "
                     f"when you switch to {name}.", C["green"])
        else:
            self.say(f"Saved in RigPanel - Upload to Rig sends '{name}' to the radio." if name else "Saved.", C["green"])
        return True

    def upload(self):
        """Save, then - after "are you sure" - send this Rig Setting to the radio, only what differs. Voice / Data /
        CW switch the radio to that mode first (like their MODE-row button)."""
        if not self.save(apply=False):
            return
        app, name = self.app, self._sel_name()
        if not name:
            return
        if not app.connected:
            return self.say("Not connected to flrig - nothing sent.", C["red"])
        kind = next((k for k, n in app.KIND_NAMES.items() if n.lower() == name.strip().lower()), None)
        here = memory_kind(app.mode) if app.mode else None
        try:
            steps = app._macro_steps(name)
        except ValueError:
            return
        switch = kind is not None and kind != here
        n = len(steps) if switch else len(app._only_changed(name, steps))
        if n == 0 and not switch:
            return self.say(f"The radio already matches '{name}' - nothing to send.", C["green"])
        what = f"your {name.upper()} settings" if kind else f"the Rig Setting '{name}'"
        msg = f"Upload {what} to your rig?\n\n"
        if switch:
            msg += f"The radio is in {app.KIND_NAMES.get(here, app.mode or '?')} now - it will switch to {name}.\n"
        msg += f"Up to {n} setting(s) on the radio will change.\n\nAre you sure you want to make changes to your rig?"
        if not messagebox.askyesno(f"Upload {name} to Rig", msg, parent=self):
            return self.say("Nothing sent.", C["dim"])
        if switch:
            app.set_voice_data(kind)
        else:
            app.run_macro(name, only_changed=True)
        self.say(f"Uploading '{name}' to the radio...", C["green"])

    def close(self):
        """Unsaved changes: ask Save new settings? Yes = save and close, No = close without saving, Cancel = stay (11-26f)."""
        self._commit()
        if self.dirty:
            name = self._sel_name()
            what = f'You changed "{name}" but didn\'t save it.' if name else "You have changes that aren't saved."
            ans = messagebox.askyesnocancel("Save new settings?", f"{what}\n\nYes = save, then close\n"
                                            "No = close without saving\nCancel = keep the editor open", parent=self)
            if ans is None:
                return self.say("Still open - nothing lost.", C["dim"])
            if ans and not self.save():
                return                                              # save refused (message shown) - stay open
        try:
            self.app.cfg["rs_geom"] = self.geometry()                  # size and place, for next time
        except tk.TclError:
            pass
        self.destroy()
