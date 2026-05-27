import os
import json
from pathlib import Path
from typing import List

# Path to the data/courses directory
DATA_DIR = Path(__file__).parent.parent.parent / "data" / "courses"

class ContentService:
    @staticmethod
    def list_courses() -> List[str]:
        if not DATA_DIR.exists():
            return []
        courses = []
        for d in DATA_DIR.iterdir():
            if d.is_dir() and (d / "course.json").exists():
                courses.append(d.name)
        return courses

    @staticmethod
    def get_course_markdown(course_id: str) -> str:
        course_dir = DATA_DIR / course_id
        if not course_dir.exists() or not course_dir.is_dir():
            raise FileNotFoundError(f"Course directory '{course_id}' not found")
        
        course_file = course_dir / "course.json"
        if not course_file.exists():
            raise FileNotFoundError("Course metadata not found")
            
        with open(course_file, "r", encoding="utf-8") as f:
            course_data = json.load(f)
            
        # Build the structured markdown response
        md = f"# {course_data.get('title', 'Unknown Title')}\n\n"
        md += f"**Description:** {course_data.get('description', '')}\n\n"
        
        prereqs = course_data.get('prerequisites', [])
        if prereqs:
            md += "### Prerequisites\n"
            for p in prereqs:
                md += f"- {p}\n"
            md += "\n"
        
        md += "## Modules & Lessons\n"
        modules = course_data.get("modules", [])
        for mod in modules:
            md += f"### Module {mod.get('position', '')}: {mod.get('title', '')}\n"
            for lesson in mod.get("lessons", []):
                lesson_file = course_dir / "modules" / f"{lesson}.json"
                if lesson_file.exists():
                    with open(lesson_file, "r", encoding="utf-8") as lf:
                        lesson_data = json.load(lf)
                        md += f"#### Lesson: {lesson_data.get('title', lesson)}\n"
                        # Append the actual markdown content from the lesson
                        for block in lesson_data.get('content_blocks', []):
                            if block.get('block_type') == 'markdown':
                                md += f"{block.get('content')}\n\n"
        
        return md
