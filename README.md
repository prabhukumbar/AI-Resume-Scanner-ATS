# 🧠 AI-Resume-Scanner (ATS)  
An ATS-style AI Resume Scanner built using **Python, Flask, PyPDF2, and Machine Learning (TF-IDF + Cosine Similarity)**.  
This system analyzes resumes, calculates job match scores, extracts key information, and provides improvement suggestions — similar to Jobscan and modern Applicant Tracking Systems.

---

## 🚀 Features

### ✅ 1. PDF Resume Text Extraction  
- Extracts raw text from any PDF resume using **PyPDF2**  
- Detects email, phone number, skills, projects, and education lines  

### ✅ 2. Job Description Matching  
- User can paste a Job Description (JD)  
- System converts both resume text and JD into numeric vectors using **TF-IDF**  
- Calculates similarity using **Cosine Similarity**  
- Outputs a clear **Job Match %**

### ✅ 3. Resume Score (Out of 100)  
Evaluates your resume based on:  
- Skill coverage  
- Project details  
- Education presence  
- Contact information  

### ✅ 4. Suggestions Engine  
Provides improvement tips such as:  
- Missing important skills  
- Territories where JD match is low  
- Weak sections needing enhancement  
- Resume optimization advice for ATS  

### ✅ 5. Clean Web Dashboard  
- Upload your resume  
- Paste a job description  
- View ATS match score and resume score  
- Preview extracted text and structured output  

---

## 🛠️ Tech Stack

| Component           | Technology                                  |
|---------------------|---------------------------------------------|
| Backend             | Python, Flask                                |
| PDF Text Extraction | PyPDF2                                       |
| Machine Learning    | TF-IDF Vectorization, Cosine Similarity (scikit-learn) |
| Frontend            | HTML, CSS                                     |
| Deployment          | GitHub + Render / similar                      |

---

## 📁 Project Structure

│── app.py
│── requirements.txt
│── Procfile
│── templates/
│ ├─ base.html
│ ├─ index.html
│ └─ result.html
│── static/
└─ style.css