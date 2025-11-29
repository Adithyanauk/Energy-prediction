"""
Energy Consumption Forecasting Dashboard
A professional sustainability-focused analytics platform
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os

# Page configuration
st.set_page_config(
    page_title="Energy Consumption Forecasting | Sustainability Analytics",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS styling - Sustainability Theme
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0a1f0a 0%, #1a3a1a 50%, #0d2818 100%);
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main container styling */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Hero Section */
    .hero-section {
        background: linear-gradient(135deg, rgba(34, 139, 34, 0.3) 0%, rgba(0, 100, 0, 0.2) 100%);
        border-radius: 20px;
        padding: 60px 40px;
        margin-bottom: 40px;
        border: 1px solid rgba(76, 175, 80, 0.3);
        backdrop-filter: blur(10px);
        position: relative;
        overflow: hidden;
    }
    
    .hero-section::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(76, 175, 80, 0.15) 0%, transparent 70%);
        border-radius: 50%;
    }
    
    .hero-title {
        font-size: 3.2rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 15px;
        letter-spacing: -1px;
        line-height: 1.2;
    }
    
    .hero-subtitle {
        font-size: 1.3rem;
        color: #a8d5a2;
        font-weight: 300;
        margin-bottom: 25px;
    }
    
    .hero-description {
        font-size: 1rem;
        color: #c8e6c9;
        line-height: 1.8;
        max-width: 700px;
    }
    
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(145deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0.03) 100%);
        border: 1px solid rgba(76, 175, 80, 0.25);
        border-radius: 16px;
        padding: 30px 25px;
        text-align: center;
        transition: all 0.4s ease;
        backdrop-filter: blur(10px);
        position: relative;
        overflow: hidden;
    }
    
    .metric-card:hover {
        transform: translateY(-8px);
        border-color: rgba(76, 175, 80, 0.6);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3), 0 0 30px rgba(76, 175, 80, 0.15);
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #4CAF50, #81C784, #4CAF50);
        background-size: 200% 100%;
        animation: shimmer 3s infinite;
    }
    
    @keyframes shimmer {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }
    
    .metric-icon {
        width: 70px;
        height: 70px;
        margin: 0 auto 20px;
        background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 10px 30px rgba(76, 175, 80, 0.3);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #4CAF50;
        margin-bottom: 8px;
        text-shadow: 0 0 20px rgba(76, 175, 80, 0.3);
    }
    
    .metric-label {
        font-size: 0.95rem;
        color: #a8d5a2;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1.5px;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 2rem;
        font-weight: 600;
        color: #ffffff;
        margin: 50px 0 30px;
        padding-bottom: 15px;
        border-bottom: 3px solid #4CAF50;
        display: inline-block;
    }
    
    .section-subheader {
        font-size: 1.1rem;
        color: #a8d5a2;
        margin-bottom: 30px;
        font-weight: 300;
    }
    
    /* Feature Cards */
    .feature-card {
        background: linear-gradient(145deg, rgba(255,255,255,0.06) 0%, rgba(255,255,255,0.02) 100%);
        border: 1px solid rgba(76, 175, 80, 0.2);
        border-radius: 16px;
        padding: 35px 30px;
        height: 100%;
        transition: all 0.3s ease;
        backdrop-filter: blur(10px);
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        border-color: rgba(76, 175, 80, 0.5);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
    }
    
    .feature-title {
        font-size: 1.3rem;
        font-weight: 600;
        color: #ffffff;
        margin-bottom: 15px;
    }
    
    .feature-text {
        font-size: 0.95rem;
        color: #b8d4b8;
        line-height: 1.7;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d2818 0%, #1a3a1a 50%, #0a1f0a 100%);
        border-right: 1px solid rgba(76, 175, 80, 0.2);
    }
    
    [data-testid="stSidebar"] .stRadio > label {
        color: #ffffff !important;
        font-weight: 500;
    }
    
    /* Data Table Styling */
    .data-table {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        margin: 25px 0;
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    }
    
    .data-table th {
        background: linear-gradient(135deg, #2E7D32 0%, #1B5E20 100%);
        color: #ffffff;
        padding: 18px 20px;
        text-align: left;
        font-weight: 600;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .data-table td {
        background: rgba(255, 255, 255, 0.03);
        color: #e0e0e0;
        padding: 16px 20px;
        border-bottom: 1px solid rgba(76, 175, 80, 0.1);
        font-size: 0.9rem;
    }
    
    .data-table tr:hover td {
        background: rgba(76, 175, 80, 0.1);
    }
    
    /* Chart Container */
    .chart-container {
        background: linear-gradient(145deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 100%);
        border: 1px solid rgba(76, 175, 80, 0.2);
        border-radius: 16px;
        padding: 25px;
        margin: 25px 0;
        backdrop-filter: blur(10px);
    }
    
    /* Info Banner */
    .info-banner {
        background: linear-gradient(135deg, rgba(76, 175, 80, 0.15) 0%, rgba(46, 125, 50, 0.1) 100%);
        border-left: 4px solid #4CAF50;
        border-radius: 0 12px 12px 0;
        padding: 25px 30px;
        margin: 30px 0;
    }
    
    .info-banner-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #4CAF50;
        margin-bottom: 10px;
    }
    
    .info-banner-text {
        color: #c8e6c9;
        line-height: 1.7;
        font-size: 0.95rem;
    }
    
    /* Image Card Styling */
    .image-card {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.3);
        margin: 20px 0;
        border: 1px solid rgba(76, 175, 80, 0.2);
    }
    
    .image-overlay {
        position: relative;
        background: linear-gradient(135deg, #1a3a1a 0%, #0d2818 100%);
        height: 250px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-direction: column;
    }
    
    .image-caption {
        color: #a8d5a2;
        font-size: 0.95rem;
        font-weight: 500;
        margin-top: 15px;
    }
    
    /* Footer */
    .footer {
        margin-top: 60px;
        padding: 40px 0;
        border-top: 1px solid rgba(76, 175, 80, 0.2);
        text-align: center;
    }
    
    .footer-text {
        color: #6b8e6b;
        font-size: 0.9rem;
    }
    
    /* Streamlit element overrides */
    .stSelectbox label, .stMultiSelect label {
        color: #ffffff !important;
        font-weight: 500;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%);
        color: white;
        border: none;
        padding: 12px 30px;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px rgba(76, 175, 80, 0.4);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(0, 0, 0, 0.2);
        padding: 10px;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #a8d5a2;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%) !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)


def get_base_path():
    """Get the base path for the project"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_data():
    """Load the energy consumption dataset"""
    base_path = get_base_path()
    data_path = os.path.join(base_path, "data", "energy_consumption.csv")
    
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        elif 'datetime' in df.columns:
            df['timestamp'] = pd.to_datetime(df['datetime'])
        return df
    return None


