import logging
import os

import sentry_sdk
from sentry_sdk.integrations.apscheduler import APSchedulerIntegration
from sentry_sdk.integrations.logging import LoggingIntegration, ignore_logger, ignore_logger_for_events


def configure_sentry() -> None:
    dsn = os.getenv("SENTRY_DSN")
    if not dsn:
        return

    # Access logs contain client addresses. HTTPX logs include upstream query tokens.
    for name in ("app.access", "httpx", "httpx2", "uvicorn.access"):
        ignore_logger(name)
        ignore_logger_for_events(name)

    environment = os.getenv("SENTRY_ENVIRONMENT", "development")
    integrations = [LoggingIntegration(event_level=logging.ERROR)]
    if environment == "production":
        integrations.append(APSchedulerIntegration())

    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        release=os.getenv("SENTRY_RELEASE") or None,
        traces_sample_rate=1.0 if environment == "development" else 0.1,
        trace_propagation_targets=[],  # The collector only calls third parties.
        integrations=integrations,
        data_collection={
            "user_info": False,
            "cookies": {"mode": "off"},
            "http_headers": {"request": {"mode": "off"}},
            "url_query_params": {"mode": "off"},
            "http_bodies": [],
            "stack_frame_variables": False,
        },
    )
