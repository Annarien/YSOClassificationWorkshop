# Star Classification Workshop

Classify young stellar objects (YSOs) in three H II regions (M8, SH2-252 and M42) from their WISE and 2MASS colours, then compare the regions.

## What's here

| Folder | Contents |
|---|---|
| `WorkshopDocumentation/` | The workshop guides. Start with **1. Getting Data**, then **2. main.py Steps**. |
| `YSOClassification_starter/` | The code and data you work in during the workshop. The output folders start empty. |
| `YSOClassification_completed/` | The same code with all the outputs already made, so you can check your results. |

## Running the code

You need Python 3.9 or newer.

```
cd YSOClassification_starter
pip install -r requirements.txt
python main.py
```

Always run `main.py` from inside its own folder, because the file paths in the code are relative to it. Near the end, five plot windows open one after another; close each one so the script can carry on.

The plots are saved to `W1_W2_vs_W2_W3_Images`, `J_vs_J-H_Images`, `Metrics` and `Trends`, the results table to `Table`, and a log of every count to `logs`.

## Shortcuts with `make`

The `Makefile` in this folder holds short names for the commands above, so you don't have to remember them or change folders. It needs the `make` program, which is already on macOS and Linux. On Windows, use the commands above instead, or Docker (below).

Run these from the top folder of the workshop (the one with the `Makefile` in it):

| Command | What it does |
|---|---|
| `make help` | Lists all the commands |
| `make install` | Installs the Python packages |
| `make run` | Runs `main.py` in `YSOClassification_starter` |
| `make docs` | Rebuilds the main.py Steps guide from the completed code and its plots |
| `make docker-build` | Builds the Docker image (see below) |
| `make docker-run` | Runs `main.py` inside Docker |
| `make docker-shell` | Opens a terminal inside the Docker container |
| `make clean` | Deletes Python cache folders and log files |

To work on the completed version instead of the starter, or to use a particular Python, add a setting at the end:

```
make run FOLDER=YSOClassification_completed
make run PYTHON=/path/to/python
```

## Running with Docker

Docker runs the code inside a *container*: a small, separate Linux system that already has the right version of Python and every package installed. Use it if installing the packages on your own computer doesn't work, or if you want everyone in the workshop to get exactly the same setup.

1. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and start it.
2. Build the image once. This downloads Python and installs the packages, so it takes a few minutes the first time:
   ```
   make docker-build
   ```
3. Run the code:
   ```
   make docker-run
   ```

Your workshop folder is shared with the container, so:

- the plots, CSV files and spreadsheet appear in `YSOClassification_starter` on your own computer, just as if you had run it there;
- changes you make to the code are used the next time you run it, without building the image again.

There is no screen inside the container, so the five plot windows don't open. The plots are only saved to their folders.

You only need to run `make docker-build` again if `requirements.txt` changes.

Without `make` (for example on Windows), use these commands from the top folder of the workshop:

```
docker build -t yso-workshop .
docker run --rm -v "${PWD}/YSOClassification_starter:/workshop/YSOClassification_starter" yso-workshop
```
