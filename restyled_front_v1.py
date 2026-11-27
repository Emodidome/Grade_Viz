"""Window definition used by LetMyPeopleGo.py (restyled)."""

import os
import tkinter as tk
from tkinter import filedialog, font as tkfont, ttk
import json
import threading
import urllib.request
import webbrowser

import matplotlib
from cycler import cycler
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

colorA, colorB, colorBonus = "blue", "gold", "lightblue"

# --- Palette -----------------------------------------------------------------
BG = "#EEF0F4"        # window background (cool light grey)
CARD = "#FFFFFF"      # panels
INK = "#1F2430"       # primary text
MUTED = "#6B7280"     # secondary text
LINE = "#DCE0E8"      # borders and gridlines
ACCENT = "#3F5EFB"    # primary button / focus
ACCENT_HOVER = "#314ADB"
ACCENT_SOFT = "#E8ECFF"
DANGER = "#C2410C"
DANGER_BG = "#FEF1EA"

# BG = "#12141A"
# CARD = "#1C1F27"
# INK = "#E6E8EE"
# MUTED = "#9AA1AF"
# LINE = "#2E333D"
# ACCENT = "#6C86FF"
# ACCENT_HOVER = "#8398FF"
# ACCENT_SOFT = "#262C45"
# DANGER = "#FB923C"
# DANGER_BG = "#3A2418"

APP_VERSION = "1.1"
VERSION_URL = "https://raw.githubusercontent.com/Emodidome/Grade_Viz/main/version.json"

def _pick_font(root, candidates, fallback="TkDefaultFont"):
    """Return the first installed font family from candidates."""
    available = set(tkfont.families(root))
    for name in candidates:
        if name in available:
            return name
    return tkfont.nametofont(fallback).actual("family")


def _style_matplotlib(family):
    """Give plots a clean look that matches the window."""
    matplotlib.rcParams.update({
        "font.family": family,
        "figure.facecolor": CARD,
        "axes.facecolor": CARD,
        "axes.edgecolor": LINE,
        "axes.labelcolor": MUTED,
        "axes.titlecolor": INK,
        "axes.titlesize": 13,
        "axes.titleweight": "semibold",
        "axes.titlelocation": "left",
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": "#EDEFF3",
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "axes.prop_cycle": cycler(
            color=[ACCENT, "#F59E0B", "#10B981", "#8B5CF6", "#EF4444"]
        ),
    })


def _tidy_plot(ax):
    """Post-process the chart after plot_scores has drawn it.

    - Keeps only horizontal gridlines.
    - Keeps only the grade-band reference lines in the legend.
    """
    ax.xaxis.grid(False)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)

    handles, labels = ax.get_legend_handles_labels()
    if not handles:
        return

    line_entries = [
        (handle, label)
        for handle, label in zip(handles, labels)
        if isinstance(handle, Line2D)
    ]
    ax.legend(
        [handle for handle, _ in line_entries],
        [label for _, label in line_entries],
        loc="upper right", frameon=False,
        handlelength=1.2, handletextpad=0.6, labelspacing=0.7,
    )

def _version_tuple(text):
    """'1.2.3' -> (1, 2, 3) so versions compare correctly."""
    try:
        return tuple(int(part) for part in str(text).split("."))
    except ValueError:
        return (0,)

def _fetch_update_info():
    """Return the parsed version.json, or None if anything goes wrong."""
    try:
        with urllib.request.urlopen(VERSION_URL, timeout=5) as response:
            return json.load(response)
    except Exception as error:
        print("Update check failed:", error)
        return None
    
