import pandas as pd
import plotly.express as px
import streamlit as st
import random
from datetime import datetime, timedelta

# --- 1. Generate Mock Data ---
@st.cache_data # Cache the data generation for better performance
def generate_mock_data(num_students=50, num_courses=5):
    student_data = []
    course_names = [f"Course {chr(65 + i)}" for i in range(num_courses)]
    grade_letters = ['A', 'B', 'C', 'D', 'F']
    semesters = ['Fall 2023', 'Spring 2024', 'Fall 2024', 'Spring 2025', 'Fall 2025'] # Added a new semester

    for i in range(num_students):
        student_id = f"S{1000 + i}"
        student_name = f"Student {i+1}"
        age = random.randint(18, 24)
        gender = random.choice(['Male', 'Female', 'Non-binary'])
        major = random.choice(['Computer Science', 'Engineering', 'Mathematics', 'Physics', 'Chemistry', 'Biology', 'Arts', 'Business'])

        # Each student takes courses in 1 to N semesters
        selected_semesters = random.sample(semesters, k=random.randint(1, len(semesters)))
        for semester in selected_semesters:
            # Each student takes 1 to N courses per semester
            selected_courses = random.sample(course_names, k=random.randint(1, num_courses))
            for course_name in selected_courses:
                midterm_score = random.randint(50, 100)
                final_score = random.randint(50, 100)
                overall_grade = int((midterm_score * 0.4) + (final_score * 0.6))
                grade_letter = 'F'
                if overall_grade >= 90:
                    grade_letter = 'A'
                elif overall_grade >= 80:
                    grade_letter = 'B'
                elif overall_grade >= 70:
                    grade_letter = 'C'
                elif overall_grade >= 60:
                    grade_letter = 'D'
                else:
                    grade_letter = 'F'

                attendance_percentage = random.randint(70, 100)
                submission_count = random.randint(5, 10)
                total_assignments = 10
                last_activity = (datetime.now() - timedelta(days=random.randint(1, 60))).strftime('%Y-%m-%d %H:%M:%S') # More varied recent activity

                student_data.append({
                    'StudentID': student_id,
                    'StudentName': student_name,
                    'Age': age,
                    'Gender': gender,
                    'Major': major,
                    'Semester': semester,
                    'Course': course_name,
                    'MidtermScore': midterm_score,
                    'FinalScore': final_score,
                    'OverallGrade': overall_grade,
                    'GradeLetter': grade_letter,
                    'AttendancePercentage': attendance_percentage,
                    'AssignmentsSubmitted': submission_count,
                    'TotalAssignments': total_assignments,
                    'LastActivity': last_activity
                })
    return pd.DataFrame(student_data)

df = generate_mock_data()

# --- Streamlit Dashboard Layout ---

st.set_page_config(layout="wide", page_title="Student Dashboard", page_icon="🎓")

st.title("🎓 Student Performance Dashboard")

# Sidebar for student selection
st.sidebar.header("Select Student")
student_names = sorted(df['StudentName'].unique())
selected_student = st.sidebar.selectbox("Choose a Student:", student_names)

# --- Dashboard Content ---