def load_predictions():
    """Load model predictions"""
    base_path = get_base_path()
    pred_path = os.path.join(base_path, "outputs", "predictions.csv")
    
    if os.path.exists(pred_path):
        df = pd.read_csv(pred_path)
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    return None


def load_metrics():
    """Load model evaluation metrics"""
    base_path = get_base_path()
    metrics_path = os.path.join(base_path, "outputs", "metrics.json")
    
    if os.path.exists(metrics_path):
        with open(metrics_path, 'r') as f:
            return json.load(f)
    return None


def create_svg_icon(icon_type):
    """Create SVG icons for visual elements"""
    icons = {
        "energy": '''<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
        </svg>''',
        "leaf": '''<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <path d="M6.5 6.5c3-3 9.5-3.5 11-2s1 8-2 11-8.5 3.5-10 2 -2-8 1-11z"/>
            <path d="M14 9l-7 7"/>
        </svg>''',
        "chart": '''<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <path d="M18 20V10"/>
            <path d="M12 20V4"/>
            <path d="M6 20v-6"/>
        </svg>''',
        "building": '''<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <rect x="4" y="2" width="16" height="20" rx="2"/>
            <path d="M9 22v-4h6v4"/>
            <path d="M8 6h.01"/>
            <path d="M16 6h.01"/>
            <path d="M12 6h.01"/>
            <path d="M12 10h.01"/>
            <path d="M12 14h.01"/>
            <path d="M16 10h.01"/>
            <path d="M16 14h.01"/>
            <path d="M8 10h.01"/>
            <path d="M8 14h.01"/>
        </svg>''',
        "analytics": '''<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
        </svg>''',
        "solar": '''<svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <circle cx="12" cy="12" r="4"/>
            <path d="M12 2v2"/>
            <path d="M12 20v2"/>
            <path d="M4.93 4.93l1.41 1.41"/>
            <path d="M17.66 17.66l1.41 1.41"/>
            <path d="M2 12h2"/>
            <path d="M20 12h2"/>
            <path d="M6.34 17.66l-1.41 1.41"/>
            <path d="M19.07 4.93l-1.41 1.41"/>
        </svg>''',
        "wind": '''<svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <path d="M9.59 4.59A2 2 0 1 1 11 8H2m10.59 11.41A2 2 0 1 0 14 16H2m15.73-8.27A2.5 2.5 0 1 1 19.5 12H2"/>
        </svg>''',
        "globe": '''<svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="#4CAF50" stroke-width="2">
            <circle cx="12" cy="12" r="10"/>
            <ellipse cx="12" cy="12" rx="4" ry="10"/>
            <path d="M2 12h20"/>
        </svg>'''
    }
    return icons.get(icon_type, icons["energy"])


