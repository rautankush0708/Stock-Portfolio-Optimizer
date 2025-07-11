# src/utils/config_manager.py
# =============================================================================
# CONFIGURATION MANAGEMENT MODULE
# This module provides the ConfigManager class to handle loading, parsing, and
# validation of configuration files in JSON or YAML format for the Stock Portfolio
# Optimizer project. It integrates with the Logger class for structured JSON logging
# and uses ConfigurationError for error handling to avoid circular dependencies.
# Key features:
# 1. Loads JSON or YAML configuration files with comprehensive error handling.
# 2. Validates required configuration keys to ensure data integrity.
# 3. Provides flexible access to configuration values with detailed logging.
# =============================================================================

"""Module for loading, parsing, and validating JSON or YAML configuration files."""

# Standard library imports for file operations, JSON parsing, and type hinting.
import json  # For parsing JSON configuration files.
import os  # For file path validation and directory operations.
from typing import Any, Dict, List, Optional  # For type hints to ensure type safety.

# Third-party imports for YAML parsing.
import yaml  # For safe parsing of YAML configuration files.

# Local imports for project-specific utilities.
from .errors import ConfigurationError  # Custom exception for configuration errors.
from .logger import Logger  # Structured JSON logger for logging configuration events.


class ConfigManager:
    """Manages the loading, parsing, and validation of configuration files in JSON or YAML format.

    This class provides a robust interface for accessing configuration data,
    ensuring files are loaded correctly, required keys are present, and errors
    are logged and raised appropriately using ConfigurationError. It integrates
    with the Logger class for structured logging of all operations.
    """

    def __init__(self, config_path: str, config_type: str = "json") -> None:
        """
        Initializes the ConfigManager with a configuration file path and type.

        Args:
            config_path: Path to the configuration file (relative or absolute).
            config_type: Type of configuration file, either 'json' or 'yaml'. Defaults to 'json'.

        Raises:
            ConfigurationError: If the file does not exist, has an invalid format, or has an unsupported type.
        """
        # Initialize logger with module-specific name for consistent logging.
        self._logger = Logger(name = __name__)
        # Store configuration file path for loading.
        self._config_path = config_path
        # Normalize config type to lowercase for consistent comparison.
        self._config_type = config_type.lower()
        # Initialize empty dictionary to store parsed configuration data.
        self._config: Dict[str, Any] = {}
        # Load configuration file during initialization.
        self._load_config()

    def _load_config(self) -> None:
        """Loads the configuration file based on its specified type (JSON or YAML).

        This method checks if the file exists, validates the file type, and parses
        the file content into the internal config dictionary. It logs all actions
        and raises ConfigurationError for invalid files or formats.

        Raises:
            ConfigurationError: If the file is not found, has an invalid format, or an unsupported type.
        """
        # Check if the configuration file exists at the specified path.
        if not os.path.exists(self._config_path):
            self._logger.error(f"Configuration file not found: {self._config_path}")
            raise ConfigurationError(f"Configuration file not found: {self._config_path}")

        # Validate that the configuration type is supported (json or yaml).
        if self._config_type not in {"json", "yaml"}:
            self._logger.error(f"Unsupported configuration type: {self._config_type}")
            raise ConfigurationError(f"Unsupported configuration type: {self._config_type}")

        # Attempt to read and parse the configuration file.
        try:
            with open(self._config_path, "r", encoding = "utf-8") as file:
                if self._config_type == "json":
                    # Parse JSON file into a dictionary.
                    self._config = json.load(file)
                else:  # yaml
                    # Parse YAML file using safe loading to prevent arbitrary code execution.
                    self._config = yaml.safe_load(file)
            self._logger.info(f"Successfully loaded configuration from {self._config_path}")
        except (json.JSONDecodeError, yaml.YAMLError) as error:
            # Handle parsing errors specific to JSON or YAML formats.
            self._logger.error(f"Failed to parse {self._config_type} file: {error}")
            raise ConfigurationError(f"Invalid {self._config_type} format in {self._config_path}: {error}")
        except Exception as error:
            # Catch any unexpected errors during file loading for robust error handling.
            self._logger.critical(f"Unexpected error while loading config: {error}")
            raise ConfigurationError(f"Failed to load configuration: {error}")

    def get_config(self, key: Optional[str] = None) -> Any:
        """
        Retrieves the entire configuration dictionary or a specific key's value.

        Args:
            key: The key to retrieve from the configuration. If None, returns the entire configuration.

        Returns:
            The value associated with the specified key, or the entire configuration dictionary if no key is provided.

        Raises:
            ConfigurationError: If the specified key is not found in the configuration.
        """
        # Return the entire configuration if no specific key is requested.
        if key is None:
            self._logger.debug("Retrieved entire configuration dictionary")
            return self._config
        # Check if the requested key exists in the configuration.
        if key not in self._config:
            self._logger.error(f"Configuration key not found: {key}")
            raise ConfigurationError(f"Configuration key not found: {key}")
        # Log successful retrieval of the specific key's value.
        self._logger.debug(f"Retrieved configuration value for key: {key}")
        return self._config[key]

    def validate_config(self, required_keys: List[str]) -> None:
        """
        Validates the presence of required keys in the configuration.

        Args:
            required_keys: List of keys that must be present in the configuration.

        Raises:
            ConfigurationError: If any required key is missing from the configuration.
        """
        # Identify any required keys that are missing from the configuration.
        missing_keys = [key for key in required_keys if key not in self._config]
        if missing_keys:
            # Log and raise an error for missing required keys.
            self._logger.error(f"Missing required configuration keys: {missing_keys}")
            raise ConfigurationError(f"Missing required configuration keys: {missing_keys}")
        # Log successful validation of all required keys.
        self._logger.info("Configuration validation passed successfully")
