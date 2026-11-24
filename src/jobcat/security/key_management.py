
"""Password-based cryptographic key derivation."""

import secrets

from dataclasses import dataclass

from .policy import (
    POLICY,
    SecurityError,
    EncryptionUnavailableError,
)


KDF_VERSION = "argon2id-v1"

ARGON2_TIME_COST = 3

ARGON2_MEMORY_COST = 65536

ARGON2_PARALLELISM = 4


@dataclass(frozen=True, slots=True)
class KeyParameters:

    salt: bytes

    version: str = KDF_VERSION

    time_cost: int = ARGON2_TIME_COST

    memory_cost: int = ARGON2_MEMORY_COST

    parallelism: int = ARGON2_PARALLELISM


def generate_salt() -> bytes:
    """Generate a cryptographically secure random salt."""

    return secrets.token_bytes(
        POLICY.salt_length
    )


def create_key_parameters() -> KeyParameters:
    """Create parameters for a new private vault."""

    return KeyParameters(
        salt=generate_salt()
    )


def validate_password(password: str) -> bytes:
    """Validate a new vault password."""

    if not isinstance(password, str):

        raise SecurityError(
            "Vault password must be text."
        )

    if len(password) < POLICY.minimum_password_length:

        raise SecurityError(
            f"Use a password containing at least "
            f"{POLICY.minimum_password_length} characters."
        )

    try:

        encoded = password.encode("utf-8")

    except UnicodeEncodeError as error:

        raise SecurityError(
            "Password contains unsupported characters."
        ) from error

    if len(encoded) > POLICY.maximum_password_bytes:

        raise SecurityError(
            "Vault password exceeds the supported length."
        )

    return encoded


def validate_key_parameters(
    parameters: KeyParameters,
) -> None:
    """Reject unsupported or unsafe derivation parameters."""

    if not isinstance(parameters, KeyParameters):

        raise SecurityError(
            "Invalid key derivation parameters."
        )

    if parameters.version != KDF_VERSION:

        raise SecurityError(
            "Unsupported key derivation version."
        )

    if not isinstance(parameters.salt, bytes):

        raise SecurityError(
            "Invalid encryption salt."
        )

    if len(parameters.salt) != POLICY.salt_length:

        raise SecurityError(
            "Invalid encryption salt length."
        )

    if (
        parameters.time_cost != ARGON2_TIME_COST
        or parameters.memory_cost != ARGON2_MEMORY_COST
        or parameters.parallelism != ARGON2_PARALLELISM
    ):

        raise SecurityError(
            "Unsupported key derivation configuration."
        )


def derive_key(
    password: str,
    parameters: KeyParameters,
) -> bytes:
    """Derive a 256-bit encryption key using Argon2id."""

    validate_key_parameters(parameters)

    encoded_password = validate_password(password)

    try:

        from argon2.low_level import (
            Type,
            hash_secret_raw,
        )

    except ImportError as error:

        raise EncryptionUnavailableError(
            "The required Argon2 encryption "
            "dependency is unavailable."
        ) from error

    return hash_secret_raw(
        secret=encoded_password,
        salt=parameters.salt,
        time_cost=parameters.time_cost,
        memory_cost=parameters.memory_cost,
        parallelism=parameters.parallelism,
        hash_len=POLICY.key_length,
        type=Type.ID,
        version=19,
    )
