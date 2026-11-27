"""Plotting functions for the recipe ranking results."""

import matplotlib.pyplot as plt


def plot_top_rankings(rankings, top_n=10):
    """Plot the top recipes for each ranking method in a 2-by-2 figure.

    Parameters
    ----------
    rankings : dict
        Mapping of panel titles to a tuple containing a ranked dataframe,
        its score column, and the score scale maximum.
    top_n : int, optional
        Number of recipes to show for each method. Defaults to 10.

    Returns
    -------
    matplotlib.figure.Figure
        Figure containing one horizontal bar chart per method.
    """
    figure, axes = plt.subplots(nrows=2, ncols=2, figsize=(16, 12))
    axes = axes.flatten()

    for ax, (title, (ranking, score_column, scale_max)) in zip(
        axes, rankings.items()
    ):
        top_recipes = ranking.head(top_n).iloc[::-1]
        names = [
            f"{name} "
            f"(n={int(count)})"
            for name, count in zip(
                top_recipes["name"], top_recipes["rating_count"]
            )
        ]
        scores = top_recipes[score_column]

        bars = ax.barh(names, scores)
        ax.set_title(title)
        ax.set_xlim(0, scale_max)
        if scale_max == 1:
            ax.set_xlabel("Wilson lower bound (proportion)")
        else:
            ax.set_xlabel("Score (1-5 stars)")
        ax.grid(axis="x", alpha=0.25)
        ax.set_axisbelow(True)

        for bar, score in zip(bars, scores):
            ax.text(
                score - scale_max * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{score:.3f}",
                va="center",
                ha="right",
                color="white",
                fontsize=8,
                fontweight="bold",
            )

    figure.suptitle(
        f"Top {top_n} recipes by ranking method (n = valid ratings)", fontsize=16
    )
    figure.tight_layout(rect=(0, 0, 1, 0.96))
    return figure


def plot_ranking_positions(comparison, rank_columns):
    """Plot recipe positions with interactive labels.

    Parameters
    ----------
    comparison : pandas.DataFrame
        Output of ``compare_top_rankings``, with a recipe name and one rank
        column for each method.
    rank_columns : list
        Names of the ranking position columns, in the order to display.

    Returns
    -------
        plotly.graph_objects.Figure
        Interactive figure containing one line per recipe.
    """
    import plotly.express as px

    long_comparison = comparison.melt(
        id_vars="name",
        value_vars=rank_columns,
        var_name="method",
        value_name="rank",
    )
    method_names = [
        column.replace("_rank", "").replace("_", " ").title()
        for column in rank_columns
    ]
    method_labels = dict(zip(rank_columns, method_names))
    long_comparison["method"] = long_comparison["method"].map(method_labels)

    figure = px.line(
        long_comparison,
        x="method",
        y="rank",
        color="name",
        hover_name="name",
        markers=True,
        category_orders={"method": method_names},
        color_discrete_sequence=px.colors.qualitative.Alphabet,
        title="Recipe positions across ranking methods",
        labels={
            "method": "Ranking method",
            "rank": "Position in full ranking (1 = best)",
            "name": "Recipe",
        },
    )
    figure.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br>Method: %{x}<br>Position: %{y:,.0f}<extra></extra>"
        ),
    )

    max_rank = comparison[rank_columns].max().max()
    tick_values = []
    tick = 1
    while tick <= max_rank:
        tick_values.append(tick)
        tick *= 10

    figure.update_yaxes(
        type="log",
        autorange="reversed",
        tickmode="array",
        tickvals=tick_values,
        ticktext=[f"{int(value):,}".replace(",", ".") for value in tick_values],
        showgrid=True,
    )
    figure.update_layout(
        height=900,
        legend={
            "title": "Recipes (click to highlight)",
            "orientation": "h",
            "yanchor": "top",
            "y": -0.2,
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 9},
        },
        margin={"b": 180},
    )
    return figure


def plot_preparation_time_representation(comparison):
    """Plot group over- or under-representation in each method's top recipes."""
    figure, ax = plt.subplots(figsize=(11, 6))
    difference_table = comparison.pivot(
        index="time_group",
        columns="method",
        values="difference_pp",
    )
    time_group_order = comparison["time_group"].drop_duplicates()
    difference_table = difference_table.reindex(time_group_order)
    method_order = [
        "Bayesian lower bound",
        "Bayesian average",
        "Simple average",
        "Wilson",
    ]
    difference_table = difference_table.reindex(columns=method_order)
    difference_table.plot.bar(ax=ax)

    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Preparation-time groups in each method's top 1% (ties included)")
    ax.set_xlabel("Preparation time")
    ax.set_ylabel("Difference from dataset share (percentage points)")
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    ax.legend(title="Ranking method")

    figure.tight_layout()
    return figure
