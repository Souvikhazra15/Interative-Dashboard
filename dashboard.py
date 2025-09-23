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

# Data View Section
st.markdown("---")
st.subheader("📊 Data Analytics")

category_col, region_col = st.columns(2)

with category_col:
    with st.expander("📈 Category Sales Data", expanded=False):
        st.write("**Category wise sales breakdown:**")
        st.dataframe(
            category_df.style.background_gradient(cmap="Wistia"),
            use_container_width=True
        )
        csv = category_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Category Data (CSV)",
            data=csv,
            file_name='category_sales_data.csv',
            mime='text/csv',
            help="Download category sales data as CSV file"
        )

with region_col:
    with st.expander("🌍 Region Sales Data", expanded=False):
        region_summary = filter_df.groupby(by=["Region"], as_index=False)["Sales"].sum()
        st.write("**Region wise sales breakdown:**")
        st.dataframe(
            region_summary.style.background_gradient(cmap="Oranges"),
            use_container_width=True
        )
        csv = region_summary.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Region Data (CSV)",
            data=csv,
            file_name='region_sales_data.csv',
            mime='text/csv',
            help="Download region sales data as CSV file"
        )

filter_df["month_year"] = filter_df["Order Date"].dt.to_period("M")
st.subheader('📈 Time Series Analysis')

# Convert period to string for proper grouping
filter_df["month_year_str"] = filter_df["month_year"].dt.strftime("%Y-%m")
linechart = filter_df.groupby("month_year_str")["Sales"].sum().reset_index()
linechart.columns = ["month_year", "Sales"]

fig2 = px.line(linechart, x="month_year", y="Sales", 
               labels={"Sales": "Sales Amount", "month_year": "Month-Year"}, 
               height=500, 
               template="plotly_white",
               title="Sales Trend Over Time")
fig2.update_traces(line_color='#1f77b4', line_width=3)
fig2.update_layout(
    xaxis_title="Month-Year",
    yaxis_title="Sales Amount ($)",
    title_x=0.5
)
st.plotly_chart(fig2, use_container_width=True)

with st.expander("📉 Monthly Sales Data", expanded=False):
    st.write(linechart.style.background_gradient(cmap="Blues"))
    csv = linechart.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Monthly Sales Data (CSV)",
        data=csv,
        file_name='monthly_sales_data.csv',
        mime='text/csv',
        help="Download monthly sales data as CSV file"
    )

#create a tree map using tree map
st.subheader("Hierarchical Sales Analysis using treeMap")
fig3 = px.treemap(filter_df, path = ["Region","Category", "Sub-Category"], values = "Sales",
                  color = "Sales", color_continuous_scale = "RdBu",)
fig3.update_layout(width = 800, height = 500)
st.plotly_chart(fig3, use_container_width=True)

chart1, chart2 = st.columns(2)
with chart1:
    st.subheader('Segment wise Sales')
    fig = px.pie(filter_df, values = "Sales", names = "Segment", hole = 0.5, template = "seaborn")
    fig.update_traces(text = filter_df["Segment"], textposition = "outside", textinfo = "percent+label")
    st.plotly_chart(fig, use_container_width=True, height = 200)

with chart2:
    st.subheader("Ship Mode Sales")
    fig = px.pie(filter_df, values = "Sales", names = "Ship Mode", hole = 0.5, template = "seaborn")
    fig.update_traces(text = filter_df["Ship Mode"], textposition = "outside", textinfo = "percent+label")
    st.plotly_chart(fig, use_container_width=True, height = 200)

import plotly.figure_factory as ff
st.subheader(":point_right: Month wise Sub-Category Sales Summary")
with st.expander("Summary_Table"):
    df_sample = df[0:5][["Region","State","City","Category","Sales","Profit","Quantity"]]
    fig = ff.create_table(df_sample, colorscale = "Cividis")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("Month wise sub-Category Table")
    filter_df["month"] = filter_df["Order Date"].dt.month_name()
    sub_category_Year = pd.pivot_table(data = filter_df, values = "Sales", index = ["Sub-Category"],columns = "month")
    st.write(sub_category_Year.style.background_gradient(cmap="Blues"))

# Create a scatter plot
data1 = px.scatter(filter_df, x = "Sales", y = "Profit", size = "Quantity")
data1.update_layout(
    title={
        'text': "Relationship between Sales and Profits using Scatter Plot",
        'x': 0.5,
        'xanchor': 'center',
        'font': {'size': 20}
    },
    xaxis={
        'title': {
            'text': "Sales",
            'font': {'size': 19}
        }
    },
    yaxis={
        'title': {
            'text': "Profit", 
            'font': {'size': 19}
        }
    }
)
st.plotly_chart(data1, use_container_width=True)

with st.expander("View Data"):
    st.write(filter_df.iloc[:500,1:20:2].style.background_gradient(cmap="Oranges"))

# Download original DataSet
csv = df.to_csv(index = False).encode('utf-8')
st.download_button('Download Data', data = csv, file_name = "Data.csv",mime = "text/csv")