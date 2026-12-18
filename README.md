<div align="center">

# World Covid Hub

**A Streamlit website where users who log in can explore charts, graphs, maps and chat about Covid-19 data for every country.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)
**GitHub repository:** https://github.com/ashiraawoodun/CST1510_CW2
[Demo Video] The demo video was submitted separately via Moodle.

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

The problem is the disorganised Covid-19 data. The app solves this problem by cleaning the data, making the graphs and charts more user friendly and simpler to understand. It is for anyone who wants to explore Covid-19 numbers by country, such as students and researchers. The data set comes from the URL "https://disease.sh/v3/covid-19/countries".

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords
- **Two-factor reset** – forgot password uses a 6-digit code from an authenticator app (PyOTP)
- **SQLite database** – full CRUD using parameterised queries
- **Data page** – search, sort, filters and a country view with a map
- **Dashboard** – metrics, bar and pie chart, and a world map (Plotly)
- **Profile Page** – shows the logged in user's details
- **AI chat page** – ask questions about the data using Groq (`openai/gpt-oss-120b`)
- **External data** – fetched and loaded automatically from the disease.sh API

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11+ |
| Web app | Streamlit |
| Database | SQLite |
| Security | bcrypt, PyOTP, Streamlit secrets |
| Data | pandas, requests |
| Charts and maps | Streamlit charts, Plotly |
| AI | Groq API (via the `openai` library) |
| Testing | pytest |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/ashiraawoodun/CST1510_CW2
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data
python load_data.py                # load it into the database
streamlit python -m streamlit run main.py

```
On Windows, if `python` is not found, use `py` instead.

### Configuration

The Ask AI page needs a free Groq API key from console.groq.com. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste your key in it. **Never commit `secrets.toml`.**


```toml
AI_API_KEY = "your-key-here"
```

## Usage

1. **Register** a new account and scan the QR code with an authenticator app (Microsoft Authenticator).
2. **Log in** with your username and password.
3. Open the **Data** page to search, sort, filter and view a country on a map.
4. Open the **Dashboard** page to see charts, a pie chart and a world map.
5. Open the **Manage** page to add, edit or delete records.
6. Open the **Ask AI** page to ask questions about the data.
7. Open the **Profile** page to see your details.
8. Forgot your password? Click **Forgot password?** after a failed login and enter the 6-digit code from your authenticator app.

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-chat.png" alt="Ask AI page" width="400">


## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (login / register / home)
├── pages/
│   ├── 1_Data.py        # Search, filters, table and country map
│   ├── 2_Dashboard.py   # Metrics, charts and world map
│   ├── 3_Manage.py      # Add, edit and delete records
│   ├── 4_Ask_AI.py      # AI chat assistant
│   └── 5_Profile.py     # Logged-in user's details
├── app_model/
│   ├── db.py            # Database connection
│   ├── schema.py        # Table definitions
│   ├── users.py         # Registration, login and password reset
│   ├── records.py       # CRUD functions for records
│   ├── session.py       # Login state (st.session_state)
│   └── ai.py            # AI summary and chat function
├── tests/
│   └── test_project.py  # Automatic tests (pytest)
├── DATA/                # Raw data and SQLite file
├── docs/                # Screenshots for the README
├── fetch_data.py        # Downloads data from the source and cleans data
├── load_data.py         # Cleans data and loads it into SQLite
├── .streamlit/
│   └── secrets.toml     # API keys (not committed)
├── requirements.txt
├── .gitignore
└── README.md
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- Passwords must have 8+ characters, a capital letter, a lowercase letter, a number and a symbol (checked with regex).
- Forgot password needs a 6 digit code from an authenticator app (**PyOTP**), so only the account owner can reset it.
- All SQL uses **parameterised queries** to prevent SQL injection, and column names are checked before they are used in a search.
- Login errors say "Wrong username or password", so nobody can tell which usernames exist.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.
- Protected pages call `require_login()`, which checks `st.session_state` and stops logged-out users.

## Known limitations

- There is no limit on wrong login attempts.
- Authenticator secrets are stored as plain text in the database (a real app would encrypt them).
- The free Groq tier has a token limit, so the AI is sent the table without `row_id`, `active` and `critical`.
- The database file is not uploaded to GitHub. Run `load_data.py` to create it, then register a new account.

## Author

**Ashira Bibi Awoodun** · M01128289 · [GitHub](https://github.com/ashiraawoodun)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [disease.sh Covid-19 API](https://disease.sh/v3/covid-19/countries), a free public source of Covid-19 statistics by country.
- **Libraries:** [requests](https://docs.python-requests.org/en/latest/index.html), [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/), [Plotly](https://plotly.com/python/), [PyOTP](https://github.com/pyauth/pyotp), [qrcode](https://pypi.org/project/qrcode/), [openai](https://github.com/openai/openai-python) (used to connect to Groq) and [pytest](https://docs.pytest.org/).
- **AI service:** [Groq](https://console.groq.com) (`openai/gpt-oss-120b`) powers the Ask AI page.
- **Generative AI:** Claude (Anthropic) was used for explanations, debugging help and code suggestions while building the app. I tested the code and can explain it.
