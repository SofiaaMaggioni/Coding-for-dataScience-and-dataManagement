"""Analyses of recipe rankings by preparation time and ingredient count."""

import pandas as pd


def _group_recipes(rated_recipes, column, group_column, bins, labels):
    """Group rated recipes by a positive numeric characteristic."""
    grouped_recipes = rated_recipes.loc[
        rated_recipes[column] > 0
    ].copy() # make a copy of the dataframe to avoid modifying the original dataframe
    excluded_recipes = len(rated_recipes) - len(grouped_recipes) # count the number of recipes that were excluded because they had a non-positive value in the specified column

    grouped_recipes[group_column] = pd.cut( # assign each recipe to a group based on the specified column using the provided bins and labels
        grouped_recipes[column],
        bins=bins,
        labels=labels,
        include_lowest=True,
    )

    group_frequency = grouped_recipes[group_column].value_counts(
        sort=False
    ).to_frame(name="recipe_count") # new table with the counts of recipes in each group, sorted by the order of the labels
    group_frequency["percentage"] = (
        group_frequency["recipe_count"] / len(grouped_recipes) * 100
    ).round(2)

    return grouped_recipes, group_frequency, excluded_recipes


def _rank_within_groups(rankings, column, group_column, bins, labels, top_n):
    """Return top recipes in each group with their overall positions."""
    ranking_tables = []
    excluded_recipes = 0
    eligible_recipes = 0

    for method_name, (ranking, score_column) in rankings.items():
        ranked_recipes = ranking.copy()
        ranked_recipes["overall_rank"] = range(1, len(ranked_recipes) + 1)

        grouped_recipes = ranked_recipes.loc[
            ranked_recipes[column] > 0
        ].copy()
        excluded_count = len(ranked_recipes) - len(grouped_recipes)

        grouped_recipes[group_column] = pd.cut(
            grouped_recipes[column],
            bins=bins,
            labels=labels,
            include_lowest=True,
        )
        grouped_recipes["category_rank"] = grouped_recipes.groupby(
            group_column, observed=False
        ).cumcount() + 1
        grouped_recipes["rank_gain"] = (
            grouped_recipes["overall_rank"] - grouped_recipes["category_rank"] # calculate the difference between the overall rank and the category rank for each recipe
        )
        grouped_recipes["score"] = grouped_recipes[score_column] # assign the score for each recipe based on the specified score column

        for group in labels:
            top_recipes = grouped_recipes.loc[
                grouped_recipes[group_column] == group
            ].head(top_n).copy()
            top_recipes["method"] = method_name
            ranking_tables.append(top_recipes)

        excluded_recipes = excluded_count
        eligible_recipes = len(grouped_recipes)

    comparison = pd.concat(ranking_tables, ignore_index=True)
    comparison = comparison[
        [
            "method",
            group_column,
            "id",
            "category_rank",
            "overall_rank",
            "rank_gain",
            "name",
            "rating_count",
            "score",
        ]
    ]
    return comparison, eligible_recipes, excluded_recipes


def rank_recipes_by_preparation_time(rankings, top_n=5):
    """List top recipes within each preparation-time group.

    Each recipe keeps its score and overall rank. The category rank is its
    position after recipes outside its preparation-time group are filtered out.
    """
    time_bins = [0, 30, 60, 120, 1440, float("inf")]
    time_labels = [
        "1-30 min",
        "31-60 min",
        "61-120 min",
        "121-1,440 min",
        ">1,440 min",
    ]
    return _rank_within_groups(
        rankings, "minutes", "time_group", time_bins, time_labels, top_n
    )


def rank_recipes_by_ingredient_count(rankings, top_n=5):
    """List top recipes within each ingredient-count group.

    Each recipe keeps its score and overall rank. The category rank is its
    position after recipes outside its ingredient-count group are filtered out.
    """
    ingredient_bins = [0, 5, 10, 15, float("inf")]
    ingredient_labels = [
        "1-5 ingredients",
        "6-10 ingredients",
        "11-15 ingredients",
        ">15 ingredients",
    ]
    return _rank_within_groups(
        rankings,
        "n_ingredients",
        "ingredient_group",
        ingredient_bins,
        ingredient_labels,
        top_n,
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
