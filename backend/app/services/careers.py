"""The same assessment ID always measures the same skill across roles."""
from .questions import CATEGORIES

# Skill weights are percentages of the skills component of career readiness.
GOALS = {
    "Software Developer": ({"coding": 35, "dsa": 30, "sql": 20, "git": 15},
                           "Build a library checkout app with search, a waiting list and automated tests."),
    "Frontend Developer": ({"js": 40, "web": 30, "design": 15, "git": 15},
                           "Build a responsive course finder with filters, keyboard navigation and saved courses."),
    "Backend Developer": ({"api": 35, "sql": 30, "coding": 20, "dsa": 15},
                          "Create an appointment API that prevents double bookings and supports cancellation."),
    "Full Stack Developer": ({"js": 30, "api": 30, "sql": 25, "web": 15},
                             "Build a job tracker with a React dashboard, an API and a searchable database."),
    "Mobile App Developer": ({"mobile": 40, "coding": 25, "api": 20, "design": 15},
                             "Create an offline habit tracker with a calendar and a progress screen."),
    "Data Analyst": ({"sql": 35, "sheets": 25, "stats": 20, "viz": 20},
                     "Analyse monthly sales by region and present three findings in a dashboard."),
    "Data Scientist": ({"stats": 30, "python": 30, "ml": 25, "sql": 15},
                       "Explore public rental data, estimate prices and explain your model’s errors."),
    "Machine Learning Engineer": ({"ml": 40, "python": 25, "api": 20, "devops": 15},
                                  "Train a review classifier, serve predictions through an API and test the deployment."),
    "Cloud Engineer": ({"cloud": 40, "devops": 25, "api": 20, "problem": 15},
                       "Design a fault-tolerant photo gallery and estimate its monthly infrastructure cost."),
    "DevOps Engineer": ({"devops": 40, "cloud": 30, "git": 15, "coding": 15},
                        "Build a test and release pipeline for a small API. Demonstrate a rollback."),
    "QA Engineer": ({"qa": 40, "api": 25, "problem": 20, "communication": 15},
                    "Prepare a checkout test suite covering the interface, API and boundary cases."),
    "UI/UX Designer": ({"design": 35, "research": 30, "web": 20, "communication": 15},
                       "Prototype a campus booking flow and compare task completion before and after a redesign."),
    "Business Analyst": ({"product": 30, "sheets": 25, "communication": 25, "sql": 20},
                         "Map an order process, measure delays and propose a change with acceptance criteria."),
    "Product Manager": ({"product": 35, "research": 25, "communication": 25, "stats": 15},
                        "Plan a student events app. Interview students and define one metric for the first release."),
    "HR Executive": ({"hr": 40, "communication": 30, "sheets": 15, "aptitude": 15},
                     "Design an internship hiring process with a scorecard and a tracker using fictional applicants."),
    "Digital Marketer": ({"marketing": 40, "viz": 20, "communication": 20, "sheets": 20},
                         "Plan a college fest campaign and make a dashboard for clicks, sign-ups and cost per sign-up."),
}

CATALOG = [{"name": name, "skills": [CATEGORIES[key] for key in weights]}
           for name, (weights, _) in GOALS.items()]