def run_window(load_data, compute_scores, format_summary, plot_scores):
    """Create the grade visualizer window and connect it to the analyzer."""
    root = tk.Tk()
    root.title("Grade Visualizer")
    root.geometry("1200x720")
    root.minsize(900, 550)
    root.configure(bg=BG)

    family = _pick_font(
        root, ["Segoe UI", "SF Pro Text", "Helvetica Neue", "Inter", "Ubuntu", "DejaVu Sans"]
    )
    f_body = (family, 10)
    f_small = (family, 9)
    f_title = (family, 17, "bold")
    f_label = (family, 10, "bold")
    f_value = (family, 11)

    _style_matplotlib(family)

    # --- ttk styles ----------------------------------------------------------
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure("Card.TFrame", background=CARD)
    style.configure("App.TFrame", background=BG)

    style.configure("TLabel", background=CARD, foreground=INK, font=f_body)
    style.configure("Title.TLabel", font=f_title)
    style.configure("Muted.TLabel", foreground=MUTED, font=f_small)
    style.configure("Field.TLabel", font=f_label)
    style.configure("File.TLabel", foreground=MUTED, font=f_body)
    style.configure("Summary.TLabel", font=f_value, foreground=INK)
    style.configure(
        "Error.TLabel", background=DANGER_BG, foreground=DANGER, font=f_small,
        padding=(10, 8),
    )

    style.configure(
        "TEntry", fieldbackground=CARD, foreground=INK, bordercolor=LINE,
        lightcolor=LINE, darkcolor=LINE, padding=(8, 6), font=f_value,
    )
    style.map(
        "TEntry",
        bordercolor=[("focus", ACCENT)],
        lightcolor=[("focus", ACCENT)],
        darkcolor=[("focus", ACCENT)],
    )

    style.configure(
        "Primary.TButton", background=ACCENT, foreground="#FFFFFF",
        font=(family, 10, "bold"), padding=(18, 10), borderwidth=0, focusthickness=0,
    )
    style.map(
        "Primary.TButton",
        background=[("active", ACCENT_HOVER), ("pressed", ACCENT_HOVER)],
    )
    style.configure(
        "Secondary.TButton", background=ACCENT_SOFT, foreground=ACCENT,
        font=(family, 10, "bold"), padding=(14, 8), borderwidth=0, focusthickness=0,
    )
    style.map(
        "Secondary.TButton",
        background=[("active", "#D9E0FF"), ("pressed", "#D9E0FF")],
    )
    style.configure(
        "Link.TButton", background=CARD, foreground=ACCENT, font=f_body,
        padding=(0, 4), borderwidth=0, focusthickness=0,
    )
    style.map(
        "Link.TButton",
        foreground=[("active", ACCENT_HOVER)],
        background=[("active", CARD)],
    )

    # --- Layout: left controls, right plot -----------------------------------
    frame = ttk.Frame(root, style="App.TFrame", padding=18)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1, uniform="cols")
    frame.columnconfigure(1, weight=2, uniform="cols")
    frame.rowconfigure(0, weight=1)

    def card(parent, **grid):
        """A white panel with a thin border."""
        outer = tk.Frame(parent, bg=LINE)
        outer.grid(**grid)
        inner = ttk.Frame(outer, style="Card.TFrame", padding=24)
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        return inner

    controls = card(frame, row=0, column=0, sticky="nsew", padx=(0, 9))
    controls.columnconfigure(0, weight=1)

    plot_frame = card(frame, row=0, column=1, sticky="nsew", padx=(9, 0))
    plot_frame.configure(padding=12)

    figure = Figure(figsize=(8, 6), dpi=100)
    ax = figure.add_subplot(111)
    ax.set_title("Your chart will appear here")
    ax.tick_params(length=0)
    figure.tight_layout(pad=2)
    canvas = FigureCanvasTkAgg(figure, master=plot_frame)
    canvas.get_tk_widget().configure(bg=CARD, highlightthickness=0)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    # --- Hover tooltip: total of the bar under the cursor --------------------
    note = None  # the tooltip label; created after each plot in visualize()

    def on_motion(event):
        if note is None:
            return
        bars = [p for c in ax.containers for p in c.patches]
        show = False
        if event.inaxes is ax:
            for bar in bars:
                if bar.get_height() and bar.contains(event)[0]:
                    x = bar.get_x() + bar.get_width() / 2
                    stack = [b for b in bars
                             if abs(b.get_x() + b.get_width() / 2 - x) < 1e-6]
                    note.set_text(f"{sum(b.get_height() for b in stack):.1f}%")
                    note.xy = (x, max(b.get_y() + b.get_height() for b in stack))
                    show = True
                    break
        if show or note.get_visible():
            note.set_visible(show)
            canvas.draw_idle()

    canvas.mpl_connect("motion_notify_event", on_motion)

    # --- State ---------------------------------------------------------------
    filepath = tk.StringVar()
    ratio_a = tk.StringVar(value="50")
    ratio_b = tk.StringVar(value="50")
    bonus = tk.StringVar(value="0")
    bonus_visible = tk.BooleanVar(value=False)
    error_message = tk.StringVar()
    summary_message = tk.StringVar()

    # --- Header --------------------------------------------------------------
    ttk.Label(controls, text="Grade Visualizer", style="Title.TLabel").grid(
        row=0, column=0, sticky="w"
    )
    ttk.Label(
        controls, text="Load a workbook, set the weights, and see the result.",
        style="Muted.TLabel", wraplength=300, justify="left",
    ).grid(row=1, column=0, sticky="w", pady=(2, 20))

    # --- File picker ---------------------------------------------------------
    file_row = ttk.Frame(controls, style="Card.TFrame")
    file_row.grid(row=2, column=0, sticky="ew", pady=(0, 20))
    file_row.columnconfigure(1, weight=1)

    selected_name = ttk.Label(file_row, text="No file selected", style="File.TLabel")

    def choose_file():
        selected = filedialog.askopenfilename(
            parent=root,
            title="Select score workbook",
            filetypes=[("Excel workbooks", "*.xlsx")],
        )
        if selected:
            filepath.set(selected)
            selected_name.config(text=os.path.basename(selected), foreground=INK)

    ttk.Button(
        file_row, text="Choose file", style="Secondary.TButton", command=choose_file
    ).grid(row=0, column=0, sticky="w")
    selected_name.grid(row=0, column=1, sticky="ew", padx=(12, 0))

    # --- Weights -------------------------------------------------------------
    def field(row, label, var, marker=None):
        box = ttk.Frame(controls, style="Card.TFrame")
        box.grid(row=row, column=0, sticky="ew", pady=(0, 14))
        box.columnconfigure(1, weight=1)
        label_column = 0
        if marker:
            dot = tk.Canvas(
                box, width=12, height=12, bg=CARD, highlightthickness=0,
            )
            dot.create_oval(2, 2, 10, 10, fill=marker, outline=marker)
            dot.grid(row=0, column=0, sticky="w", padx=(0, 7), pady=(0, 5))
            label_column = 1
        ttk.Label(box, text=label, style="Field.TLabel").grid(
            row=0, column=label_column, sticky="w", pady=(0, 5)
        )
        entry = ttk.Entry(box, textvariable=var)
        entry.grid(row=1, column=0, columnspan=2, sticky="ew")
        return box

    field(3, "Section A weight (%)", ratio_a, marker=colorA)
    field(4, "Section B weight (%)", ratio_b, marker=colorB)

    # --- Optional bonus ------------------------------------------------------
    bonus_button = ttk.Button(controls, text="+ Add bonus points", style="Link.TButton")
    bonus_button.grid(row=5, column=0, sticky="w")

    bonus_box = field(6, "Bonus points", bonus, marker=colorBonus)
    bonus_box.grid_remove()

    def toggle_bonus():
        if bonus_visible.get():
            bonus_box.grid_remove()
            bonus_button.config(text="+ Add bonus points")
            bonus_visible.set(False)
        else:
            bonus_box.grid()
            bonus_button.config(text="– Remove bonus points")
            bonus_visible.set(True)

    bonus_button.config(command=toggle_bonus)

    # --- Error banner (only shown when there is a message) -------------------
    error_label = ttk.Label(
        controls, textvariable=error_message, style="Error.TLabel",
        wraplength=300, justify="left",
    )
    error_after_id = None

    def clear_error():
        nonlocal error_after_id
        error_after_id = None
        error_message.set("")
        error_label.grid_remove()

    def show_error(text):
        nonlocal error_after_id
        if error_after_id is not None:
            root.after_cancel(error_after_id)
            error_after_id = None
        error_message.set(text)
        if text:
            error_label.grid(row=7, column=0, sticky="ew", pady=(14, 0))
            error_after_id = root.after(6000, clear_error)
        else:
            error_label.grid_remove()

    # --- Action + summary ----------------------------------------------------
    def visualize():
        nonlocal note
        if not filepath.get():
            show_error("Choose a score workbook first.")
            return

        try:
            a_weight = float(ratio_a.get())
            b_weight = float(ratio_b.get())
            bonus_points = float(bonus.get()) if bonus_visible.get() else 0
        except ValueError:
            show_error("Section weights and bonus points must be numbers.")
            return
        
        bonus_capped = bonus_points > 100
        if bonus_capped:
            bonus_points = 100
            bonus.set("100")

        try:
            df = load_data(filepath.get())
            df = compute_scores(df, a_weight, b_weight, bonus_points)
        except (ImportError, OSError, ValueError) as error:
            show_error(str(error))
            return

        show_error("")
        if bonus_capped:
            show_error("Bonus points are capped at 100. Your entry was reset to 100.")

        summary_message.set(format_summary(df))
        plot_scores(ax, df, a_weight, b_weight)
        _tidy_plot(ax)
        note = ax.annotate(
            "", xy=(0, 0), xytext=(0, 9), textcoords="offset points",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color="white",
            bbox=dict(boxstyle="round,pad=0.4", fc=INK, ec="none", alpha=0.94),
            annotation_clip=False, zorder=20, visible=False,
        )
        canvas.draw_idle()

    ttk.Button(
        controls, text="Visualize", style="Primary.TButton", command=visualize
    ).grid(row=8, column=0, sticky="new", pady=(22, 0))

    summary_box = tk.Frame(controls, bg=LINE)
    summary_box.grid(row=9, column=0, sticky="sew", pady=(22, 0))
    summary_inner = ttk.Frame(summary_box, style="Card.TFrame", padding=14)
    summary_inner.pack(fill="both", expand=True, padx=1, pady=1)
    ttk.Label(summary_inner, text="Summary", style="Muted.TLabel").pack(anchor="w")
    ttk.Label(
        summary_inner, textvariable=summary_message, style="Summary.TLabel",
        justify="left", anchor="nw", wraplength=290,
    ).pack(anchor="w", pady=(6, 0))

    controls.rowconfigure(8, weight=0)
    controls.rowconfigure(9, weight=1)

    # --- Update notice (popup) -----------------------------------------------
    def show_update(info):
        if not info or _version_tuple(info.get("version")) <= _version_tuple(APP_VERSION):
            return
        url = info.get("download_url", "")
        features = "\n".join(f"•  {item}" for item in info.get("features", []))
        guide = (
            "1. Click Download. A web page opens (no GitHub account or sign-in needed).\n"
            "2. Scroll to “Assets” and click the file ending in .exe.\n"
            "3. If your browser or Windows warns about the file, choose “Keep”, "
            "then “More info” → “Run anyway”. This is normal for a small independent app.\n"
            "4. Close this app, open the downloaded file and follow the installer."
        )

        win = tk.Toplevel(root, bg=BG)
        win.title("Update available")
        win.resizable(False, False)
        win.transient(root)
        box = ttk.Frame(win, style="Card.TFrame", padding=24)
        box.pack(padx=18, pady=18)

        ttk.Label(box, text=f"Version {info['version']} is available",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(box, text=features, wraplength=420, justify="left").pack(
            anchor="w", pady=(12, 16))
        ttk.Label(box, text="How to update", style="Field.TLabel").pack(anchor="w")
        ttk.Label(box, text=guide, style="Muted.TLabel", wraplength=420,
                  justify="left").pack(anchor="w", pady=(4, 20))

        row = ttk.Frame(box, style="Card.TFrame")
        row.pack(anchor="w")
        ttk.Button(row, text="Download", style="Primary.TButton",
                   command=lambda: webbrowser.open(url)).pack(side="left")
        ttk.Button(row, text="Maybe later", style="Secondary.TButton",
                   command=win.destroy).pack(side="left", padx=(10, 0))

        win.update_idletasks()
        x = root.winfo_rootx() + (root.winfo_width() - win.winfo_reqwidth()) // 2
        y = root.winfo_rooty() + (root.winfo_height() - win.winfo_reqheight()) // 2
        win.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    result = []
    threading.Thread(
        target=lambda: result.append(_fetch_update_info()), daemon=True
    ).start()

    def poll_update():
        if result:
            show_update(result[0])
        else:
            root.after(300, poll_update)

    poll_update()

    root.update_idletasks()
    width, height = root.winfo_width(), root.winfo_height()
    x = (root.winfo_screenwidth() - width) // 2
    y = (root.winfo_screenheight() - height) // 2
    root.geometry(f"{width}x{height}+{x}+{y}")

    root.mainloop()