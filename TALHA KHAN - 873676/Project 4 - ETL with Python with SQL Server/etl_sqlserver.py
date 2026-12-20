# ETL with Python - Largest Banks data
# Same project as before, but this time database is SQL Server (not sqlite3)
from io import StringIO
import requests
from bs4 import BeautifulSoup
import pandas as pd
import pyodbc
from datetime import datetime

# ---------------------------------------------------------------
# SETTINGS - change these according to your PC
# Server name SSMS me login screen par likha hota hai
# Example: r'LAPTOP-ABC\SQLEXPRESS' ya sirf 'localhost'
SERVER = r'localhost\SQLEXPRESS'
DATABASE = 'BanksDB'
TABLE_NAME = 'Largest_banks'

# Windows login use karna hai to ye True rakho (sab se easy)
USE_WINDOWS_LOGIN = True
USERNAME = 'sa'          # sirf tab use hoga jab USE_WINDOWS_LOGIN = False
PASSWORD = 'your_password_here'
# ---------------------------------------------------------------


def log_progress(message):
    """Har step ka message log file me likhta hai"""
    with open('./logs/code_log.txt', 'a') as f:
        f.write(f'{datetime.now()}: {message}\n')
    print(message)


def extract(url, table_attribs):
    """Website se largest banks wali table nikaal kar DataFrame banata hai"""
    soup = BeautifulSoup(requests.get(url).text, 'html.parser')
    table = soup.find('span', string=table_attribs).find_next('table')
    df = pd.read_html(StringIO(str(table)))[0]

    log_progress('Data extraction complete. Initiating Transformation process')
    return df


def transform(df, csv_path):
    """Exchange rate CSV parh kar GBP, EUR, INR wale columns add karta hai"""
    exchange_rate = pd.read_csv(csv_path, index_col=0).to_dict()['Rate']

    df['MC_GBP_Billion'] = round(df['Market cap (US$ billion)'] * exchange_rate['GBP'], 2)
    df['MC_EUR_Billion'] = round(df['Market cap (US$ billion)'] * exchange_rate['EUR'], 2)
    df['MC_INR_Billion'] = round(df['Market cap (US$ billion)'] * exchange_rate['INR'], 2)

    print(df.head())
    log_progress('Data transformation complete. Initiating Loading process')
    return df


def load_to_csv(df, output_path):
    """Final DataFrame ko CSV file me save karta hai"""
    df.to_csv(output_path, index=False)
    log_progress('Data saved to CSV file')


def get_connection(database):
    """SQL Server se connection banata hai (pyodbc use karke)"""
    if USE_WINDOWS_LOGIN:
        conn_str = (
            'DRIVER={ODBC Driver 17 for SQL Server};'
            f'SERVER={SERVER};DATABASE={database};Trusted_Connection=yes;'
        )
    else:
        conn_str = (
            'DRIVER={ODBC Driver 17 for SQL Server};'
            f'SERVER={SERVER};DATABASE={database};UID={USERNAME};PWD={PASSWORD};'
        )
    return pyodbc.connect(conn_str)


def create_database():
    """Agar BanksDB database nahi bana to pehle wo banata hai"""
    # database banane ke liye pehle master database se connect karte hain
    conn = get_connection('master')
    conn.autocommit = True
    cursor = conn.cursor()
    cursor.execute(
        f"IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = '{DATABASE}') "
        f"CREATE DATABASE {DATABASE}"
    )
    conn.close()
    log_progress(f'Database {DATABASE} ready hai')


def load_to_db(df):
    """DataFrame ka data SQL Server ki table me load karta hai"""
    create_database()

    conn = get_connection(DATABASE)
    cursor = conn.cursor()

    # purani table ho to delete karke nayi banate hain (sqlite wale replace jaisa)
    cursor.execute(f"IF OBJECT_ID('{TABLE_NAME}', 'U') IS NOT NULL DROP TABLE {TABLE_NAME}")
    cursor.execute(f'''
        CREATE TABLE {TABLE_NAME} (
            [Rank] INT,
            [Bank name] NVARCHAR(100),
            [Market cap (US$ billion)] FLOAT,
            MC_GBP_Billion FLOAT,
            MC_EUR_Billion FLOAT,
            MC_INR_Billion FLOAT
        )
    ''')

    # ek ek row insert karte hain, ? ka matlab hai value baad me ayegi
    insert_query = f'INSERT INTO {TABLE_NAME} VALUES (?, ?, ?, ?, ?, ?)'
    for index, row in df.iterrows():
        cursor.execute(insert_query,
                       int(row['Rank']),
                       row['Bank name'],
                       float(row['Market cap (US$ billion)']),
                       float(row['MC_GBP_Billion']),
                       float(row['MC_EUR_Billion']),
                       float(row['MC_INR_Billion']))

    conn.commit()   # commit ke baghair data save nahi hota
    log_progress('Data loaded to SQL Server Database as a table, Executing queries')
    return conn


def run_query(query_statement, conn):
    """SQL Server par query chala kar result print karta hai"""
    cursor = conn.cursor()
    cursor.execute(query_statement)
    result = cursor.fetchall()
    for row in result:
        print(row)
    log_progress('Process Complete')
    return result


if __name__ == '__main__':
    url = 'https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks'
    output_csv_path = './output/Largest_banks_data.csv'

    log_progress('Preliminaries complete. Initiating ETL process')

    df = extract(url, 'By market capitalization')
    print('Extracted rows:', len(df))

    df = transform(df, './input/exchange_rate.csv')

    load_to_csv(df, output_csv_path)

    conn = load_to_db(df)

    print('\n--- All data from SQL Server ---')
    run_query(f'SELECT * FROM {TABLE_NAME}', conn)

    print('\n--- Average GBP market cap ---')
    run_query(f'SELECT AVG(MC_GBP_Billion) FROM {TABLE_NAME}', conn)

    print('\n--- Top 5 banks ---')
    # SQL Server me LIMIT nahi hota, TOP 5 use hota hai
    run_query(f'SELECT TOP 5 [Bank name] FROM {TABLE_NAME}', conn)

    conn.close()
    print('\nETL process complete!')
