"""Analyses of rankings by preparation time, ingredients, and tags."""

import math

import pandas as pd


def _group_recipes(rated_recipes, column, group_column, bins, labels):
    """Group rated recipes by a positive numeric characteristic."""
    grouped_recipes = rated_recipes.loc[
        rated_recipes[column] > 0
    ].copy()
    excluded_recipes = len(rated_recipes) - len(grouped_recipes)

    grouped_recipes[group_column] = pd.cut(
        grouped_recipes[column],
        bins=bins,
        labels=labels,
        include_lowest=True,
    )

    group_frequency = grouped_recipes[group_column].value_counts(
        sort=False
    ).to_frame(name="recipe_count")
    group_frequency["percentage"] = (
        group_frequency["recipe_count"] / len(grouped_recipes) * 100
    ).round(2)

    return grouped_recipes, group_frequency, excluded_recipes


def _compare_rankings_by_group(rankings, group_column, group_frequency, top_percent):
    """Compare group shares in each ranking's top percentage."""
    first_ranking, _ = next(iter(rankings.values()))
    top_recipe_count = math.ceil(len(first_ranking) * top_percent / 100)
    comparison_rows = []

    for method_name, (ranking, score_column) in rankings.items():
        cutoff_score = ranking[score_column].iloc[top_recipe_count - 1]
        better_recipes = ranking[score_column] > cutoff_score
        tied_recipes = ranking[score_column] == cutoff_score
        slots_for_ties = top_recipe_count - better_recipes.sum()
        tie_weight = slots_for_ties / tied_recipes.sum()

        ranked_recipes = ranking.copy()
        ranked_recipes["top_weight"] = 0.0
        ranked_recipes.loc[better_recipes, "top_weight"] = 1.0
        ranked_recipes.loc[tied_recipes, "top_weight"] = tie_weight
        top_group_weights = ranked_recipes.groupby(
            group_column, observed=False
        )["top_weight"].sum()

        for group, row in group_frequency.iterrows():
            top_group_count = top_group_weights.loc[group]
            top_percentage = top_group_count / top_recipe_count * 100
            difference = top_percentage - row["percentage"]

            comparison_rows.append(
                {
                    "method": method_name,
                    group_column: group,
                    "dataset_percentage": row["percentage"],
                    "top_percentage": round(top_percentage, 2),
                    "difference_pp": round(difference, 2),
                }
            )

    return pd.DataFrame(comparison_rows), top_recipe_count


def _compare_characteristic(
    rankings, column, group_column, bins, labels, top_percent
):
    """Prepare a characteristic group for each ranking and compare them."""
    grouped_rankings = {}
    group_frequency = None
    excluded_recipes = 0

    for method_name, (ranking, score_column) in rankings.items():
        grouped_recipes, frequency, excluded_count = _group_recipes(
            ranking, column, group_column, bins, labels
        )
        grouped_rankings[method_name] = (grouped_recipes, score_column)

        if group_frequency is None:
            group_frequency = frequency
            excluded_recipes = excluded_count

    comparison, top_recipe_count = _compare_rankings_by_group(
        grouped_rankings, group_column, group_frequency, top_percent
    )
    return comparison, top_recipe_count, excluded_recipes


def compare_preparation_time_rankings(rankings, top_percent=1):
    """Compare preparation-time groups in each method's top-ranked recipes.

    Recipes with missing or non-positive preparation times are excluded.
    Ties at the top-percent cutoff share the remaining places equally.

    Parameters
    ----------
    rankings : dict
        Mapping of method names to (ranked dataframe, score column) pairs.
    top_percent : int, optional
        Percentage of eligible recipes to compare. Defaults to 1.

    Returns
    -------
    tuple
        Comparison table, target number of recipes in the top group, and the
        number of recipes excluded for invalid preparation time.
    """
    time_bins = [0, 30, 60, 120, 1440, float("inf")]
    time_labels = [
        "1-30 min",
        "31-60 min",
        "61-120 min",
        "121-1,440 min",
        ">1,440 min",
    ]
    return _compare_characteristic(
        rankings,
        "minutes",
        "time_group",
        time_bins,
        time_labels,
        top_percent,
    )


def compare_ingredient_count_rankings(rankings, top_percent=1):
    """Compare ingredient-count groups in each method's top-ranked recipes.

    Recipes with missing or non-positive ingredient counts are excluded.
    Ties at the top-percent cutoff share the remaining places equally.

    Parameters
    ----------
    rankings : dict
        Mapping of method names to (ranked dataframe, score column) pairs.
    top_percent : int, optional
        Percentage of eligible recipes to compare. Defaults to 1.

    Returns
    -------
    tuple
        Comparison table, target number of recipes in the top group, and the
        number of recipes excluded for invalid ingredient count.
    """
    ingredient_bins = [0, 5, 10, 15, float("inf")]
    ingredient_labels = [
        "1-5 ingredients",
        "6-10 ingredients",
        "11-15 ingredients",
        ">15 ingredients",
    ]
    return _compare_characteristic(
        rankings,
        "n_ingredients",
        "ingredient_group",
        ingredient_bins,
        ingredient_labels,
        top_percent,
    )


def main():
    """Print recipe counts by preparation time and ingredient count."""
    from src.analysis import add_rating_summary, summarize_recipe_ratings
    from src.data_loader import load_raw_data

    recipes, interactions = load_raw_data()
    rating_summary = summarize_recipe_ratings(interactions)
    recipes_with_ratings = add_rating_summary(recipes, rating_summary)
    rated_recipes = recipes_with_ratings.dropna(subset=["rating_count"])

    _, time_frequency, excluded_times = _group_recipes(
        rated_recipes,
        "minutes",
        "time_group",
        [0, 30, 60, 120, 1440, float("inf")],
        ["1-30 min", "31-60 min", "61-120 min", "121-1,440 min", ">1,440 min"],
    )
    _, ingredient_frequency, excluded_ingredients = _group_recipes(
        rated_recipes,
        "n_ingredients",
        "ingredient_group",
        [0, 5, 10, 15, float("inf")],
        ["1-5 ingredients", "6-10 ingredients", "11-15 ingredients", ">15 ingredients"],
    )

    print("Rated recipes by preparation time:")
    for group, row in time_frequency.iterrows():
        print(f"{group}: {int(row['recipe_count']):,} recipes ({row['percentage']:.2f}%)")
    print("Rated recipes excluded for invalid preparation time:", excluded_times)

    print("\nRated recipes by number of ingredients:")
    for group, row in ingredient_frequency.iterrows():
        print(f"{group}: {int(row['recipe_count']):,} recipes ({row['percentage']:.2f}%)")
    print("Rated recipes excluded for invalid ingredient count:", excluded_ingredients)


if __name__ == "__main__":
    main()
