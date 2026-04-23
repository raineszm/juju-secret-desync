#!/usr/bin/env python3
# Copyright 2026 zachary.raines@canonical.com
# See LICENSE file for licensing details.

"""Charm the application."""

import logging

import ops
from ops.model import SecretNotFoundError


logger = logging.getLogger(__name__)

SECRET_NAME = "MYVERYSTUPIDSECRET"
SECOND_SECRET = "SECOND"


class ItsASecretK8SCharm(ops.CharmBase):
    """Charm the application."""

    def __init__(self, framework: ops.Framework):
        super().__init__(framework)
        framework.observe(self.on.start, self._on_start)
        framework.observe(self.on.config_changed, self._on_config_changed)

    def _on_start(self, _: ops.StartEvent):
        """Handle start event."""
        self._configure()
        self.unit.status = ops.ActiveStatus()

    def _on_config_changed(self, _: ops.ConfigChangedEvent):
        """Handle config changed event."""
        self._configure()

    def _on_pebble_ready(self, _: ops.PebbleReadyEvent):
        """Handle pebble-ready event."""
        self._configure()

    def _configure(self):
        self._make_secret(SECRET_NAME)
        self._make_secret(SECOND_SECRET)

    def _make_secret(self, label: str):
        """Make a secret."""
        logger.info("Making a secret")
        # Check if a secret with this label already exists
        # If so we're done
        if self._secret_exists(label):
            logger.info(f"Secret {label} already exists, skipping")
            return

        logger.info(f"Secret {label} does not exist, creating it")
        self._store_secret(label, "1")

        logger.info(f"Created {label}")

    def _secret_exists(self, label: str) -> bool:
        try:
            secret = self.model.get_secret(label=label)
            secret.get_content(refresh=True)
            return True
        except SecretNotFoundError:
            return False

    def _store_secret(self, label: str, value: str) -> None:
        try:
            secret = self.model.get_secret(label=label)
            secret.set_content({"value": value})
            secret.get_content(refresh=True)
        except SecretNotFoundError:
            self.unit.add_secret(
                content={"value": value},
                label=label,
            )

    def _remove_secret(self, label: str) -> None:
        """Remove the private key secret."""
        try:
            secret = self.model.get_secret(label=label)
            secret.remove_all_revisions()
        except SecretNotFoundError:
            logger.warning("Private key secret not found, nothing to remove")


if __name__ == "__main__":  # pragma: nocover
    ops.main(ItsASecretK8SCharm)
