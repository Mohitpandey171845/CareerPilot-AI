"""
agent.py - The "brain" of the agent.

A chatbot answers once. An agent works in a loop:
    think -> pick a tool -> read the result -> think again -> ... -> final answer
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tools import TOOL_FUNCTIONS, TOOLS

load_dotenv()

# Works with any OpenAI-compatible provider that has a free tier (Groq, Gemini, ...).
# Set these three values in your .env file.
MODEL = os.getenv("LLM_MODEL")
_client = None


def get_client() -> OpenAI:
    """Create the LLM client once, the first time we need it."""
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("LLM_API_KEY"), base_url=os.getenv("LLM_BASE_URL"))
    return _client

MAX_STEPS = 6  # safety limit so the agent can never loop forever

SYSTEM_PROMPT = """You are an AI Placement Agent for Indian engineering students.
Your goal: help the student find the best-matching jobs and get ready to apply.

Steps:
1. Call search_jobs with the student's skills, preferred roles and batch.
2. Call skill_gap_report for the top jobs you found.
3. Call get_job_details for the single best job.
4. Write the final answer in Markdown with three sections:
   ## Top Matches - each job with match score, why it fits, and apply link
   ## Skill Gaps - top 3 skills to learn next and why
   ## Referral Message - a short, polite LinkedIn message for the best job

Rules: only mention jobs returned by the tools. Never invent companies, links or numbers."""


def extract_profile(resume_text: str) -> dict:
    """Extract a structured candidate profile without inventing missing details."""
    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("The resume text is empty.")

    response = get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful resume parser. Extract ONLY information explicitly "
                    "supported by the resume. Never guess, infer, or invent employers, dates, "
                    "degrees, grades, certifications, experience, projects, or skills. "
                    "Return valid JSON only with these keys: "
                    "name (string), batch (graduation year as string or empty string), "
                    "education (list of concise strings), "
                    "experience (list of concise strings; include internships only if stated), "
                    "skills (list of short skill names), "
                    "preferred_roles (list of role names supported by the resume, or empty list), "
                    "projects (list of concise strings), "
                    "certifications (list of strings), "
                    "summary (one short factual sentence, or empty string). "
                    "Do not include phone numbers, email addresses, or street addresses. "
                    "If a section is absent, return an empty list or empty string."
                ),
            },
            {"role": "user", "content": resume_text[:24000]},
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    content = response.choices[0].message.content or "{}"
    try:
        profile = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("The AI returned an unreadable resume profile.") from exc

    if not isinstance(profile, dict):
        raise ValueError("The AI returned an invalid resume profile.")

    list_fields = ("education", "experience", "skills", "preferred_roles",
                   "projects", "certifications")
    for field in list_fields:
        value = profile.get(field, [])
        if isinstance(value, str):
            value = [value] if value.strip() else []
        if not isinstance(value, list):
            value = []
        profile[field] = [str(item).strip() for item in value if str(item).strip()]

    for field in ("name", "batch", "summary"):
        value = profile.get(field, "")
        profile[field] = str(value).strip() if value is not None else ""

    return normalize_profile_skills(profile)


def normalize_profile_skills(profile: dict) -> dict:
    """Canonicalize skill aliases and infer likely roles from resume evidence."""
    from tools import normalize_skill

    raw = profile.get("skills", [])
    if isinstance(raw, str):
        raw = [raw]
    skills, seen = [], set()
    for item in raw if isinstance(raw, list) else []:
        value = normalize_skill(item)
        if value and value not in seen:
            skills.append(value)
            seen.add(value)
    profile["skills"] = skills

    roles = profile.get("preferred_roles", [])
    if isinstance(roles, str):
        roles = [roles] if roles.strip().lower() not in {"", "not specified", "none", "n/a"} else []
    if not isinstance(roles, list):
        roles = []

    if not roles:
        found = set(skills)
        rules = [
            ({"java", "spring boot"}, "Java Developer"),
            ({"python", "django", "flask", "fastapi"}, "Python Developer"),
            ({"node.js", "express.js", "rest api", "mongodb"}, "Backend Developer"),
            ({"react", "javascript", "typescript", "html", "css"}, "Frontend Developer"),
            ({"docker", "kubernetes", "jenkins", "aws", "azure", "linux", "ci/cd"}, "DevOps / Cloud Engineer"),
            ({"machine learning", "deep learning", "generative ai", "llm"}, "AI / ML Engineer"),
            ({"sql", "mysql", "postgresql", "power bi", "tableau", "excel"}, "Data Analyst"),
        ]
        roles = [role for triggers, role in rules if found.intersection(triggers)]
        if not roles:
            roles = ["Software Engineer"]
    profile["preferred_roles"] = roles
    return profile


def run_agent(profile: dict, on_step=print) -> str:
    """The agent loop. `on_step` lets the UI show each step live."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Here is my profile: {json.dumps(profile)}"},
    ]

    for step in range(1, MAX_STEPS + 1):
        response = get_client().chat.completions.create(model=MODEL, messages=messages, tools=TOOLS)
        message = response.choices[0].message

        # No tool requested -> the agent is done, this is the final answer
        if not message.tool_calls:
            return message.content

        messages.append(message.model_dump(exclude_none=True))  # remember what the agent asked for
        for call in message.tool_calls:
            args = json.loads(call.function.arguments)
            on_step(f"Step {step}: calling `{call.function.name}`")
            result = TOOL_FUNCTIONS[call.function.name](**args)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "Stopped after the step limit. Try again with a clearer resume."


