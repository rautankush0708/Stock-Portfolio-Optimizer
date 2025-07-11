# src/utils/helpers.py
# =============================================================================
# HELPER UTILITY MODULE
# This module provides the Helpers class for miscellaneous utility functions in
# the Stock Portfolio Optimizer project. It includes methods for saving DataFrames
# to CSV, merging dictionaries, and formatting portfolio weights for reports.
# Integrates with Logger for structured logging and uses custom exceptions for
# error handling.
# Key features:
# 1. Saves pandas DataFrames to CSV files.
# 2. Merges multiple dictionaries with conflict detection.
# 3. Formats portfolio weights for display in reports.
# 4. Validates inputs and logs operations with critical error logging for failures.
# =============================================================================

"""Module for helper functions in the Stock Portfolio Optimizer project."""

# Standard library imports for type safety.
from typing import Any, Dict, List  # For type hints in method signatures.

# Third-party imports for data handling.
import pandas as pd  # For DataFrame operations and CSV saving.

# Local imports for project-specific utilities.
from .errors import ConfigurationError  # Custom exception for configuration errors.
from .exceptions import ValidationError  # Custom exception for validation errors.
from .logger import Logger  # Structured JSON logger for logging helper operations.


class Helpers:
    """Provides miscellaneous helper functions for the Stock Portfolio Optimizer.

    Offers utility methods for saving DataFrames, merging dictionaries, and
    formatting portfolio weights. Integrates with Logger for structured JSON
    logging and raises custom exceptions for input or configuration failures,
    with support for critical logging for severe errors.
    """

    def __init__(self) -> None:
        """
        Initializes the Helpers with a configured logger.

        Sets up a Logger instance for structured JSON logging of helper operations,
        using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)

    def save_to_csv(self, df: pd.DataFrame, path: str, is_critical: bool = False) -> None:
        """
        Saves a DataFrame to a CSV file.

        Writes a pandas DataFrame to a specified CSV file path with UTF-8 encoding.
        Validates inputs, logs success or failure, and raises ConfigurationError
        for file-related issues, with optional critical logging.

        Args:
            df: pandas DataFrame to save.
            path: File path to save the CSV.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ConfigurationError: If input validation or CSV saving fails.
        """
        # Validate df is a pandas DataFrame.
        if not isinstance(df, pd.DataFrame):
            self._logger.error("Input must be a pandas DataFrame.")
            raise ConfigurationError("Input must be a pandas DataFrame.", is_critical=is_critical)
        # Validate path is a non-empty string.
        if not isinstance(path, str) or not path.strip():
            self._logger.error("File path must be a non-empty string.")
            raise ConfigurationError("File path must be a non-empty string.", is_critical=is_critical)
        try:
            # Save DataFrame to CSV with index and UTF-8 encoding.
            df.to_csv(path, index=True, encoding="utf-8")
            # Log successful CSV save.
            self._logger.info(f"DataFrame saved to {path}")
        except Exception as e:
            # Log and raise error for CSV save failure.
            self._logger.error(f"Failed to save DataFrame to {path}: {e}")
            raise ConfigurationError(f"Failed to save DataFrame to {path}: {e}", is_critical=is_critical)

    def merge_dicts(self, dicts: List[Dict[str, Any]], is_critical: bool = False) -> Dict[str, Any]:
        """
        Merges multiple dictionaries into one.

        Combines a list of dictionaries, checking for key conflicts. Validates
        inputs, logs success or failure, and raises ValidationError for issues,
        with optional critical logging.

        Args:
            dicts: List of dictionaries to merge.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Returns:
            Dict[str, Any]: Merged dictionary.

        Raises:
            ValidationError: If input validation or merging fails due to key conflicts.
        """
        # Validate dicts is a list of dictionaries.
        if not isinstance(dicts, list) or not all(isinstance(d, dict) for d in dicts):
            self._logger.error("Input must be a list of dictionaries.")
            raise ValidationError("Input must be a list of dictionaries.", is_critical=is_critical)
        # Initialize result dictionary.
        result: Dict[str, Any] = {}
        try:
            # Iterate through dictionaries to merge.
            for d in dicts:
                for key, value in d.items():
                    # Check for key conflicts.
                    if key in result:
                        self._logger.error(f"Key conflict detected: {key}")
                        raise ValidationError(f"Key conflict detected: {key}", is_critical=is_critical)
                    # Add key-value pair to result.
                    result[key] = value
            # Log successful merge.
            self._logger.debug("Dictionaries merged successfully.")
            return result
        except Exception as e:
            # Log and raise error for merging failure.
            self._logger.error(f"Failed to merge dictionaries: {e}")
            raise ValidationError(f"Failed to merge dictionaries: {e}", is_critical=is_critical)

    def format_weights(self, weights: Dict[str, float], is_critical: bool = False) -> str:
        """
        Formats portfolio weights for display in reports.

        Converts a dictionary of ticker-weight pairs into a formatted string with
        weights rounded to four decimal places. Validates inputs, logs success or
        failure, and raises ValidationError for issues, with optional critical logging.

        Args:
            weights: Dictionary of ticker-weight pairs.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Returns:
            str: Formatted string of weights (e.g., "AAPL: 0.6000\nMSFT: 0.4000").

        Raises:
            ValidationError: If input validation or formatting fails.
        """
        # Validate weights is a dictionary.
        if not isinstance(weights, dict):
            self._logger.error("Weights must be a dictionary.")
            raise ValidationError("Weights must be a dictionary.", is_critical=is_critical)
        # Validate keys are strings and values are numbers.
        if not all(isinstance(k, str) and isinstance(v, (int, float)) for k, v in weights.items()):
            self._logger.error("Weights must have string keys and numeric values.")
            raise ValidationError("Weights must have string keys and numeric values.", is_critical=is_critical)
        try:
            # Format weights as strings with four decimal places.
            formatted = "\n".join([f"{ticker}: {weight:.4f}" for ticker, weight in weights.items()])
            # Log successful formatting.
            self._logger.debug("Formatted portfolio weights successfully.")
            return formatted
        except Exception as e:
            # Log and raise error for formatting failure.
            self._logger.error(f"Failed to format weights: {e}")
            raise ValidationError(f"Failed to format weights: {e}", is_critical=is_critical)