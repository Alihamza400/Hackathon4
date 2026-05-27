import pytest
from app.services.content_service import ContentService

def test_list_courses():
    courses = ContentService.list_courses()
    assert isinstance(courses, list)
    # Based on our data/courses directory
    assert "ai-agent-development" in courses
    assert "cloud-native-python" in courses

def test_get_course_markdown():
    # Test with a known course
    course_id = "ai-agent-development"
    md = ContentService.get_course_markdown(course_id)
    assert "# AI Agent Development" in md
    assert "## Modules & Lessons" in md
    assert "Module 1: Agent Foundations and Architectures" in md

def test_get_course_markdown_not_found():
    with pytest.raises(FileNotFoundError):
        ContentService.get_course_markdown("non-existent-course")
