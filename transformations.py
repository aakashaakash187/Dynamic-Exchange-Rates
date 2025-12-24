from DataTransformationUtil import DataTransformationUtil
from ZohoAnalytics import ZohoAnalytics
import pandas as pd
import requests

class DataTransformation:
    def __init__(self, za: ZohoAnalytics):
        self.za = za
        self.dt = DataTransformationUtil(self.za)
        self.log = self.za.context.log

    def process_data(self):
        url = "https://www.alphavantage.co/query/"
        currency_pairs = {
            'GBPINR': {'from': 'GBP', 'to': 'INR'},
            'INRUSD': {'from': 'INR', 'to': 'USD'},
            'AEDUSD': {'from': 'AED', 'to': 'USD'}
        }

        all_rows = []

        for symbol, currencies in currency_pairs.items():
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': symbol,
                'apikey': 'C0LCUEM6QNB1ZF41'
            }

            response = requests.get(url, params=params)
            self.log.INFO(f"{symbol} ? Status Code: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                if "Time Series (Daily)" in data:
                    time_series = data["Time Series (Daily)"]
                    for date, values in time_series.items():
                        all_rows.append([
                            date,
                            currencies['from'],
                            currencies['to'],
                            values.get('1. open'),
                            values.get('2. high'),
                            values.get('3. low'),
                            values.get('4. close'),
                            values.get('5. volume')
                        ])
                else:
                    self.log.INFO(f"{symbol} ? API did not return 'Time Series (Daily)' data.")
            else:
                self.log.INFO(f"{symbol} ? API request failed with status code {response.status_code}.")

        if all_rows:
            df = pd.DataFrame(all_rows, columns=["Date", "From Currency", "To Currency", "Open", "High", "Low", "Close", "Volume"])
            self.log.INFO(df)
            self.dt.upload_tabledata_from_DataFrame("Daily Exchange Rate Data1", df, {"importType": "truncateadd"})
            self.log.INFO("Data upload completed.")
        else:
            self.log.INFO("No data to upload.")