# ---------- Demo mode: no API key needed ----------
# Runs the SAME tools in a fixed order, so you can try the app before getting a key.
# The real agent above lets the LLM choose the steps and write the report.

KNOWN_SKILLS = [
    "python", "java", "c++", "c", "c#", "javascript", "typescript", "sql", "mysql",
    "postgresql", "mongodb", "html", "css", "react", "angular", "node.js", "express.js",
    "fastapi", "django", "flask", "spring boot", "rest api", "git", "github", "docker",
    "kubernetes", "jenkins", "aws", "azure", "linux", "pandas", "numpy", "machine learning",
    "deep learning", "natural language processing", "generative ai", "llm", "data analysis",
    "data structures", "algorithms", "dsa", "object oriented programming", "oops",
    "operating systems", "computer networks", "power bi", "tableau", "excel",
    "problem solving", "communication", " selenium", "postman", "maven", "gradle",
]


def _clean_resume_lines(resume_text: str) -> list:
    import re
    return [
        re.sub(r"\s+", " ", line).strip(" •|-\t")
        for line in resume_text.splitlines()
        if re.sub(r"\s+", " ", line).strip(" •|-\t")
    ]


def _extract_section(lines: list, headings: tuple) -> list:
    """Collect lines below a known heading until the next common section heading."""
    import re
    heading_pattern = re.compile(
        r"^(education|academic details|academic qualifications|experience|work experience|"
        r"professional experience|internships?|projects?|personal projects|technical skills|"
        r"skills|certifications?|certificates|achievements|awards|summary|profile|"
        r"career objective|objective|interests|activities|positions of responsibility)\s*:?$",
        re.I,
    )
    wanted = {h.lower() for h in headings}
    active = False
    collected = []
    for line in lines:
        normalized = line.strip().lower().rstrip(":")
        if normalized in wanted:
            active = True
            continue
        if heading_pattern.match(line.strip()):
            if active:
                break
            active = False
            continue
        if active:
            collected.append(line)
    return collected


def _compact_entries(lines: list, limit: int = 8) -> list:
    entries = []
    for line in lines:
        line = line.strip(" •|-")
        if len(line) >= 3 and line not in entries:
            entries.append(line[:260])
        if len(entries) >= limit:
            break
    return entries


