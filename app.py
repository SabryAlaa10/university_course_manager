import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import os
import database as db
import auth
import file_manager as fm
import utils
from streamlit_lottie import st_lottie
import urllib.request
import urllib.error

# Page Configuration
st.set_page_config(
    page_title="University Course Manager",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize
db.init_db()
fm.ensure_base_directories()
auth.init_auth_session()
utils.set_custom_style()

# Seed Admin if not exists
with db.get_db_connection() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        admin_pw = auth.hash_password("admin123")
        cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', ?, 'Admin')", (admin_pw,))
        
        student_pw = auth.hash_password("student123")
        cursor.execute("INSERT INTO users (username, password, role) VALUES ('student', ?, 'Student')", (student_pw,))
        conn.commit()

# SIDEBAR
selected = None
with st.sidebar:
    st.markdown("<h1 style='text-align: center; color: #fff;'>🎓 UniManager</h1>", unsafe_allow_html=True)
    
    if st.session_state['logged_in']:
        st.write(f"Welcome, **{st.session_state['username']}** ({st.session_state['role']})")
        
        if st.session_state['role'] == "Admin":
            menu_items = ["Dashboard", "My Subjects", "Admin Panel", "Search", "Logout"]
            icons = ["house", "book", "clipboard-data", "search", "door-open"]
        else:
            menu_items = ["Dashboard", "Task Management", "My Subjects", "Search", "Logout"]
            icons = ["house", "check2-square", "book", "search", "door-open"]
            
        selected = option_menu(
            "Main Menu", menu_items, 
            icons=icons, menu_icon="cast", default_index=0,
            styles={
                "container": {"padding": "5!important", "background-color": "#0d1117"},
                "icon": {"color": "#58a6ff", "font-size": "20px"}, 
                "nav-link": {"font-size": "16px", "text-align": "left", "margin":"0px", "--hover-color": "#161b22", "color": "#8b949e"},
                "nav-link-selected": {"background-color": "#21262d", "color": "#58a6ff"},
            }
        )
    else:
        selected = "Login"

# LOGIN PAGE
if not st.session_state['logged_in']:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div class='fade-in'>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align: center;'>Portal Login</h2>", unsafe_allow_html=True)
        with st.form("login_form"):
            user_input = st.text_input("Username")
            pw_input = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In")
            
            if submitted:
                with db.get_db_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM users")
                    all_users = cursor.fetchall()
                
                if auth.login_user(user_input, pw_input, all_users):
                    st.success("Login Successful!")
                    st.rerun()
                else:
                    st.error("Invalid Credentials")
        st.markdown("</div>", unsafe_allow_html=True)

# DASHBOARD
elif selected == "Dashboard":
    import plotly.express as px
    import plotly.graph_objects as go
    
    st.markdown("<h1 class='main-header'>🎓 System Command Center</h1>", unsafe_allow_html=True)
    
    subjects = db.get_subjects()
    file_count, storage_size = fm.get_file_stats()
    user_id = db.get_user_id(st.session_state['username'])
    user_tasks = db.get_user_tasks(user_id)
    
    # 💎 Top Row: Executive Metrics
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        utils.render_premium_metric("Active Subjects", len(subjects), "📚")
    with m2:
        utils.render_premium_metric("Resources", file_count, "📄")
    with m3:
        total_tasks = len(user_tasks)
        utils.render_premium_metric("Study Tasks", total_tasks, "🎯")
    with m4:
        completed_tasks = len([t for t in user_tasks if t[5] == "Completed"])
        progress = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        utils.render_premium_metric("Velocity", f"{progress:.0f}%", "⚡")

    st.write("") 
    
    # 📊 Middle Row: Interactive Analytics
    col_chart1, col_chart2 = st.columns([1, 1])
    
    with col_chart1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("#### 🎯 Study Status Distribution")
        if user_tasks:
            status_df = pd.DataFrame(user_tasks, columns=["ID", "UID", "FID", "Title", "Desc", "Status", "Due", "Created", "File"])
            fig = px.pie(status_df, names='Status', hole=0.6, 
                         color='Status',
                         color_discrete_map={'Pending':'#d29922', 'In Progress':'#58a6ff', 'Completed':'#238636'})
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#8b949e',
                margin=dict(t=0, b=0, l=0, r=0),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No task data available yet.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_chart2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("#### 📈 Weekly Productivity")
        if user_tasks:
            # Simple bar for now, can be improved with time data later
            day_counts = status_df['Status'].value_counts().reset_index()
            fig_bar = px.bar(day_counts, x='Status', y='count', color='Status',
                            color_discrete_map={'Pending':'#d29922', 'In Progress':'#58a6ff', 'Completed':'#238636'})
            fig_bar.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#8b949e',
                margin=dict(t=20, b=20, l=0, r=0),
                xaxis_title=None,
                yaxis_title="Task Count",
                showlegend=False
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Start adding tasks to see your productivity trends!")
        st.markdown("</div>", unsafe_allow_html=True)

    # 📚 Bottom Section: Subject Exploration
    st.markdown("### 🔍 Knowledge Domains")
    if not subjects:
        st.info("The repository is currently empty. Initialize a subject to begin.")
    else:
        subj_cols = st.columns(3)
        for i, s in enumerate(subjects):
            with subj_cols[i % 3]:
                f_count = len(db.get_files_by_subject(s[0]))
                utils.render_subject_card(s[1], s[2], s[3], f_count)

# TASK MANAGEMENT (STUDENT)
elif selected == "Task Management":
    st.markdown("<h1 class='main-header'>Study Progress Tracker</h1>", unsafe_allow_html=True)
    user_id = db.get_user_id(st.session_state['username'])
    
    t_col1, t_col2 = st.columns([1, 2])
    
    with t_col1:
        st.markdown("### ➕ New Study Task")
        with st.form("new_task_form", clear_on_submit=True):
            t_title = st.text_input("Task Title", placeholder="e.g., Study OS Lecture 1")
            t_desc = st.text_area("Details")
            t_date = st.date_input("Due Date")
            t_btn = st.form_submit_button("Add Task")
            
            if t_btn:
                if t_title:
                    db.add_task(user_id, t_title, t_desc, due_date=str(t_date))
                    st.success("Task added!")
                    st.rerun()
                else:
                    st.error("Title is required.")

    with t_col2:
        st.markdown("### 📝 My Active Tasks")
        tasks = db.get_user_tasks(user_id)
        if not tasks:
            st.info("No active tasks. You can add them manually or click 'Study Now' on course materials.")
        else:
            for t in tasks:
                # t: (id, user_id, file_id, title, description, status, due_date, created_at, file_name)
                utils.render_task_card(t[0], t[3], t[4], t[5], t[6], t[8])
                
                c_status, c_del, _ = st.columns([2, 1, 3])
                with c_status:
                    new_status = st.selectbox("Update Status", ["Pending", "In Progress", "Completed"], 
                                           index=["Pending", "In Progress", "Completed"].index(t[5]),
                                           key=f"status_{t[0]}")
                    if new_status != t[5]:
                        db.update_task_status(t[0], new_status)
                        st.rerun()
                with c_del:
                    if st.button("Delete", key=f"del_{t[0]}", type="secondary"):
                        db.delete_task(t[0])
                        st.rerun()
                st.divider()

# MY SUBJECTS (STUDENT VIEW)
elif selected == "My Subjects":
    st.markdown("<h1 class='main-header'>Course Material Portal</h1>", unsafe_allow_html=True)
    
    subjects = db.get_subjects()
    if not subjects:
        st.warning("No subjects available at the moment.")
    else:
        subj_names = [s[1] for s in subjects]
        col_sel, _ = st.columns([2, 1])
        with col_sel:
            choice = st.selectbox("Select subject to browse materials", subj_names)
        
        subj_id = [s[0] for s in subjects if s[1] == choice][0]
        
        st.write("") # Spacer
        tabs = st.tabs([f"📁 {cat}" for cat in fm.CATEGORIES])
        
        for i, cat in enumerate(fm.CATEGORIES):
            with tabs[i]:
                files = db.get_files_by_subject(subj_id, cat)
                if not files:
                    st.info(f"No {cat} have been uploaded yet for {choice}.")
                else:
                    for f in files:
                        col_f1, col_f2, col_f3 = st.columns([4, 1, 1])
                        with col_f1:
                            utils.render_file_item_html(f[2], f[5])
                        with col_f2:
                            st.write("") # Spacer
                            st.write("")
                                file_path = f[4]
                                if os.path.exists(file_path):
                                    with open(file_path, "rb") as file_bytes:
                                        st.download_button(
                                            label="Download",
                                            data=file_bytes,
                                            file_name=f[2],
                                            key=f"dl_{f[0]}",
                                            use_container_width=True
                                        )
                                else:
                                    # Fallback: try to fetch file from GitHub raw (repository must be public)
                                    try:
                                        raw_url = f"https://raw.githubusercontent.com/SabryAlaa10/university_course_manager/main/{file_path.replace('\\\\','/') }"
                                        resp = urllib.request.urlopen(raw_url)
                                        data = resp.read()
                                        st.download_button(
                                            label="Download (from GitHub)",
                                            data=data,
                                            file_name=f[2],
                                            key=f"dl_{f[0]}",
                                            use_container_width=True
                                        )
                                    except Exception:
                                        st.error("File not found on server. Re-upload the resource or contact the admin.")
                        with col_f3:
                            st.write("")
                            st.write("")
                            if st.button("🕒 Study Now", key=f"study_{f[0]}", use_container_width=True):
                                user_id = db.get_user_id(st.session_state['username'])
                                db.add_task(user_id, f"Study: {f[2]}", f"Finish reviewing {cat} material.", file_id=f[0])
                                st.success("Added to Study Progress!")
                                st.toast("New task added!")

# ADMIN PANEL
elif selected == "Admin Panel":
    st.markdown("<h1 class='main-header'>Administrative Management</h1>", unsafe_allow_html=True)
    
    a_tab1, a_tab2 = st.tabs(["➕ Define New Subject", "📤 Upload Materials"])
    
    with a_tab1:
        st.markdown("### 📚 Subject Configuration")
        with st.form("add_subject_form", clear_on_submit=True):
            col_a1, col_a2 = st.columns([3, 1])
            with col_a1:
                s_name = st.text_input("Subject Name", placeholder="e.g. Artificial Intelligence")
            with col_a2:
                s_icon = st.text_input("Emoji Icon", "📖")
            s_desc = st.text_area("Subject Description", placeholder="Brief overview of course objectives...")
            s_submit = st.form_submit_button("Create Subject Entity")
            
            if s_submit:
                if s_name:
                    if db.add_subject(s_name, s_icon, s_desc):
                        fm.create_subject_folders(s_name)
                        st.success(f"System: Successfully initialized '{s_name}'.")
                        st.rerun()
                    else:
                        st.error("Error: Subject entity already exists in database.")
                else:
                    st.error("Input missing: Subject name is mandatory.")
                    
    with a_tab2:
        st.markdown("### 📁 Resource Deployment")
        subjects = db.get_subjects()
        if not subjects:
            st.info("No active subject entities found. Please define a subject first.")
        else:
            subj_map = {s[1]: s[0] for s in subjects}
            col_u1, col_u2 = st.columns(2)
            with col_u1:
                s_choice = st.selectbox("Primary Subject", list(subj_map.keys()))
            with col_u2:
                c_choice = st.selectbox("Material Category", fm.CATEGORIES)
            
            uploaded_file = st.file_uploader("Select Resource for Upload", help="Supported: PDF, PPTX, DOCX, ZIP etc.")
            
            if st.button("Execute Upload", type="primary"):
                if uploaded_file:
                    with st.spinner("Processing file..."):
                        path, size = fm.save_file(s_choice, c_choice, uploaded_file)
                        db.add_file_record(subj_map[s_choice], uploaded_file.name, c_choice, path, size)
                        st.success(f"Deployed: {uploaded_file.name}")
                else:
                    st.error("Action denied: No file selected for upload.")

# SEARCH
elif selected == "Search":
    st.markdown("<h1 class='main-header'>Global Search</h1>", unsafe_allow_html=True)
    query = st.text_input("Search for subjects, files, or categories...", placeholder="e.g. Operating System")
    
    if query:
        results = db.search_files(query)
        if results:
            df = pd.DataFrame(results, columns=["ID", "SubjID", "File Name", "Category", "Path", "Size", "Downloads", "Date", "Subject"])
            st.dataframe(df[["File Name", "Subject", "Category", "Date", "Downloads"]], use_container_width=True)
        else:
            st.warning("No matches found.")

# LOGOUT
elif selected == "Logout":
    auth.logout_user()

utils.render_footer()
