"""Parsea las respuestas de Voyager: las tarjetas de una búsqueda."""

import json

from src.portals.linkedinsession.constants import JOB_POSTING_TYPE, URN_SEPARATOR


def extract_job_ids(raw: str) -> dict[str, str]:
    """
    Extrae el id y el título de cada oferta de una página de resultados.
    Args:
        raw: JSON devuelto por voyagerJobsDashJobCards.
    Returns:
        dict[str, str]: id : título.
    """
    jobs: dict[str, str] = {}
    for entity in json.loads(raw)["included"]:
        if entity["$type"] == JOB_POSTING_TYPE:
            job_id = entity["entityUrn"].split(URN_SEPARATOR)[-1]
            jobs[job_id] = entity["title"]
    return jobs


def extract_total(raw: str) -> int:
    """
    Extrae cuántas ofertas tiene la búsqueda en total.
    Args:
        raw: JSON devuelto por voyagerJobsDashJobCards.
    Returns:
        int: El total que informa LinkedIn.
    """
    return json.loads(raw)["data"]["paging"]["total"]
