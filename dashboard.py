import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import io
import base64

st.set_page_config(
    page_title="Interactive Excel Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def check_authentication():
    """Check if user is authenticated"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        st.title("🔐 Dashboard Login")
        st.markdown("Please enter your credentials to access the Interactive Excel Dashboard")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if username == "Harishankar.Chakrapani" and password == "SaiSwarna#321":
                    st.session_state.authenticated = True
                    st.success("Login successful! Redirecting to dashboard...")
                    st.rerun()
                else:
                    st.error("Invalid username or password. Please try again.")
        
        st.stop()
    
    return True

def load_default_data():
    """Load the default ACM report data"""
    try:
        file_path = '/home/ubuntu/attachments/803f61d5-97cc-4cf9-b003-94a8412780d3/ACM_Report_Final.xlsx'
        df = pd.read_excel(file_path, sheet_name='Data')
        return df, "ACM_Report_Final.xlsx"
    except Exception as e:
        st.error(f"Error loading default data: {e}")
        return None, None

def detect_column_types(df):
    """Automatically detect column types for visualization"""
    categorical_cols = []
    numeric_cols = []
    datetime_cols = []
    
    for col in df.columns:
        if df[col].dtype in ['object', 'category']:
            if df[col].nunique() <= 50:
                categorical_cols.append(col)
        elif df[col].dtype in ['int64', 'float64']:
            numeric_cols.append(col)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            datetime_cols.append(col)
    
    return categorical_cols, numeric_cols, datetime_cols

def create_summary_metrics(df, numeric_cols):
    """Create summary metrics cards"""
    cols = st.columns(4)
    
    with cols[0]:
        st.metric("Total Records", len(df))
    
    with cols[1]:
        if numeric_cols:
            total_sum = df[numeric_cols[0]].sum()
            st.metric(f"Total {numeric_cols[0]}", total_sum)
        else:
            st.metric("Columns", len(df.columns))
    
    with cols[2]:
        if numeric_cols:
            avg_val = df[numeric_cols[0]].mean()
            st.metric(f"Average {numeric_cols[0]}", f"{avg_val:.2f}")
        else:
            st.metric("Unique Values", df.nunique().sum())
    
    with cols[3]:
        if numeric_cols:
            max_val = df[numeric_cols[0]].max()
            st.metric(f"Max {numeric_cols[0]}", max_val)
        else:
            st.metric("Data Types", len(df.dtypes.unique()))

def create_bar_chart(df, x_col, y_col, title):
    """Create an interactive bar chart"""
    if x_col in df.columns and y_col in df.columns:
        grouped_data = df.groupby(x_col)[y_col].sum().reset_index()
        grouped_data = grouped_data.sort_values(y_col, ascending=False)
        
        fig = px.bar(
            grouped_data, 
            x=x_col, 
            y=y_col,
            title=title,
            color=y_col,
            color_continuous_scale='viridis'
        )
        fig.update_layout(
            xaxis_tickangle=-45,
            height=400,
            showlegend=False
        )
        return fig
    return None

def create_line_chart(df, x_col, y_col, title):
    """Create an interactive line chart"""
    if x_col in df.columns and y_col in df.columns:
        grouped_data = df.groupby(x_col)[y_col].sum().reset_index()
        
        month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        if x_col == 'Month' and all(month in month_order for month in grouped_data[x_col]):
            grouped_data[x_col] = pd.Categorical(grouped_data[x_col], categories=month_order, ordered=True)
            grouped_data = grouped_data.sort_values(x_col)
        
        fig = px.line(
            grouped_data, 
            x=x_col, 
            y=y_col,
            title=title,
            markers=True
        )
        fig.update_layout(height=400)
        return fig
    return None

def create_heatmap(df, x_col, y_col, value_col, title):
    """Create an interactive heatmap"""
    if all(col in df.columns for col in [x_col, y_col, value_col]):
        pivot_data = df.pivot_table(
            values=value_col, 
            index=y_col, 
            columns=x_col, 
            aggfunc='sum',
            fill_value=0
        )
        
        fig = px.imshow(
            pivot_data,
            title=title,
            color_continuous_scale='viridis',
            aspect='auto'
        )
        fig.update_layout(height=500)
        return fig
    return None

def create_distribution_chart(df, col, title):
    """Create a distribution chart for numeric columns"""
    if col in df.columns:
        fig = px.histogram(
            df, 
            x=col,
            title=title,
            nbins=20,
            color_discrete_sequence=['#636EFA']
        )
        fig.update_layout(height=400)
        return fig
    return None

def create_top_performers_chart(df, group_col, value_col, title, top_n=10):
    """Create a chart showing top performers"""
    if group_col in df.columns and value_col in df.columns:
        top_data = df.groupby(group_col)[value_col].sum().sort_values(ascending=False).head(top_n).reset_index()
        
        fig = px.bar(
            top_data,
            x=value_col,
            y=group_col,
            orientation='h',
            title=title,
            color=value_col,
            color_continuous_scale='plasma'
        )
        fig.update_layout(
            height=400,
            yaxis={'categoryorder': 'total ascending'}
        )
        return fig
    return None

def create_reviewer_component_timeline(df, reviewer, title):
    """Create a timeline chart showing MR counts across months for each component by a specific reviewer"""
    if 'Reviewer' in df.columns and 'Component' in df.columns and 'Month' in df.columns and 'MR Count' in df.columns:
        reviewer_data = df[df['Reviewer'] == reviewer].copy()
        
        if len(reviewer_data) == 0:
            return None
            
        grouped_data = reviewer_data.groupby(['Month', 'Component'])['MR Count'].sum().reset_index()
        
        month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        if all(month in month_order for month in grouped_data['Month']):
            grouped_data['Month'] = pd.Categorical(grouped_data['Month'], categories=month_order, ordered=True)
            grouped_data = grouped_data.sort_values('Month')
        
        fig = px.line(
            grouped_data,
            x='Month',
            y='MR Count',
            color='Component',
            title=title,
            markers=True,
            line_shape='linear'
        )
        fig.update_layout(
            height=500,
            xaxis_title='Month',
            yaxis_title='MR Count',
            legend_title='Component'
        )
        return fig
    return None

def apply_filters(df, filters):
    """Apply selected filters to the dataframe"""
    filtered_df = df.copy()
    
    for col, values in filters.items():
        if values and col in df.columns:
            filtered_df = filtered_df[filtered_df[col].isin(values)]
    
    return filtered_df

def main():
    check_authentication()
    
    col1, col2 = st.columns([6, 1])
    with col1:
        st.title("📊 Interactive Excel Dashboard")
        st.markdown("Upload an Excel file or use the default data to create interactive visualizations")
    with col2:
        if st.button("🚪 Logout"):
            st.session_state.authenticated = False
            st.rerun()
    
    uploaded_file = st.file_uploader(
        "Choose an Excel file", 
        type=['xlsx', 'xls'],
        help="Upload an Excel file with a 'Data' sheet"
    )
    
    df = None
    filename = None
    
    if uploaded_file is not None:
        try:
            df = pd.read_excel(uploaded_file, sheet_name='Data')
            filename = uploaded_file.name
            st.success(f"Successfully loaded: {filename}")
        except Exception as e:
            st.error(f"Error reading uploaded file: {e}")
            st.info("Trying to load default data...")
            df, filename = load_default_data()
    else:
        df, filename = load_default_data()
    
    if df is None:
        st.error("No data available. Please upload a valid Excel file with a 'Data' sheet.")
        return
    
    st.subheader(f"Data from: {filename}")
    
    categorical_cols, numeric_cols, datetime_cols = detect_column_types(df)
    
    st.sidebar.header("🔧 Filters & Controls")
    
    filters = {}
    for col in categorical_cols:
        unique_values = sorted(df[col].unique().tolist())
        selected_values = st.sidebar.multiselect(
            f"Filter by {col}",
            options=unique_values,
            default=unique_values,
            key=f"filter_{col}"
        )
        filters[col] = selected_values
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("📊 Reviewer Analysis")
    
    reviewer_for_timeline = None
    if 'Reviewer' in df.columns:
        all_reviewers = sorted(df['Reviewer'].unique().tolist())
        reviewer_for_timeline = st.sidebar.selectbox(
            "Select Reviewer for Timeline Analysis",
            options=["None"] + all_reviewers,
            index=0,
            key="reviewer_timeline"
        )
        if reviewer_for_timeline == "None":
            reviewer_for_timeline = None
    
    if st.sidebar.button("Reset All Filters"):
        st.rerun()
    
    filtered_df = apply_filters(df, filters)
    
    if len(filtered_df) == 0:
        st.warning("No data matches the selected filters. Please adjust your selection.")
        return
    
    st.subheader("📈 Summary Metrics")
    create_summary_metrics(filtered_df, numeric_cols)
    
    st.subheader("📊 Data Preview")
    st.dataframe(filtered_df.head(100), use_container_width=True)
    
    if len(categorical_cols) > 0 and len(numeric_cols) > 0:
        st.subheader("📊 Interactive Visualizations")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
                fig1 = create_bar_chart(
                    filtered_df, 
                    categorical_cols[0], 
                    numeric_cols[0],
                    f"{numeric_cols[0]} by {categorical_cols[0]}"
                )
                if fig1:
                    st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            if len(categorical_cols) >= 2 and len(numeric_cols) >= 1:
                fig2 = create_line_chart(
                    filtered_df,
                    categorical_cols[1] if len(categorical_cols) > 1 else categorical_cols[0],
                    numeric_cols[0],
                    f"{numeric_cols[0]} Trend"
                )
                if fig2:
                    st.plotly_chart(fig2, use_container_width=True)
        
        if len(categorical_cols) >= 2 and len(numeric_cols) >= 1:
            st.subheader("🔥 Activity Heatmap")
            fig3 = create_heatmap(
                filtered_df,
                categorical_cols[1],
                categorical_cols[0],
                numeric_cols[0],
                f"{numeric_cols[0]} Heatmap: {categorical_cols[0]} vs {categorical_cols[1]}"
            )
            if fig3:
                st.plotly_chart(fig3, use_container_width=True)
        
        col3, col4 = st.columns(2)
        
        with col3:
            if len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
                fig4 = create_top_performers_chart(
                    filtered_df,
                    categorical_cols[0],
                    numeric_cols[0],
                    f"Top 10 {categorical_cols[0]} by {numeric_cols[0]}"
                )
                if fig4:
                    st.plotly_chart(fig4, use_container_width=True)
        
        with col4:
            if len(numeric_cols) >= 1:
                fig5 = create_distribution_chart(
                    filtered_df,
                    numeric_cols[0],
                    f"{numeric_cols[0]} Distribution"
                )
                if fig5:
                    st.plotly_chart(fig5, use_container_width=True)
        
        if reviewer_for_timeline:
            st.subheader(f"📈 MR Timeline Analysis for {reviewer_for_timeline}")
            fig6 = create_reviewer_component_timeline(
                filtered_df,
                reviewer_for_timeline,
                f"MR Count Across Months by Component - {reviewer_for_timeline}"
            )
            if fig6:
                st.plotly_chart(fig6, use_container_width=True)
            else:
                st.info(f"No data found for reviewer '{reviewer_for_timeline}' with current filters.")
    
    st.subheader("📋 Data Summary")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Column Information:**")
        info_df = pd.DataFrame({
            'Column': df.columns,
            'Type': df.dtypes.astype(str),
            'Unique Values': [df[col].nunique() for col in df.columns],
            'Missing Values': [df[col].isnull().sum() for col in df.columns]
        })
        st.dataframe(info_df, use_container_width=True)
    
    with col2:
        if numeric_cols:
            st.write("**Numeric Statistics:**")
            st.dataframe(filtered_df[numeric_cols].describe(), use_container_width=True)
        
        if categorical_cols:
            st.write("**Categorical Summary:**")
            for col in categorical_cols[:3]:
                st.write(f"**{col}:** {filtered_df[col].nunique()} unique values")
                value_counts = filtered_df[col].value_counts().head(5)
                for idx, (value, count) in enumerate(value_counts.items()):
                    st.write(f"  {idx+1}. {value}: {count}")

if __name__ == "__main__":
    main()
