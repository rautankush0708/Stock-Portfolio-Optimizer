# src/utils/validators.py
# =============================================================================
# VALIDATION UTILITY MODULE
# This module provides the Validator class to handle input and data validation
# for the Stock Portfolio Optimizer project. It validates stock tickers, DataFrames,
# and portfolio weights, ensuring data integrity before processing. It integrates
# with the Logger class for structured JSON logging and uses ValidationError for
# error handling, supporting critical error logging for severe validation failures.
# Key features:
# 1. Validates stock ticker lists for non-empty strings.
# 2. Ensures DataFrames contain required columns and non-empty data.
# 3. Checks portfolio weights for validity (non-negative, sum to 1.0).
# 4. Logs validation events with appropriate severity levels.
# =============================================================================

"""Module for validating inputs and data in the Stock Portfolio Optimizer project."""

# Standard library imports for type safety.
from typing import Any, List, Optional  # For type hints in method signatures.

# Third-party imports for data handling.
import numpy as np  # For numerical operations on portfolio weights.
import pandas as pd  # For DataFrame validation and manipulation.

# Local imports for project-specific utilities.
from .exceptions import ValidationError  # Custom exception for validation errors.
from .logger import Logger  # Structured JSON logger for logging validation events.


class Validator:
    """Handles input and data validation for the Stock Portfolio Optimizer.

    Provides methods to validate stock tickers, DataFrames, and portfolio weights,
    ensuring data integrity before use in portfolio optimization, forecasting, or
    reporting. Integrates with Logger for structured logging and raises
    ValidationError for invalid inputs, with optional critical logging for severe
    validation failures.
    """

    def __init__(self) -> None:
        """
        Initializes the Validator with a configured logger.

        Sets up a Logger instance for structured JSON logging of validation
        events, using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging validation events.
        self._logger = Logger(name=__name__)

    def validate_stock_tickers(self, tickers: List[str], is_critical: bool = False) -> None:
        """
        Validates a list of stock tickers for non-empty strings.

        Ensures the ticker list is not empty and contains only non-empty strings.
        Logs validation success or failure, raising ValidationError for invalid
        inputs with optional critical logging for severe cases.

        Args:
            tickers: List of stock ticker symbols (e.g., ['AAPL', 'MSFT']).
            is_critical: If True, logs validation errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ValidationError: If the ticker list is empty or contains invalid tickers.
        """
        # Check if the ticker list is empty.
        if not tickers:
            self._logger.error("Stock ticker list is empty.")
            raise ValidationError("Stock ticker list cannot be empty.", is_critical=is_critical)
        # Verify all tickers are non-empty strings.
        if not all(isinstance(ticker, str) and ticker.strip() for ticker in tickers):
            self._logger.error("Invalid ticker format detected in list.")
            raise ValidationError("All tickers must be non-empty strings.", is_critical=is_critical)
        # Log successful validation with ticker count.
        self._logger.info(f"Validated {len(tickers)} stock tickers successfully.")

    def validate_dataframe(self, df: pd.DataFrame, required_columns: List[str], is_critical: bool = False) -> None:
        """
        Validates a DataFrame for required columns and non-empty data.

        Checks that the DataFrame is not empty and contains all required columns.
        Logs validation success or failure, raising ValidationError for invalid
        DataFrames with optional critical logging for severe cases.

        Args:
            df: pandas DataFrame to validate.
            required_columns: List of required column names in the DataFrame.
            is_critical: If True, logs validation errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ValidationError: If the DataFrame is empty or missing required columns.
        """
        # Check if the DataFrame is empty.
        if df.empty:
            self._logger.error("DataFrame is empty.")
            raise ValidationError("DataFrame cannot be empty.", is_critical=is_critical)
        # Identify missing required columns.
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            self._logger.error(f"Missing required columns: {missing_cols}")
            raise ValidationError(f"Missing required columns: {missing_cols}", is_critical=is_critical)
        # Log successful validation of DataFrame.
        self._logger.info(f"DataFrame validated successfully with columns: {list(df.columns)}.")

    def validate_weights(self, weights: np.ndarray, is_critical: bool = True) -> None:
        """
        Validates portfolio weights for correctness.

        Ensures weights are a numpy array, non-negative, and sum to approximately 1.0.
        Logs validation success or failure, raising ValidationError for invalid
        weights with critical logging by default due to their critical role in
        portfolio optimization.

        Args:
            weights: numpy array of portfolio weights.
            is_critical: If True, logs validation errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Raises:
            ValidationError: If weights are not a numpy array, contain negative values, or do not sum to 1.0.
        """
        # Verify weights are a numpy array.
        if not isinstance(weights, np.ndarray):
            self._logger.error("Weights must be a numpy array.")
            raise ValidationError("Weights must be a numpy array.", is_critical=is_critical)
        # Check for negative weights.
        if np.any(weights < 0):
            self._logger.error("Weights contain negative values.")
            raise ValidationError("Weights cannot be negative.", is_critical=is_critical)
        # Verify weights sum to approximately 1.0.
        weight_sum = np.sum(weights)
        if not np.isclose(weight_sum, 1.0, atol=1e-6):
            self._logger.error(f"Weights sum to {weight_sum:.6f}, expected 1.0.")
            raise ValidationError(f"Weights must sum to 1.0, got {weight_sum:.6f}.", is_critical=is_critical)
        # Log successful validation of weights.
        self._logger.info("Portfolio weights validated successfully.")
