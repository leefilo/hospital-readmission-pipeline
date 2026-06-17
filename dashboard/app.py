from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import duckdb
import pandas as pd
import os

# Page config
st.set_page_config(page_title="Hospital Readmission Penalties", layout="wide")
st.title("Hospital Readmission Penalty Analysis")
st.markdown("*Analyzing which hospital characteristics predict CMS readmission penalties*")

# Connect to S3 and load data
@st.cache_data
def load_data():
    S3_BUCKET = os.environ.get("S3_BUCKET", "hospital-readmission-pipeline-leefilo")
    AWS_ACCESS_KEY_ID = os.environ.get("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.environ.get("AWS_SECRET_ACCESS_KEY")
    AWS_REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-2")
    
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")
    con.execute(f"SET s3_region = '{AWS_REGION}';")
    con.execute(f"SET s3_access_key_id = '{AWS_ACCESS_KEY_ID}';")
    con.execute(f"SET s3_secret_access_key = '{AWS_SECRET_ACCESS_KEY}';")
    
    # Find the latest mart file
    result = con.execute(f"""
        SELECT * FROM read_parquet('s3://{S3_BUCKET}/mart/*/hospital_performance_mart.parquet')
    """).fetchdf()
    
    return result

# Load data
try:
    df = load_data()
    
    # --- Summary Stats ---
    st.header("Summary Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_hospitals = len(df)
    
    # Count penalized hospitals (any ERR column > 1.0 means penalized)
    err_columns = [col for col in df.columns if 'READM' in col.upper() and df[col].dtype in ['float64', 'float32']]
    if err_columns:
        df['max_err'] = df[err_columns].max(axis=1)
        penalized = df[df['max_err'] > 1.0]
        penalized_count = len(penalized)
        penalized_pct = (penalized_count / total_hospitals) * 100
        avg_err = df['max_err'].mean()
    else:
        penalized_count = 0
        penalized_pct = 0
        avg_err = 0
    
    col1.metric("Total Hospitals", f"{total_hospitals:,}")
    col2.metric("Penalized Hospitals", f"{penalized_count:,}")
    col3.metric("Penalty Rate", f"{penalized_pct:.1f}%")
    col4.metric("Avg Excess Readmission Ratio", f"{avg_err:.3f}")
    
    st.divider()
    
    # --- By Ownership Type ---
    st.header("Penalties by Hospital Ownership")
    
    if 'hospital_ownership' in df.columns:
        ownership_stats = df.groupby('hospital_ownership').agg(
            total=('facility_id', 'count'),
            avg_err=('max_err', 'mean')
        ).reset_index()
        ownership_stats = ownership_stats.sort_values('avg_err', ascending=False)
        
        col1, col2 = st.columns(2)
        with col1:
            st.bar_chart(ownership_stats.set_index('hospital_ownership')['total'])
            st.caption("Hospital Count by Ownership")
        with col2:
            st.bar_chart(ownership_stats.set_index('hospital_ownership')['avg_err'])
            st.caption("Avg Excess Readmission Ratio by Ownership")
    
    st.divider()
    
    # --- Rural vs Urban ---
    st.header("Rural vs Urban Comparison")
    
    if 'rural_or_urban' in df.columns:
        rural_stats = df.groupby('rural_or_urban').agg(
            total=('facility_id', 'count'),
            avg_err=('max_err', 'mean')
        ).reset_index()
        
        col1, col2 = st.columns(2)
        with col1:
            st.bar_chart(rural_stats.set_index('rural_or_urban')['total'])
            st.caption("Hospital Count")
        with col2:
            st.bar_chart(rural_stats.set_index('rural_or_urban')['avg_err'])
            st.caption("Avg Excess Readmission Ratio")
    
    st.divider()
    
    # --- By Hospital Size ---
    st.header("Penalty by Hospital Size (Beds)")
    
    if 'num_of_beds' in df.columns:
        df['bed_category'] = pd.cut(
            df['num_of_beds'], 
            bins=[0, 50, 100, 200, 500, 10000],
            labels=['<50', '50-100', '100-200', '200-500', '500+']
        )
        
        size_stats = df.groupby('bed_category').agg(
            total=('facility_id', 'count'),
            avg_err=('max_err', 'mean')
        ).reset_index()
        
        col1, col2 = st.columns(2)
        with col1:
            st.bar_chart(size_stats.set_index('bed_category')['total'])
            st.caption("Hospital Count by Size")
        with col2:
            st.bar_chart(size_stats.set_index('bed_category')['avg_err'])
            st.caption("Avg Excess Readmission Ratio by Size")
    
    st.divider()
    
    # --- By State ---
    st.header("Penalties by State")
    
    if 'state' in df.columns:
        state_stats = df.groupby('state').agg(
            total=('facility_id', 'count'),
            avg_err=('max_err', 'mean')
        ).reset_index()
        state_stats = state_stats.sort_values('avg_err', ascending=False)
        
        st.bar_chart(state_stats.set_index('state')['avg_err'])
        st.caption("Avg Excess Readmission Ratio by State (sorted highest to lowest)")
    
    st.divider()
    
    # --- Raw Data Preview ---
    st.header("Data Preview")
    st.dataframe(df.head(100))

except Exception as e:
    st.error(f"Error loading data: {e}")
    st.info("Make sure AWS credentials are set as environment variables.")