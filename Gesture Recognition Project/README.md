# ESI Project — Gesture Classification

A small project to clean, merge, and model gesture sensor data (gestures: `gun`, `three`, `fist`) and to perform realtime sampling from an ESP32 device.

**This README covers:** setup (Python venv), running the preprocessing and training scripts, realtime ESP32 sampling, using `run.bat`, and steps to upload the project to a Git repository.

**Prerequisites**
- Windows 10/11 (PowerShell) or any OS with Python 3.11+ installed.
- Git installed and configured (https://git-scm.com/).
- USB drivers for the ESP32 (if using realtime sampling).
- A Python virtual environment is recommended (this project uses `.venv`).

**Repository layout (typical)**
- `Dataset_cleaning.py` — dataset cleaning, decimation, smoothing, per-file outputs, merged `CLEANED_DATA.csv`.
- `RandomForest_Model_Training.py` or `RandomForest.py` — model training and saving `gesture_model.pkl`.
- `ML_Realtime.py` / `realtime_predict.py` — realtime prediction reading serial data from ESP32.
- `run.bat` — convenience batch file to create venv, install requirements, run scripts (excluding data collection).
- `requirements.txt` — pip dependencies (e.g., `pandas`, `numpy`, `scikit-learn`, `pyserial`).
- Dataset CSVs: `GUN.csv`, `THREE.csv`, `FIST BUMP.csv`, processed outputs like `CLEANED_DATA.csv`.

If your scripts are inside a `Scripts/` subfolder, the batch runner calls them as `Scripts\Dataset_cleaning.py` etc.; otherwise run them from the repository root.

**1) Create and activate the virtual environment (PowerShell)**

```powershell
cd "C:\Users\Sharvesh V\Downloads\ESI project"
py -3 -m venv .venv
# Activate the venv in PowerShell
.\.venv\Scripts\Activate.ps1
# Then upgrade pip and install requirements
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If activation fails due to execution policy, run PowerShell as Administrator and:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**2) Run dataset cleaning**

Default behavior: the cleaning script will load the raw CSVs, decimate (downsample) by time window, smooth signals, and save per-file cleaned CSVs and a merged `CLEANED_DATA.csv`.

Basic run (balanced by default):

```powershell
# If scripts are in root
.venv\Scripts\python.exe Dataset_cleaning.py
# Or if they are in Scripts/ folder
.venv\Scripts\python.exe Scripts\Dataset_cleaning.py
```

Useful flags supported by `Dataset_cleaning.py`:
- `--no-balance` : keep all cleaned rows (don't downsample classes to balance)
- `--decimation-ms N` : use N milliseconds when decimating (default may be lower to keep more rows)
- `--no-decimate` : skip decimation entirely and keep all original timestamps

Example — keep everything and use a small decimation window:

```powershell
.venv\Scripts\python.exe Scripts\Dataset_cleaning.py --no-balance --decimation-ms 20
```

Note: The cleaner auto-detects epoch-second timestamps and adjusts decimation units as needed.

**3) Train the model**

After `CLEANED_DATA.csv` exists you can train the Random Forest model:

```powershell
.venv\Scripts\python.exe Scripts\RandomForest_Model_Training.py
# or
.venv\Scripts\python.exe RandomForest.py
```

Outputs: a model file (e.g., `gesture_model.pkl`) and evaluation metrics printed to the terminal.

**4) Realtime ESP32 sampling and prediction**

Hardware setup:
- Connect ESP32 to your PC via USB. Ensure the device is programmed to stream sensor frames over serial (typically at 115200 baud or as documented in the ESP32 sketch).
- Install drivers if Windows does not recognize the device. Verify COM port in Device Manager > Ports (COM & LPT).

List COM ports with Python (inside venv):

```powershell
.venv\Scripts\python.exe -m pip install pyserial
.venv\Scripts\python.exe -m serial.tools.list_ports
```

Or list from PowerShell:

```powershell
Get-WmiObject Win32_SerialPort | Select-Object DeviceID, Description
```

Edit or pass the COM port to `ML_Realtime.py` / `realtime_predict.py` as needed. If the script fails with "could not open port 'COMX'", check the device, try another COM number, and close other apps that may be holding the port.

**5) run.bat (quick automation)**

`run.bat` was added to automate common steps: create `.venv` if missing, install `requirements.txt`, run dataset cleaning, run model training, and run realtime script. To execute:

```powershell
# From project root
.\run.bat
```

You can edit `run.bat` to pass flags to `Dataset_cleaning.py` (for example `--no-balance --decimation-ms 20`) if you want the automated runner to use non-default behavior.

**6) Uploading this project to GitHub (recommended steps)**

1. Create a repository on GitHub (https://github.com/new) and copy the repository URL.
2. Locally initialize and push:

```powershell
cd "C:\Users\Sharvesh V\Downloads\ESI project"
# Initialize
git init
# Create a safe .gitignore first (example below)
# Stage + commit
git add .
git commit -m "Initial project commit"
# Replace with your GitHub repo URL below
git branch -M main
git remote add origin https://github.com/USERNAME/REPO.git
git push -u origin main
```

Suggested `.gitignore` content (do NOT commit your `.venv` or large data/artifacts):

```
# Virtual env
.venv/
# Python cache
__pycache__/
*.py[cod]
# Model and large data outputs
*.pkl
CLEANED_*.csv
gesture_model.pkl
# IDE folders
.vscode/

# OS files
Thumbs.db
.DS_Store
```

You can create a file named `.gitignore` containing the above before running `git add .`.

**7) Data privacy & file size**
- Avoid pushing large raw datasets or proprietary data to a public repo. Consider using Git LFS for large files or keep raw data out of the repo and provide small sample data for reproducibility.

**8) Troubleshooting**
- Missing Python modules: ensure the venv is activated and run `pip install -r requirements.txt`.
- `run.bat` errors: open PowerShell, run `.















Tell me which of these (if any) you'd like me to do next.- Update `run.bat` to include your preferred `Dataset_cleaning.py` flags.- Add the `--target-per-label` upsampling option to `Dataset_cleaning.py` and run a test.- Create the `.gitignore` file for you now.If you want, I can:---- Add a `tests/` folder with small data samples and unit tests for `decimate()` and `clean_df()` behavior.- Add a `README` section documenting the exact sensor packet format expected from the ESP32 (so others can reproduce the streaming sketch).- Add a `--target-per-label N` option in `Dataset_cleaning.py` to upsample under-represented classes (samples real rows with replacement) if you want deterministic upsampling to a target class size.**9) Next steps / optional improvements**- Serial port errors: check Device Manager, try reconnecting the ESP32, ensure no other program uses the COM port.un.bat` to see stdout/stderr; check that `.venv\Scripts\python.exe` exists.