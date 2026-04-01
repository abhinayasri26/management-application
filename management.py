import streamlit as st
import sqlite3

conn = sqlite3.connect('tasks.db', check_same_thread=False)
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
''')
c.execute('''
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    task TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',
    FOREIGN KEY(user_id) REFERENCES users(id)
)
''')
conn.commit()
def register_user(username, password):
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except:
        return False

def login_user(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    return c.fetchone()

st.title("Task Management Application")
st.write("Develop a task management web application for creating, updating, and tracking tasks.")
auth_mode = st.sidebar.selectbox("Choose Action", ["Login", "Register"])

if auth_mode == "Register":
    st.sidebar.subheader("Create New Account")
    new_user = st.sidebar.text_input("Username")
    new_pass = st.sidebar.text_input("Password", type="password")
    if st.sidebar.button("Register"):
        if new_user and new_pass:
            if register_user(new_user, new_pass):
                st.sidebar.success("User registered! Please login.")
            else:
                st.sidebar.error("Username already exists.")
        else:
            st.sidebar.error("Enter username and password.")

elif auth_mode == "Login":
    st.sidebar.subheader("Login to Your Account")
    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")
    if st.sidebar.button("Login"):
        user = login_user(username, password)
        if user:
            st.success(f"Welcome, {username}!")
            user_id = user[0]

            with st.form(key='add_task'):
                new_task = st.text_input("Add New Task")
                submitted = st.form_submit_button("Add Task")
                if submitted and new_task:
                    c.execute("INSERT INTO tasks (user_id, task) VALUES (?, ?)", (user_id, new_task))
                    conn.commit()
                    st.experimental_rerun()

            st.markdown("### Your Tasks")
            c.execute("SELECT id, task, status FROM tasks WHERE user_id=?", (user_id,))
            tasks = c.fetchall()

            for task_id, task, status in tasks:
                cols = st.columns([6, 2, 2])
                cols[0].write(f"**{task}**")
                cols[1].write(f"*{status}*")

                if cols[2].button(f"Complete {task_id}"):
                    c.execute("UPDATE tasks SET status='Completed' WHERE id=?", (task_id,))
                    conn.commit()
                    st.experimental_rerun()
            task_to_delete = st.selectbox("Select Task to Delete", [t[1] for t in tasks])
            if st.button("Delete Selected Task"):
                c.execute("DELETE FROM tasks WHERE user_id=? AND task=?", (user_id, task_to_delete))
                conn.commit()
                st.experimental_rerun()

        else:
            st.error("Invalid username or password.")
