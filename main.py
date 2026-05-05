import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    # Spusti Streamlit aplikaciu ulozenu v podpriecinku App.
    app = Path(__file__).parent / "App/app.py"
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(app)], check=True)

