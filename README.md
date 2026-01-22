# Weather Station Dashboard

A real time weather monitoring dashboard that collects, processes, and visualizes sensor data from remote weather stations. This project demonstrates end to end data ingestion, backend services, and analytics driven visualization using a lightweight and scalable architecture.

## Overview

The Weather Station Dashboard ingests time series sensor data from external sources, stores it in a structured database, and exposes it through a backend API for visualization and analysis. The system is designed to support frequent updates, reliable data parsing, and clear presentation of trends over time.

This project focuses on building a practical data pipeline that mirrors real world monitoring systems used in environmental science, infrastructure, and IoT applications.

## Tech Stack

- **Backend:** Python, Flask  
- **Database:** MySQL  
- **Data Processing:** Pandas, SQL  
- **Visualization:** Plotly  
- **Data Format:** JSON, NDJSON  
- **Tools:** Git, environment based configuration  

## Features

- Automated ingestion of weather station data  
- Parsing and validation of structured and semi structured data  
- Relational database schema optimized for time series queries  
- REST API for querying historical and recent observations  
- Interactive dashboard with trend visualizations  
- Configurable refresh intervals

  ## Data Collected

Typical data points include:

- Temperature  
- Humidity  
- Wind speed and direction  
- Atmospheric pressure  
- Timestamped sensor readings  

The system is designed to be extensible to additional sensors or stations.

## Getting Started

### Prerequisites

- Python 3.9 or higher  
- MySQL  
- Git

## Dashboard Functionality

The dashboard provides:

- Time series plots for key weather metrics  
- Recent observation summaries  
- Interactive filtering by date range  
- Automatically updating visualizations  

## What I Learned

- Designing data pipelines for continuous ingestion  
- Modeling time series data in a relational database  
- Writing efficient SQL queries for trend analysis  
- Building REST APIs to support visualization layers  
- Handling real world data formats and edge cases  

## Future Improvements

- Support for multiple weather stations  
- Authentication for ingestion endpoints  
- Data quality checks and alerting  
- Deployment using Docker or cloud infrastructure  

## Author

**Sarah Weaver**  
Master’s in Data Science  
