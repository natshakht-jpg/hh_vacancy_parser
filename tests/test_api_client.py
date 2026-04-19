import json
import os
import tempfile
from typing import Any, Dict, Generator, List

import pytest

from src.api_client import get_employer, get_vacancies_by_employer


@pytest.fixture
def temp_data_dir() -> Generator[None, None, None]:
    """Создаёт временную папку с тестовыми JSON-файлами."""
    with tempfile.TemporaryDirectory() as tmpdir:
        employers_data: List[Dict[str, Any]] = [
            {"id": 1, "name": "Company A", "url": "url1", "alternate_url": "alt1"},
            {"id": 2, "name": "Company B", "url": "url2", "alternate_url": "alt2"}
        ]
        employers_path = os.path.join(tmpdir, 'employers_data.json')
        with open(employers_path, 'w', encoding='utf-8') as f:
            json.dump(employers_data, f)

        vacancies_data: List[Dict[str, Any]] = [
            {"id": 101, "employer_id": 1, "name": "Vacancy A1"},
            {"id": 102, "employer_id": 1, "name": "Vacancy A2"},
            {"id": 103, "employer_id": 2, "name": "Vacancy B1"}
        ]
        vacancies_path = os.path.join(tmpdir, 'vacancies_data.json')
        with open(vacancies_path, 'w', encoding='utf-8') as f:
            json.dump(vacancies_data, f)

        import src.api_client as api
        api.EMPLOYERS_DATA_PATH = employers_path
        api.VACANCIES_DATA_PATH = vacancies_path

        yield


def test_get_employer(temp_data_dir: None) -> None:
    employer = get_employer(1)
    assert employer is not None
    assert employer['name'] == 'Company A'

    employer = get_employer(999)
    assert employer is None


def test_get_vacancies_by_employer(temp_data_dir: None) -> None:
    vacancies = get_vacancies_by_employer(1)
    assert len(vacancies) == 2
    assert vacancies[0]['name'] == 'Vacancy A1'

    vacancies = get_vacancies_by_employer(999)
    assert vacancies == []


def test_get_employer_file_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    import src.api_client as api
    monkeypatch.setattr(api, 'EMPLOYERS_DATA_PATH', 'non_existent_file.json')
    result = api.get_employer(1)
    assert result is None


def test_get_vacancies_file_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    import src.api_client as api
    monkeypatch.setattr(api, 'VACANCIES_DATA_PATH', 'non_existent_file.json')
    result = api.get_vacancies_by_employer(1)
    assert result == []
