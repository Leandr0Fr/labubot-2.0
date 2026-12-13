"""LinkedIn con sesión: qué pedirle a Voyager con la cookie de una cuenta."""

import logging
from itertools import count
from urllib.parse import quote

from src.config.settings import settings
from src.driver.http import Driver
from src.exceptions.exceptions import LabubotError
from src.portals.linkedin import LinkedIn
from src.portals.linkedinsession.constants import (
    GEO_ID,
    HEADERS,
    JOBS_PER_PAGE,
    SEARCH_URL,
)
from src.portals.linkedinsession.json_extractor import extract_job_ids, extract_total


logger = logging.getLogger(__name__)


class LinkedInSession:
    """Ofertas de la búsqueda de LinkedIn logueada, con la cuenta del .env."""

    def __init__(self, driver: Driver) -> None:
        """Recibe el driver y arranca sin ofertas leídas: las guarda `search()`."""
        self.driver = driver
        self.linkedin = LinkedIn(driver)
        self.headers = {
            **HEADERS,
            "csrf-token": settings.linkedin_jsessionid,
            "cookie": (
                f"li_at={settings.linkedin_li_at}; "
                f'JSESSIONID="{settings.linkedin_jsessionid}"'
            ),
        }
        self.urls: dict[str, str] = {}
        self.descriptions: dict[str, str] = {}

    def search(self, keywords: str) -> dict[str, str]:
        """
        Trae url y título de las ofertas recientes del término.

        La url es la del invitado, así una oferta que traen los dos no se repite.
        Args:
            keywords: Término de búsqueda, tal como lo escribirías en el portal.
        Returns:
            dict[str, str]: url : título, sin repetir dentro del término.
        """
        job_ids: dict[str, str] = {}
        for start in count(0, JOBS_PER_PAGE):
            url = SEARCH_URL.format(
                count=JOBS_PER_PAGE,
                keywords=quote(keywords, safe=""),
                geo_id=GEO_ID,
                seconds=settings.hours * 3600,
                start=start,
            )
            try:
                raw = self.driver.get(url, "la búsqueda logueada", headers=self.headers)
            except LabubotError as error:
                logger.warning(f"Búsqueda '{keywords}' cortada: {error}")
                break
            page_ids = extract_job_ids(raw)
            job_ids.update(page_ids)
            if not page_ids or start + JOBS_PER_PAGE >= extract_total(raw):
                break

        jobs: dict[str, str] = {}
        for job_id, title in job_ids.items():
            if job_id not in self.urls:
                self._read_offer(job_id)
            if job_id in self.urls:
                jobs[self.urls[job_id]] = title
        return jobs

    def description(self, url: str) -> str:
        """
        Devuelve la descripción que ya trajo la búsqueda.
        Args:
            url: URL de la oferta, tal como la devuelve `search()`.
        Returns:
            str: La descripción en texto plano.
        """
        return self.descriptions[url]

    def _read_offer(self, job_id: str) -> None:
        """
        Lee la ficha de invitado de la oferta y guarda su url y su descripción.
        Args:
            job_id: El id que devolvió Voyager.
        """
        offer = self.linkedin.offer(job_id)
        if offer is None:
            return
        self.urls[job_id] = offer["url"]
        self.descriptions[offer["url"]] = offer["description"]
