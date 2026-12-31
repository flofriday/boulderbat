import os
import unittest
from unittest.mock import patch

from sentry_sdk.integrations.apscheduler import APSchedulerIntegration

from app.monitoring import configure_sentry


class MonitoringTests(unittest.TestCase):
    def test_missing_dsn_keeps_monitoring_off(self):
        with patch.dict(os.environ, {"SENTRY_DSN": ""}), patch("sentry_sdk.init") as init:
            configure_sentry()
            init.assert_not_called()

    def test_sampling_and_scheduler_follow_environment(self):
        for environment, rate, monitor in [
            ("development", 1.0, False),
            ("staging", 0.1, False),
            ("production", 0.1, True),
        ]:
            settings = {
                "SENTRY_DSN": "https://abc@example.invalid/1",
                "SENTRY_ENVIRONMENT": environment,
                "SENTRY_RELEASE": "test-release",
            }
            with self.subTest(environment=environment), patch.dict(os.environ, settings), \
                    patch("app.monitoring.ignore_logger") as ignore, \
                    patch("app.monitoring.ignore_logger_for_events") as ignore_events, \
                    patch("sentry_sdk.init") as init:
                configure_sentry()
                options = init.call_args.kwargs
                self.assertEqual(options["traces_sample_rate"], rate)
                self.assertEqual(options["release"], "test-release")
                self.assertEqual(any(isinstance(i, APSchedulerIntegration) for i in options["integrations"]), monitor)
                self.assertFalse(options["data_collection"]["user_info"])
                self.assertEqual(options["data_collection"]["url_query_params"], {"mode": "off"})
                for name in ("app.access", "httpx", "httpx2"):
                    ignore.assert_any_call(name)
                    ignore_events.assert_any_call(name)
