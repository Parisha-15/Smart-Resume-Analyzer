import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import mysql.connector  
import re
import pdfplumber
from datetime import datetime
import time
from Priority_Queue import Priority_Queue
import pandas as pd
st.set_page_config(
    page_title = "Smart Resume Analyzer",
    page_icon = r"D:\Python\Project\logo.jpg",
    layout = "wide"
)
if "score_saved" not in st.session_state:
    st.session_state.score_saved = False
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False
if "adminname" not in st.session_state:
    st.session_state.adminname = None 
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False       
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = None    
job_role_skills = {
    'AI Engineer': ['python', 'machine learning', 'deep learning', 'numpy', 'pandas','scikit-learn', 'tensorflow', 'pytorch', 'model deployment', 'rest apis'],
    'Andrid Development': ['java', 'kotlin', 'android studio', 'xml', 'apis', 'git','firebase', 'mvvm', 'gradle'],
    'Automation Engineer': ['python', 'java', 'selenium', 'test automation', 'ci/cd','pytest', 'testng', 'jira'],
    'Backend Development': ['python', 'java', 'django', 'flask', 'spring boot','sql', 'rest apis', 'authentication', 'git'],
    'Big Data Engineer': ['hadoop', 'spark', 'sql', 'python', 'data pipelines','hive', 'kafka', 'etl'],
    'Blockchain Development': ['solidity', 'smart contracts', 'ethereum', 'web3','cryptography', 'truffle', 'ganache'],
    'Cyber Security Analyst': ['networking', 'linux', 'cyber security', 'risk analysis','vulnerability assessment', 'siem', 'incident response'],
    'Computer Vision Engineer': ['python', 'opencv', 'deep learning', 'image processing','cnn', 'tensorflow', 'pytorch'],
    'Cloud Engineer': ['aws', 'azure', 'gcp', 'linux', 'networking','cloud security', 'terraform', 'docker'],
    'Data Science': ['python', 'statistics', 'machine learning', 'sql', 'pandas','numpy', 'data visualization', 'big data'],
    'Data Analyst': ['excel', 'sql', 'python', 'power bi', 'tableau','data cleaning', 'data visualization'],
    'DevOps Engineer': ['linux', 'docker', 'ci/cd', 'kubernetes', 'cloud','jenkins', 'ansible', 'git'],
    'Database Administrator': ['sql', 'database design', 'performance tuning','backup and recovery', 'indexing', 'mysql', 'postgresql'],
    'Embedded Systems Engineer': ['c', 'c++', 'microcontrollers', 'embedded linux','hardware basics', 'rtos'],
    'ETL Developer': ['sql', 'python', 'data warehousing','etl tools', 'airflow', 'data pipelines'],
    'Frontend Developer': ['html', 'css', 'javascript', 'react','responsive design', 'bootstrap', 'git'],
    'Full Stack Development': ['html', 'css', 'javascript', 'python', 'java','sql', 'react', 'nodejs'],
    'Firmware Engineer': ['c', 'c++', 'embedded systems','hardware interfaces', 'device drivers'],
    'Game Development': ['unity', 'unreal engine', 'c#', 'c++','game physics', '3d modeling'],
    'GIS Development': ['gis tools', 'python', 'spatial data','databases', 'qgis', 'geopandas'],
    'Hardware Engineer': ['digital electronics', 'microprocessors','circuit design', 'verilog', 'pcb design'],
    'IoT Engineer': ['embedded systems', 'sensors', 'networking','python', 'c', 'mqtt', 'raspberry pi'],
    'Information Security Analyst': ['security fundamentals', 'risk management','compliance', 'iso 27001', 'auditing'],
    'IT Consultant': ['it fundamentals', 'business analysis','communication', 'stakeholder management'],
    'java Developer': ['java', 'oop', 'spring', 'sql','hibernate', 'rest apis'],
    'Machine Learning Engineer': ['python', 'ml algorithms', 'numpy', 'pandas','model deployment', 'docker', 'mlops'],
    'Mobile App Development': ['flutter', 'react native', 'apis','ui design', 'firebase'],
    'Network Engineer': ['networking', 'tcp/ip', 'routing','switching', 'firewalls', 'dns'],
    'python development': ['python', 'oop', 'libraries','file handling', 'exception handling', 'unit testing'],
    'Product Manager': ['product strategy', 'data analysis','communication', 'agile', 'roadmapping'],
    'Power BI Development': ['power bi', 'dax', 'sql','data visualization', 'data modeling'],
    'QA Engineer': ['manual testing', 'automation basics','test cases', 'bug tracking', 'jira'],
    'Software Engineer': ['programming', 'dsa', 'sql','html', 'css', 'nodejs', 'react','c++', 'python', 'java', 'git'],
    'System Architect': ['system design', 'scalability','databases', 'cloud', 'microservices'],
    'Security Engineer': ['network security', 'encryption','security tools', 'penetration testing'],
    'UI/UX Designer': ['figma', 'ux principles','wireframing', 'prototyping', 'user research'],
    'Web Development': ['html', 'css', 'javascript','responsive design', 'seo basics']
}
class Resume_data:
    def __init__(self):
        self.text = ""
        self.text_lower=""

    # Get job role and resume from User    
    def Extract_data(self):
        self.candidate_name = st.text_input("Candidate Full Name (as on resume)")
        self.user_job = st.selectbox("Select Job Role",list(job_role_skills.keys()))
        user_file = st.file_uploader("Upload Resume",type=["pdf"])
        if user_file is not None:
            with pdfplumber.open(user_file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        self.text+=page_text+"\n"
            
            self.text_lower = self.text.lower()
            
    @staticmethod        
    def spaced(word):
        return r"\s*".join(list(word))
    section_header = {
        "skills": rf"^\s*({spaced('skills')}|{spaced('technical skills')}|{spaced('programming skills')}|{spaced('professional skills')})\s*:?",
        "education": rf"^({spaced('education')}|{spaced('academic')}|{spaced('qualifications')}|{spaced('education and training')})\s*$",
        "experience": rf"^({spaced('experience')}|{spaced('work experience')}|{spaced('professional experience')})\s*$"
    }

    # Find Sections Like Skills, Education and Experience 
    def find_section(self,text):
        positions=[]
        for section, pattern in self.section_header.items():
            for match in re.finditer(pattern, text, re.I | re.M):
                positions.append((match.start(), section))
        positions.sort()
        return positions

    # Extract Sections From User Uploaded Resume
    def extract_section(self,text):
        sections={}
        positions = self.find_section(self.text_lower)
        for i,(start,section_name) in enumerate(positions):
            end = positions[i+1][0] if i+1<len(positions) else len(text)
            content = text[start:end].split("\n", 1)
            sections[section_name] = content[1].strip() if len(content) > 1 else ""
        return sections   

    # Calculate Score Based on User's Skill, Education and Experience
    def calculate_Score(self,section):
        progress_placeholder = st.empty()
        exp_placeholder = st.empty()
        edu_placeholder = st.empty()

        # Calculate Skills score
        self.skill = section.get("skills")
        if not self.skill:
            user_skill = []
            return
        skills_text = self.skill.lower()
        skills_text = skills_text.replace(":", ",")
        user_skills = re.split(r'[,/\n•]\s*|\s{2,}', skills_text)
        cleaned = []
        for s in user_skills:
            s = s.strip()
            if len(s.split()) > 1:
                cleaned.append(s)              
                cleaned.extend(s.split())      
            else:
                cleaned.append(s)
        user_skills = list(set(cleaned))
        remove_words = {"languages", "technologies", "programming", "skills"}
        user_skills = [s.strip() for s in user_skills if s.strip() and s not in remove_words]
        required_skills = job_role_skills.get(self.user_job)
        matched = []
        for req in required_skills:
            for usr in user_skills:
                if req in usr or usr in req:
                    matched.append(req)
        matched = list(set(matched))
        skills_score = round((len(matched)/len(required_skills))*100, 2)

        # Calculate Experience score
        self.experience = section.get("experience")

        if not self.experience:
            total_years = 0
            exp_pct = 0
        else:
            exp = self.experience.lower()
            years = re.findall(r"(?:19|20)\d{2}", exp)
            years = list(map(int, years))

            if len(years) >= 2:
                total_years = max(years) - min(years)
            else:
                total_years = 0

            experience_score = min(10, total_years)
            exp_pct = (experience_score / 10) * 100

        # Calculate Education score
        self.education = section.get("education","").lower()
        education_score = 0
        if self.education:
            if re.search(r"ph\.?d|doctorate", self.education):
                education_score += 30
            elif re.search(r"m\.?tech|m\.?e|master|m\.?s|msc|mba", self.education):
                education_score += 25
            elif re.search(r"b\.?tech|b\.?e|bachelor|b\.?s|bsc", self.education):
                education_score += 20
            elif re.search(r"diploma", self.education):
                education_score += 15
            else:
                education_score = 0  

        with progress_placeholder:
            x = st.progress(0)
            with st.spinner("Calculating Skills...."):
                for i in range(33):
                    time.sleep(0.05)
                    x.progress(i)
            with st.spinner("Calculating Experience...."):
                for i in range(33,66):
                    time.sleep(0.05)
                    x.progress(i)
            with st.spinner("Calculating Education...."):
                for i in range(66,101):
                    time.sleep(0.05)
                    x.progress(i)
                st.markdown("** Calculating Successfully **")        
        if skills_score>80:
            st.success(f"Skills Matching : {skills_score}%")
            st.write(f"Your Skills : {matched}")
            st.write(f"Skills You Must Learn : {list(set(required_skills)-set(matched))}")
            st.success(f"Skills Score : {skills_score}/100")
        elif skills_score>60:
            st.warning(f"Need Little Improvement : {skills_score}%")  
            st.write(f"Your Skills : {matched}")
            st.write(f"Skills You Must Learn : {list(set(required_skills)-set(matched))}")
            st.success(f"Skills Score : {skills_score}/100")
        else:
            st.error(f"Improve More : {skills_score}%")  
            st.write(f"Your Skills : {matched}")
            st.write(f"Skills You Must Learn : {list(set(required_skills)-set(matched))}")
            st.success(f"Skills Score : {skills_score}/100")

        exp_placeholder.success(f"Year Of Experience : {total_years}")
        edu_placeholder.success(f"Education Score : {education_score}/100")


        # Calculate Final Score
        pq = Priority_Queue()
        weights = np.array([0.5, 0.2, 0.3])
        components = np.array([skills_score, education_score, exp_pct])
        self.final_score = np.dot(weights, components)
        st.subheader(f"Final Score : {self.final_score:.2f}")
        if not st.session_state.score_saved:
            cursor.execute(
                "INSERT INTO score_breakdown (skill_score,education_score,experience_score,user_name) VALUES (%s,%s,%s,%s)",
                (skills_score, education_score, exp_pct, st.session_state.username)
            )
            conn.commit()
            st.session_state.score_saved = True
        return self.final_score

conn = mysql.connector.connect(host="localhost",user="root",password="",database="resume_analzer")
cursor = conn.cursor()            
st.sidebar.title("Role Selection")
role = st.sidebar.selectbox("Select role ",["User","Admin"])
if role=="User":
    try:
        r = Resume_data()
        st.title("Smart Resume Analyzer")
        if not st.session_state.logged_in:
            t1,t2 = st.tabs(["Create An Account","Already Have An Account"])
            with t1:
                is_valid=True
                user_name = st.text_input("Username",key="signup_username")
                if user_name!="":
                        if not re.search("[a-zA-z]",user_name):
                            st.warning("User name Must Contains Only Letters")
                            is_valid=False
                password = st.text_input("Password",type="password",key="Signup_password")
                if password!="":
                        if len(password)<8:
                            st.warning("Password lenght must be greater then 8")
                            is_valid=False
                        elif not re.search(r"[a-zA-Z]",password):
                            st.warning("Password must contains letter")
                            is_valid=False
                        elif not re.search(r"[0-9]",password):
                            st.warning("Password must contains digits")
                            is_valid=False
                        elif not re.search(r"[!@#$%^&*(),.?\":{}|<>]",password):
                            st.warning("Password must contain any special character")
                            is_valid=False
                cpassword = st.text_input("Confirm Password",type="password",key="signup_cpassword")
                if password!="" and cpassword!="" and cpassword!=password:
                    st.warning("Current Password Doesn't Match Previous Password")  
                    is_valid=False
                if st.button("Create Account",key="signup_btn") and is_valid:
                    if user_name=="" or password=="" or cpassword=="":
                        st.error("Please Fill All Fields")
                    else:    
                        cursor.execute(
                            "INSERT INTO user_details (user_name,user_password) VALUES(%s,%s)",(user_name,password)
                        )    
                        conn.commit()
                        st.success("Account Created Successfully")
                        st.session_state.logged_in = True
                        st.session_state.username = user_name
                        st.rerun()
            with t2:
                flag = True
                uname = st.text_input("Username",key="login_username")
                p = st.text_input("Password",type="password",key="login_password")
                if st.button("Login",key="login_btn"):
                    if uname=="" or p=="":
                        st.error("Please Fill All Fields")
                    else:
                        cursor.execute(
                            "SELECT * FROM user_details WHERE user_name=%s AND user_password=%s",(uname,p)
                        )              
                        d = cursor.fetchone()
                        conn.commit()
                        if d:
                            st.success("Login Successfully")
                            st.session_state.logged_in = True
                            st.session_state.username = uname
                            st.rerun()
                        else:
                            st.error("Invalid Username or Password. Please Create Account")    
        if st.session_state.logged_in:
            st.success(f"Welcome {st.session_state.username} 👋")
            r.Extract_data()    
            sections = r.extract_section(r.text_lower) 
            if sections!={}:
                upload_time = datetime.now()
                score = r.calculate_Score(sections)
                cursor.execute(
                    "SELECT resume_id FROM resume WHERE username = %s",(st.session_state.username,)
                )
                existing = cursor.fetchone()
                if existing:
                    cursor.execute(
                        "UPDATE resume SET resume_name = %s,final_score = %s,upload_time = %s WHERE username = %s",
                        (r.candidate_name, score, upload_time, st.session_state.username))
                else:
                    if r.user_job is not None:
                        cursor.execute(
                            "INSERT INTO resume (resume_name, final_score, upload_time, username, job_role) VALUES (%s,%s,%s,%s,%s)",
                            (r.candidate_name, score, upload_time, st.session_state.username, r.user_job)
                        )    
                conn.commit()    
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = None
            st.rerun()    
    except(Exception) as e:
        st.error(e)
else:
    if not st.session_state.admin_logged_in:
        st.title("Admin Details")
        aname = st.text_input("Adminname",key="login_admin")
        ap = st.text_input("Password",type="password",key="login_password")
        if st.button("Login",key="login_btn"):
            if aname=="" or ap=="":
                st.error("Please Fill All Fields")
            else:
                cursor.execute(
                    "SELECT * FROM admin WHERE admin_name=%s AND admin_password=%s",(aname,ap)
                )              
                d = cursor.fetchone()
                conn.commit()
                if d:
                    st.success("Admin Login Successfully")
                    st.session_state.admin_logged_in = True
                    st.session_state.adminname = aname
                    st.rerun()
                else:
                    st.error("Invalid Admin name or Password")
    if st.session_state.admin_logged_in:
        st.subheader("Admin Dashboard")   
        option = st.selectbox("Admin Panel",["Dashboard","User Data","Resume Data","Add Admin","Delete Admin","Top Resumes","Resume Score Breakdown","View Analysis"])  
        match option:
            case 'User Data':
                cursor.execute(
                    "SELECT * FROM user_details"
                )
                data = cursor.fetchall()
                if not data:
                    st.warning("No Data Found!!")
                else:    
                    st.subheader("User Data")
                    labels = ["User ID","User Name","User Password"]
                    df = pd.DataFrame(data,columns=labels)
                    st.dataframe(df, use_container_width=True)
            case 'Resume Data':
                cursor.execute(
                    "SELECT * FROM resume"
                )
                data = cursor.fetchall()
                if not data:
                    st.warning("No Data Found!!")
                else:    
                    st.subheader("Resume Data")
                    labels = ["resume ID","Resume Name","Final Score","Upload Time","User Name","Job Role"]
                    df = pd.DataFrame(data,columns=labels)
                    df["Upload Time"] = df["Upload Time"].dt.strftime("%d-%m-%Y %H:%M:%S")
                    st.dataframe(df, use_container_width=True)
            case 'Add Admin':
                name = st.text_input('New Admin name')
                apass = st.text_input('Set Password',type="password")
                if st.button("Add Admin"):
                    if name=="" and apass=="":
                        st.warning("Fill Fields!!")
                    else:
                        st.success("Admin Added Successfully")    
                        cursor.execute(
                            "INSERT INTO admin (admin_name,admin_password) VALUES(%s,%s)",(name,apass)
                        )
                        conn.commit()
            case 'Delete Admin':
                name = st.text_input("Admin name that you want to delete")
                if st.button("Delete Admin"):
                    if name=="":
                        st.warning("Please enter Admin name!!!")
                    elif name=="Admin":
                        st.warning("You Cannot Delete Super Admin!!!")    
                    else:
                        cursor.execute(
                            "DELETE FROM admin WHERE admin_name=%s", (name,)
                        )    
                        conn.commit()
                        st.success("Admin Deleted Successfully!!")
            case 'Top Resumes':
                st.subheader("Top 5 Resumes")
                cursor.execute(
                    "SELECT * FROM resume"
                )
                data = cursor.fetchall()
                if not data:
                    st.warning("No Resume Found!!")
                else:
                    pq = Priority_Queue()
                    for row in data:
                        pq.push((row[2],row))
                    top_resume=[]
                    for _ in range(min(5,len(data))):
                        item = pq.pop()
                        if item:
                            top_resume.append(item[1])
                    labels = ["resume ID","Resume Name","Final Score","Upload Time","User Name","Job Role"]
                    df = pd.DataFrame(top_resume,columns=labels)
                    df["Upload Time"] = df["Upload Time"].dt.strftime("%d-%m-%Y %H:%M:%S")
                    st.dataframe(df, use_container_width=True)                 
            case 'Resume Score Breakdown':
                st.subheader("Resume Score Breakdown")
                labels = ["Resume ID","Skill Score","Education Score","Experience Score","User name"]
                cursor.execute(
                    "SELECT * FROM score_breakdown"
                )                  
                data = cursor.fetchall()
                if not data:
                    st.warning("No Data Found")
                else:
                    df = pd.DataFrame(data,columns=labels)
                    st.dataframe(df,use_container_width=True)   
            case 'View Analysis':
                cursor.execute("SELECT DISTINCT job_role FROM resume")
                roles = [r[0] for r in cursor.fetchall()]
                job_role = st.selectbox("Select Job Role", roles)  
                if st.button("View Analysis"):
                    if job_role is None or job_role == "":
                        st.error("Please select a valid job role")
                    else:
                        cursor.execute(
                            "SELECT * FROM resume WHERE LOWER(job_role)=LOWER(%s)",
                            (job_role.lower(),)
                        )
                        data = cursor.fetchall()
                        name = []
                        scores = []

                        for row in data:
                            name.append(row[1])
                            scores.append(row[2])
                        scores_np = np.array(scores)
                        avg_score = np.mean(scores_np)
                        max_score = np.max(scores_np)
                        min_score = np.min(scores_np)
                        if len(name) > 0:
                            st.metric("Average Score", round(avg_score, 2))
                            st.metric("Best Score", max_score)
                            st.metric("Lowest Score", min_score)
                            y_pos = np.arange(len(name))

                            plt.barh(y_pos, scores_np)
                            plt.yticks(y_pos, name)
                            plt.xlabel("Final Score")
                            plt.ylabel("Candidate Name")
                            plt.title(f"Resume Analysis for {job_role}")
                            st.pyplot(plt)
                            # if st.download_button("Download Analysis",data=)  
                        else:
                            st.warning("No data found for this job role")

    if st.button("Logout"):
        st.session_state.admin_logged_in = False
        st.session_state.adminname = None
        st.rerun()              