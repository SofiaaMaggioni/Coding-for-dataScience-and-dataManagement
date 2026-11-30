"""Plotting functions for the recipe ranking results."""

import matplotlib.pyplot as plt # for creating static plots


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
    axes = axes.flatten() #flatten the 2D array of axes into a 1D array for easier iteration

    for ax, (title, (ranking, score_column, scale_max)) in zip(
        axes, rankings.items()
    ):
        top_recipes = ranking.head(top_n).iloc[::-1] # get the top_n recipes and reverse the order for horizontal bar chart
        # the 1st classified appears on thr top
        names = [
            f"{name} "
            f"(n={int(count)})"
            for name, count in zip( # zip the recipe names and their rating counts together to create a list of strings 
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
                bar.get_y() + bar.get_height() / 2, # center the text vertically in the bar
                f"{score:.3f}",  #show the score with 3 decimal places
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
    import plotly.express as px # for creating interactive plots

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
        markers=True, # add markers to the lines for better visibility of data points
        category_orders={"method": method_names},
        color_discrete_sequence=px.colors.qualitative.Alphabet,
        title="Recipe positions across ranking methods",
        labels={
            "method": "Ranking method",
            "rank": "Position in full ranking (1 = best)",
            "name": "Recipe",
        },
    )
    figure.update_traces( # add hover template to show recipe name, method, and position in the full ranking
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


def plot_category_ranking_positions(comparison, group_column, title):
    """Plot overall and within-category ranks for top recipes.

    Parameters
    ----------
    comparison : pandas.DataFrame
        Output of a category ranking function in
        ``src.recipe_characteristics``.
    group_column : str
        Name of the category column to use for point colours.
    title : str
        Figure title.

    Returns
    -------
    plotly.graph_objects.Figure
        Interactive scatter plot with one panel per ranking method.
    """
    import plotly.express as px

    method_order = comparison["method"].drop_duplicates().tolist()
    group_order = comparison[group_column].drop_duplicates().tolist()
    max_rank = comparison["overall_rank"].max()
    tick_values = [1]
    while tick_values[-1] * 10 <= max_rank:
        tick_values.append(tick_values[-1] * 10)

    figure = px.scatter(
        comparison,
        x="overall_rank",
        y="category_rank",
        color=group_column,
        facet_col="method",
        facet_col_wrap=2,
        hover_name="name",
        hover_data={
            "method": False,
            "id": False,
            group_column: True,
            "overall_rank": ":,",
            "category_rank": True,
            "rank_gain": ":,",
            "rating_count": ":,",
            "score": ":.3f",
        },
        category_orders={
            "method": method_order,
            group_column: group_order,
        },
        title=title,
        labels={
            "overall_rank": "Overall rank (log scale)",
            "category_rank": "Rank within category (1 = best)",
            group_column: "Category",
            "method": "Ranking method",
        },
    )
    figure.update_traces(marker={"size": 10, "opacity": 0.8})
    figure.for_each_annotation(
        lambda annotation: annotation.update(
            text=annotation.text.replace("method=", "")
        )
    )
    figure.update_xaxes(
        type="log",
        tickmode="array",
        tickvals=tick_values,
        ticktext=[f"{value:,}".replace(",", ".") for value in tick_values],
        showgrid=True,
    )
    figure.update_yaxes(
        autorange="reversed",
        tickmode="array",
        tickvals=[1, 2, 3, 4, 5],
        ticktext=["1 (best)", "2", "3", "4", "5"],
        showgrid=True,
    )
    figure.update_layout(
        height=750,
        legend={
            "title": "Category",
            "orientation": "h",
            "yanchor": "top",
            "y": -0.2,
            "xanchor": "center",
            "x": 0.5,
        },
        margin={"b": 140},
    )
    return figure
