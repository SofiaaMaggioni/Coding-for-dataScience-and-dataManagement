"""Analyses of rankings by preparation time, ingredients, and tags."""

import math

import pandas as pd


def _group_by_preparation_time(rated_recipes):
    """Add preparation-time groups and count recipes in each group."""
    preparation_time = rated_recipes.loc[
        rated_recipes["minutes"] > 0
    ].copy()
    excluded_recipes = len(rated_recipes) - len(preparation_time)

    time_bins = [0, 30, 60, 120, 1440, float("inf")]
    time_labels = [
        "1-30 min",
        "31-60 min",
        "61-120 min",
        "121-1,440 min",
        ">1,440 min",
    ]
    preparation_time["time_group"] = pd.cut(
        preparation_time["minutes"],
        bins=time_bins,
        labels=time_labels,
        include_lowest=True,
    )

    time_frequency = preparation_time["time_group"].value_counts(
        sort=False
    ).to_frame(name="recipe_count")
    time_frequency["percentage"] = (
        time_frequency["recipe_count"] / len(preparation_time) * 100
    ).round(2)

    return preparation_time, time_frequency, excluded_recipes


def compare_preparation_time_rankings(rankings, top_percent=1):
    """Compare preparation-time groups in each method's top-ranked recipes.

    Recipes with missing or non-positive preparation times are excluded. For
    every method, the function compares each time group's share in the full
    eligible dataset with its share in the method's top ``top_percent``. Ties
    at the cutoff receive equal fractional weights so equally scored recipes
    are not selected arbitrarily.

    Parameters
    ----------
    rankings : dict
        Mapping of ranking method names to a tuple containing the ranked
        dataframe and its score column. Each dataframe must contain
        ``minutes`` and be sorted from the highest score to the lowest.
    top_percent : int, optional
        Percentage of top recipes to compare for each method. Defaults to 1.

    Returns
    -------
    tuple
        A comparison dataframe, the equivalent number of recipes in each top
        group, and the number of recipes excluded for invalid preparation time.
    """
    first_ranking, _ = next(iter(rankings.values()))
    rated_recipes, time_frequency, excluded_recipes = (
        _group_by_preparation_time(first_ranking)
    )
    top_recipe_count = math.ceil(len(rated_recipes) * top_percent / 100)

    comparison_rows = []

    for method_name, (ranking, score_column) in rankings.items():
        ranked_recipes, _, _ = _group_by_preparation_time(ranking)
        cutoff_score = ranked_recipes[score_column].iloc[top_recipe_count - 1]
        better_recipes = ranked_recipes[score_column] > cutoff_score
        tied_recipes = ranked_recipes[score_column] == cutoff_score
        slots_for_ties = top_recipe_count - better_recipes.sum()
        tie_weight = slots_for_ties / tied_recipes.sum()

        ranked_recipes["top_weight"] = 0.0
        ranked_recipes.loc[better_recipes, "top_weight"] = 1.0
        ranked_recipes.loc[tied_recipes, "top_weight"] = tie_weight
        top_group_weights = ranked_recipes.groupby(
            "time_group", observed=False
        )["top_weight"].sum()

        for time_group, row in time_frequency.iterrows():
            top_group_count = top_group_weights.loc[time_group]
            top_percentage = top_group_count / top_recipe_count * 100
            difference = top_percentage - row["percentage"]

            comparison_rows.append(
                {
                    "method": method_name,
                    "time_group": time_group,
                    "dataset_percentage": row["percentage"],
                    "top_percentage": round(top_percentage, 2),
                    "difference_pp": round(difference, 2),
                }
            )

    comparison = pd.DataFrame(comparison_rows)
    return comparison, top_recipe_count, excluded_recipes


def main():
    """Print the number of rated recipes in each preparation-time group."""
    from src.analysis import add_rating_summary, summarize_recipe_ratings
    from src.data_loader import load_raw_data

    recipes, interactions = load_raw_data()
    rating_summary = summarize_recipe_ratings(interactions)
    recipes_with_ratings = add_rating_summary(recipes, rating_summary)
    rated_recipes = recipes_with_ratings.dropna(subset=["rating_count"])
    _, time_frequency, excluded_recipes = _group_by_preparation_time(
        rated_recipes
    )

    print("Rated recipes by preparation time:")
    for time_group, row in time_frequency.iterrows():
        print(
            f"{time_group}: {int(row['recipe_count']):,} recipes "
            f"({row['percentage']:.2f}%)"
        )
    print(
        "Rated recipes excluded due to missing or non-positive preparation time:",
        excluded_recipes,
    )


if __name__ == "__main__":
    main()
