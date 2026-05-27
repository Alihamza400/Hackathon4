import pytest
from app.services.skill_service import SkillService

def test_list_skills():
    skills = SkillService.list_skills()
    assert isinstance(skills, list)
    # Check for expected skill names based on frontend/chatgpt-app/skills/
    assert "concept-explainer" in skills
    assert "quiz-master" in skills
    assert "socratic-tutor" in skills

def test_get_skill_markdown():
    skill_name = "socratic-tutor"
    md = SkillService.get_skill_markdown(skill_name)
    assert "# Skill: Socratic Tutor" in md or "Socratic" in md
    assert md.startswith("#") or "---" in md # General MD check

def test_get_skill_markdown_not_found():
    with pytest.raises(FileNotFoundError):
        SkillService.get_skill_markdown("non-existent-skill")
