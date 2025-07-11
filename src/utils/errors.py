# src/utils/errors.py
# =============================================================================
# CORE ERROR MODULE
# This module defines the ConfigurationError exception for the Stock Portfolio
# Optimizer project. It is separated from other exceptions to avoid circular
# dependencies between logger, config_manager, and exceptions modules.
# Key features:
# 1. Provides ConfigurationError for configuration-related errors.
# 2. Ensures minimal dependencies to prevent import cycles.
# =============================================================================

"""Core exception for configuration errors in the Stock Portfolio Optimizer project."""


class ConfigurationError(Exception):
    """Raised when configuration loading or validation fails.

    Used for errors related to loading or validating JSON/YAML configuration files,
    such as missing files, invalid formats, or missing required keys.

    Args:
        message: A descriptive error message detailing the configuration failure.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """