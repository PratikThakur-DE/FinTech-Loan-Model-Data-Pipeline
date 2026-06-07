# FinTech Loan Model Data Pipeline

## Project Overview
This project demonstrates a data pipeline for downloading loan eligibility datasets from Kaggle and storing them in a PostgreSQL database. It is designed to help FinTech companies assess creditworthiness by managing and analyzing data.

The pipeline includes:
- Downloading datasets from Kaggle using the Kaggle API.
- Storing the data in a PostgreSQL database for further processing.

Both services (PostgreSQL database and the Python application) are Dockerized for portability and ease of deployment.

## Project Structure
```
Fintech_Loan_Model/
│
├── data/
│ ├── loan_train.csv        # Downloaded Kaggle dataset
│ ├── loan_test.csv         # Test dataset
│ │
├── src/
| | ├── init__.py           # Marks src as a Python package  
│ │ ├── db_connection.py    # Database connection configurations
│ │ ├── db_utils.py         # Script to handle processing data and db operations
| | ├── download_data.py    # Script to download data from Kaggle
| | └── log_info.py         # Logs folder initializing and modifications
│ │
├── test/
| | ├── __init__.py         # Marks src as a Python package  
│ │ └── test_db_utils.py    # Unit tests for database-related utilities
| |
├── main.py                 # Main script to run data pipeline
├── requirements.txt        # List of dependencies
├── Dockerfile              # Dockerfile for containerizing the application
├── docker-compose.yml      # Docker Compose file for multi-container setup
├── .gitignore              # List of files/folders to ignore in Git version control
└── README.md               # Project documentation
```

---

## Requirements
- **Docker**: [Install Docker](https://docs.docker.com/get-docker/)
- **Docker Compose**: [Install Docker Compose](https://docs.docker.com/compose/install/)
- **Kaggle API credentials**: [Get Kaggle API keys](https://www.kaggle.com/docs/api)

---

## Installation

You have two ways to run this project:

1. **Build from GitHub (local build)**
2. **Pull from Docker Hub (pre-built image)**

### 1. Installation from GitHub (Local Build)

This method involves cloning the repository and building the Docker images locally.

#### Steps:

#### 1.1 Clone the Repository:
```bash
git clone https://github.com/TuringCollegeSubmissions/pthaku-DE2v2.3.5.git
cd pthaku-DE2v2.3.5.git
```

#### 1.2 Set Up Environment Variables:
Create a .env file in the root of the project with the following content:
```plaintext
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_key
DB_HOST=db
DB_PORT=5432
DB_NAME=fintech_db
DB_USER=user
DB_PASSWORD=password
```
Replace the placeholder values with your actual credentials.

#### 1.3 Build and Run the Containers:
```
docker-compose up --build
```

This command will:

- Build the Python application from the Dockerfile.
- Pull and start the PostgreSQL container.
- Run the application that downloads datasets from Kaggle and stores them in the database.

#### 1.4 Access the Database (Optional):
```docker exec -it <container_name> psql -U <db_user> -d <db_name>```

Once inside the PostgreSQL prompt, you can run SQL commands, for example:
```SELECT * FROM loan_train LIMIT 10;``

### 2. Installation from Docker Hub (Pre-built Image)
If you prefer not to build the image locally, you can pull the pre-built image from Docker Hub.

#### 2.1 Set Up Environment Variables:
Create a .env file in the root of the project folder with the following content:
```plaintext
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_key
DB_HOST=db
DB_PORT=5432
DB_NAME=fintech_db
DB_USER=user
DB_PASSWORD=password
```
Replace the placeholder values with your actual credentials.

#### 2.2 Setup Docker Compose:
Create a file named ```docker-compose.yml``` in the same folder as the .env file and ensure it looks like this:

```yaml
version: '3.8'

services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
    volumes:
      - pgdata:/var/lib/postgresql/data

  app:
    image: pratikthakur08/fintech_loan_model
    container_name: fintech_loan_model
    depends_on:
      - db
    environment:
      DB_HOST: ${DB_HOST}
      DB_NAME: ${DB_NAME}
      DB_USER: ${DB_USER}
      DB_PASSWORD: ${DB_PASSWORD}
      DB_PORT: ${DB_PORT}
    command: python main.py

volumes:
  pgdata:
```

### 2.3 Run the Docker Containers:
Make sure you have added the `docker-compose.yml` file as specified in the README.md 
Then, to start the application and its services, run:
```docker-compose up -d```

#### 2.4 Access the Database (Optional):
To access PostgreSQL in this setup, run:
```docker exec -it <container_name> psql -U <db_user> -d <db_name>```

### Troubleshooting
Common Issues:
- Kaggle API Authentication Failure: Ensure that your KAGGLE_USERNAME and KAGGLE_KEY in the .env file are correct.
- Database Connection Failure: Double-check that the PostgreSQL environment variables (DB_HOST, DB_USER, DB_PASSWORD, etc.) are set correctly.

## Suggestions for Improvement
1. **Configuration Management**: Consider using tools like `Pydantic` or `ConfigParser` for better management of environment variables.
2. **Documentation Enhancements**: Expand documentation to include setup instructions and usage examples.
3. **Data Validation**: Implement data validation checks after downloading datasets to ensure data quality.
4. **Automated Data Pipeline**: Integrate scheduling tools like Apache Airflow to automate data download and processing tasks.
5. **Scalability Considerations**: Use more robust database solutions and consider orchestration tools like Kubernetes.


## Authors
* **Pratik Thakur**
