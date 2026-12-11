
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

METRO = ["Bengaluru", "Delhi", "Hyderabad", "Mumbai"]

def chart_city_bar(tickets):
    closed = tickets[tickets["resolution_hours"].notna()]
    means = closed[closed["city"].isin(METRO)].groupby(
        "city"
    )["resolution_hours"].mean().reindex(METRO)

    fig, ax = plt.subplots()
    means.plot(kind="bar", ax=ax)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Mean resolution hours")
    ax.set_title(
        f"Mean resolution by metro city (overall {closed['resolution_hours'].mean():.2f} h)"
    )
    return fig

def chart_resolution_hist(tickets):
    closed = tickets[tickets["resolution_hours"].notna()]

    fig, ax = plt.subplots()
    ax.hist(closed["resolution_hours"], bins=20)
    ax.set_xlabel("Resolution hours")
    ax.set_ylabel("Ticket count")
    ax.set_title(
        f"Resolution time distribution (median {closed['resolution_hours'].median():.1f} h)"
    )
    return fig

def chart_corr_heatmap(features):
    numeric = features.select_dtypes(include="number")
    corr = numeric.corr()

    fig, ax = plt.subplots()
    im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.columns)))
    ax.set_xticklabels(corr.columns, rotation=90, fontsize=7)
    ax.set_yticklabels(corr.columns, fontsize=7)
    ax.set_title(f"Subscriber feature correlation ({len(corr.columns)} features)")
    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    return fig