def demo_extract_profile(resume_text: str) -> dict:
    """Offline resume parser: conservative keyword and section-based extraction."""
    import re

    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("The resume text is empty.")

    lines = _clean_resume_lines(resume_text)
    text = resume_text.lower()

    # A heading or a likely name is preferable to blindly treating the first line as a name.
    name = "Student"
    for line in lines[:8]:
        candidate = re.sub(r"[^A-Za-z .'-]", "", line).strip()
        words = candidate.split()
        if 2 <= len(words) <= 4 and not re.search(
            r"\b(resume|curriculum vitae|student|engineer|developer|profile)\b", candidate, re.I
        ):
            name = candidate
            break

    years = re.findall(r"\b(20\d{2})\b", resume_text)
    batch = ""
    if years:
        # Prefer a future/recent graduation year if it appears near education/batch wording.
        for line in lines:
            if re.search(r"\b(batch|graduat|passing|expected|year of completion)\b", line, re.I):
                match = re.search(r"\b(20\d{2})\b", line)
                if match:
                    batch = match.group(1)
                    break
        if not batch:
            batch = years[-1]

    skills = []
    for skill in KNOWN_SKILLS:
        normalized = skill.strip()
        if not normalized:
            continue
        pattern = r"(?<![a-z0-9+#])" + re.escape(normalized.lower()) + r"(?![a-z0-9+#])"
        if re.search(pattern, text):
            skills.append(normalized)

    education = _compact_entries(
        _extract_section(lines, ("education", "academic details", "academic qualifications"))
    )
    experience = _compact_entries(
        _extract_section(lines, ("experience", "work experience", "professional experience", "internships", "internship"))
    )
    projects = _compact_entries(
        _extract_section(lines, ("projects", "personal projects"))
    )
    certifications = _compact_entries(
        _extract_section(lines, ("certifications", "certificates"))
    )

    # If the resume has project-like headings but no explicit section, don't fabricate projects.
    preferred_roles = []
    role_rules = [
        (("java", "spring boot", "oops", "dsa"), "Java Developer"),
        (("python", "django", "flask", "fastapi"), "Python Developer"),
        (("react", "javascript", "typescript", "html", "css"), "Frontend Developer"),
        (("node.js", "express.js", "mongodb", "rest api"), "Backend Developer"),
        (("machine learning", "deep learning", "generative ai", "llm"), "AI/ML Engineer"),
        (("sql", "mysql", "postgresql", "power bi", "tableau"), "Data Analyst"),
        (("docker", "kubernetes", "jenkins", "aws", "azure", "linux"), "DevOps/Cloud Engineer"),
    ]
    for triggers, role in role_rules:
        if any(skill in skills for skill in triggers):
            preferred_roles.append(role)
    if not preferred_roles:
        preferred_roles = ["Software Engineer"]

    summary = ""
    for line in lines:
        if re.match(r"^(summary|profile|career objective|objective)\s*:?\s+", line, re.I):
            summary = re.sub(r"^(summary|profile|career objective|objective)\s*:?\s*", "", line, flags=re.I)
            break

    profile = {
        "name": name,
        "batch": batch,
        "education": education,
        "experience": experience,
        "skills": skills,
        "preferred_roles": preferred_roles,
        "projects": projects,
        "certifications": certifications,
        "summary": summary,
    }
    return normalize_profile_skills(profile)


def run_demo_agent(profile: dict, on_step=print) -> str:
    """Calls the real tools in a fixed order and fills a simple report template."""
    from tools import get_job_details, search_jobs, skill_gap_report

    on_step("Step 1: calling `search_jobs`")
    jobs = json.loads(search_jobs(profile["skills"], profile["preferred_roles"], profile["batch"], top_k=5))
    on_step("Step 2: calling `skill_gap_report`")
    gaps = json.loads(skill_gap_report(profile["skills"], [j["job_id"] for j in jobs]))
    on_step("Step 3: calling `get_job_details`")
    best = json.loads(get_job_details(jobs[0]["job_id"]))

    lines = ["## Top Matches"]
    for j in jobs[:3]:
        lines.append(f"- **{j['title']}**, {j['company']} ({j['location']}): **{j['match_score']}% match**. "
                     f"You have: {', '.join(j['matched_skills'])}. [Apply]({j['apply_link']})")
    lines.append("\n## Skill Gaps")
    for g in gaps[:3]:
        lines.append(f"- **{g['skill']}**: needed in {g['missing_in_jobs']} of your top {g['out_of']} jobs")
    lines.append("\n## Referral Message")
    lines.append(f"> Hi! I'm a {profile['batch']} batch student skilled in {', '.join(profile['skills'][:4])}. "
                 f"I'm applying for the {best['title']} role at {best['company']} and would be grateful "
                 f"for a referral. Happy to share my resume and projects. Thank you!")
    return "\n".join(lines)


# ============================================================
# PERSONALIZED INTERVIEW QUESTION GENERATOR
# ============================================================