def render_home_page(df, metrics):
    """Render the home page with hero section and overview"""
    
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <h1 class="hero-title">Energy Consumption Forecasting</h1>
        <p class="hero-subtitle">Advanced Analytics for Sustainable Energy Management</p>
        <p class="hero-description">
            Leveraging cutting-edge machine learning and big data technologies to predict energy consumption patterns, 
            optimize resource allocation, and drive sustainable practices across commercial and industrial facilities.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key Metrics
    if df is not None:
        total_records = len(df)
        energy_col = 'consumption_kwh' if 'consumption_kwh' in df.columns else 'energy_consumption_kwh' if 'energy_consumption_kwh' in df.columns else 'actual' if 'actual' in df.columns else None
        
        if energy_col:
            total_consumption = df[energy_col].sum()
            avg_consumption = df[energy_col].mean()
        else:
            total_consumption = 0
            avg_consumption = 0
            
        unique_buildings = df['building_id'].nunique() if 'building_id' in df.columns else 3
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-icon">{create_svg_icon('chart')}</div>
                <div class="metric-value">{total_records:,}</div>
                <div class="metric-label">Data Points</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-icon">{create_svg_icon('energy')}</div>
                <div class="metric-value">{total_consumption/1000000:.2f}M</div>
                <div class="metric-label">Total kWh</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-icon">{create_svg_icon('analytics')}</div>
                <div class="metric-value">{avg_consumption:.1f}</div>
                <div class="metric-label">Avg kWh/Hour</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-icon">{create_svg_icon('building')}</div>
                <div class="metric-value">{unique_buildings}</div>
                <div class="metric-label">Buildings Monitored</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Technology Features Section
    st.markdown('<h2 class="section-header">Technology Stack</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-subheader">Powered by industry-leading big data and machine learning technologies</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="feature-card">
            <div style="margin-bottom: 20px;">{create_svg_icon('energy')}</div>
            <h3 class="feature-title">Apache Spark</h3>
            <p class="feature-text">
                Distributed computing for processing millions of energy consumption records with 
                lightning-fast ETL pipelines and real-time analytics capabilities.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="feature-card">
            <div style="margin-bottom: 20px;">{create_svg_icon('analytics')}</div>
            <h3 class="feature-title">MLlib Algorithms</h3>
            <p class="feature-text">
                Advanced machine learning models including Linear Regression, Random Forest, 
                and Gradient Boosted Trees for accurate energy forecasting.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="feature-card">
            <div style="margin-bottom: 20px;">{create_svg_icon('leaf')}</div>
            <h3 class="feature-title">Sustainability Focus</h3>
            <p class="feature-text">
                Helping organizations reduce their carbon footprint through data-driven 
                insights and predictive energy optimization strategies.
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Info Banner
    st.markdown("""
    <div class="info-banner">
        <h4 class="info-banner-title">About This Project</h4>
        <p class="info-banner-text">
            This academic research project demonstrates the application of Big Data technologies 
            for energy consumption forecasting. Using Apache Spark for distributed processing and 
            MLlib for machine learning, we analyze historical energy data to predict future consumption 
            patterns, enabling better resource planning and sustainability initiatives.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Visual Grid - Sustainability Images
    st.markdown('<h2 class="section-header">Sustainable Energy Solutions</h2>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="image-card">
            <div class="image-overlay">
                {create_svg_icon('solar')}
                <span class="image-caption">Solar Energy Analytics</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="image-card">
            <div class="image-overlay">
                {create_svg_icon('wind')}
                <span class="image-caption">Renewable Integration</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="image-card">
            <div class="image-overlay">
                {create_svg_icon('globe')}
                <span class="image-caption">Global Sustainability</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_analytics_page(df):
    """Render the analytics and visualizations page"""
    
    st.markdown('<h2 class="section-header">Energy Analytics Dashboard</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-subheader">Interactive visualizations for comprehensive energy consumption analysis</p>', unsafe_allow_html=True)
    
    if df is None:
        st.warning("No data available. Please run the data generator first.")
        return
    
    # Determine the energy column
    energy_col = 'consumption_kwh' if 'consumption_kwh' in df.columns else 'energy_consumption_kwh' if 'energy_consumption_kwh' in df.columns else 'actual' if 'actual' in df.columns else None
    
    if energy_col is None:
        st.error("Energy consumption column not found in dataset.")
        return
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if 'building_id' in df.columns:
            buildings = ['All Buildings'] + sorted(df['building_id'].unique().tolist())
            selected_building = st.selectbox("Select Building", buildings)
        else:
            selected_building = 'All Buildings'
    
    with col2:
        if 'timestamp' in df.columns:
            date_range = st.date_input(
                "Date Range",
                value=(df['timestamp'].min().date(), df['timestamp'].max().date()),
                min_value=df['timestamp'].min().date(),
                max_value=df['timestamp'].max().date()
            )
        else:
            date_range = None
    
    with col3:
        chart_type = st.selectbox(
            "Primary Chart Type",
            ["Time Series", "Distribution", "Comparison"]
        )
    
    # Filter data
    filtered_df = df.copy()
    if 'building_id' in df.columns and selected_building != 'All Buildings':
        filtered_df = filtered_df[filtered_df['building_id'] == selected_building]
    
    if date_range and len(date_range) == 2 and 'timestamp' in filtered_df.columns:
        filtered_df = filtered_df[
            (filtered_df['timestamp'].dt.date >= date_range[0]) & 
            (filtered_df['timestamp'].dt.date <= date_range[1])
        ]
    
    # Charts
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    if chart_type == "Time Series" and 'timestamp' in filtered_df.columns:
        # Aggregate by day for better visualization
        daily_df = filtered_df.groupby(filtered_df['timestamp'].dt.date)[energy_col].sum().reset_index()
        daily_df.columns = ['Date', 'Energy Consumption (kWh)']
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_df['Date'],
            y=daily_df['Energy Consumption (kWh)'],
            mode='lines',
            fill='tozeroy',
            line=dict(color='#4CAF50', width=2),
            fillcolor='rgba(76, 175, 80, 0.2)'
        ))
        fig.update_layout(
            title="Daily Energy Consumption Trend",
            xaxis_title="Date",
            yaxis_title="Energy Consumption (kWh)",
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e0e0e0'),
            height=450
        )
        st.plotly_chart(fig, use_container_width=True)
        
    elif chart_type == "Distribution":
        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=filtered_df[energy_col],
            nbinsx=50,
            marker_color='#4CAF50',
            opacity=0.7
        ))
        fig.update_layout(
            title="Energy Consumption Distribution",
            xaxis_title="Energy Consumption (kWh)",
            yaxis_title="Frequency",
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e0e0e0'),
            height=450
        )
        st.plotly_chart(fig, use_container_width=True)
        
    else:  # Comparison
        if 'building_id' in df.columns:
            building_consumption = df.groupby('building_id')[energy_col].sum().reset_index()
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=building_consumption['building_id'],
                y=building_consumption[energy_col],
                marker_color=['#4CAF50', '#81C784', '#A5D6A7']
            ))
            fig.update_layout(
                title="Total Energy Consumption by Building",
                xaxis_title="Building ID",
                yaxis_title="Total Energy Consumption (kWh)",
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0e0e0'),
                height=450
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Additional Charts Row
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        
        # Hourly pattern
        if 'hour' in filtered_df.columns:
            hourly_avg = filtered_df.groupby('hour')[energy_col].mean().reset_index()
        elif 'timestamp' in filtered_df.columns:
            filtered_df['hour'] = filtered_df['timestamp'].dt.hour
            hourly_avg = filtered_df.groupby('hour')[energy_col].mean().reset_index()
        else:
            hourly_avg = None
        
        if hourly_avg is not None:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=hourly_avg['hour'],
                y=hourly_avg[energy_col],
                mode='lines+markers',
                line=dict(color='#81C784', width=3),
                marker=dict(size=8, color='#4CAF50')
            ))
            fig.update_layout(
                title="Average Consumption by Hour of Day",
                xaxis_title="Hour",
                yaxis_title="Avg Consumption (kWh)",
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0e0e0'),
                height=350
            )
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        
        # Day of week pattern
        if 'timestamp' in filtered_df.columns:
            filtered_df['day_of_week'] = filtered_df['timestamp'].dt.dayofweek
            day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            daily_avg = filtered_df.groupby('day_of_week')[energy_col].mean().reset_index()
            daily_avg['day_name'] = daily_avg['day_of_week'].map(lambda x: day_names[x])
            
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=daily_avg['day_name'],
                y=daily_avg[energy_col],
                marker_color='#4CAF50'
            ))
            fig.update_layout(
                title="Average Consumption by Day of Week",
                xaxis_title="Day",
                yaxis_title="Avg Consumption (kWh)",
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0e0e0'),
                height=350
            )
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)


def render_data_explorer(df):
    """Render the data explorer page"""
    
    st.markdown('<h2 class="section-header">Data Explorer</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-subheader">Browse and analyze the raw energy consumption dataset</p>', unsafe_allow_html=True)
    
    if df is None:
        st.warning("No data available. Please run the data generator first.")
        return
    
    # Determine the energy column
    energy_col = 'consumption_kwh' if 'consumption_kwh' in df.columns else 'energy_consumption_kwh' if 'energy_consumption_kwh' in df.columns else 'actual' if 'actual' in df.columns else None
    
    # Dataset statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(df):,}</div>
            <div class="metric-label">Total Records</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(df.columns)}</div>
            <div class="metric-label">Features</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        if 'timestamp' in df.columns:
            date_range_days = (df['timestamp'].max() - df['timestamp'].min()).days
        else:
            date_range_days = 0
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{date_range_days}</div>
            <div class="metric-label">Days of Data</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        memory_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{memory_mb:.1f} MB</div>
            <div class="metric-label">Memory Usage</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Data preview
    st.markdown('<h3 style="color: #ffffff; margin-bottom: 20px;">Dataset Preview</h3>', unsafe_allow_html=True)
    
    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        num_rows = st.slider("Number of rows to display", 10, 100, 25)
    with col2:
        sort_col = st.selectbox("Sort by", df.columns.tolist())
    
    preview_df = df.sort_values(sort_col, ascending=False).head(num_rows)
    
    # Render as HTML table
    table_html = "<table class='data-table'><thead><tr>"
    for col in preview_df.columns:
        table_html += f"<th>{col}</th>"
    table_html += "</tr></thead><tbody>"
    
    for _, row in preview_df.iterrows():
        table_html += "<tr>"
        for val in row:
            if isinstance(val, float):
                table_html += f"<td>{val:.2f}</td>"
            else:
                table_html += f"<td>{val}</td>"
        table_html += "</tr>"
    
    table_html += "</tbody></table>"
    st.markdown(table_html, unsafe_allow_html=True)
    
    # Statistical Summary
    st.markdown('<h3 style="color: #ffffff; margin-top: 40px; margin-bottom: 20px;">Statistical Summary</h3>', unsafe_allow_html=True)
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        stats_df = df[numeric_cols].describe().T
        
        stats_html = "<table class='data-table'><thead><tr>"
        stats_html += "<th>Feature</th><th>Count</th><th>Mean</th><th>Std</th><th>Min</th><th>25%</th><th>50%</th><th>75%</th><th>Max</th>"
        stats_html += "</tr></thead><tbody>"
        
        for idx, row in stats_df.iterrows():
            stats_html += f"<tr><td><strong>{idx}</strong></td>"
            for val in row:
                stats_html += f"<td>{val:.2f}</td>"
            stats_html += "</tr>"
        
        stats_html += "</tbody></table>"
        st.markdown(stats_html, unsafe_allow_html=True)


def render_model_evaluation(predictions, metrics):
    """Render the model evaluation page"""
    
    st.markdown('<h2 class="section-header">Model Performance</h2>', unsafe_allow_html=True)
    st.markdown('<p class="section-subheader">Comprehensive evaluation of machine learning models for energy forecasting</p>', unsafe_allow_html=True)
    
    if metrics is None:
        st.warning("No metrics available. Please run the model training pipeline first.")
        return
    
    # Check for models key
    models_data = metrics.get('models', metrics)
    
    # Model comparison
    model_names = ['Linear Regression', 'Random Forest', 'Gradient Boosted Trees']
    model_keys = ['linear_regression', 'random_forest', 'gradient_boosted_trees']
    
    # Alternative keys
    alt_keys = ['linear_regression', 'random_forest', 'gbt']
    
    # Metrics cards
    for i, name in enumerate(model_names):
        key = model_keys[i] if model_keys[i] in models_data else alt_keys[i] if alt_keys[i] in models_data else None
        
        if key and key in models_data:
            m = models_data[key]
            
            st.markdown(f"""
            <div class="info-banner" style="margin-bottom: 20px;">
                <h4 class="info-banner-title">{name}</h4>
                <div style="display: flex; gap: 40px; margin-top: 15px;">
                    <div>
                        <span style="color: #6b8e6b; font-size: 0.85rem;">RMSE</span>
                        <div style="color: #4CAF50; font-size: 1.5rem; font-weight: 600;">{m.get('rmse', 0):.4f}</div>
                    </div>
                    <div>
                        <span style="color: #6b8e6b; font-size: 0.85rem;">MAE</span>
                        <div style="color: #4CAF50; font-size: 1.5rem; font-weight: 600;">{m.get('mae', 0):.4f}</div>
                    </div>
                    <div>
                        <span style="color: #6b8e6b; font-size: 0.85rem;">R-Squared</span>
                        <div style="color: #4CAF50; font-size: 1.5rem; font-weight: 600;">{m.get('r2', 0):.4f}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Comparison Chart
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    valid_models = []
    rmse_values = []
    mae_values = []
    r2_values = []
    
    for i, name in enumerate(model_names):
        key = model_keys[i] if model_keys[i] in models_data else alt_keys[i] if alt_keys[i] in models_data else None
        if key and key in models_data:
            valid_models.append(name)
            rmse_values.append(models_data[key].get('rmse', 0))
            mae_values.append(models_data[key].get('mae', 0))
            r2_values.append(models_data[key].get('r2', 0))
    
    if valid_models:
        fig = make_subplots(rows=1, cols=3, subplot_titles=('RMSE (Lower is Better)', 'MAE (Lower is Better)', 'R-Squared (Higher is Better)'))
        
        colors = ['#4CAF50', '#81C784', '#A5D6A7']
        
        fig.add_trace(go.Bar(x=valid_models, y=rmse_values, marker_color=colors[:len(valid_models)], name='RMSE'), row=1, col=1)
        fig.add_trace(go.Bar(x=valid_models, y=mae_values, marker_color=colors[:len(valid_models)], name='MAE'), row=1, col=2)
        fig.add_trace(go.Bar(x=valid_models, y=r2_values, marker_color=colors[:len(valid_models)], name='R2'), row=1, col=3)
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e0e0e0'),
            height=400,
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Predictions visualization
    if predictions is not None and len(predictions) > 0:
        st.markdown('<h3 style="color: #ffffff; margin-top: 40px;">Actual vs Predicted Values</h3>', unsafe_allow_html=True)
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        
        sample_predictions = predictions.head(200)
        
        actual_col = 'actual' if 'actual' in sample_predictions.columns else None
        pred_col = 'prediction' if 'prediction' in sample_predictions.columns else 'predicted' if 'predicted' in sample_predictions.columns else None
        
        if actual_col and pred_col:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=sample_predictions[actual_col],
                mode='lines',
                name='Actual',
                line=dict(color='#ffffff', width=2)
            ))
            fig.add_trace(go.Scatter(
                y=sample_predictions[pred_col],
                mode='lines',
                name='Predicted',
                line=dict(color='#4CAF50', width=2)
            ))
            
            fig.update_layout(
                title="Model Predictions vs Actual Values (Sample)",
                xaxis_title="Sample Index",
                yaxis_title="Energy Consumption (kWh)",
                template="plotly_dark",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e0e0e0'),
                height=400,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)


