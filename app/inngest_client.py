import logging

import inngest

from app.config.settings import settings

inngest_client = inngest.Inngest(
    app_id="python-autoresearch",
    logger=logging.getLogger("uvicorn"),
)