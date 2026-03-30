class RecommendationEngine:
    def __init__(self):
        self.skill_to_jobs = self.load_skill_job_mapping()
    
    def load_skill_job_mapping(self):
        return {
            "python": ["Data Scientist", "Backend Developer", "Software Engineer", "DevOps Engineer"],
            "javascript": ["Frontend Developer", "Full Stack Developer", "Mobile Developer"],
            "react": ["Frontend Developer", "Full Stack Developer", "Mobile Developer"],
            "sql": ["Database Administrator", "Backend Developer", "Data Scientist", "Software Engineer"],
            "docker": ["DevOps Engineer", "Backend Developer", "Cloud Architect"],
            "aws": ["Cloud Architect", "DevOps Engineer", "Backend Developer"],
            "java": ["Backend Developer", "Software Engineer", "Android Developer"],
            "machine learning": ["Data Scientist", "Software Engineer", "AI Engineer"],
            "ui/ux design": ["Frontend Developer", "Mobile Developer", "Product Designer"],
            "testing": ["QA Engineer", "Software Engineer", "DevOps Engineer"],
            "kubernetes": ["DevOps Engineer", "Cloud Architect", "Backend Developer"],
            "node.js": ["Full Stack Developer", "Backend Developer", "Mobile Developer"]
        }
    
    def get_recommendations(self, user_skills):
        user_skills_lower = [s.lower() for s in user_skills]
        job_recommendations = {}
        
        for skill in user_skills_lower:
            if skill in self.skill_to_jobs:
                for job in self.skill_to_jobs[skill]:
                    if job not in job_recommendations:
                        job_recommendations[job] = 0
                    job_recommendations[job] += 1
        
        sorted_recommendations = sorted(job_recommendations.items(), key=lambda x: x[1], reverse=True)
        return [job for job, _ in sorted_recommendations[:5]]
