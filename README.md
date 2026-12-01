# Summary
 My interests is in marine and wildlife data engineering. Focus on mastering core data engineering fundamentals first (this repo), then familiarize with spatial-temporal data tools and domain-specific portfolio projects (a different repo)
- Contents:
  - Exercises to prepare for data engineering online class starting in January 2027.
  - Sharing some reads about climate change
- Index:
  - [Weekly summary (4 weeks total)](#weekly-summary)
  - [Daily tasks for each week](#daily-tasks)
  - [Read about data science and climate change](#data-science-and-climate-change)

# Weekly summary
### Week 1	JavaScript-to-Python Translation	
- Write a clean Python script that fetches JSON from a Norwegian API and saves it to a CSV.
- Data: Entur.NO's GraphQL, MET.NO's API
- Tools used: Python (Packages: Requests, CSV, Pandas)
### Week 2	SQL & Relational Thinking
- Solve 15 intermediate SQL challenges (JOINs, GROUP BY, CTEs, and Window Functions).
- Tools: SQLBolt
### Week 3	Docker & Command Line Basics	
- Run a local PostgreSQL database inside a Docker container and connect to it via Python.
### Week 4	Mini-Pipeline & Setup	
- Combine Weeks 1–3 into one GitHub repo and complete Zoomcamp environment setup.

# Daily tasks
### Week 1 - Day 1
- Setup & Core Syntax: Create a virtual environment and write a basic loop script.
- pip, venv, looping
### Week 1 - Day 2
- Lists & Dictionaries: Transform a list of JSON-like records using list comprehensions.
- JSON to Python list
### Week 1 - Day 3
- Safe Dict Access & File I/O: Handle missing JSON keys safely and write rows to a CSV file.
- .get(), to_csv
### Week 1 - Day 4
- Fetching API and GraphQL Data: Pull live Norwegian weather data from the MET Norway API and Entur GraphQL.
- [Entur GraphQL (Journey PLanner)](https://developer.entur.no/apis/graphql/journey-planner), [MET.NO API](https://api.met.no/weatherapi/locationforecast/2.0/documentation/)
### Week 1 - Day 5
- Intro to pandas: Load the API response into a pandas DataFrame, filter, and export.
- pd data frames
### Week 2 - Day 1
- Filtering, Sorting & Aggregations: Complete SQLBolt Lessons 1–6 & group Kløfta departures by train line.
- [Online SQL practice platform(SQLBolt)](https://sqlbolt.com)
- duckdb
### Week 2 - Day 2
- Relational JOINs (INNER, LEFT, and Self-Joins)
- IS NULL, aggregate functions - Docs: [MySQL](https://dev.mysql.com/doc/refman/5.6/en/group-by-functions.html), [Postgres](http://www.postgresql.org/docs/9.4/static/functions-aggregate.html), [SQLite](http://www.sqlite.org/lang_aggfunc.html), [Microsoft SQL Server](https://msdn.microsoft.com/en-us/library/ms173454.aspx), order of execution
### Week 2 - Day 3
- CTEs (WITH clauses) & CASE WHEN: Refactor nested subqueries into clean CTEs and categorize delay severity.
- Bonus practice 1: [Leetcode #1193] (https://leetcode.com/problems/monthly-transactions-i/description/?envType=study-plan-v2&envId=top-sql-50)
- Bonus practice 2: [Leetcode #1934](https://leetcode.com/problems/confirmation-rate/description/?envType=study-plan-v2&envId=top-sql-50)

# Data science and climate change: 
  - Tackling climate change with data science and AI (Published in 2023 by The Alan Turing Institute UK)
    - Link to the [white paper PDF](https://www.turing.ac.uk/sites/default/files/2023-03/turing_asg_whitepaper_climatechange_0.pdf)
    - Link to [The Alan Turing Institute UK] (https://www.turing.ac.uk)

    #tools/packages
    - pandas, Rainbow CSV, sql-in-python-highlighter, duckdb, requests, python-dotenv