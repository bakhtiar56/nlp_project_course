# How to set up the Python environment for the labs

1. Install Python 3.11 (python.org). Check with `python --version`.
2. Create a virtual environment in the project folder:
   `python -m venv .venv`
3. Activate it:
   - Windows: `.venv\Scripts\activate`
   - macOS/Linux: `source .venv/bin/activate`
4. Install pinned dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and fill in your API key. Never commit `.env`.
6. Run the tests: `pytest -q`

Troubleshooting
- "pip is not recognized": reopen the terminal after installing Python.
- SSL errors behind the university proxy: set HTTPS_PROXY.
