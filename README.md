# Cryptocurrency Price and Trend Prediction Using Machine Learning and Pattern Recognition

## Browser demo on Vercel

Import the repository root into Vercel using the Other preset. The checked-in vercel.json runs `node scripts/web_build.mjs` and publishes only `public/`. No Python runtime, API keys or extra packages are required on Vercel. The browser computes validation KNN neighbors from the training set. Other predictions and metrics are exported from the Python run. The original Streamlit app remains available locally.

After retraining, run `python scripts/web_export.py`, then `node scripts/web_build.mjs`. For a local preview use `python -m http.server 8765 --directory public --bind 127.0.0.1` and run `python scripts/test_web.py` in a second terminal. Commit the refreshed web/study.json with the experiment outputs.

Mohammad Seyfollahi, Pattern Recognition. [راهنمای فارسی](README.fa.md)

Extract the entire archive on Windows. Use 64-bit Python 3.12, run setup.bat once online, then run.bat for an offline demo at http://127.0.0.1:8501. The bundled snapshot and trained estimators need no retraining. The app is in Persian. Use Ctrl+C to stop the server. Tested with Python 3.12.16 and scikit-learn 1.7.2.

## Reproduction from PowerShell
Run from the project root. Regeneration replaces derived artifacts. Use a copy to preserve the original run.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe scripts/download_data.py --offline
.venv\Scripts\python.exe scripts/train_models.py
.venv\Scripts\python.exe scripts/generate_results.py
.venv\Scripts\python.exe scripts/notebook.py
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

With the environment active, streamlit run app.py also works. Omit --offline to retrieve pinned files using curl. This does not update the dataset to today. The notebook runs with nbclient and ipykernel. Open the saved file in a notebook viewer such as VS Code with the Jupyter extension. The report and narration apply to the pinned run. Revise these manually if changing the experiment.

For document production, leave Streamlit running and run the following in a second terminal. Screenshots and report generation use installed Chrome via Playwright. PDF export of the editable deck requires desktop Microsoft PowerPoint on Windows. The delivered PDFs can be viewed without those tools.

```powershell
.venv\Scripts\python.exe scripts/capture_screenshots.py
.venv\Scripts\python.exe scripts/report.py
.venv\Scripts\python.exe scripts/generate_presentation.py --pdf
.venv\Scripts\python.exe scripts/package.py
```

## Experiment
Daily BTC-USD OHLC from Farmaanaa (Yahoo Finance) and dollar spot volume from Coin Metrics are joined on UTC calendar day. The shared range is 2018-01-01 to 2026-05-23. See data/metadata.json for exact sources and [attribution and license terms](docs/sources.md). The volume data are CC BY-NC 4.0, prices CC BY 4.0 per repository metadata. Retain attribution and use the combined data noncommercially. The study assumes finalized daily fields are available at prediction time. Publication delays and revisions are unknown.

Eight trailing features predict next close and a separate binary label for a strictly positive change. The latest feature row has no target. Four expanding folds tune each family on training data with a one-day purge. A separate validation period ranks models by MAE or balanced accuracy. Models are refit on pre-test data with one boundary date purged. The test period contains 456 forecast origins. Persistence achieved the lowest test MAE (USD 1,499.72). Validation-selected KNN reached 49.37% balanced accuracy on test versus 50% for the majority baseline. This is an educational study only.

Shared logic is in src. The seven views live in app.py. Results include split-specific tables, full search traces, model outputs by forecast origin, run environment, charts and screenshots. Times in seconds exclude parameter search. Load only trusted Joblib artifacts. The cover is an AI illustration. Synthetic point examples are labeled separately from market results.
