"""Hardcoded mock data for the Student Enrollment Assistant."""

PROGRAMS = {
    "bs computer science": {
        "program_name": "BS Computer Science",
        "duration": "4 years (8 semesters)",
        "tuition": "$42,000 per year",
        "prerequisites": [
            "High school diploma or equivalent",
            "Minimum GPA of 3.0",
            "SAT score of 1200+ or ACT score of 26+",
            "Completed coursework in mathematics and science",
        ],
    },
    "ms data science": {
        "program_name": "MS Data Science",
        "duration": "2 years (4 semesters)",
        "tuition": "$38,500 per year",
        "prerequisites": [
            "Bachelor's degree in a related field",
            "Minimum GPA of 3.2",
            "Proficiency in Python or R",
            "Calculus and linear algebra coursework",
        ],
    },
    "mba business administration": {
        "program_name": "MBA Business Administration",
        "duration": "2 years (6 semesters, including summer)",
        "tuition": "$55,000 per year",
        "prerequisites": [
            "Bachelor's degree from an accredited institution",
            "Minimum 2 years of professional work experience",
            "GMAT score of 600+ or GRE equivalent",
            "Resume and two letters of recommendation",
        ],
    },
}

APPLICANTS = {
    "APP-1042": {
        "applicant_name": "Alex Rivera",
        "program_applied": "BS Computer Science",
        "status": "Documents Pending",
        "next_step": "Submit official high school transcripts and one letter of recommendation by the document deadline.",
        "pending_documents": [
            "Official high school transcripts",
            "Letter of recommendation",
        ],
    },
    "APP-2089": {
        "applicant_name": "Jordan Lee",
        "program_applied": "MS Data Science",
        "status": "Under Review",
        "next_step": "Your application is being reviewed by the admissions committee. Expect a decision by the notification date.",
        "pending_documents": [],
    },
    "APP-3156": {
        "applicant_name": "Sam Patel",
        "program_applied": "MBA Business Administration",
        "status": "Accepted",
        "next_step": "Confirm your enrollment and submit your enrollment deposit by May 1.",
        "pending_documents": [],
    },
}

DEADLINES = {
    "bs computer science": {
        "program_name": "BS Computer Science",
        "application_deadline": "January 15, 2026",
        "document_submission_deadline": "February 1, 2026",
        "decision_notification_date": "March 15, 2026",
    },
    "ms data science": {
        "program_name": "MS Data Science",
        "application_deadline": "December 1, 2025",
        "document_submission_deadline": "December 15, 2025",
        "decision_notification_date": "February 1, 2026",
    },
    "mba business administration": {
        "program_name": "MBA Business Administration",
        "application_deadline": "March 1, 2026",
        "document_submission_deadline": "March 15, 2026",
        "decision_notification_date": "April 15, 2026",
    },
}
