"""Constantes de LinkedIn con sesión: la API Voyager que usa su front logueado."""

# Rest.li: la query va armada a mano, porque httpx escaparía sus paréntesis y comas.
SEARCH_URL = (
    "https://www.linkedin.com/voyager/api/voyagerJobsDashJobCards"
    "?decorationId=com.linkedin.voyager.dash.deco.jobs.search.JobSearchCardsCollection-220"
    "&count={count}&q=jobSearch"
    "&query=(origin:JOB_SEARCH_PAGE_JOB_FILTER,keywords:{keywords},"
    "locationUnion:(geoId:{geo_id}),"
    "selectedFilters:(timePostedRange:List(r{seconds})),spellCorrectionEnabled:true)"
    "&start={start}"
)

JOBS_PER_PAGE = 100

# Argentina; Voyager no acepta el nombre del lugar.
GEO_ID = "100446943"

# El csrf-token y la cookie van en cada pedido: salen del .env.
HEADERS = {
    "accept": "application/vnd.linkedin.normalized+json+2.1",
    "x-restli-protocol-version": "2.0.0",
}

JOB_POSTING_TYPE = "com.linkedin.voyager.dash.jobs.JobPosting"
# "urn:li:fsd_jobPosting:4459609643"
URN_SEPARATOR = ":"
