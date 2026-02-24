# app.py
# A minimal Shiny-for-Python dashboard showing:
# - A "dashboard-y" layout using cards
# - Two inputs (species dropdown + sepal-length range slider)
# - Two outputs (a summary table + an Altair scatter plot)
# - Reactivity: changing inputs triggers only the dependent outputs to re-run

from shiny import App, ui, render, reactive
from shinywidgets import output_widget, render_widget  # needed for Altair (web widget)
import pandas as pd
import altair as alt

# -----------------------------
# 1) DATA (global, loaded once)
# -----------------------------
# Putting data load here means it happens once when the app starts,
# not every time a user changes an input.
iris = pd.read_csv(
    "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv"
)


# -----------------------------
# 2) UI (what the user sees)
# -----------------------------
# Key idea: UI defines *containers* and *IDs* for outputs.
# The server will later "fill" those output containers using matching IDs.
app_ui = ui.page_fluid(
    # Title/header area
    ui.h2("Simple Shiny Dashboard hello (Python)"),
    # A row of two "cards" (like a dashboard)
    ui.layout_columns(
        # ---- Card 1: Controls (inputs) ----
        ui.card(
            ui.card_header("Controls"),
            ui.p(
                "These inputs drive the reactive filtering. "
                "Changing them updates the table + plot."
            ),
            # Input 1: dropdown
            # input_select id="species" → accessed in server as input.species()
            ui.input_select(
                id="species",
                label="Species",
                choices=["all"] + sorted(iris["species"].unique().tolist()),
                selected="all",
            ),
            # Input 2: range slider
            # input_slider id="sepal_range" → accessed in server as input.sepal_range()
            ui.input_slider(
                id="sepal_range",
                label="Sepal length range",
                min=float(iris["sepal_length"].min()),
                max=float(iris["sepal_length"].max()),
                value=(
                    float(iris["sepal_length"].min()),
                    float(iris["sepal_length"].max()),
                ),
                step=0.1,
            ),
        ),
        # ---- Card 2: Summary (output) ----
        ui.card(
            ui.card_header("Summary"),
            ui.p("This table is re-rendered whenever inputs change."),
            # Output container with ID "summary_table"
            # Server must provide @render.table for output.summary_table
            ui.output_table("summary_table"),
        ),
        # 2 columns in the row; cards will flow nicely
        col_widths=[4, 8],
    ),
    # Another row with a single big card for the chart
    ui.layout_columns(
        ui.card(
            ui.card_header("Plot"),
            ui.p(
                "Altair is a web-based chart. "
                "We use shinywidgets so Shiny can render it as a widget."
            ),
            # Output container with ID "scatter_plot"
            # Server must provide @render_widget for output.scatter_plot
            output_widget("scatter_plot"),
        ),
        col_widths=[12],
    ),
)


# -----------------------------
# 3) SERVER (what computes)
# -----------------------------
# Key idea: The server defines *reactive computations* and *render functions*.
# Reactivity: Shiny tracks which inputs a function uses, and re-runs it only
# when those dependencies change.
def server(input, output, session):

    # ---------------------------------------
    # 3A) REACTIVE "MODEL" / FILTERED DATASET
    # ---------------------------------------
    # This is a reactive function: it returns the filtered data.
    # Any render function that calls filtered_data() becomes dependent on it.
    #
    # IMPORTANT: reactive.Calc caches results until an input dependency changes.
    @reactive.Calc
    def filtered_data():
        # Pull user inputs (these are reactive reads)
        species = input.species()  # dropdown selection
        sepal_min, sepal_max = input.sepal_range()  # slider tuple

        # Start from full dataset
        df = iris.copy()

        # Filter by species if not "all"
        if species != "all":
            df = df[df["species"] == species]

        # Filter by sepal length range
        df = df[(df["sepal_length"] >= sepal_min) & (df["sepal_length"] <= sepal_max)]

        return df

    # ---------------------------------------
    # 3B) OUTPUT 1: TABLE
    # ---------------------------------------
    # This fills the UI container ui.output_table("summary_table")
    #
    # Reactivity: This function depends on filtered_data().
    # Shiny will re-run it only when filtered_data() changes.
    @output
    @render.table
    def summary_table():
        df = filtered_data()

        # Minimal useful summary
        # (You could replace with groupby summaries, etc.)
        summary = pd.DataFrame(
            {
                "rows": [len(df)],
                "mean_sepal_length": [
                    df["sepal_length"].mean() if len(df) else float("nan")
                ],
                "mean_petal_length": [
                    df["petal_length"].mean() if len(df) else float("nan")
                ],
            }
        )

        return summary

    # ---------------------------------------
    # 3C) OUTPUT 2: ALTAIR PLOT
    # ---------------------------------------
    # This fills the UI container output_widget("scatter_plot")
    #
    # Reactivity: also depends on filtered_data().
    @output
    @render_widget
    def scatter_plot():
        df = filtered_data()

        # Basic scatter: sepal_length vs petal_length, color by species
        # Altair returns a web/Vega-Lite object -> shinywidgets renders it.
        chart = (
            alt.Chart(df)
            .mark_circle(size=80, opacity=0.7)
            .encode(
                x=alt.X("sepal_length:Q", title="Sepal length"),
                y=alt.Y("petal_length:Q", title="Petal length"),
                color=alt.Color("species:N", title="Species"),
                tooltip=["species", "sepal_length", "petal_length"],
            )
            .properties(height=350)
        )

        return chart


# -----------------------------
# 4) APP OBJECT (wires UI + server)
# -----------------------------
# This is the final “Shiny app” that can be run.
app = App(app_ui, server)
