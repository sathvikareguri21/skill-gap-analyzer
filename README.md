# Skill Gap Analyzer 2.0

## Project Overview
Skill Gap Analyzer is a web-based application that helps users compare their existing skills with the skills required for different job roles. It identifies missing skills and provides learning suggestions to support career development.

## Features
- Manual skill analysis
- Support for 40 job roles
- Skill matching percentage
- Identification of missing skills
- Learning suggestions
- Resume PDF analysis
- User registration and login
- Password hashing
- Analysis history using SQLite
- Dashboard with summary metrics
- Learning roadmap
- Skill match bar chart
- Career recommendations

## Technologies Used
- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Chart.js
- PyPDF2

## Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/sathvikareguri21/skill-gap-analyzer.git
   ```

2. Open the project folder:

   ```bash
   cd skill-gap-analyzer
   ```

3. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:

   ```bash
   python app.py
   ```

5. Open your browser and visit:

   `http://127.0.0.1:5000`

## Project Structure

```text
skill-gap-analyzer/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── index.html
│   ├── result.html
│   ├── dashboard.html
│   ├── resume.html
│   ├── resume_result.html
│   ├── roadmap.html
│   ├── recommend.html
│   ├── register.html
│   ├── login.html
│   └── final.html
│
└── static/
    └── style.css
```

## Project Status
Version 2.0 – Completed

## Author
Sathwika Reguri
