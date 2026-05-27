import os
from pathlib import Path
from typing import List

# Path to the frontend skills directory where templates are stored
SKILLS_DIR = Path(__file__).parent.parent.parent.parent / "frontend" / "chatgpt-app" / "skills"

class SkillService:
    @staticmethod
    def list_skills() -> List[str]:
        if not SKILLS_DIR.exists():
            return []
        skills = []
        for f in SKILLS_DIR.iterdir():
            if f.is_file() and f.suffix == '.md':
                skills.append(f.stem)
        return skills

    @staticmethod
    def get_skill_markdown(skill_name: str) -> str:
        skill_file = SKILLS_DIR / f"{skill_name}.md"
        if not skill_file.exists():
            raise FileNotFoundError(f"Skill '{skill_name}' not found")
            
        with open(skill_file, "r", encoding="utf-8") as f:
            return f.read()
