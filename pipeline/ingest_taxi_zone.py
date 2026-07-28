#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import click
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
   click.echo(f"target_table:{target_table} created")
   first_chunk.to_sql(
        name=target_table,
        con=engine,
        if_exists="append",
        index=False,
        chunksize=chunksize
    )
   click.echo(f"first chuck inserted to target_table:"
         f"{len(first_chunk):,} rows to {target_table} ")
   total_rows =len(df_raw)
   total_chunks =math.ceil(total_rows/chunksize)
   click.echo(f"total rows:{total_rows} and total_chunks:{total_chunks}")
   for df_chunk in tqdm(df_iter,total=total_chunks):
       df_chunk.to_sql(
          name=target_table,
          con=engine,
          if_exists="append",
          index=False,
          chunksize=chunksize
        )
       tqdm.write (f"inserted chunk: {len(df_chunk)}")
   click.echo (f"done inserting to :{target_table}")

@click.command()
@click.option('--year',default=2020,help='year of the data to ingest')
@click.option('--month',default=1,help='month of the data to ingest')
@click.option('--pg_user',default='root',help='Postgres username')
@click.option('--pg_user_pw',default='root',help='Postgres password')
@click.option('--pg_host',default='localhost',help='Postgres host')
@click.option('--pg_port',default=5432,help='Postgres port')
@click.option('--pg_db',default='ny_taxi',help='Postgres database name')
@click.option('--chunksize',default=100_000,help='number of rows to insert at a time')
@click.option('--target_table',default='yellow_taxi_data',help='target table name in Postgres')

def run(
    year,month,pg_user,pg_user_pw,pg_host,pg_port,pg_db,chunksize,target_table
    ):
    url_prefix ='https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'
    url=f'{url_prefix}/yellow_tripdata_{year}-{month:02d}.csv.gz'
    target_table=f"{target_table}_{year}_{month:02d}"
    engine =create_engine(f'postgresql://{pg_user}:{pg_user_pw}@{pg_host}:{pg_port}/{pg_db}')
    with engine.connect() as connection:
        click.echo(connection.execute(text("SELECT current_database()")).scalar())
        click.echo(connection.execute(text("SELECT current_schema()")).scalar())
        ingest_data(url,engine,target_table,chunksize)


if __name__=='__main__':
    run()