"""Reusable Matplotlib / Seaborn visualization helpers."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns


def apply_plot_style() -> None:
    """Apply a clean, presentation-ready default plotting theme."""
    sns.set_theme(style="whitegrid", context="notebook", palette="deep")
    plt.rcParams.update(
        {
            "figure.figsize": (10, 5),
            "figure.dpi": 110,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def format_currency_axis(ax: plt.Axes, *, symbol: str = "$", axis: str = "y") -> None:
    """Format numeric ticks as compact currency values."""
    formatter = mticker.FuncFormatter(lambda x, _pos: f"{symbol}{x:,.0f}")
    if axis == "y":
        ax.yaxis.set_major_formatter(formatter)
    elif axis == "x":
        ax.xaxis.set_major_formatter(formatter)
    else:
        raise ValueError("axis must be 'x' or 'y'")


def plot_time_series(
    df: pd.DataFrame,
    *,
    x_col: str,
    y_col: str,
    title: str,
    xlabel: str,
    ylabel: str,
    currency_symbol: str | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Create a labeled line chart for trend analysis."""
    apply_plot_style()
    fig, ax = plt.subplots()
    sns.lineplot(data=df, x=x_col, y=y_col, marker="o", ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if currency_symbol:
        format_currency_axis(ax, symbol=currency_symbol, axis="y")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    return fig, ax


def plot_ranked_bar(
    df: pd.DataFrame,
    *,
    label_col: str,
    value_col: str,
    title: str,
    xlabel: str,
    ylabel: str,
    top_n: int = 10,
    currency_symbol: str | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """Create a horizontal bar chart for top-N category or product comparisons."""
    apply_plot_style()
    plot_df = df.sort_values(value_col, ascending=False).head(top_n)
    fig, ax = plt.subplots(figsize=(10, max(4.5, 0.45 * len(plot_df))))
    sns.barplot(data=plot_df, y=label_col, x=value_col, ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if currency_symbol:
        format_currency_axis(ax, symbol=currency_symbol, axis="x")
    fig.tight_layout()
    return fig, ax


def save_figure(fig: plt.Figure, output_path: str | Path, *, dpi: int = 150) -> Path:
    """Save a Matplotlib figure, creating parent directories if needed."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    return path
