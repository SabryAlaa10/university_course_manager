from passlib.hash import pbkdf2_sha256
import streamlit as st

def hash_password(password):
    return pbkdf2_sha256.hash(password)

def verify_password(password, hashed):
    if not password or not hashed:
        return False
    try:
        return pbkdf2_sha256.verify(password, hashed)
    except Exception as e:
        st.error(f"Authentication Error: {str(e)}")
        return False

def login_user(username, password, db_users):
    # db_users is a list of tuples from database.py: (id, username, hashed_pw, role)
    for user in db_users:
        # Check if username matches (case insensitive) and verify password
        if user[1].lower() == username.lower() and verify_password(password, user[2]):
            st.session_state['logged_in'] = True
            st.session_state['username'] = user[1]
            st.session_state['role'] = user[3]
            return True
    return False

def logout_user():
    st.session_state['logged_in'] = False
    st.session_state['username'] = None
    st.session_state['role'] = None
    st.rerun()

def init_auth_session():
    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False
    if 'username' not in st.session_state:
        st.session_state['username'] = None
    if 'role' not in st.session_state:
        st.session_state['role'] = None
