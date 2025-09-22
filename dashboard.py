import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(page_title="SuperStore", page_icon=":bar_chart:", layout="wide")

st.title(":bar_chart: SuperStore Dashboard")
st.markdown('<style>div.block-container{padding-top:2.5rem;}</style>', unsafe_allow_html=True)

fl = st.file_uploader(":file_folder: Upload a file", type=['csv','xlsx','xls','json','txt'])
if fl is not None : 
    filename = fl.name
    st.write(filename)
    df = pd.read_csv(filename , encoding = 'ISO-8859-1')
else: 
    os.chdir(r"E:\streamlit")
    df = pd.read_excel("superstore.xls")


col1, col2 = st.columns((2))
df["Order Date"]  = pd.to_datetime(df["Order Date"])

#getting the min and max date 

startDate = pd.to_datetime(df["Order Date"]).min()
endDate = pd.to_datetime(df["Order Date"]).max()

with col1:
    date1 = pd.to_datetime(st.date_input("Start Date", startDate))
with col2:
    date2 = pd.to_datetime(st.date_input("End Date", endDate))

df = df[(df["Order Date"] >= date1) & (df["Order Date"] <= date2)].copy()

st.sidebar.header("Please Filter Here: ")
region = st.sidebar.multiselect("Pick the Region: ", df["Region"].unique())

if not region: 
    df2 = df.copy()
else:
    df2 = df[df["Region"].isin(region)]

#create for State 
state = st.sidebar.multiselect("Pick the State: ", df2["State"].unique())
if not state: 
    df3 = df2.copy()
else:
    df3 = df2[df2["State"].isin(state)]

#create for city 

city = st.sidebar.multiselect("Pick the City: ", df3["City"].unique())

#Filter the data based on the region , state and city 

if not region and not state and not city:
    filter_df = df
elif not state and not city:
    filter_df = df[df["Region"].isin(region)]
elif not region and not state:
    filter_df = df3[df3["State"].isin(state)]
elif state and city:
    filter_df = df3[df3["State"].isin(state) & df3["City"].isin(city)]
elif region and city:
    filter_df = df3[df3["Region"].isin(region) & df3["City"].isin(city)]
elif region and state:
    filter_df = df3[df3["State"].isin(region) & df3["State"].isin(state)]
elif city:
    filter_df = df3[df3["City"].isin(city)]
else: 
    filter_df = df3[df3["Region"].isin(region) & df3["State"].isin(state) & df3["City"].isin(city)]

category_df = filter_df.groupby(by = ["Category"], as_index = False)["Sales"].sum()

with col1:
    st.subheader("Category wise sales")
    fig = px.bar(category_df , x = "Category", y = "Sales", text = ['${:,.2f}'.format(x) for x in category_df["Sales"]],
                 template = "seaborn")
    fig.update_traces(textposition = "outside", marker_color = "indianred")
    st.plotly_chart(fig, use_container_width=True, height = 200)

with col2: 
    st.subheader("Region wise sales")
    fig = px.pie(filter_df, values ="Sales", names = "Region", hole = 0.5, template = "seaborn")
    fig.update_traces(text = filter_df["Region"], textposition = "outside", textinfo = "percent+label")
    st.plotly_chart(fig, use_container_width=True, height = 200)