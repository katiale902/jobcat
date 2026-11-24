
"""Jobcat security and privacy infrastructure.

Security principles:
- User-controlled encryption keys.
- No silent plaintext fallback.
- Local-first private storage.
- Explicit consent for external processing.
- No hardcoded credentials.
- No administrative decryption backdoor.
- No sensitive information in application logs.
"""

SECURITY_VERSION = "1.0.0"

"""Central security policy for Jobcat."""

from dataclasses import dataclass
from enum import Enum


class PrivacyMode(str, Enum):

    PRIVATE_VAULT = "private_vault"
    GHOST = "ghost"


class SecurityError(RuntimeError):
    """Raised when a security requirement is violated."""


class VaultLockedError(SecurityError):
    """Raised when the private vault is locked."""


class EncryptionUnavailableError(SecurityError):
    """Raised when required encryption is unavailable."""


class MigrationRequiredError(SecurityError):
    """Raised when existing plaintext data requires migration."""


@dataclass(frozen=True, slots=True)
class SecurityPolicy:

    version: str = "1.0.0"

    default_mode: PrivacyMode = PrivacyMode.PRIVATE_VAULT

    encryption_required: bool = True

    allow_plaintext_fallback: bool = False

    allow_cloud_storage: bool = False

    allow_remote_vault_access: bool = False

    allow_external_ai: bool = False

    allow_telemetry: bool = False

    allow_sensitive_logging: bool = False

    allow_plaintext_exports: bool = False

    allow_automatic_uploads: bool = False

    minimum_password_length: int = 15

    maximum_password_bytes: int = 1024

    salt_length: int = 32

    key_length: int = 32

    inactivity_timeout_seconds: int = 900


POLICY = SecurityPolicy()
