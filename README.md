# Data Engineering Prep (`DE_Prep`)

![DE Pipeline CI](https://github.com)
![Python](https://shields.io)
![PostgreSQL](https://shields.io)
![Pandas](https://shields.io)
![Pytest](https://shields.io)
![GitHub Actions](https://shields.io)

A 4-week, hands-on data engineering portfolio project focused on building resilient ETL pipelines, relational data models, automated post-load SQL quality gates, and continuous integration workflows using real-time Norwegian public transit data (**Entur GraphQL API**).

---

## Architecture Overview

The end-to-end pipeline extracts live departure telemetry for Norwegian transit stops, standardizes and cleans nested payloads with Pandas, archives raw snapshots to Parquet, loads structured records into PostgreSQL, and enforces automated post-load SQL assertions before marking a run successful.

```mermaid
flowchart LR
    A[Entur GraphQL API] --> B[Extract<br/>Python Requests]
    B --> C[Transform<br/>Pandas Cleaning & Delay Calc]
    C --> D[(Parquet Archive<br/>Local Snapshots)]
    C --> E[(PostgreSQL<br/>live_departures)]
    E --> F{Post-Load SQL<br/>Quality Gate}
    F -->|All Checks Pass| G([Pipeline Success])
    F -->|Assertion Fails| H([Halt & Raise Error])
```

# Data science and climate change: 
 My interests is in environmental pollution, marine and wildlife data engineering. Focus on mastering core data engineering fundamentals first (this repo), then familiarize with spatial-temporal data tools and domain-specific portfolio projects (a different repo)
- Tackling climate change with data science and AI (Published in 2023 by The Alan Turing Institute UK)
  - Link to the [white paper PDF](https://www.turing.ac.uk/sites/default/files/2023-03/turing_asg_whitepaper_climatechange_0.pdf)
  - Link to [The Alan Turing Institute UK] (https://www.turing.ac.uk)
- I came across an online publication site called "ProPublica". Their mission was stated as:
“To expose abuses of power and betrayals of the public trust by government, business, and other institutions, using the moral force of investigative journalism to spur reform through the sustained spotlighting of wrongdoing.”
  - To be honest, I was probably targeted by the algolrithm. The article that was presented to me by this site was about PFOS and PFAS (They fall under "Forever Chemicals" that will stay in the organism's body, forever). The article is about a whistleblower at 3M in the 90s (3M invented PFOS), she was tasked to find out if humans are affected by PFOS. The results were shocking (YES, PFOS is indeed in our blood) but she was not able to proceed with the kind of impact that could change the outcome. She was interviewed extensively in this article, together with her boss who had to take an early 'retirement' when she told him the results. 3M had already done this check in the 70s but kept it a secret because they want to proceed to produce this chemical. PFOS was and is still used to so many things in our daily life. One funny fact is that when they tested blood samples from a group of indegenious people living deep in the rural with no contact with the modern world, their blood does not contain PFOS. That was the sample she was looking for the whole time, as a controlled baseline of the study. The site contains an audio recording of the interview, it is 46 minutes long. Link to the [article with audio recording] (https://www.propublica.org/article/3m-forever-chemicals-pfas-pfos-inside-story)

### Tools/Python packages
- pandas, Rainbow CSV, sql-in-python-highlighter, duckdb, requests, python-dotenv, sqlalchemy, psycopg2-binary
