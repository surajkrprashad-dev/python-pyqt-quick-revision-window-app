Package the Script into an Executable (.exe)
We will use PyInstaller to bundle your Python file and its dependencies (like PyQt5) into a single executable.

Open your terminal or command prompt and install PyInstaller:
#pip install pyinstaller

Navigate to the directory containing your script (e.g., main.py):
#cd path/to/your/project

Run the following command to build a single, windowed executable:
#python -m PyInstaller --noconsole --onefile --name="FormulaLoop" RevisionMaster.py

What these flags do:
--onefile: Bundles everything into a single .exe file.
--noconsole: Hides the black command prompt window when the app runs (crucial for system tray apps).
--name="FormulaLoop": Names your executable file.
Once finished, you will find your standalone executable inside a newly created dist/ folder.
