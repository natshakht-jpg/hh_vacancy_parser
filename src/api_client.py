import json
import os
from typing import Any, Dict, List, Optional

EMPLOYERS_DATA_PATH = os.path.join('data', 'employers_data.json')
VACANCIES_DATA_PATH = os.path.join('data', 'vacancies_data.json')


def get_employer(employer_id: int) -> Optional[Dict[str, Any]]:
    """Получает данные о компании из локального JSON-файла."""
    try:
        with open(EMPLOYERS_DATA_PATH, 'r', encoding='utf-8') as f:
            employers = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return None
    for employer in employers:
        if employer['id'] == employer_id:
            return employer
    return None


def get_vacancies_by_employer(employer_id: int) -> List[Dict[str, Any]]:
    """Получает список вакансий компании из локального JSON-файла."""
    try:
        with open(VACANCIES_DATA_PATH, 'r', encoding='utf-8') as f:
            vacancies = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    return [vac for vac in vacancies if vac.get('employer_id') == employer_id]
