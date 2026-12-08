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
