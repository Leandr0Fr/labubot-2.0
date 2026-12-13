"""LinkedIn: qué pedirle al endpoint `jobs-guest` y a quién parsearlo."""

import logging
import time
from itertools import count

from src.config.settings import settings
from src.driver.http import Driver
from src.exceptions.exceptions import LabubotError
from src.portals.linkedin.constants import (
    JOB_POSTING_URL,
    JOBS_PER_PAGE,
    PAUSE,
    RETRIES,
    SEARCH_URL,
)
from src.portals.linkedin.html_extractor import (
    extract_description,
    extract_job_cards,
    extract_offer,
    extract_post,
)
from src.schemas.job import Offer


logger = logging.getLogger(__name__)


class LinkedIn:
    """Ofertas del endpoint `jobs-guest`: lo que ve un visitante deslogueado."""

    def __init__(self, driver: Driver) -> None:
        """Recibe el driver con el que hace todos los pedidos."""
        self.driver = driver

    def search(self, keywords: str) -> dict[str, str]:
        """
        Trae url y título de las ofertas del término, sin pedir su detalle.
        Args:
            keywords: Término de búsqueda, tal como lo escribirías en el portal.
        Returns:
            dict[str, str]: url : título, sin repetir dentro del término.
        """
        jobs = {}
        for start in count(0, JOBS_PER_PAGE):
            try:
                list_offers_html = self._get(
                    SEARCH_URL,
                    "el listado de ofertas",
                    {
                        "keywords": keywords,
                        "location": settings.location,
                        "f_TPR": f"r{settings.hours * 3600}",
                        "start": str(start),
                    },
                )
            except LabubotError as error:
                logger.warning(f"Búsqueda '{keywords}' cortada: {error}")
                break
            page_jobs = extract_job_cards(list_offers_html)
            if not page_jobs:
                break
            jobs.update(page_jobs)
        return jobs

    def description(self, url: str) -> str:
        """
        Trae la descripción completa de una oferta.
        Args:
            url: URL de la oferta, tal como la devuelve `search()`.
        Returns:
            str: La descripción en texto plano. Vacía si la oferta ya no existe
            o LinkedIn no la pudo servir.
        """
        try:
            offer_html = self._get(url, "el detalle de la oferta")
        except LabubotError as error:
            logger.warning(f"Sin descripción de {url}: {error}")
            return ""
        if not offer_html:
            return ""
        return extract_description(offer_html)

    def offer(self, job_id: str) -> Offer | None:
        """
        Trae una oferta por su id, con la misma url que le da `search()`.
        Args:
            job_id: El número del final de la url de la oferta.
        Returns:
            Offer | None: Título, url y descripción. None si la oferta ya no
            existe o LinkedIn no la pudo servir.
        """
        try:
            posting_html = self._get(JOB_POSTING_URL.format(job_id=job_id), "la ficha")
        except LabubotError as error:
            logger.warning(f"Sin ficha de la oferta {job_id}: {error}")
            return None
        if not posting_html:
            return None
        return extract_offer(posting_html)

    def post(self, url: str) -> str:
        """
        Trae el texto de una publicación pública, como las de un recruiter.
        Args:
            url: URL de la publicación o su link corto (lnkd.in/p/...).
        Returns:
            str: Autor y texto, en texto plano. Vacío si no es pública, no
            tiene texto o LinkedIn no la pudo servir.
        """
        try:
            post_html = self._get(url, "la publicación")
        except LabubotError as error:
            logger.warning(f"Sin texto de {url}: {error}")
            return ""
        return extract_post(post_html)

    def _get(self, url: str, subject: str, params: dict[str, str] | None = None) -> str:
        """
        Pide la URL, reintentando si LinkedIn contesta 429 o deja colgado el pedido.

        Los 429 y los cuelgues salen sueltos hasta con un navegador, y el pedido
        siguiente pasa.
        Args:
            url: URL completa a pedir.
            subject: Cómo nombrar el recurso dentro del mensaje de error.
            params: Query string, si el endpoint la lleva.
        Returns:
            str: Lo que devuelva `Driver.get()`.
        Raises:
            LabubotRateLimitError: Si contestó 429 en el último intento.
            LabubotForbiddenError: Si contestó 403 en el último intento.
            LabubotRequestError: Si el último intento falló por red u otro status.
        """
        for _ in range(RETRIES - 1):
            try:
                return self.driver.get(url, subject, params)
            except LabubotError as error:
                logger.debug(f"Reintento tras: {error}")
                time.sleep(PAUSE)
        return self.driver.get(url, subject, params)
