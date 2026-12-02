"""Generate dummy resume files in PDF, TXT, and DOCX formats."""

import textwrap
from pathlib import Path

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

RESUME_DIR = Path("resumes")

SAMPLE_RESUMES = [
    (
        "resume_john_doe.pdf",
        """JOHN DOE
Backend Software Engineer
Email: john.doe@example.com | Phone: (555) 010-1001

SUMMARY
Backend engineer with five years of experience building reliable web services and APIs.

SKILLS
Python, Django, Flask, REST APIs, PostgreSQL, Redis, Docker, AWS, unit testing

EXPERIENCE
Senior Backend Developer, TechNova Solutions, 2022-2025
- Designed Python/Django services used by more than 200,000 monthly users.
- Built REST APIs for customer accounts, billing, and reporting.
- Improved PostgreSQL query performance and reduced API response time by 35 percent.

Software Developer, BrightApps, 2020-2022
- Created Flask microservices and automated data processing jobs.
- Added pytest test coverage and continuous integration checks.

EDUCATION
B.S. Computer Science, Example State University, 2020
""",
    ),
    (
        "resume_jane_smith.docx",
        """JANE SMITH
Full Stack Developer
Email: jane.smith@example.com | Phone: (555) 010-1002

SUMMARY
Full stack developer focused on business applications, clean interfaces, and maintainable systems.

SKILLS
Java, Spring Boot, JavaScript, React, SQL, MySQL, Git, Jenkins, Agile

EXPERIENCE
Full Stack Developer, Northwind Digital, 2021-2025
- Developed Spring Boot APIs and React screens for inventory management.
- Led accessibility improvements and reduced customer support tickets.
- Mentored junior developers and performed code reviews.

Junior Developer, City Software Group, 2019-2021
- Maintained Java applications and wrote SQL reports.
- Automated routine deployment tasks.

EDUCATION
B.Tech. Software Engineering, Example Institute of Technology, 2019
""",
    ),
    (
        "resume_alex_brown.txt",
        """ALEX BROWN
Machine Learning Engineer
Email: alex.brown@example.com | Phone: (555) 010-1003

SUMMARY
Machine learning engineer who turns data science prototypes into production systems.

SKILLS
Python, machine learning, scikit-learn, pandas, NumPy, TensorFlow, SQL, MLflow, AWS

EXPERIENCE
Machine Learning Engineer, DataBridge Analytics, 2022-2025
- Trained classification and forecasting models for retail clients.
- Built Python feature pipelines with pandas and scikit-learn.
- Deployed monitored models using Docker and AWS.

Data Scientist, Insight Labs, 2020-2022
- Analyzed customer behavior and created predictive models.
- Presented experiment results to product and engineering teams.

EDUCATION
M.S. Data Science, Example University, 2020
""",
    ),
    (
        "resume_maria_garcia.pdf",
        """MARIA GARCIA
Technical Project Manager
Email: maria.garcia@example.com | Phone: (555) 010-1004

SUMMARY
Project manager with eight years of experience delivering software and infrastructure programs.

SKILLS
Agile, Scrum, Jira, stakeholder management, risk management, budgeting, SQL, documentation

EXPERIENCE
Senior Technical Project Manager, Meridian Systems, 2019-2025
- Managed cross-functional teams delivering cloud migration projects.
- Created delivery plans, tracked risks, and communicated executive status.
- Improved sprint predictability through clearer backlog refinement.

Project Coordinator, Orion Services, 2016-2019
- Coordinated releases and maintained project documentation.
- Facilitated meetings between engineering, QA, and operations.

EDUCATION
B.A. Business Administration, Example College, 2016
PMP Certification, 2021
""",
    ),
    (
        "resume_david_lee.docx",
        """DAVID LEE
Data Engineer
Email: david.lee@example.com | Phone: (555) 010-1005

SUMMARY
Data engineer specializing in scalable pipelines, data quality, and analytics platforms.

SKILLS
Python, SQL, Apache Spark, Airflow, Kafka, dbt, Snowflake, AWS, Docker

EXPERIENCE
Senior Data Engineer, StreamWorks, 2021-2025
- Built Python and Spark pipelines processing millions of events per day.
- Created Airflow orchestration and data quality checks.
- Partnered with analysts to design warehouse models in Snowflake.

Data Engineer, Alto Retail Group, 2018-2021
- Migrated batch jobs from legacy scripts to cloud-native workflows.
- Developed SQL and Python validation utilities.

EDUCATION
B.S. Information Systems, Example University, 2018
""",
    ),
    (
        "resume_sophia_patel.txt",
        """SOPHIA PATEL
Frontend Developer
Email: sophia.patel@example.com | Phone: (555) 010-1006

SUMMARY
Frontend developer who creates responsive, accessible, and high-performing user interfaces.

SKILLS
JavaScript, TypeScript, React, Vue, HTML, CSS, accessibility, Figma, Jest, performance optimization

EXPERIENCE
Frontend Developer, PixelCraft Studio, 2021-2025
- Built React applications for e-commerce and education customers.
- Improved page performance and implemented WCAG accessibility fixes.
- Created reusable component libraries with TypeScript.

Web Developer, Finch Media, 2019-2021
- Developed responsive marketing pages and interactive forms.
- Collaborated closely with designers and content teams.

EDUCATION
B.S. Computer Engineering, Example State University, 2019
""",
    ),
    (
        "resume_michael_johnson.pdf",
        """MICHAEL JOHNSON
DevOps Engineer
Email: michael.johnson@example.com | Phone: (555) 010-1007

SUMMARY
DevOps engineer experienced in cloud automation, observability, and secure deployment pipelines.

SKILLS
Python, Bash, Terraform, Kubernetes, Docker, AWS, GitHub Actions, Prometheus, Linux

EXPERIENCE
DevOps Engineer, Cloud Harbor, 2020-2025
- Automated infrastructure provisioning with Terraform and Python.
- Operated Kubernetes clusters and improved incident response runbooks.
- Built CI/CD pipelines for containerized applications.

Systems Administrator, Brightfield Health, 2017-2020
- Managed Linux servers, backups, monitoring, and access controls.
- Automated repetitive operational tasks with scripts.

EDUCATION
B.S. Network Engineering, Example Technical University, 2017
""",
    ),
    (
        "resume_emily_clark.docx",
        """EMILY CLARK
Business Intelligence Analyst
Email: emily.clark@example.com | Phone: (555) 010-1008

SUMMARY
Business intelligence analyst with a strong record of converting operational data into decisions.

SKILLS
SQL, Excel, Power BI, Tableau, data modeling, requirements gathering, statistics, communication

EXPERIENCE
Business Intelligence Analyst, Harbor Logistics, 2021-2025
- Designed Power BI dashboards for finance and operations leadership.
- Wrote SQL queries to investigate shipment and revenue trends.
- Gathered reporting requirements from business stakeholders.

Operations Analyst, Northstar Supply, 2018-2021
- Produced weekly KPI reporting and process improvement analysis.
- Maintained Excel models and data quality procedures.

EDUCATION
B.B.A. Business Analytics, Example University, 2018
""",
    ),
]


