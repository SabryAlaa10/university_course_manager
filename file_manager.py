import os
import shutil

BASE_DATA_DIR = "data"

CATEGORIES = ["Lectures", "Labs", "Assignments", "Summaries", "Resources"]

def ensure_base_directories():
    if not os.path.exists(BASE_DATA_DIR):
        os.makedirs(BASE_DATA_DIR)

def create_subject_folders(subject_name):
    clean_name = subject_name.replace(" ", "_").replace("/", "_")
    subject_dir = os.path.join(BASE_DATA_DIR, clean_name)
    if not os.path.exists(subject_dir):
        os.makedirs(subject_dir)
        for cat in CATEGORIES:
            os.makedirs(os.path.join(subject_dir, cat))
    return subject_dir

def save_file(subject_name, category, uploaded_file):
    clean_subj = subject_name.replace(" ", "_").replace("/", "_")
    save_path = os.path.join(BASE_DATA_DIR, clean_subj, category, uploaded_file.name)
    
    with open(save_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return save_path, uploaded_file.size

def get_file_stats():
    total_files = 0
    total_size = 0
    for root, dirs, files in os.walk(BASE_DATA_DIR):
        for f in files:
            total_files += 1
            total_size += os.path.getsize(os.path.join(root, f))
    return total_files, total_size / (1024 * 1024) # MB
