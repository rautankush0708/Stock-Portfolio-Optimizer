# src/utils/exceptions.py
# =============================================================================
# EXCEPTION HANDLING MODULE
# This module defines a hierarchy of custom exceptions for the Stock Portfolio
# Optimizer project, built on a base StockPortfolioError class. Each exception
# addresses specific error scenarios, enabling precise error handling and logging
# across data fetching, processing, optimization, database operations, validation,
# reporting, and forecasting tasks. Critical errors are logged at the CRITICAL
# level, while others use the ERROR level.
# Key features:
# 1. Provides a clear exception hierarchy with StockPortfolioError as the base.
# 2. Defines specific exceptions for project error cases, excluding configuration errors.
# 3. Integrates with Logger for structured JSON logging with severity-based levels.
# =============================================================================

"""Custom exception classes for the Stock Portfolio Optimizer project."""

# Standard library imports for exception handling and type safety.
from typing import Any, Optional  # For type hints in exception initialization.

# Local imports for project-specific logging utilities.
from .logger import Logger  # Structured JSON logger for logging exception events.


class StockPortfolioError(Exception):
    """Base exception class for all errors in the Stock Portfolio Optimizer project.

    Serves as the parent class for all project-specific exceptions, enabling
    consistent error handling and logging across the application. Inherits from
    the built-in Exception class to integrate with Python's exception framework.
    Logs critical errors (e.g., DatabaseError) at the CRITICAL level and others
    at the ERROR level for appropriate severity.

    Args:
        message: A descriptive error message detailing the issue.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to False.
        *args: Variable length argument list passed to the base Exception class.
        **kwargs: Arbitrary keyword arguments passed to the base Exception class.
    """

    def __init__(self, message: str, is_critical: bool = False, *args: Any, **kwargs: Any) -> None:
        # Initialize logger for structured logging of exceptions.
        self._logger = Logger(name=__name__)
        # Log the error at CRITICAL level if specified, otherwise at ERROR level.
        if is_critical:
            self._logger.critical(f"StockPortfolioError: {message}")
        else:
            self._logger.error(f"StockPortfolioError: {message}")
        # Initialize the base Exception class with the provided message.
        super().__init__(message, *args, **kwargs)


class DataFetchError(StockPortfolioError):
    """Raised when data fetching from external sources (e.g., yfinance) fails.

    Handles errors related to network issues, API connectivity failures, data
    unavailability, or invalid responses during data retrieval from external
    sources such as financial APIs.

    Args:
        message: A descriptive error message detailing the fetch failure.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to False.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """


class DataProcessingError(StockPortfolioError):
    """Raised when an error occurs during data preprocessing or transformation.

    Covers issues in data cleaning, interpolation, feature engineering, or other
    data transformation steps, such as invalid data formats or computation errors.

    Args:
        message: A descriptive error message detailing the processing failure.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to False.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """


class OptimizationError(StockPortfolioError):
    """Raised when portfolio optimization fails.

    Handles errors during mean-variance optimization or other portfolio optimization
    processes, such as convergence failures, invalid constraints, or numerical issues.

    Args:
        message: A descriptive error message detailing the optimization failure.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to False.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """


class DatabaseError(StockPortfolioError):
    """Raised when database operations fail.

    Applies to errors in database connections, queries, or data storage/retrieval,
    such as connection timeouts, query syntax errors, or database unavailability.
    Logged at CRITICAL level by default due to its severe impact.

    Args:
        message: A descriptive error message detailing the database failure.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to True.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """

    def __init__(self, message: str, is_critical: bool = True, *args: Any, **kwargs: Any) -> None:
        # Initialize the parent class with critical logging enabled by default.
        super().__init__(message, is_critical, *args, **kwargs)


class ValidationError(StockPortfolioError):
    """Raised when input or data validation fails.

    Used for errors related to invalid user inputs, data schema mismatches, or
    constraint violations, such as missing required fields or incorrect data types.

    Args:
        message: A descriptive error message detailing the validation failure.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to False.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """


class ReportGenerationError(StockPortfolioError):
    """Raised when report generation fails.

    Covers errors in generating Markdown, HTML, or other report formats, including
    issues with data visualization, template rendering, or file output.

    Args:
        message: A descriptive error message detailing the report generation failure.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to False.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """


class ForecastingError(StockPortfolioError):
    """Raised when time series forecasting fails.

    Handles errors in forecasting models (e.g., ARIMA, ETS, LSTM), such as model
    fitting failures, invalid input data, or prediction errors.

    Args:
        message: A descriptive error message detailing the forecasting failure.
        is_critical: If True, logs the error at CRITICAL level; otherwise, ERROR level. Defaults to False.
        *args: Variable length argument list passed to the parent class.
        **kwargs: Arbitrary keyword arguments passed to the parent class.
    """