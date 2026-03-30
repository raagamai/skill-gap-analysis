import json
from datetime import datetime

class ReportGenerator:
    def __init__(self):
        self.learning_resources = self.load_resources()
    
    def load_resources(self):
        return {
            "python": [
                {"name": "Python Official Docs", "link": "https://docs.python.org/3/", "type": "Documentation"},
                {"name": "Real Python", "link": "https://realpython.com/", "type": "Tutorial"},
                {"name": "Codecademy Python", "link": "https://www.codecademy.com/learn/learn-python-3", "type": "Course"},
                {"name": "Udemy Python Course", "link": "https://www.udemy.com/course/complete-python-bootcamp/", "type": "Course"}
            ],
            "javascript": [
                {"name": "MDN JavaScript", "link": "https://developer.mozilla.org/en-US/docs/Web/JavaScript", "type": "Documentation"},
                {"name": "JavaScript.info", "link": "https://javascript.info/", "type": "Tutorial"},
                {"name": "Codecademy JavaScript", "link": "https://www.codecademy.com/learn/learn-javascript", "type": "Course"},
                {"name": "Udemy JS Course", "link": "https://www.udemy.com/course/the-complete-javascript-course-2023/", "type": "Course"}
            ],
            "react": [
                {"name": "React Official Docs", "link": "https://react.dev/", "type": "Documentation"},
                {"name": "React Tutorial", "link": "https://react.dev/learn", "type": "Tutorial"},
                {"name": "Udemy React Course", "link": "https://www.udemy.com/course/react-the-complete-guide/", "type": "Course"},
                {"name": "FreeCodeCamp React", "link": "https://www.youtube.com/watch?v=9-1g06YddYw", "type": "Video"}
            ],
            "sql": [
                {"name": "SQL Tutorial", "link": "https://www.w3schools.com/sql/", "type": "Tutorial"},
                {"name": "SQLZoo", "link": "https://sqlzoo.net/", "type": "Interactive"},
                {"name": "Udemy SQL Course", "link": "https://www.udemy.com/course/the-complete-sql-bootcamp/", "type": "Course"},
                {"name": "Mode Analytics SQL", "link": "https://mode.com/sql-tutorial/", "type": "Tutorial"}
            ],
            "machine learning": [
                {"name": "Fast.ai", "link": "https://www.fast.ai/", "type": "Course"},
                {"name": "Scikit-learn Docs", "link": "https://scikit-learn.org/", "type": "Documentation"},
                {"name": "Coursera ML", "link": "https://www.coursera.org/learn/machine-learning", "type": "Course"},
                {"name": "Kaggle ML", "link": "https://www.kaggle.com/learn/intro-to-machine-learning", "type": "Course"}
            ],
            "docker": [
                {"name": "Docker Docs", "link": "https://docs.docker.com/", "type": "Documentation"},
                {"name": "Docker Tutorial", "link": "https://www.docker.com/101-app/", "type": "Tutorial"},
                {"name": "Udemy Docker", "link": "https://www.udemy.com/course/docker-kubernetes-the-complete-guide/", "type": "Course"},
                {"name": "Play with Docker", "link": "https://www.play-with-docker.com/", "type": "Interactive"}
            ],
            "aws": [
                {"name": "AWS Training", "link": "https://aws.amazon.com/training/", "type": "Official"},
                {"name": "AWS Docs", "link": "https://docs.aws.amazon.com/", "type": "Documentation"},
                {"name": "Udemy AWS", "link": "https://www.udemy.com/course/aws-certified-solutions-architect-associate/", "type": "Course"},
                {"name": "A Cloud Guru", "link": "https://acloudguru.com/", "type": "Platform"}
            ],
            "default": [
                {"name": "Udemy", "link": "https://www.udemy.com/", "type": "Platform"},
                {"name": "Coursera", "link": "https://www.coursera.org/", "type": "Platform"},
                {"name": "FreeCodeCamp", "link": "https://www.freecodecamp.org/", "type": "Platform"},
                {"name": "GeeksforGeeks", "link": "https://www.geeksforgeeks.org/", "type": "Platform"}
            ]
        }
    
    def get_resources_for_skill(self, skill_name):
        skill_lower = skill_name.lower()
        for key in self.learning_resources.keys():
            if key in skill_lower or skill_lower in key:
                return self.learning_resources[key]
        return self.learning_resources["default"]
    
    def generate_report(self, analysis_result, user_skills):
        resources = {}
        for skill in analysis_result['missing_skills']:
            resources[skill] = self.get_resources_for_skill(skill)
        
        return {
            'job_role': analysis_result['job_role'],
            'user_skills': user_skills,
            'required_skills': analysis_result['required_skills'],
            'match_percentage': analysis_result['match_percentage'],
            'difficulty_level': analysis_result['difficulty_level'],
            'estimated_learning_time': f"{analysis_result['estimated_months']} months",
            'matched_skills': analysis_result['matched_skills'],
            'missing_skills': analysis_result['missing_skills'],
            'learning_resources': resources,
            'roadmap': self.generate_roadmap(analysis_result, resources),
            'report_date': datetime.now().isoformat()
        }
    
    def generate_roadmap(self, analysis_result, resources):
        missing_skills = analysis_result['missing_skills']
        months = analysis_result['estimated_months']
        weeks_per_skill = (months * 4) / len(missing_skills) if missing_skills else 0
        
        roadmap = []
        weeks_passed = 0
        
        for i, skill in enumerate(missing_skills):
            roadmap.append({
                'step': i + 1,
                'skill': skill,
                'start_week': int(weeks_passed) + 1,
                'end_week': int(weeks_passed + weeks_per_skill),
                'duration_weeks': int(weeks_per_skill),
                'proficiency_target': 'Intermediate' if i < len(missing_skills) // 2 else 'Advanced',
                'resources': resources.get(skill, [])
            })
            weeks_passed += weeks_per_skill
        
        return roadmap
