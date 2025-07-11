# src/utils/date_utils.py
# =============================================================================
# DATE UTILITY MODULE
# This module provides the DateUtils class for date and time manipulation in the
# Stock Portfolio Optimizer project. It supports parsing dates, generating date
# ranges, and validating date ranges. Integrates with Logger for structured logging
# and uses ValidationError for consistent error handling.
# Key features:
# 1. Parses date strings into datetime objects.
# 2. Generates pandas DatetimeIndex for specified date ranges.
# 3. Validates date ranges for reasonableness and constraints.
# 4. Logs operations with critical error logging for severe failures.
# =============================================================================

"""Module for date and time manipulation in the Stock Portfolio Optimizer project."""

# Standard library imports for date handling and type safety.
from datetime import datetime, timedelta  # For date parsing and manipulation.
from typing import Union  # For type hints allowing multiple types.

# Third-party imports for date range generation.
import pandas as pd  # For generating DatetimeIndex ranges.

# Local imports for project-specific utilities.
from .exceptions import ValidationError  # Custom exception for validation errors.
from .logger import Logger  # Structured JSON logger for logging date operations.


class DateUtils:
    """Provides utilities for date and time manipulation.

    Offers methods for parsing date strings, generating date ranges, and validating
    date ranges. Integrates with Logger for structured JSON logging and raises
    ValidationError for failures, with support for critical logging for severe errors.
    """

    def __init__(self) -> None:
        """
        Initializes the DateUtils with a configured logger.

        Sets up a Logger instance for structured JSON logging of date operations,
        using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)

    def parse_date(self, date_str: str, date_format: str = "%Y-%m-%d", is_critical: bool = True) -> datetime:
        """
        Parses a date string into a datetime object.

        Converts a date string to a datetime object using the specified format.
        Validates inputs, logs success or failure, and raises ValidationError for
        issues, with critical logging by default due to the importance of date parsing.

        Args:
            date_str: Date string to parse (e.g., '2023-01-01').
            date_format: Format of the date string (e.g., '%Y-%m-%d'). Defaults to '%Y-%m-%d'.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            datetime: Parsed datetime object.

        Raises:
            ValidationError: If input validation or date parsing fails.
        """
        # Validate date_str is a non-empty string.
        if not isinstance(date_str, str) or not date_str.strip():
            self._logger.error("Date string must be a non-empty string.")
            raise ValidationError("Date string must be a non-empty string.", is_critical=is_critical)
        # Validate date_format is a non-empty string.
        if not isinstance(date_format, str) or not date_format.strip():
            self._logger.error("Date format must be a non-empty string.")
            raise ValidationError("Date format must be a non-empty string.", is_critical=is_critical)
        try:
            # Parse date string to datetime object.
            parsed_date = datetime.strptime(date_str, date_format)
            # Log successful parsing.
            self._logger.debug(f"Parsed date: {date_str} -> {parsed_date}")
            return parsed_date
        except ValueError as e:
            # Log and raise error for parsing failure.
            self._logger.critical(f"Failed to parse date '{date_str}': {e}")
            raise ValidationError(f"Invalid date format: {date_str}", is_critical=is_critical)

    def generate_date_range(
        self,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime],
        freq: str = "D",
        is_critical: bool = True,
    ) -> pd.DatetimeIndex:
        """
        Generates a date range.

        Creates a pandas DatetimeIndex from start_date to end_date with the specified
        frequency. Validates inputs, logs success or failure, and raises ValidationError
        for issues, with critical logging by default due to the importance of date ranges.

        Args:
            start_date: Start date as string or datetime.
            end_date: End date as string or datetime.
            freq: Frequency of the date range ('D' for daily). Defaults to 'D'.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            pd.DatetimeIndex: Date range as a pandas DatetimeIndex.

        Raises:
            ValidationError: If input validation or date range generation fails.
        """
        # Parse start_date if string.
        if isinstance(start_date, str):
            start_date = self.parse_date(start_date, is_critical=is_critical)
        # Parse end_date if string.
        if isinstance(end_date, str):
            end_date = self.parse_date(end_date, is_critical=is_critical)
        # Validate start_date and end_date are datetime objects.
        if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
            self._logger.error("Start and end dates must be datetime objects or valid date strings.")
            raise ValidationError(
                "Start and end dates must be datetime objects or valid date strings.", is_critical=is_critical
            )
        # Validate freq is a non-empty string.
        if not isinstance(freq, str) or not freq.strip():
            self._logger.error("Frequency must be a non-empty string.")
            raise ValidationError("Frequency must be a non-empty string.", is_critical=is_critical)
        # Validate end_date is not before start_date.
        if end_date < start_date:
            self._logger.error("End date cannot be before start date.")
            raise ValidationError("End date cannot be before start date.", is_critical=is_critical)
        try:
            # Generate date range using pandas.
            date_range = pd.date_range(start=start_date, end=end_date, freq=freq)
            # Log successful date range generation.
            self._logger.info(f"Generated date range from {start_date} to {end_date} with freq {freq}.")
            return date_range
        except Exception as e:
            # Log and raise error for date range generation failure.
            self._logger.critical(f"Failed to generate date range: {e}")
            raise ValidationError(f"Failed to generate date range: {e}", is_critical=is_critical)

    def validate_date_range(
        self,
        start_date: Union[str, datetime],
        end_date: Union[str, datetime],
        max_years: float = 5.0,
        is_critical: bool = True,
    ) -> None:
        """
        Validates that the date range is reasonable and within bounds.

        Ensures the date range is valid, not in the future, and within the specified
        maximum years. Validates inputs, logs success or failure, and raises
        ValidationError for issues, with critical logging by default due to the
        importance of valid date ranges.

        Args:
            start_date: Start date as string or datetime.
            end_date: End date as string or datetime.
            max_years: Maximum allowed years in the range. Defaults to 5.0.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Raises:
            ValidationError: If input validation or date range validation fails.
        """
        # Parse start_date if string.
        if isinstance(start_date, str):
            start_date = self.parse_date(start_date, is_critical=is_critical)
        # Parse end_date if string.
        if isinstance(end_date, str):
            end_date = self.parse_date(end_date, is_critical=is_critical)
        # Validate start_date and end_date are datetime objects.
        if not isinstance(start_date, datetime) or not isinstance(end_date, datetime):
            self._logger.error("Start and end dates must be datetime objects or valid date strings.")
            raise ValidationError(
                "Start and end dates must be datetime objects or valid date strings.", is_critical=is_critical
            )
        # Validate max_years is a positive float.
        if not isinstance(max_years, (int, float)) or max_years <= 0:
            self._logger.error("Max years must be a positive number.")
            raise ValidationError("Max years must be a positive number.", is_critical=is_critical)
        try:
            # Validate end_date is not before start_date.
            if end_date < start_date:
                self._logger.error("End date cannot be before start date.")
                raise ValidationError("End date cannot be before start date.", is_critical=is_critical)
            # Validate start_date is not in the future.
            if start_date > datetime.now():
                self._logger.error("Start date cannot be in the future.")
                raise ValidationError("Start date cannot be in the future.", is_critical=is_critical)
            # Check date range against max_years.
            delta = end_date - start_date
            if delta.days / 365.25 > max_years:
                self._logger.error(f"Date range exceeds {max_years} years.")
                raise ValidationError(f"Date range exceeds {max_years} years.", is_critical=is_critical)
            # Log successful validation.
            self._logger.info(f"Date range validated: {start_date} to {end_date}")
        except Exception as e:
            # Log and raise error for validation failure.
            self._logger.critical(f"Failed to validate date range: {e}")
            raise ValidationError(f"Failed to validate date range: {e}", is_critical=is_critical)