if selected_student:
    student_df = df[df['StudentName'] == selected_student].copy()

    if student_df.empty:
        st.warning(f"No data found for {selected_student}")
    else:
        st.header(f"Dashboard for {selected_student}")

        # 1. Student Profile
        st.subheader("Student Profile")
        profile = student_df[['StudentID', 'Age', 'Gender', 'Major']].iloc[0].to_dict()
        st.write(f"**Student ID:** {profile['StudentID']}")
        st.write(f"**Age:** {profile['Age']}")
        st.write(f"**Gender:** {profile['Gender']}")
        st.write(f"**Major:** {profile['Major']}")

        st.markdown("---") # Separator

        # 2. Course Performance Table
        st.subheader("Course Performance")
        st.dataframe(student_df[['Semester', 'Course', 'MidtermScore', 'FinalScore', 'OverallGrade', 'GradeLetter', 'AttendancePercentage', 'AssignmentsSubmitted', 'TotalAssignments']].sort_values(by=['Semester', 'Course']).reset_index(drop=True), use_container_width=True)

        st.markdown("---")

        # Layout for charts (using columns)
        col1, col2 = st.columns(2)

        with col1:
            # 3. Overall Grade Distribution (for selected student's courses compared to all students)
            st.subheader("Grade Distribution (Student vs. All in their Courses)")
            unique_courses_of_student = student_df['Course'].unique()
            df_relevant_courses = df[df['Course'].isin(unique_courses_of_student)]

            fig_grade_dist = px.histogram(df_relevant_courses, x='GradeLetter', color='StudentName',
                                          category_orders={"GradeLetter": ['A', 'B', 'C', 'D', 'F']},
                                          title="Grade Distribution Across Relevant Courses",
                                          labels={'GradeLetter': 'Grade Letter', 'count': 'Number of Grades'},
                                          barmode='group')
            # Highlight the selected student's grades
            for student_name in df_relevant_courses['StudentName'].unique():
                if student_name == selected_student:
                    fig_grade_dist.update_traces(selector=dict(name=student_name), marker_line_width=2, marker_line_color='black')
                else:
                    fig_grade_dist.update_traces(selector=dict(name=student_name), opacity=0.3)

            st.plotly_chart(fig_grade_dist, use_container_width=True)

        with col2:
            # 4. Grade Trend over Semesters (Line Chart)
            st.subheader("Grade Trend Over Semesters")
            # Ensure 'Semester' is sortable by creating a key
            def get_semester_sort_key(semester):
                parts = semester.split(' ')
                year = int(parts[1])
                season_order = {'Fall': 0, 'Spring': 1} # Fall comes before Spring in academic year
                return (year, season_order.get(parts[0], 99))

            student_df['SemesterSortKey'] = student_df['Semester'].apply(get_semester_sort_key)
            student_df_sorted = student_df.sort_values(by=['SemesterSortKey', 'Course'])

            fig_grade_trend = px.line(student_df_sorted, x='Semester', y='OverallGrade', color='Course',
                                       markers=True, title="Overall Grade Trend by Semester and Course",
                                       labels={'OverallGrade': 'Overall Grade', 'Semester': 'Semester'})
            fig_grade_trend.update_layout(xaxis_title="Semester", yaxis_title="Overall Grade")
            st.plotly_chart(fig_grade_trend, use_container_width=True)

        st.markdown("---")

        col3, col4 = st.columns(2)

        with col3:
            # 5. Attendance Percentage by Course (Bar Chart)
            st.subheader("Attendance Percentage by Course")
            fig_attendance = px.bar(student_df, x='Course', y='AttendancePercentage',
                                    title="Attendance Percentage by Course",
                                    labels={'AttendancePercentage': 'Attendance (%)', 'Course': 'Course'},
                                    color='AttendancePercentage', # Color by attendance for visual cue
                                    color_continuous_scale=px.colors.sequential.Teal)
            st.plotly_chart(fig_attendance, use_container_width=True)

        with col4:
            # 6. Assignments Submitted vs. Total Assignments (Bar Chart)
            st.subheader("Assignments Submitted vs. Total Assignments")
            student_df['AssignmentsRemaining'] = student_df['TotalAssignments'] - student_df['AssignmentsSubmitted']
            fig_assignments = px.bar(student_df.melt(id_vars=['Course'], value_vars=['AssignmentsSubmitted', 'AssignmentsRemaining'], var_name='AssignmentStatus', value_name='Count'),
                                     x='Course', y='Count', color='AssignmentStatus',
                                     title="Assignments Submitted vs. Remaining by Course",
                                     labels={'Count': 'Number of Assignments', 'Course': 'Course', 'AssignmentStatus': 'Status'},
                                     barmode='group',
                                     color_discrete_map={'AssignmentsSubmitted': 'lightseagreen', 'AssignmentsRemaining': 'salmon'})
            st.plotly_chart(fig_assignments, use_container_width=True)

        st.markdown("---")

        # 7. Last Activity
        st.subheader("Last Activity in Courses")
        for index, row in student_df.iterrows():
            st.markdown(f"- **{row['Course']}:** {row['LastActivity']}")
else:
    st.info("Please select a student from the sidebar to view their dashboard.")