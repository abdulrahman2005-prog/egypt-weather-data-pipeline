# Egypt Weather Data Pipeline 🌦️

An end-to-end data engineering project that collects historical weather data for Cairo, processes and transforms it, stores it in Snowflake, and visualizes daily weather insights through a Streamlit dashboard.

## 📌 Project Overview

This project demonstrates a modern data engineering workflow using Python, Apache Airflow, Snowflake, dbt, and Streamlit.

The pipeline extracts historical weather data from the Open-Meteo API, loads it into Snowflake, transforms raw data into analytical models using dbt, and presents the results through an interactive dashboard.

## 🏗️ Architecture

```text
Open-Meteo API
      |
      v
Python Data Extraction
      |
      v
Raw CSV Data
      |
      v
Apache Airflow
      |
      v
Snowflake Staging Table
      |
      v
Snowflake Raw Table
      |
      v
dbt Transformations
      |
      v
Daily Weather Mart
      |
      v
Streamlit Dashboard
```

## 🛠️ Tech Stack

- Python – Data extraction and loading
- Open-Meteo API – Historical weather data source
- Apache Airflow – Workflow orchestration
- Snowflake – Cloud data warehouse
- dbt – Data transformation and testing
- SQL – Data modeling and analytical queries
- Streamlit – Interactive data visualization
- Docker & Astro CLI – Local Airflow development environment
- Git & GitHub – Version control

## ⚙️ Pipeline Workflow

### 1. Data Extraction

Python retrieves historical weather data from the Open-Meteo Archive API.

Weather variables include:

- Temperature
- Relative humidity
- Rain
- Wind speed

The extracted data is saved as a CSV file for further processing.

### 2. Data Loading

The Python loading script:

- Reads the extracted CSV file
- Connects to Snowflake
- Loads data into a staging table
- Uses a SQL MERGE operation to update existing records and insert new records

### 3. Data Transformation

dbt transforms the raw weather data into analytical models.

The project includes:

- Staging model: `stg_cairo_weather`
- Daily mart: `mart_cairo_weather_daily`

The daily mart provides aggregated weather data for analysis and visualization.

### 4. Orchestration

Apache Airflow orchestrates the pipeline through the DAG:

`egypt_weather_pipeline`

The workflow runs daily at 6:00 AM Cairo time.

The task sequence is:

- `extract_weather`
- `load_to_snowflake`
- `run_dbt`

### 5. Dashboard

A Streamlit dashboard visualizes daily weather insights from the Snowflake analytical mart.

## 📂 Project Structure

```text
egypt-weather-data-pipeline/
│
├── airflow/
│   ├── dags/
│   │   ├── dashboard/
│   │   │   └── app.py
│   │   └── weather_pipeline.py
│   │
│   ├── include/
│   │   ├── extraction/
│   │   │   └── extract_weather.py
│   │   ├── load_to_snowflake.py
│   │   └── weather_analytics/
│   │
│   ├── Dockerfile
│   └── requirements.txt
│
├── src/
│   └── extraction/
│       └── extract_weather.py
│
├── weather_analytics/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   └── dbt_project.yml
│
└── .gitignore
```

## 🚀 Getting Started

### Prerequisites

Make sure you have the following installed:

- Python
- Docker Desktop
- Astro CLI
- A Snowflake account

### 1. Clone the Repository

```bash
git clone https://github.com/abdulrahman2005-prog/egypt-weather-data-pipeline.git
cd egypt-weather-data-pipeline
```

### 2. Configure Snowflake Credentials

Configure your Snowflake connection and required environment variables locally.

The Snowflake password is read from the environment variable:

`SNOWFLAKE_PASSWORD`

Do not commit passwords, tokens, `.env` files, or personal credential files to GitHub.

### 3. Start Airflow

From the project root:

```bash
cd airflow
astro dev start
```

Open the Airflow UI:

[http://localhost:12411](http://localhost:12411)

### 4. Run the Pipeline

In the Airflow UI:

1. Find `egypt_weather_pipeline`.
2. Enable the DAG.
3. Trigger a run.
4. Monitor the task execution.

## 📊 Dashboard

The project includes a Streamlit dashboard that reads analytical data from Snowflake.

**Live Dashboard:** [Cairo Weather Insights](https://cairo-weather-insights.streamlit.app/)

To run the dashboard locally, install its required dependencies and launch the app:

```bash
streamlit run airflow/dags/dashboard/app.py
```

Make sure the Snowflake connection settings are configured before running the dashboard.

## 🔐 Security

Sensitive configuration files and local development artifacts are excluded through `.gitignore`.

Never commit:

- Snowflake passwords
- API credentials or tokens
- `.env` files
- `profiles.yml`
- Streamlit secrets
- Local raw data or logs

## 🎯 Project Goals

This project was built to practice and demonstrate:

- Building an end-to-end data pipeline
- Working with external APIs
- Data ingestion into a cloud data warehouse
- Workflow orchestration with Airflow
- Data transformation with dbt
- Analytical data modeling
- Building data visualization dashboards

## 👨‍💻 Author

Abdulrahman

Computer Science Student | Aspiring Data Engineer

GitHub: [abdulrahman2005-prog](https://github.com/abdulrahman2005-prog)