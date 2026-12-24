# GitHub Repository Dashboard

## Overview
A Python application that fetches GitHub repository data, stores it in SQLite and displays it through a Streamlit dashboard.

## Features
- GitHub API data collection
- Data cleaning with Pandas
- SQLite database storage
- User registration and login
- Password hashing with bcrypt
- Protected Streamlit pages
- Repository statistics and charts
- Add, search, update and delete records
- Automated unit tests

## Technologies
Python, Streamlit, Pandas, Requests, SQLite, bcrypt and unittest.

## Installation
Clone the repository:
    git clone https://github.com/rayyanhaiderali2000-tech/CST1510_CW2.git
    cd CST1510_CW2

Create and activate a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

## Database Setup
The project includes DATA/raw.csv.

Initialise the database and load the CSV:

    python load_data.py

Note: This replaces the existing records table with the CSV contents.

## Run the Application

    streamlit run main.py

Open the local URL shown in the terminal, usually http://localhost:8501.

Register an account and log in to access the application.

## Update Dataset

    python fetch_data.py
    python load_data.py

The data source is:
https://api.github.com/orgs/python/repos

## Run Tests

    python -m unittest discover -s tests -v

## Project Structure

    CST1510_CW2/
    ├── app_model/
    ├── DATA/
    ├── pages/
    ├── tests/
    ├── fetch_data.py
    ├── load_data.py
    ├── main.py
    ├── requirements.txt
    └── README.md

## Security
Passwords are hashed using bcrypt. Parameterised SQL queries are used for database operations. Private database, user and secrets files are excluded through .gitignore.
