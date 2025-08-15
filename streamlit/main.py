import streamlit as st
import mysql.connector
from mysql.connector import Error
import base64
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# --- MySQL Connection ---
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='online_learning'
    )

def info_row(label, value):
    cols = st.columns([1, 2])
    cols[0].write(label)
    cols[1].write(value)

# --- Verify User Credentials ---
def verify_user(username, password):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT UserID, Password FROM User WHERE Username = %s", (username,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        if result:
            user_id, db_password = result
            return password == db_password, user_id
        return False, None
    except Error as e:
        st.error(f"Database error: {e}")
        return False, None

# --- Get User Role ---
def get_user_role(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Student WHERE UserID = %s", (user_id,))
        if cursor.fetchone():
            return "Student"
        cursor.execute("SELECT * FROM Lecturer WHERE InstID = %s", (user_id,))
        if cursor.fetchone():
            return "Lecturer"
        return "Unknown"
    except Error as e:
        st.error(f"Database error: {e}")
        return "Unknown"

# --- Get Courses ---
def get_courses():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.CourseID, c.CourseName, u.Username 
            FROM Course c
            JOIN Teach t ON c.CourseID = t.CourseID
            JOIN Lecturer l ON t.InstID = l.InstID
            JOIN User u ON l.InstID = u.UserID
        """)
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result
    except Error as e:
        st.error(f"Database error: {e}")
        return []

# --- Get Course Details ---
def get_course_details(course_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Course WHERE CourseID = %s", (course_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result
    except Error as e:
        st.error(f"Database error: {e}")
        return None

# --- Get Assessments ---
def get_assessments(course_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Assessment WHERE CourseID = %s", (course_id,))
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result
    except Error as e:
        st.error(f"Database error: {e}")
        return []

# --- Enroll & Unenroll Course ---
def enroll_in_course(user_id, course_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Enrolled (UserID, CourseID, StartDate, Status) VALUES (%s, %s, CURDATE(), 'Enrolled')", (user_id, course_id))
        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        st.error(f"Database error: {e}")

def unenroll_course(user_id, course_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Enrolled WHERE UserID = %s AND CourseID = %s", (user_id, course_id))
        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        st.error(f"Database error: {e}")

# --- Assessment Completion Check ---
def all_assessments_completed(user_id, course_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT AssmtID FROM Assessment WHERE CourseID = %s", (course_id,))
        assessments = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        for assmt_id in assessments:
            if assmt_id not in st.session_state['results']:
                return False
            if st.session_state['results'][assmt_id] < 60:
                return False
        return True
    except Error as e:
        st.error(f"Database error: {e}")
        return False

# --- Generate PDF Certificate ---
def generate_certificate_pdf(username, course_name):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(width / 2, height - 100, "Certificate of Completion")
    c.setFont("Helvetica", 16)
    c.drawCentredString(width / 2, height - 160, f"This certifies that")
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 190, username)
    c.setFont("Helvetica", 16)
    c.drawCentredString(width / 2, height - 220, f"has successfully completed the course")
    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 250, course_name)
    c.save()
    buffer.seek(0)
    return buffer

# --- Initialize Session State ---
def initialize_session():
    defaults = {
        'is_logged_in': False,
        'username': "",
        'user_id': None,
        'role': None,
        'enrolled_courses': set(),
        'completed_courses': set(),
        'page': "Login",
        'certificates': {},
        'test_clicks': {},
        'attempts': {},
        'results': {},
        'selected_course_id': None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

initialize_session()

# --- Streamlit Config ---
st.set_page_config(page_title="Online Learning Platform", layout="wide")

# --- Custom CSS ---
st.markdown("""
<style>
.centered-title {
    text-align: center;
    color: black;
    font-size: 36px;
    font-weight: bold;
    margin-top: 40px;
    margin-bottom: 20px;
}
.stButton>button {
    background-color: #28a745;
    color: white;
    width: 100%;
    padding: 12px;
    border-radius: 4px;
    font-weight: 600;
    border: 1px solid #ccc;
    margin-top: 1.5rem;
    cursor: pointer;
}
.course-title {
    text-align: center;
    color: black;
    font-size: 36px;
    font-weight: bold;
    margin-top: 10px;
    margin-bottom: 10px;
}
.welcome-container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 5px 0 15px 0;
}
.professor-text, .duration-text {
    font-size: 0.9em;
    color: #555;
    margin-top: -8px;
}
</style>
""", unsafe_allow_html=True)

# --- Sidebar Navigation (Role-Based View) ---
st.sidebar.title("Navigation")
role = st.session_state.get('role', None)
if not st.session_state.is_logged_in:
    page = st.sidebar.radio("Menu", ["Login"])
else:
    if role == "Student":
        page = st.sidebar.radio("Menu", ["My Info", "Enroll", "Course Info", "Exam", "Result", "Certificates", "Feedback", "Logout"])
    elif role == "Lecturer":
        page = st.sidebar.radio("Menu", ["My Info", "Enrolled Students", "Feedback", "Logout"])
    else:
        page = "Login"

st.session_state.page = page

# --- Logout Logic ---
if page == "Logout":
    st.session_state.clear()
    st.rerun()


# --- Login Page ---
if st.session_state.page == "Login":
    st.markdown('<div class="centered-title">Online Learning Platform</div>', unsafe_allow_html=True)
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if username and password:
            valid, user_id = verify_user(username, password)
            if valid:
                st.session_state.is_logged_in = True
                st.session_state.username = username
                st.session_state.user_id = user_id
                st.session_state.role = get_user_role(user_id)
                st.session_state.page = "My Info"
                st.rerun()
            else:
                st.error("❌ Invalid username or password.")
        else:
            st.warning("⚠️ Please enter both username and password.")

# --- My Info Page ---
elif st.session_state.page == "My Info":
    st.markdown(f'<div class="course-title">Welcome, {st.session_state.username}</div>', unsafe_allow_html=True)
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM User WHERE UserID = %s", (st.session_state.user_id,))
        user_data = cursor.fetchone()

        cursor.execute("SELECT * FROM Student WHERE UserID = %s", (st.session_state.user_id,))
        student_data = cursor.fetchone()

        cursor.execute("SELECT * FROM Lecturer WHERE InstID = %s", (st.session_state.user_id,))
        lecturer_data = cursor.fetchone()

        cursor.close()
        conn.close()

        # Display common User info
        info_row = st.columns([1, 2])
        info_row[0].write("User ID")
        info_row[1].write(user_data['UserID'])

        info_row = st.columns([1, 2])
        info_row[0].write("Username")
        info_row[1].write(user_data['Username'])

        info_row = st.columns([1, 2])
        info_row[0].write("Email")
        info_row[1].write(user_data['Email'])

        info_row = st.columns([1, 2])
        info_row[0].write("Password")
        info_row[1].write(user_data['Password'])

        # If Student, show DOB and Address
        if student_data:
            info_row = st.columns([1, 2])
            info_row[0].write("Date of Birth")
            info_row[1].write(student_data['DOB'])

            info_row = st.columns([1, 2])
            info_row[0].write("Address")
            info_row[1].write(student_data['Address'])

        # If Lecturer, show Department, Experience, Rating
        if lecturer_data:
            info_row = st.columns([1, 2])
            info_row[0].write("Department")
            info_row[1].write(lecturer_data['Department'])

            info_row = st.columns([1, 2])
            info_row[0].write("Experience (years)")
            info_row[1].write(lecturer_data['Experience'])

            info_row = st.columns([1, 2])
            info_row[0].write("Rating")
            info_row[1].write(lecturer_data['Rating'])

        if st.session_state.role == "Student":
            st.markdown("---")
            st.subheader("My Courses")
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT c.CourseName, c.Descr, u.Username FROM Enrolled e JOIN Course c ON e.CourseID = c.CourseID JOIN Teach t ON c.CourseID = t.CourseID JOIN Lecturer l ON t.InstID = l.InstID JOIN User u ON l.InstID = u.UserID WHERE e.UserID = %s", (st.session_state.user_id,))
            courses = cursor.fetchall()
            cursor.close()
            conn.close()
            for cname, desc, prof in courses:
                cols = st.columns(3)
                cols[0].write(f"✅ {cname}")
                cols[1].write(desc)
                cols[2].write(f"Professor: {prof}")

    except Error as e:
        st.error(f"Database error: {e}")

# --- Enroll Page ---
elif st.session_state.page == "Enroll":
    st.header("Available Courses")
    courses = get_courses()
    for course_id, course_name, professor_name in courses:
        cols = st.columns([4, 1])
        with cols[0]:
            if st.button(course_name, key=f"course_{course_id}"):
                st.session_state.selected_course_id = course_id
                st.session_state.page = "Course Info"
                st.rerun()
            st.markdown(f'<div class="professor-text">Professor: {professor_name}</div>', unsafe_allow_html=True)
        with cols[1]:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Enrolled WHERE UserID = %s AND CourseID = %s", (st.session_state.user_id, course_id))
            enrolled = cursor.fetchone() is not None
            cursor.close()
            conn.close()
            label = "Enrolled" if enrolled else "Enroll"
            if st.button(label, key=f"enroll_{course_id}"):
                if enrolled:
                    unenroll_course(st.session_state.user_id, course_id)
                else:
                    enroll_in_course(st.session_state.user_id, course_id)
                st.rerun()

# --- Course Info Page ---
elif st.session_state.page == "Course Info":
    st.header("Course Information")
    if st.session_state.selected_course_id:
        course = get_course_details(st.session_state.selected_course_id)
        if course:
            info_row("Course Name", course['CourseName'])
            info_row("Course Number", course['CourseNo'])
            info_row("Description", course['Descr'])
            info_row("Subject", course['Subject'])
            info_row("Prerequisites", course['Prereq'])
            info_row("Grade", course['Grade'])
            info_row("Credits", course['Credit'])

            if st.button("⬅ Back to Enroll"):
                st.session_state.page = "Enroll"
                st.rerun()

# --- Exam Page ---
elif st.session_state.page == "Exam":
    st.header("Assessments")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.CourseID, c.CourseName 
        FROM Enrolled e 
        JOIN Course c ON e.CourseID = c.CourseID 
        WHERE e.UserID = %s
    """, (st.session_state.user_id,))
    enrolled_courses = cursor.fetchall()
    cursor.close()
    conn.close()

    for course_id, course_name in enrolled_courses:
        st.subheader(course_name)
        assessments = get_assessments(course_id)
        for assmt in assessments:
            cols = st.columns([4, 1])
            with cols[0]:
                st.markdown(f"**{assmt['Title']}**")
                st.markdown(f'<div class="duration-text">Type: {assmt["Type"]} | Max Score: {assmt["Score"]} | Duration: 60 mins</div>', unsafe_allow_html=True)
                
                # Get current attempt count
                attempts = st.session_state.attempts.get(assmt['AssmtID'], 0)

                if attempts >= 2:
                    st.success("Assessment Completed!")
                else:
                    attempts_left = 2 - attempts
                    if attempts_left == 1:
                        st.warning("⚠️ 1 attempt left!")
                    else:
                        st.info(f"{attempts_left} attempts left.")

            with cols[1]:
                btn_key = f"take_test_{assmt['AssmtID']}"
                if st.button("Take Test", key=btn_key, disabled=(attempts >= 2)):
                    st.session_state.attempts[assmt['AssmtID']] = attempts + 1
                    # Simulate score (you can replace this with actual test logic)
                    st.session_state.results[assmt['AssmtID']] = 80
                    st.success(f"Test '{assmt['Title']}' completed with score 80%!")
                    st.rerun()


