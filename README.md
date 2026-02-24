Simple Shiny Dashboard (Python)
================================

This project contains a minimal Shiny-for-Python app that demonstrates a small dashboard with controls, a summary table, and an Altair scatter plot.

Quick setup
-----------

1. Create the conda environment:

```bash
conda env create -f environment.yml
conda activate dsci_532_dashboard
```

2. (Alternative) Install with pip into your active environment:

```bash
pip install -r requirements.txt
```

Run the app
-----------

From the repository root run:

```bash
python -m shiny run src/app.py --reload
```

Or use the included helper targets in the `Makefile`:

```bash
make env-create     # create the conda environment
make pip-install    # install pip requirements
make run            # run the shiny app (reload enabled)
```

Files of interest
-----------------
- `src/app.py`: the Shiny app source
- `environment.yml`: conda environment spec
- `requirements.txt`: pip requirements
- `.gitignore`: ignores virtualenv and cache files
- `run.sh`: convenience run script

Notes
-----
- The app pulls the Iris dataset from GitHub at runtime. If you run without network access, download the CSV into `data/` and update `src/app.py`.
- `run.sh` is a simple convenience script that calls the same run command.
# DSCI_532_dashboard_practice