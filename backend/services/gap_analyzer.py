class SkillGapAnalyzer:
    def __init__(self):
        self.job_database = self.load_job_database()
    
    def load_job_database(self):
        return {
            "data scientist": {
                "required_skills": ["Python", "Machine Learning", "Statistics", "SQL", "Data Visualization", "TensorFlow"],
                "difficulty": "Hard",
                "months": 9
            },
            "full stack developer": {
                "required_skills": ["JavaScript", "React", "Node.js", "MongoDB", "SQL", "CSS", "HTML"],
                "difficulty": "Hard",
                "months": 8
            },
            "frontend developer": {
                "required_skills": ["JavaScript", "React", "CSS", "HTML", "UI/UX Design", "Git"],
                "difficulty": "Medium",
                "months": 6
            },
            "backend developer": {
                "required_skills": ["Python", "Java", "SQL", "REST APIs", "Docker", "System Design"],
                "difficulty": "Hard",
                "months": 8
            },
            "devops engineer": {
                "required_skills": ["Docker", "Kubernetes", "AWS", "Linux", "CI/CD", "Terraform"],
                "difficulty": "Hard",
                "months": 7
            },
            "qa engineer": {
                "required_skills": ["Testing", "Automation", "Selenium", "SQL", "Python", "Bug Tracking"],
                "difficulty": "Medium",
                "months": 5
            },
            "mobile developer": {
                "required_skills": ["React Native", "JavaScript", "Mobile UI", "APIs", "Git", "Firebase"],
                "difficulty": "Medium",
                "months": 6
            },
            "database administrator": {
                "required_skills": ["SQL", "Database Design", "Linux", "Backup & Recovery", "MongoDB", "AWS"],
                "difficulty": "Medium",
                "months": 6
            },
            "software engineer": {
                "required_skills": ["Data Structures", "Algorithms", "System Design", "OOP", "Git", "SQL"],
                "difficulty": "Hard",
                "months": 10
            },
            "cloud architect": {
                "required_skills": ["AWS", "Azure", "Cloud Design", "Security", "Docker", "Kubernetes"],
                "difficulty": "Hard",
                "months": 9
            }
        }
    
    def find_job_requirements(self, job_role):
        job_role_lower = job_role.lower().strip()
        for role, details in self.job_database.items():
            if role in job_role_lower or job_role_lower in role:
                return details
        return None
    
    def calculate_gap(self, user_skills, required_skills):
        user_skills_lower = [s.lower() for s in user_skills]
        required_skills_lower = [s.lower() for s in required_skills]
        
        matched_skills = [s for s in user_skills_lower if s in required_skills_lower]
        missing_skills = [s for s in required_skills_lower if s not in user_skills_lower]
        
        match_percentage = (len(matched_skills) / len(required_skills_lower)) * 100 if required_skills_lower else 0
        
        return {
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'match_percentage': round(match_percentage, 2),
            'skills_to_learn_count': len(missing_skills)
        }
    
    def analyze(self, user_skills, job_role):
        job_requirements = self.find_job_requirements(job_role)
        if not job_requirements:
            return None
        
        required_skills = job_requirements['required_skills']
        gap_analysis = self.calculate_gap(user_skills, required_skills)
        
        return {
            'job_role': job_role,
            'user_skills': user_skills,
            'required_skills': required_skills,
            'matched_skills': gap_analysis['matched_skills'],
            'missing_skills': gap_analysis['missing_skills'],
            'match_percentage': gap_analysis['match_percentage'],
            'difficulty_level': job_requirements['difficulty'],
            'estimated_months': job_requirements['months'],
            'skills_count': len(required_skills),
            'matched_count': len(gap_analysis['matched_skills']),
            'gap_count': len(gap_analysis['missing_skills'])
        }
