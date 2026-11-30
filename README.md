# Rate My Recipe

This project compares ways of ranking recipes from Food.com user ratings. It examines how the ranking results vary across preparation-time and ingredient-count groups.

## Data

The project uses the [Food.com Recipes and Interactions dataset](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions). Download the dataset and place these files in `data/raw/`:

```text
data/
└── raw/
    ├── RAW_recipes.csv
    └── RAW_interactions.csv
```

The data files are not included in this repository. They are excluded by `.gitignore` and must be downloaded separately.

Reviews with a rating of `0` have no star rating and are excluded from rating calculations. Recipes without valid ratings are not included in the rankings.

## Libraries

The project uses:

- **pandas** to load, clean, group, and compare the recipe and rating data;
- **NumPy** for numerical calculations;
- **Matplotlib** for plots;
- **Plotly** for the interactive ranking-position plot;
- **ipykernel** to run the notebook in Jupyter or VS Code.

All required libraries are listed in `requirements.txt` and can be installed with the setup commands below.

## Ranking methods

The project compares four methods:

- **Simple average:** the mean of a recipe's valid ratings.
- **Bayesian average:** combines the recipe's mean rating with the global mean; the current value of `m` is 25.
- **Bayesian lower bound (BLB):** estimates a conservative score using the distribution of ratings from 1 to 5.
- **Wilson score:** uses the lower bound for the proportion of positive ratings; ratings of 4 or 5 are treated as positive.

## Category analysis

Recipes are grouped by preparation time and number of ingredients. For each ranking method, the notebook lists the top five recipes within each group and compares their positions in the filtered ranking with their positions in the full ranking. Interactive scatter plots show each recipe's overall rank against its rank within the selected group. Filtering changes the comparison set, not the recipe's score or its order relative to other recipes in the same group.

The preparation-time groups are 1–30, 31–60, 61–120, 121–1,440, and over 1,440 minutes. The ingredient-count groups are 1–5, 6–10, 11–15, and over 15 ingredients.

## Setup

From the project directory, create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell does not allow activation, run the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the project

Print the top recipes produced by each ranking method:

```powershell
python -m src.ranking
```

Print recipe counts by preparation-time and ingredient-count groups:

```powershell
python -m src.recipe_characteristics
```

To view the plots and category comparisons, open `notebooks/recipe_rankings.ipynb` in VS Code, select the project virtual environment as the notebook kernel, and run the cells from top to bottom.

## Project structure

```text
src/
├── analysis.py                 # Rating summaries
├── data_loader.py              # Loading and cleaning input files
├── plots.py                    # Plotting functions
├── ranking.py                  # Ranking methods and comparison
└── recipe_characteristics.py   # Analyses by time and ingredient count

notebooks/
└── recipe_rankings.ipynb        # Project presentation and visual analysis

data/raw/                        # Downloaded input CSV files (not tracked)
```

## Project result

Use the notebook recipe_rankings.ipynb for comparison metrics and plots.
