@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"

echo Activating virtual environment and running scripts (excluding Data_collection.py)...

@echo off
chcp 65001 >nul
setlocal
pushd "%~dp0"

echo Activating virtual environment and running scripts (excluding Data_collection.py)...

:: If virtual environment doesn't exist, create it
if not exist ".venv\Scripts\python.exe" (
	echo Virtual environment not found. Creating .venv...
	py -m venv .venv
	if errorlevel 1 (
		echo Failed to create virtual environment. Falling back to system Python 'py'.
		set "PY=py"
	) else (
		set "PY=.venv\Scripts\python.exe"
	)
) else (
	set "PY=.venv\Scripts\python.exe"
)

echo Using Python: %PY%

echo -----------------------------
echo Checking and installing dependencies from requirements.txt...
"%PY%" -m pip install --upgrade pip
if exist "requirements.txt" (
	"%PY%" -m pip install -r requirements.txt
	if errorlevel 1 echo Warning: pip install reported errors.
) else (
	echo No requirements.txt found; skipping dependency install.
)

echo -----------------------------
echo Running Dataset cleaning (balanced by default)...
"%PY%" "Scripts\Dataset_cleaning.py"
if errorlevel 1 (
	echo Dataset_cleaning.py returned error %errorlevel%
) else (
	echo Data cleaning completed.
)
echo -----------------------------

echo Running RandomForest model training...
"%PY%" "Scripts\RandomForest_Model_Training.py"
if errorlevel 1 (
	echo RandomForest_Model_Training.py returned error %errorlevel%
) else (
	echo Model training completed.
)
echo -----------------------------

echo Running ML realtime script (ML_Realtime.py)...
"%PY%" "Scripts\ML_Realtime.py"
if errorlevel 1 (
	echo ML_Realtime.py returned error %errorlevel%
) else (
	echo ML realtime script completed.
)
echo -----------------------------

echo All scripts finished. Press any key to close this window.
pause

popd
endlocal