# News Sentiment Analysis Dashboard

An automated news sentiment analysis application that collects recent Indian news articles, analyzes their sentiment using VADER, stores the results in PostgreSQL, and presents insights through an interactive Streamlit dashboard.

The application is deployed on AWS, with an automated news-processing pipeline scheduled to run every 30 minutes.

## Project Overview

This project aims to collect and analyze news articles from Indian publishers and classify their sentiment into three categories:

- **Positive**
- **Negative**
- **Neutral**

News articles are fetched through the NewsAPI Everything endpoint. Their titles and descriptions are analyzed using VADER (Valence Aware Dictionary and sEntiment Reasoner). The resulting sentiment scores and article information are stored in PostgreSQL and displayed through a Streamlit dashboard.

## Dashboard Preview

The dashboard provides an interactive overview of Indian news sentiment, publisher activity, and individual article classifications.

### Main Dashboard

![News Sentiment Analysis Dashboard](docs/images/news-sentiment-analysis-dashboard.jpeg)

### Sentiment Analysis

![News Sentiment Bar Graph](docs/images/news-sentiment-bargraph.jpeg)

![News Sentiment Pie Chart](docs/images/news-sentiment-piechart.jpeg)

### Publisher Analysis

![News Publisher Analysis](docs/images/news-publisher-analysis.jpeg)

### Article Explorer

![News Sentiment Article Explorer](docs/images/news-sentiment-article-explorer.jpeg)


## Features

- Automated news collection using NewsAPI.
- Filtering of recent articles from Indian news publishers.
- Article validation and cleaning.
- VADER-based sentiment analysis.
- Positive, negative, and neutral classification.
- Storage of article details and sentiment scores in PostgreSQL.
- Duplicate prevention and updates using article URLs.
- Timestamped JSON output for processed articles.
- Interactive dashboard with sentiment statistics and visualizations.
- Article search and filtering by sentiment and publisher.
- Daily sentiment trend analysis.
- Automated pipeline execution using AWS services.
- Persistent dashboard hosting using systemd.

## Architecture

```mermaid
flowchart TD
    A[NewsAPI] --> B[News Fetcher]
    B --> C[Article Cleaning and Filtering]
    C --> D[VADER Sentiment Analysis]
    D --> E[PostgreSQL on Amazon RDS]
    D --> F[Timestamped JSON Results]
    E --> G[Streamlit Dashboard on Amazon EC2]

    H[Amazon EventBridge Scheduler] -->|Every 30 minutes| I[AWS Lambda]
    I --> J[AWS Systems Manager]
    J -->|Run pipeline on EC2| B
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| News collection | NewsAPI |
| Sentiment analysis | VADER |
| Data processing | Pandas |
| Database | PostgreSQL |
| Database integration | SQLAlchemy |
| Dashboard | Streamlit |
| Visualization | Plotly |
| Cloud hosting | Amazon EC2 |
| Managed database | Amazon RDS |
| Pipeline automation | Amazon EventBridge Scheduler |
| Serverless trigger | AWS Lambda |
| Remote command execution | AWS Systems Manager |
| Dashboard process management | systemd |

## Project Structure

```text
news-sentiment-analysis/
|-- config/
|   `-- __init__.py
|-- dashboard/
|   `-- app.py
|-- docs/
|   `-- images/
|       |-- news-publisher-analysis.jpeg
|       |-- news-sentiment-analysis-dashboard.jpeg
|       |-- news-sentiment-article-explorer.jpeg
|       |-- news-sentiment-bargraph.jpeg
|       `-- news-sentiment-piechart.jpeg
|-- src/
|   |-- __init__.py
|   |-- database.py
|   |-- evaluate_sentiment.py
|   |-- main.py
|   |-- news_fetcher.py
|   `-- sentiment_analyzer.py
|-- .gitignore
|-- README.md
`-- requirements.txt
```

Generated data, virtual environments, and `.env` credentials are excluded from version control.

## Sentiment Analysis Methodology

The application uses VADER to calculate positive, negative, neutral, and compound sentiment scores.

The compound score determines the final sentiment label:

| Compound score | Classification |
|---|---|
| Greater than or equal to 0.05 | Positive |
| Less than or equal to -0.05 | Negative |
| Between -0.05 and 0.05 | Neutral |

Both the article title and description are combined before analysis.

## Dashboard

The Streamlit dashboard provides an interactive view of the collected news data.

Its main sections include:

- **News Overview:** Total article count and positive, negative, and neutral article statistics.
- **Sentiment Analysis:** Visualizations of sentiment distribution.
- **News Publisher Analysis:** Comparison of news articles across publishers.
- **Daily Sentiment Trends:** Historical sentiment trends.
- **Article Explorer:** Search and filter articles by available criteria.

## AWS Deployment

The application is deployed using the following AWS services:

### Amazon EC2

Hosts the Python application and Streamlit dashboard.

The dashboard runs as a systemd service named `news-dashboard`, allowing it to continue running independently of an SSH session and restart automatically after a process failure or instance reboot.

### Amazon RDS

Hosts the PostgreSQL database used to store article information and sentiment scores.

### AWS Lambda

The Lambda function `news-sentiment-trigger` sends a pipeline execution command to the EC2 instance through AWS Systems Manager.

### Amazon EventBridge Scheduler

The schedule `news-sentiment-every-30-minutes` invokes the Lambda function every 30 minutes.

### AWS Systems Manager

Executes the news-processing pipeline remotely on the EC2 instance without requiring an interactive SSH session.

## Automated Pipeline

The automated execution sequence is:

1. EventBridge Scheduler triggers the Lambda function.
2. Lambda sends a command through AWS Systems Manager.
3. Systems Manager executes the Python pipeline on EC2.
4. NewsAPI provides recent news articles.
5. Articles are cleaned and filtered.
6. VADER calculates sentiment scores.
7. Processed results are saved as timestamped JSON files.
8. Article records and sentiment scores are inserted or updated in PostgreSQL.
9. The Streamlit dashboard reads the stored data.

A file lock is used to prevent overlapping pipeline executions.

## Local Installation and Setup

### Prerequisites

- Python 3.11 or compatible version
- PostgreSQL
- NewsAPI API key
- Git

### 1. Clone the repository

```bash
git clone https://github.com/kevinraju/news-sentiment-analysis.git
cd news-sentiment-analysis
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The evaluation script also requires scikit-learn. Install it if you intend to run the evaluation:

