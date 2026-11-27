"""
Grade statistics software with bonus points.
"""
import pandas as pd
from restyled_front_v1 import run_window, colorA, colorB, colorBonus


# ---------- Data loading ----------
def load_data(filepath):
    """Load the Excel file and sort students alphabetically by name."""
    df = pd.read_excel(filepath)
    required = {"Student", "Section A", "Section B"}
    if not required.issubset(df.columns):
        raise ValueError(f"Excel file must contain columns: {required}")
    df = df.sort_values("Student").reset_index(drop=True)
    return df

# ---------- Scoring ----------
def compute_scores(df, ratio_a, ratio_b, bonus):
    """
    ratio_a, ratio_b : weights summing to 100
    bonus            : bonus points on the 0–100 scale
    max_A, max_B     : maximum possible raw score for each section
    """
    if abs((ratio_a + ratio_b) - 100) > 1e-6:
        raise ValueError("Ratios must sum to 100.")
    if ratio_a < 0 or ratio_b < 0:
        raise ValueError("Section weights cannot be negative.")
    if bonus < 0:
        raise ValueError("Bonus points cannot be negative.")
    
    bonus = min(bonus, 100)
    df = df.copy()
    df["weighted_A"] = df["Section A"] * (ratio_a / 100)
    df["weighted_B"] = df["Section B"] * (ratio_b / 100)

    scale = 100 / (100 + bonus)
    # df["seg_A"]     = df["Section A"] / max_A * (ratio_a / 100) * scale

    df["seg_A"]     = df["weighted_A"] * scale
    df["seg_B"]     = df["weighted_B"] * scale
    df["seg_bonus"] = bonus * scale

    df["total"] = df["seg_A"] + df["seg_B"] + df["seg_bonus"]


    return df

def classify_band(total):
    """Return the grade band label for a given total score."""
    if total >= 80:          return "Distinction"
    elif total >= 50:        return "Pass"
    elif total >= 45:        return "Borderline-fail"
    else:                    return "Fail"

# ---------- Plotting ----------
def plot_scores(ax, df, ratio_a, ratio_b):
    """Draw the stacked bar chart with grade-band reference lines."""
    ax.clear()
    ax.bar(df["Student"], df["seg_A"], color=colorA, label="Section A")
    ax.bar(df["Student"], df["seg_B"], bottom=df["seg_A"], color=colorB, label="Section B")
    ax.bar(df["Student"], df["seg_bonus"], bottom=df["seg_A"] + df["seg_B"],
           color=colorBonus, label="Bonus")   

    ax.axhline(80, color="green", linestyle="--", linewidth=1, label="Distinction (80%)")
    ax.axhline(50, color="orange", linestyle="--", linewidth=1, label="Pass (50%)")
    ax.axhline(45, color="red", linestyle="--", linewidth=1, label="Borderline-fail (45%)")

    ax.set_ylabel("Weighted Total Score (%)")
    ax.set_title(f"Student Scores (Section A:B ratio = {ratio_a} : {ratio_b})")
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels(df["Student"], rotation=45, ha="right")
    ax.legend(loc="upper right")
    ax.figure.tight_layout()

# --- Calculate for average pass ---


# ---------- Summary ----------

def format_summary(df):
    """Format band counts and the top/bottom scorer for display."""
    df = df.copy()
    df["band"] = df["total"].apply(classify_band)

    lines = ["Grade Band Summary"]
    for band in ["Distinction", "Pass", "Borderline-fail", "Fail"]:
        count = (df["band"] == band).sum()
        lines.append(f"{band:<16}: {count} student(s)")

    top = df.loc[df["total"].idxmax()]
    bottom = df.loc[df["total"].idxmin()]
    lines.extend([
        "",
        f"Highest: {top['Student']} — {top['total']:.2f}%",
        f"Lowest: {bottom['Student']} — {bottom['total']:.2f}%",
    ])
    return "\n".join(lines)


# ---------- Entry point ----------
def main():
    run_window(load_data, compute_scores, format_summary, plot_scores)

if __name__ == "__main__":
    
    main()
