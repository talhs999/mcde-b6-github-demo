# Project 4: ETL with Python with SQL Server

Name: TALHA KHAN
Roll No: 873676

This is the same ETL project (world's largest banks) redone with
**SQL Server** instead of sqlite3.

## What the project does

1. **Extract** - Takes the "By market capitalization" table of the
   world's largest banks from the Wikipedia page (archived version)
   using requests + BeautifulSoup + pandas.
2. **Transform** - Reads exchange rates from `input/exchange_rate.csv`
   and adds three new columns: market cap in GBP, EUR and INR billions.
3. **Load to CSV** - Saves the final data to `output/Largest_banks_data.csv`.
4. **Load to SQL Server** - Connects with pyodbc, creates the `BanksDB`
   database if it does not exist, creates the `Largest_banks` table
   and inserts all rows.
5. **Queries** - Runs verification queries on SQL Server:
   all data, average GBP market cap, and top 5 banks (`TOP 5`).
6. **Logging** - Every step is written to `logs/code_log.txt`.

## How to run

1. Install SQL Server (Express edition is fine) and SSMS.
2. Install "ODBC Driver 17 for SQL Server".
3. Install Python packages:

   ```
   pip install -r requirements.txt
   ```

4. Open `etl_sqlserver.py` and set `SERVER` to your SQL Server name
   (the name shown on the SSMS login screen, for example
   `localhost\SQLEXPRESS`).
5. Run:

   ```
   python etl_sqlserver.py
   ```

6. Open SSMS, refresh Databases, and check `BanksDB > Tables >
   dbo.Largest_banks`. Run `SELECT * FROM Largest_banks` to see the data.

## Files

- `etl_sqlserver.py` - main ETL code
- `input/exchange_rate.csv` - exchange rates (EUR, GBP, INR)
- `output/Largest_banks_data.csv` - final transformed data
- `logs/code_log.txt` - log of every ETL step
- `requirements.txt` - Python packages needed
