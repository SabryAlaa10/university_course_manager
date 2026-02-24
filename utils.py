import streamlit as st
import json
import base64
from streamlit_lottie import st_lottie
import requests

def load_lottie_url(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

def set_custom_style():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&family=Inter:wght@300;400;600&display=swap');

    /* Global Overrides */
    html, body, [class*="css"] {
        font-family: 'Outfit', 'Inter', sans-serif !important;
    }

    /* Main Background - Ultra Dark Premium */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #0b0e14 !important;
        color: #c9d1d9 !important;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"], [data-testid="stSidebarContent"] {
        background-color: #010409 !important;
        color: #c9d1d9 !important;
        border-right: 1px solid #30363d !important;
    }

    /* Glassmorphic Container */
    .glass-card {
        background: rgba(22, 27, 34, 0.7) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(240, 246, 252, 0.1) !important;
        border-radius: 12px !important;
        padding: 24px !important;
        margin-bottom: 24px !important;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3) !important;
    }

    /* Card Styling - Professional GitHub Dark Style */
    .subject-card {
        background: #161b22 !important;
        padding: 24px !important;
        border-radius: 12px !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24) !important;
        transition: all 0.3s cubic-bezier(.25,.8,.25,1) !important;
        text-align: center !important;
        border: 1px solid #30363d !important;
        border-top: 4px solid #58a6ff !important;
        margin-bottom: 24px !important;
        color: #c9d1d9 !important;
        animation: fadeIn 0.6s ease-out;
    }
    
    .subject-card:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 14px 28px rgba(0,0,0,0.25), 0 10px 10px rgba(0,0,0,0.22) !important;
        border: 1px solid #58a6ff !important;
        border-top: 4px solid #58a6ff !important;
    }

    /* Premium Metric Styling */
    .premium-metric-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 20px;
        background: linear-gradient(145deg, #1c2128, #161b22);
        border: 1px solid #30363d;
        border-radius: 12px;
        transition: 0.3s;
    }
    .premium-metric-container:hover {
        border-color: #58a6ff;
        transform: scale(1.02);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #f0f6fc;
        font-family: 'Outfit', sans-serif;
        margin-bottom: 4px;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #8b949e;
        text-transform: uppercase;
        letter-spacing: 1px;
        font-weight: 600;
    }

    /* File Item Styling */
    .file-item {
        background-color: #161b22 !important;
        border: 1px solid #30363d !important;
        border-radius: 10px !important;
        padding: 16px 24px !important;
        margin-bottom: 12px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: space-between !important;
        transition: 0.2s !important;
        animation: slideIn 0.4s ease-out;
    }
    
    .file-item:hover {
        background-color: #1c2128 !important;
        border-color: #8b949e !important;
        transform: scale(1.005);
    }

    .file-info {
        display: flex !important;
        align-items: center !important;
        gap: 15px !important;
    }

    .file-icon {
        font-size: 1.8rem !important;
        color: #58a6ff !important;
    }

    /* Button Styling */
    .stButton>button {
        border-radius: 6px !important;
        background-color: #238636 !important;
        color: white !important;
        transition: 0.2s !important;
        border: 1px solid rgba(240, 246, 252, 0.1) !important;
        padding: 8px 16px !important;
        font-weight: 600 !important;
    }

    .stButton>button:hover {
        background-color: #2ea043 !important;
        color: white !important;
        border-color: #8b949e !important;
    }

    /* Headers */
    .main-header {
        color: #f0f6fc !important;
        font-weight: 700 !important;
        border-bottom: 1px solid #30363d !important;
        padding-bottom: 15px !important;
        margin-bottom: 30px !important;
        letter-spacing: -0.5px !important;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px !important;
    }
    .stTabs [data-baseweb="tab"] {
        height: 40px !important;
        white-space: pre !important;
        background-color: #0d1117 !important;
        border-radius: 6px 6px 0 0 !important;
        color: #8b949e !important;
        border: 1px solid transparent !important;
        padding: 0 20px !important;
    }
    .stTabs [aria-selected="true"] {
        border-color: #30363d #30363d transparent !important;
        color: #f0f6fc !important;
        background-color: #161b22 !important;
    }

    /* Inputs */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>div {
        background-color: #0d1117 !important;
        color: #c9d1d9 !important;
        border: 1px solid #30363d !important;
        border-radius: 6px !important;
    }

    /* Metric */
    [data-testid="stMetric"] {
        background-color: #161b22 !important;
        padding: 20px !important;
        border-radius: 12px !important;
        border: 1px solid #30363d !important;
    }
    
    [data-testid="stMetricValue"] {
        color: #58a6ff !important;
        font-weight: 700 !important;
    }

    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-10px); }
        to { opacity: 1; transform: translateX(0); }
    }

    .footer {
        text-align: center !important;
        padding: 40px !important;
        color: #7d8590 !important;
        font-size: 0.85rem !important;
        border-top: 1px solid #30363d !important;
        margin-top: 60px !important;
    }
    </style>
    """, unsafe_allow_html=True)

def render_footer():
    st.markdown("""
    <div class="footer">
        © 2026 University Course Management System | Enterprise Dark Edition
    </div>
    """, unsafe_allow_html=True)

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def render_subject_card(name, icon, desc, file_count=0):
    st.markdown(f"""
    <div class="subject-card">
        <div style="font-size: 3rem; margin-bottom: 15px;">{icon}</div>
        <h3 style="color: #f0f6fc; margin: 12px 0; font-family: 'Outfit';">{name}</h3>
        <p style="color: #8b949e; font-size: 0.95rem; min-height: 50px;">{desc}</p>
        <div style="background: rgba(56, 139, 253, 0.1); padding: 6px 16px; border-radius: 20px; display: inline-block; margin-top: 10px; border: 1px solid rgba(56, 139, 253, 0.4);">
            <span style="color: #58a6ff; font-weight: 600; font-size: 0.85rem;">{file_count} Materials Available</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_file_item_html(name, size):
    st.markdown(f"""
    <div class="file-item">
        <div class="file-info">
            <span class="file-icon">📄</span>
            <div>
                <div style="color: #f0f6fc; font-weight: 600; font-size: 1.05rem;">{name}</div>
                <div style="color: #8b949e; font-size: 0.85rem;">Size: {size/1024:.1f} KB</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_premium_metric(label, value, icon="📈", trend=None):
    trend_html = f'<div style="color: #3fb950; font-size: 0.8rem; margin-top: 5px;">↑ {trend}</div>' if trend else ''
    st.markdown(f"""
    <div class="premium-metric-container">
        <div style="font-size: 1.5rem; margin-bottom: 10px;">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
        {trend_html}
    </div>
    """, unsafe_allow_html=True)

def render_task_card(task_id, title, description, status, due_date, file_name=None):
    # Status colors
    status_colors = {
        "Pending": "#d29922",     # Yellow/Orange
        "In Progress": "#58a6ff", # Blue
        "Completed": "#238636"    # Green
    }
    color = status_colors.get(status, "#8b949e")
    
    linked_info = f'<div style="color: #58a6ff; font-size: 0.8rem; margin-top: 8px;">🔗 Linked: {file_name}</div>' if file_name else ''
    desc_info = f'<p style="color: #8b949e; font-size: 0.95rem; margin: 8px 0;">{description}</p>' if description else ''
    
    html = f"""
    <div style="background-color: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 20px; margin-bottom: 15px; border-left: 5px solid {color};">
        <div style="display: flex; justify-content: space-between; align-items: start; gap: 15px;">
            <div style="flex: 1;">
                <h4 style="color: #f0f6fc; margin: 0; font-family: 'Outfit', sans-serif; font-size: 1.1rem;">{title}</h4>
                {desc_info}
                {linked_info}
                <div style="color: #7d8590; font-size: 0.85rem; margin-top: 8px;">📅 Due: {due_date if due_date else 'Not set'}</div>
            </div>
            <div style="background-color: {color}22; color: {color}; padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; font-weight: 600; border: 1px solid {color}44; white-space: nowrap;">
                {status}
            </div>
        </div>
    </div>
    """.replace('\n', ' ').strip()
    
    st.markdown(html, unsafe_allow_html=True)
