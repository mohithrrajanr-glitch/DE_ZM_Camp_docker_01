#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd


# In[2]:


import os
print(os.getcwd())


# In[3]:


pd.__file__


# In[4]:

year =2021
month =1
prefix ='https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'
url=f'{prefix}/yellow_tripdata_{year}-{month:02d}.csv.gz'
df=pd.read_csv(
    url
)
df.head()


# In[5]:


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
df=pd.read_csv(
    url,
    dtype=dtype,
    parse_dates=parse_dates
)
df.head()


# In[6]:


df.dtypes


# In[12]:


df.shape
print(len(df))
print(df.shape[0])


# In[1]:


import pyspark as ps


# In[2]:


ps.__file__


# In[19]:


import requests
prefix ='https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'
url=f'{prefix}/yellow_tripdata_2021-01.csv.gz'


# In[20]:


response =requests.get(url)


# In[1]:


import requests
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("Taxi").getOrCreate()

print(

    spark.sparkContext._jvm.java.lang.System.getProperty("java.version")

)

prefix ='https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow'
url=f'{prefix}/yellow_tripdata_2021-01.csv.gz'
response =requests.get(url)

if response.status_code == 200:
    print("Download successful")
    print(type(response.content))
    with open("yellow_tripdata_2021-01.csv.gz","wb") as f:
        f.write(response.content)
    df =spark.read.csv("yellow_tripdata_2021-01.csv.gz",header=True,inferSchema=True)
    df.show(5)
else:
    print("Download failed")


# In[8]:


import os
print(os.getcwd())
print(os.path.exists("yellow_tripdata_2021-01.csv.gz"))


# In[13]:


get_ipython().system('uv add sqlalchemy')


# In[14]:


from sqlalchemy import create_engine
engine =create_engine('postgresql://root:root@localhost:5432/ny_taxi')


# In[9]:


get_ipython().system('uv add psycopg2')


# In[15]:


get_ipython().system('docker ps')


# In[17]:


get_ipython().system('docker run -d    --name ny_taxi_postgres    -e POSTGRES_USER="root"    -e POSTGRES_PASSWORD="root"    -e POSTGRES_DB="ny_taxi"    -v ny_taxi_postgres_data:/var/lib/postgresql    -p 5432:5432    postgres:18')


# In[16]:


get_ipython().system('docker rm ny_taxi_postgres')


# In[ ]:





# In[11]:


import os

print(os.getcwd())


# In[18]:


print("hello")


# In[19]:


from sqlalchemy import create_engine, text

engine = create_engine(
    "postgresql://root:root@localhost:5432/ny_taxi"
)

with engine.connect() as connection:
    print(connection.execute(text("SELECT current_database()")).scalar())


# In[21]:


from sqlalchemy import create_engine
engine =create_engine('postgresql://root:root@localhost:5432/ny_taxi')
print(engine.url)


# In[22]:


from sqlalchemy import text

with engine.connect() as connection:
    print(connection.execute(text("SELECT current_database()")).scalar())
    print(connection.execute(text("SELECT current_schema()")).scalar())


# In[20]:


print(pd.io.sql.get_schema(df,name='yellow_taxi_data',con=engine))


# In[21]:


print(
    df.head(0).to_sql(
        name="yellow_taxi_data",
        con=engine,
        if_exists="replace",
        index=False
    )
)


# In[23]:


from sqlalchemy import text

with engine.begin() as conn:
    print(conn.execute(text("SELECT COUNT(*) from yellow_taxi_data;")).scalar())



# In[24]:


df_iter=pd.read_csv(
    url,
    dtype=dtype,
    parse_dates=parse_dates,
    chunksize =100000
)


# In[18]:


get_ipython().system('uv add tqdm')


# In[39]:


from tqdm.auto import tqdm


# In[ ]:


import math
from tqdm.auto import tqdm

total_rows =len(df)
chunk_size =100_000
total_chunks =math.ceil(total_rows/chunk_size)

for df_chunks in tqdm(df_iter,total=total_chunks):
    df_chunks.to_sql(
        name="yellow_taxi_data",
        con=engine,
        if_exists="append",
        index=False,
        chunksize=chunk_size
    )


# In[40]:


import math
from tqdm.auto import tqdm

total_rows = 1_369_765
chunk_size = 100_000
total_chunks = math.ceil(total_rows / chunk_size)

for df_chunk in tqdm(df_iter, total=total_chunks):
    df_chunk.to_sql(
        name="yellow_taxi_data",
        con=engine,
        if_exists="append",
        index=False,
        chunksize =100_000
    )



# In[33]:


from sqlalchemy import text
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE yellow_taxi_data;"))


# In[36]:


df=next(df_iter)
df.head(10)


# In[ ]:





# In[ ]:




