# 🚀 CareerPilot AI – AI-Powered Career Companion

An intelligent AI-powered career assistant that helps students and job seekers prepare for placements, discover relevant job opportunities, identify skill gaps, and improve their interview readiness.

CareerPilot AI brings multiple career preparation tools together in one application, helping candidates make better career decisions and prepare confidently for recruitment.

## ✨ Key Features

### 📄 1. Resume Analyzer
- Upload and analyze resumes in PDF format.
- Extract candidate information, education, technical skills, projects, and experience.
- Generate structured resume insights.
- Identify strengths and areas for improvement.

### 💼 2. Job Recommendations
- Recommend relevant job opportunities based on candidate profiles.
- Match candidate skills with job requirements.
- Display job match scores.
- Help candidates discover suitable career opportunities.

### 🧠 3. Skill Gap Analysis
- Compare existing candidate skills with job requirements.
- Identify missing technical and professional skills.
- Highlight important skills to improve employability.
- Provide guidance for targeted learning.

### 🎯 4. Career Preparation
- Support placement and interview preparation.
- Generate personalized career guidance.
- Help candidates prepare for technical and HR interviews.
- Improve recruitment readiness.

### 🤖 5. AI-Powered Assistance
- Uses an AI model to understand candidate information.
- Generates contextual recommendations.
- Provides intelligent career-related insights.
- Supports multiple resume profiles.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | Interactive web application |
| Groq / LLM API | AI-powered responses |
| PyPDF | PDF resume extraction |
| Pandas | Data processing |
| Git & GitHub | Version control and source management |

## 📂 Project Structure

```text
CareerPilot-AI/
│
├── app.py
├── agent.py
├── tools.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   └── jobs.csv
│
├── tests/
│   └── test_agent.py
│
└── README.md
```

*The structure above is illustrative. Adjust it to match the actual files in the repository.*

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later
- Git
- GitHub account
- API key from a supported LLM provider (optional if demo mode is implemented)

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CareerPilot-AI
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=your_provider_base_url
LLM_MODEL=your_model_name
```

Never commit your actual API key to GitHub.

### 4. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## ☁️ Deployment

CareerPilot AI can be deployed using Streamlit Community Cloud.

1. Push the project to a GitHub repository.
2. Open Streamlit Community Cloud.
3. Connect your GitHub account.
4. Select the CareerPilot AI repository.
5. Set `app.py` as the main application file.
6. Configure the required API credentials under application secrets.
7. Deploy the application.

Once deployed, the application will have a public URL that can be shared with recruiters and other users.

## 🔐 Security

- Store API keys using environment variables or deployment secrets.
- Exclude `.env` files from Git commits.
- Validate uploaded resume files.
- Handle missing or invalid API responses gracefully.
- Avoid exposing sensitive candidate information.

## 🔮 Future Enhancements

- Live job search through external job APIs.
- Cover letter and referral message generation.
- Personalized learning roadmaps.
- Resume improvement suggestions.
- Application tracking dashboard.
- Interview performance evaluation.
- Additional document format support.

## 🎓 Project Objective

The objective of CareerPilot AI is to simplify career discovery and placement preparation by combining resume analysis, job recommendations, skill gap identification, and AI-powered career guidance in one platform.

## 👨‍💻 Project Information

**Project Name:** CareerPilot AI  
**Version:** 2.1  
**Category:** Artificial Intelligence / Generative AI  
**Application:** AI-Powered Career Companion

---

*CareerPilot AI – Navigate Your Career With Confidence.*