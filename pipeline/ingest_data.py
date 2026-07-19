#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import os
from tqdm.auto import tqdm
import math
from sqlalchemy import create_engine,text




dtype ={
	"VendorID": "Int64",
	"passenger_count": "Int64",
	"trip_distance": "float64",
	"RatecodeID": "Int64",
	"store_and_fwd_flag": "string",
	"PULocationID": "Int64",
	"DOLocationID": "Int64",
	"payment_type": "Int64",
	"fare_amount": "float64",
	"extra": "float64",
	"mta_tax": "float64",
	"tip_amount": "float64",
	"tolls_amount": "float64",
	"improvement_surcharge": "float64",
	"total_amount": "float64",
	"congestion_surcharge": "float64"

}

parse_dates=[
	"tpep_pickup_datetime",
	"tpep_dropoff_datetime"

    ]

def ingest_data(
        url:str,
        engine,
        target_table:str,
        chunksize:int =100_000,
        
)->None:
   df_raw=pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        
    )
   df_iter=pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        chunksize =chunksize,
        iterator=True
    )
   first_chunk =next(df_iter)
   first_chunk.head(0).to_sql(
        name=target_table,
        con=engine,
        if_exists="replace",
        index=False,
    )
   print(f"target_table:{target_table} created")
   first_chunk.to_sql(
        name=target_table,
        con=engine,
        if_exists="append",
        index=False,
        chunksize=chunksize
    )
   print(f"first chuck inserted to target_table:"
         f"{len(first_chunk):,} rows to {target_table} ")
   total_rows =len(df_raw)
   total_chunks =math.ceil(total_rows/chunksize)
   print(f"total rows:{total_rows} and total_chunks:{total_chunks}")
   for df_chunk in tqdm(df_iter,total=total_chunks):
       df_chunk.to_sql(
          name=target_table,
          con=engine,
          if_exists="append",
          index=False,
          chunksize=chunksize
        )
       tqdm.write (f"inserted chunk: {len(df_chunk)}")
   print (f"done inserting to :{target_table}")

def run():
    year =2021
    month =1
    pg_user ='root'
    pg_user_pw ='root'
    pg_host ='localhost'
    pg_port =5432
    pg_db='ny_taxi'
    #pg_mount='/var/lib/postgresql'
    chunksize =100_000
    target_table='yellow_taxi_data'

    url_prefix ='https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'
    url=f'{url_prefix}/yellow_tripdata_{year}-{month:02d}.csv.gz'
    engine =create_engine(f'postgresql://{pg_user}:{pg_user_pw}@{pg_host}:{pg_port}/{pg_db}')
    with engine.connect() as connection:
        print(connection.execute(text("SELECT current_database()")).scalar())
        print(connection.execute(text("SELECT current_schema()")).scalar())
    ingest_data(url,engine,target_table,chunksize)

if __name__=='__main__':
    run()

