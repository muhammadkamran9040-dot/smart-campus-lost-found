# Smart Campus Lost and Found Management System

A desktop application that helps students and staff report and recover lost items on campus.

## Features
- Report lost and found items
- Search by name, category, location or description
- Smart matching between lost and found reports (text similarity score)
- Mark items as returned, or delete reports
- Data saved in a local SQLite database

## Technologies
Python 3, Tkinter, SQLite, difflib (no extra packages needed)

## How to run
    python main.py

On Linux you may need: `sudo apt install python3-tk`

## Project structure
- `main.py`: user interface
- `database.py`: storage and matching logic