def generate_interview_questions(profile: dict) -> list:
    """
    Generate interview questions and sample answers using
    the candidate's extracted resume profile.
    """

    skills = profile.get("skills", [])
    projects = profile.get("projects", [])
    preferred_roles = profile.get("preferred_roles", "Software Engineer")

    prompt = f"""
Create a personalized placement interview preparation set
using ONLY the candidate information provided below.

Candidate profile:
{json.dumps(profile, ensure_ascii=False)}

Generate:
1. Five technical questions based on the candidate's skills.
2. Three project questions based on the candidate's actual projects.
3. Two HR questions relevant to a fresher.

Rules:
- Questions must be relevant to the supplied resume.
- Do not invent projects, work experience, or certifications.
- If project details are limited, ask questions about the
  project title and technologies that the candidate can explain.
- Include a clear, beginner-friendly sample answer for each question.
- Answers should help the candidate understand the concept,
  not encourage memorizing responses.
- Keep answers concise and suitable for a fresher interview.
- Use a mix of beginner and intermediate difficulty.

Return JSON only in this format:
{{
  "questions": [
    {{
      "category": "Technical",
      "difficulty": "Beginner",
      "question": "Question text",
      "sample_answer": "Sample answer"
    }}
  ]
}}
"""

    response = get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a technical interview coach for engineering students. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.5
    )

    result = json.loads(response.choices[0].message.content)
    questions = result.get("questions", [])

    if not isinstance(questions, list):
        raise ValueError("The AI returned an invalid question format.")

    clean_questions = []

    for item in questions:
        if isinstance(item, str):
            clean_questions.append({
                "category": "General",
                "difficulty": "Beginner",
                "question": item.strip(),
                "sample_answer": (
                    "Prepare an answer using your technical knowledge "
                    "and practical examples."
                )
            })

        elif isinstance(item, dict):
            question_text = str(item.get("question", "")).strip()

            # Ignore malformed entries that do not contain a question.
            if question_text:
                clean_questions.append({
                    "category": str(item.get("category", "General")),
                    "difficulty": str(item.get("difficulty", "Beginner")),
                    "question": question_text,
                    "sample_answer": str(item.get("sample_answer", ""))
                })

    return clean_questions


def demo_generate_interview_questions(profile: dict) -> list:
    """
    Generate basic personalized questions without an API key.
    Questions are selected from the candidate's detected skills.
    """

    skills = [
        str(skill).lower()
        for skill in profile.get("skills", [])
    ]

    projects = profile.get("projects", [])

    question_bank = {
        "java": [
            (
                "Explain the four pillars of OOP in Java.",
                "The four pillars are encapsulation, inheritance, polymorphism, and abstraction. They help organize code and improve reusability."
            ),
            (
                "What is the difference between an interface and an abstract class?",
                "An interface defines a contract that implementing classes follow. An abstract class can contain both abstract and implemented methods, along with instance variables."
            )
        ],
        "python": [
            (
                "What are the main features of Python?",
                "Python is a high-level, interpreted language known for readable syntax, dynamic typing, and a large collection of libraries."
            ),
            (
                "What is the difference between a list and a tuple?",
                "A list is mutable, so its contents can be changed. A tuple is immutable after creation."
            )
        ],
        "sql": [
            (
                "What is the difference between WHERE and HAVING?",
                "WHERE filters rows before grouping. HAVING filters groups after GROUP BY."
            ),
            (
                "What is a primary key?",
                "A primary key uniquely identifies each row in a database table and cannot contain NULL values."
            )
        ],
        "docker": [
            (
                "What is the difference between a Docker image and a container?",
                "An image is a packaged template containing application code and dependencies. A container is a running instance of that image."
            )
        ],
        "kubernetes": [
            (
                "What is Kubernetes used for?",
                "Kubernetes manages containerized applications. It helps with deployment, scaling, service discovery, and maintaining application availability."
            )
        ],
        "git": [
            (
                "What is the difference between git pull and git fetch?",
                "git fetch downloads remote changes without merging them. git pull downloads the changes and integrates them into the current branch."
            )
        ],
        "dsa": [
            (
                "What is the difference between an array and a linked list?",
                "Arrays store elements in contiguous memory locations and support indexed access. Linked lists use connected nodes and allow flexible insertion and deletion."
            )
        ],
        "aws": [
            (
                "What is cloud computing?",
                "Cloud computing provides computing resources such as servers, storage, and databases over the internet."
            )
        ],
        "node.js": [
            (
                "What is Node.js?",
                "Node.js is a JavaScript runtime that allows JavaScript to run outside the browser, commonly for backend applications."
            )
        ],
        "react": [
            (
                "What are React components?",
                "Components are reusable building blocks of a React application. They can contain UI and application logic."
            )
        ],
        "machine learning": [
            (
                "What is the difference between supervised and unsupervised learning?",
                "Supervised learning uses labelled data. Unsupervised learning finds patterns in data without predefined labels."
            )
        ]
    }

    questions = []
    used_questions = set()

    # Technical questions based on detected skills
    for skill in skills:
        for question, answer in question_bank.get(skill, []):
            if question not in used_questions:
                questions.append({
                    "category": "Technical",
                    "difficulty": "Beginner",
                    "question": question,
                    "sample_answer": answer
                })
                used_questions.add(question)

            if len(questions) >= 5:
                break

        if len(questions) >= 5:
            break

    # Fallback if the resume contains skills not in the demo bank
    if not questions:
        for skill in skills[:5]:
            questions.append({
                "category": "Technical",
                "difficulty": "Beginner",
                "question": f"Explain your understanding of {skill}. Where have you used it?",
                "sample_answer": (
                    f"{skill} is one of the skills identified in my resume. "
                    "I would explain its purpose, important concepts, and how "
                    "I have practised it through learning or projects."
                )
            })

    # Project questions based on actual extracted project names
    for project in projects[:3]:
        questions.append({
            "category": "Project",
            "difficulty": "Intermediate",
            "question": f"Can you explain the architecture and main features of your project: {project}?",
            "sample_answer": (
                f"I would explain the purpose of {project}, the technologies "
                "used, the main components, my contribution, challenges, "
                "and what I learned while developing it."
            )
        })

    # HR questions
    questions.extend([
        {
            "category": "HR",
            "difficulty": "Beginner",
            "question": "Tell me about yourself.",
            "sample_answer": (
                "I am a final-year engineering student interested in software "
                "development. I have worked with the technical skills and "
                "projects mentioned in my resume. I enjoy learning new "
                "technologies and improving my problem-solving skills."
            )
        },
        {
            "category": "HR",
            "difficulty": "Beginner",
            "question": "Why should we hire you as a fresher?",
            "sample_answer": (
                "I am willing to learn, adapt to new technologies, and work "
                "with a team. My academic projects have helped me develop "
                "technical and problem-solving skills, and I am ready to "
                "apply them in a professional environment."
            )
        }
    ])

    return questions