def write_txt(path: Path, text: str) -> None:
    path.write_text(text.strip() + "\n", encoding="utf-8")


def write_pdf(path: Path, text: str) -> None:
    pdf = canvas.Canvas(str(path), pagesize=letter)
    _, height = letter
    y = height - 54
    pdf.setFont("Helvetica", 10)

    for raw_line in text.strip().splitlines():
        wrapped_lines = textwrap.wrap(raw_line, width=92) or [""]
        for line in wrapped_lines:
            if y < 54:
                pdf.showPage()
                pdf.setFont("Helvetica", 10)
                y = height - 54
            pdf.drawString(54, y, line)
            y -= 13
    pdf.save()


def write_docx(path: Path, text: str) -> None:
    document = Document()
    for index, line in enumerate(text.strip().splitlines()):
        if index == 0:
            document.add_heading(line, level=0)
        elif line.isupper() and line.strip():
            document.add_heading(line, level=1)
        else:
            document.add_paragraph(line)
    document.save(str(path))


def main() -> None:
    RESUME_DIR.mkdir(parents=True, exist_ok=True)
    for filename, text in SAMPLE_RESUMES:
        path = RESUME_DIR / filename
        if filename.endswith(".pdf"):
            write_pdf(path, text)
        elif filename.endswith(".docx"):
            write_docx(path, text)
        else:
            write_txt(path, text)
    print(f"Generated {len(SAMPLE_RESUMES)} sample resumes in {RESUME_DIR.resolve()}")


if __name__ == "__main__":
    main()