# --- Result Page ---
elif st.session_state.page == "Result":
    st.header("Results")
    for assmt_id, score in st.session_state.results.items():
        attempts = st.session_state.attempts.get(assmt_id, 0)
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Title, CourseID FROM Assessment WHERE AssmtID = %s", (assmt_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row:
            title, course_id = row
            cols = st.columns(3)
            cols[0].write(title)
            cols[1].write(f"Score: {score}")
            cols[2].write(f"Attempts: {attempts}")

    # Show certificate button
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT c.CourseID, c.CourseName FROM Course c JOIN Enrolled e ON c.CourseID = e.CourseID WHERE e.UserID = %s", (st.session_state.user_id,))
    enrolled_courses = cursor.fetchall()
    cursor.close()
    conn.close()

    for course_id, course_name in enrolled_courses:
        if all_assessments_completed(st.session_state.user_id, course_id):
            if st.button(f"Get Certificate for {course_name}", key=f"cert_course_{course_id}"):
                st.session_state.completed_courses.add(course_id)
                st.session_state.page = "Certificates"
                st.session_state.selected_course_id = course_id
                st.rerun()

# --- Certificates Page ---
elif st.session_state.page == "Certificates":
    st.header("Certificate of Completion")
    if st.session_state.selected_course_id in st.session_state.completed_courses:
        course = get_course_details(st.session_state.selected_course_id)
        st.success(f"🎉 Congratulations, {st.session_state.username}! You have successfully completed the course '{course['CourseName']}'.")
        pdf_buffer = generate_certificate_pdf(st.session_state.username, course['CourseName'])
        b64 = base64.b64encode(pdf_buffer.read()).decode()
        href = f'<a href="data:application/pdf;base64,{b64}" download="{course['CourseName']}_certificate.pdf">📥 Download Certificate (PDF)</a>'
        st.markdown(href, unsafe_allow_html=True)
    else:
        st.warning("No completed course selected.")

    if st.button("Back to Results"):
        st.session_state.page = "Result"
        st.rerun()