# ============================================================
# MOCK INTERVIEW ANSWER EVALUATION
# ============================================================

def evaluate_interview_answer(
    question: str,
    answer: str,
    profile: dict
) -> dict:
    """Evaluate a candidate's practice answer using the AI model."""

    response = get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a supportive technical interview coach "
                    "for engineering students and freshers. Evaluate "
                    "answers constructively. Do not assume experience "
                    "or achievements that the candidate has not stated. "
                    "Be accurate, specific, and encouraging. Return JSON only."
                )
            },
            {
                "role": "user",
                "content": f"""
Candidate profile:
{json.dumps(profile, ensure_ascii=False)}

Interview question:
{question}

Candidate's answer:
{answer}

Evaluate the answer and return JSON with these keys:
{{
  "assessment": "A short overall assessment",
  "strengths": ["Specific strength 1", "Specific strength 2"],
  "improvements": ["Specific improvement 1", "Specific improvement 2"],
  "suggestion": "One practical way to improve this answer"
}}

If the answer is incomplete or incorrect, explain what is missing.
Do not invent facts about the candidate.
"""
            }
        ],
        response_format={"type": "json_object"},
        temperature=0.3
    )

    result = json.loads(response.choices[0].message.content)

    return {
        "assessment": str(result.get("assessment", "Answer received.")),
        "strengths": result.get("strengths", []),
        "improvements": result.get("improvements", []),
        "suggestion": str(result.get("suggestion", "Add more relevant detail."))
    }


def demo_evaluate_interview_answer(
    question: str,
    answer: str,
    profile: dict
) -> dict:
    """Provide basic feedback without requiring an API key."""

    cleaned_answer = answer.strip()

    if len(cleaned_answer.split()) < 10:
        return {
            "assessment": (
                "Your answer is a useful starting point, "
                "but it needs more explanation."
            ),
            "strengths": [
                "You attempted the question."
            ],
            "improvements": [
                "Explain the main concept in more detail.",
                "Include an example where possible."
            ],
            "suggestion": (
                "Try answering in three parts: definition, "
                "explanation, and a practical example."
            )
        }

    return {
        "assessment": (
            "You have provided a reasonable practice response. "
            "Review it for technical accuracy and clarity."
        ),
        "strengths": [
            "Your answer includes an explanation.",
            "You have made an effort to address the question."
        ],
        "improvements": [
            "Use precise technical terms.",
            "Add a practical example related to your skills or projects."
        ],
        "suggestion": (
            "Structure your response with a short introduction, "
            "two or three key points, and a relevant example."
        )
    }