```bash
pip install scikit-learn
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
NEWS_API_KEY=your_newsapi_key

DB_HOST=localhost
DB_PORT=5432
DB_NAME=news_sentiment_db
DB_USER=postgres
DB_PASSWORD=your_database_password
```

Replace the example values with your own credentials.

**Never commit your `.env` file or expose API keys and database passwords.**

### 5. Create database tables

Ensure PostgreSQL is running and the database exists, then execute:

```bash
python -m src.database
```

### 6. Run the news sentiment pipeline

```bash
python -m src.main
```

### 7. Launch the dashboard

```bash
python -m streamlit run dashboard/app.py
```

The dashboard will normally be available at:

```text
http://localhost:8501
```

## Evaluation

The project includes an evaluation script that compares VADER predictions with manually assigned labels.

Run:

```bash
python -m src.evaluate_sentiment
```

The evaluation reads:

```text
data/raw/event_impact_labeled.csv
```

It reports:

- Number of manually labelled articles.
- Overall classification accuracy.
- Confusion matrix.
- Classification report.

In one evaluation using 53 manually labelled articles, VADER achieved 28.30% accuracy (15 correct predictions).

This result highlights the limitations of general-purpose lexicon-based sentiment analysis when applied to news and real-world event impact. The current implementation is an experimental baseline, not a financial or event-impact prediction system.

## Limitations

- NewsAPI Developer plan results may have a 24-hour publication delay.
- VADER may misinterpret financial terminology, context, sarcasm, and complex news events.
- Sentiment classification does not establish the actual economic or social impact of an event.
- Dashboard access is restricted through an EC2 security-group IP allowlist; the current deployment uses HTTP rather than HTTPS.
- News availability and API request limits depend on the NewsAPI subscription.

## Future Improvements

- Improve sentiment classification using domain-specific NLP models.
- Expand and improve the manually labelled evaluation dataset.
- Compare VADER with transformer-based sentiment models.
- Add more detailed historical analysis and reporting.
- Introduce authenticated HTTPS dashboard access.
- Add automated failure notifications and pipeline monitoring.
- Improve data quality and handling of duplicate or incomplete news articles.

## Disclaimer

This project is developed for educational and experimental purposes. Sentiment classifications are automated estimates and should not be treated as verified assessments of news impact or as financial advice.
