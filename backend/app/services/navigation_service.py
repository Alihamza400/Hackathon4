import json
from pathlib import Path
from typing import List

# Path to the data/courses folder (same as used in ContentService)
BASE_DIR = Path(__file__).parent.parent.parent / "data" / "courses"

class NavigationService:
    @staticmethod
    def _load_course(course_id: str) -> dict:
        """Load the JSON metadata for a course.
        Raises FileNotFoundError if the course does not exist.
        """
        course_path = BASE_DIR / course_id / "course.json"
        if not course_path.is_file():
            raise FileNotFoundError(f"Course '{course_id}' not found")
        with open(course_path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def _module_ids(course_data: dict) -> List[str]:
        """Return an ordered list of module IDs for the given course metadata."""
        modules = course_data.get("modules", [])
        # Ensure deterministic order using the "position" field if present
        modules_sorted = sorted(modules, key=lambda m: m.get("position", 0))
        return [m.get("module_id") for m in modules_sorted]

    @classmethod
    def get_next(cls, course_id: str, current_module_id: str | None = None) -> str:
        """Return the next module ID for a course.
        If *current_module_id* is ``None`` the first module is returned.
        Raises ``ValueError`` when there is no next module.
        """
        data = cls._load_course(course_id)
        ids = cls._module_ids(data)
        if not ids:
            raise ValueError("Course has no modules")
        if current_module_id is None:
            return ids[0]
        try:
            idx = ids.index(current_module_id)
        except ValueError:
            raise ValueError(f"Module '{current_module_id}' not found in course '{course_id}'")
        if idx + 1 >= len(ids):
            raise ValueError("Already at the last module")
        return ids[idx + 1]

    @classmethod
    def get_prev(cls, course_id: str, current_module_id: str | None = None) -> str:
        """Return the previous module ID for a course.
        If *current_module_id* is ``None`` a ``ValueError`` is raised because there is no previous.
        """
        data = cls._load_course(course_id)
        ids = cls._module_ids(data)
        if not ids:
            raise ValueError("Course has no modules")
        if current_module_id is None:
            raise ValueError("Current module must be provided to get previous")
        try:
            idx = ids.index(current_module_id)
        except ValueError:
            raise ValueError(f"Module '{current_module_id}' not found in course '{course_id}'")
        if idx == 0:
            raise ValueError("Already at the first module")
        return ids[idx - 1]