def main():
    """Main application entry point"""
    
    # Load data
    df = load_data()
    predictions = load_predictions()
    metrics = load_metrics()
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 30px 0;">
            <div style="width: 80px; height: 80px; margin: 0 auto 20px; background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%); border-radius: 50%; display: flex; align-items: center; justify-content: center;">
                <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
                    <path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/>
                </svg>
            </div>
            <h2 style="color: #ffffff; font-size: 1.3rem; margin-bottom: 5px;">Energy Forecast</h2>
            <p style="color: #6b8e6b; font-size: 0.85rem;">Sustainability Analytics</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<hr style='border-color: rgba(76, 175, 80, 0.2);'>", unsafe_allow_html=True)
        
        page = st.radio(
            "Navigation",
            ["Home", "Analytics", "Data Explorer", "Model Evaluation"],
            label_visibility="collapsed"
        )
        
        st.markdown("<hr style='border-color: rgba(76, 175, 80, 0.2);'>", unsafe_allow_html=True)
        
        # Data status
        st.markdown("""
        <div style="padding: 20px; background: rgba(76, 175, 80, 0.1); border-radius: 12px; margin-top: 20px;">
            <h4 style="color: #4CAF50; font-size: 0.9rem; margin-bottom: 15px;">Data Status</h4>
        </div>
        """, unsafe_allow_html=True)
        
        if df is not None:
            st.success(f"Dataset: {len(df):,} records")
        else:
            st.warning("Dataset not loaded")
        
        if predictions is not None:
            st.success(f"Predictions: {len(predictions):,} records")
        else:
            st.info("Predictions not available")
        
        if metrics is not None:
            st.success("Metrics loaded")
        else:
            st.info("Metrics not available")
    
    # Render selected page
    if page == "Home":
        render_home_page(df, metrics)
    elif page == "Analytics":
        render_analytics_page(df)
    elif page == "Data Explorer":
        render_data_explorer(df)
    elif page == "Model Evaluation":
        render_model_evaluation(predictions, metrics)
    
    # Footer
    st.markdown("""
    <div class="footer">
        <p class="footer-text">Energy Consumption Forecasting | Academic Research Project | Powered by PySpark and Streamlit</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