# --- Feedback Page ---
elif st.session_state.page == "Feedback":
    st.header("Course Feedback")
    if st.session_state.role == "Student":
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT c.CourseID, c.CourseName FROM Course c JOIN Enrolled e ON c.CourseID = e.CourseID WHERE e.UserID = %s", (st.session_state.user_id,))
        courses = cursor.fetchall()
        cursor.close()
        conn.close()

        selected_course = st.selectbox("Select Course", options=[(cid, cname) for cid, cname in courses], format_func=lambda x: x[1])
        comment = st.text_area("Your Comments")
        rating = st.slider("Rating", min_value=1, max_value=5, value=3)

        if st.button("Submit Feedback"):
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("INSERT INTO Feedback (UserID, CourseID, Comment, Rating, FeedbackDate) VALUES (%s, %s, %s, %s, CURDATE())", (st.session_state.user_id, selected_course[0], comment, rating))
                conn.commit()
                cursor.close()
                conn.close()
                st.success("Thank you for your feedback!")
                st.rerun()
            except Error as e:
                st.error(f"Database error: {e}")
    elif st.session_state.role == "Lecturer":
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT CourseID FROM Teach WHERE InstID = %s", (st.session_state.user_id,))
        courses = [row[0] for row in cursor.fetchall()]
        if courses:
            format_courses = ','.join(['%s'] * len(courses))
            cursor.execute(f"SELECT f.Comment, f.Rating, u.Username, c.CourseName FROM Feedback f JOIN User u ON f.UserID = u.UserID JOIN Course c ON f.CourseID = c.CourseID WHERE f.CourseID IN ({format_courses})", tuple(courses))
            feedbacks = cursor.fetchall()
            for comment, rating, username, course in feedbacks:
                st.info(f"Course: {course} | Student: {username} | Rating: {rating}")
                st.write(f"""{comment}""")
        else:
            st.info("No courses assigned.")
        cursor.close()
        conn.close()

# --- Enrolled Students (Lecturer Only) ---
elif st.session_state.page == "Enrolled Students":
    st.header("Enrolled Students")
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT c.CourseID, c.CourseName FROM Teach t JOIN Course c ON t.CourseID = c.CourseID WHERE t.InstID = %s", (st.session_state.user_id,))
    courses = cursor.fetchall()
    for course_id, course_name in courses:
        st.subheader(course_name)
        cursor.execute("SELECT u.Username FROM Enrolled e JOIN User u ON e.UserID = u.UserID WHERE e.CourseID = %s", (course_id,))
        students = cursor.fetchall()
        if students:
            for (username,) in students:
                st.write(f"- {username}")
        else:
            st.write("No students enrolled.")
    cursor.close()
    conn.close()

# --- Fallback ---
else:
    st.warning("Page not found.")