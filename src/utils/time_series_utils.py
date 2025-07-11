# src/utils/time_series_utils.py
# =============================================================================
# TIME SERIES UTILITY MODULE
# This module provides the TimeSeriesUtils class for time series analysis in the
# Stock Portfolio Optimizer project. It includes methods for calculating moving
# averages and splitting time series data for forecasting. Integrates with Logger
# for structured logging and uses ForecastingError for consistent error handling.
# Key features:
# 1. Calculates simple moving averages for time series data.
# 2. Splits time series into training and testing sets.
# 3. Validates inputs and logs operations with critical error logging for failures.
# =============================================================================

"""Module for time series analysis in the Stock Portfolio Optimizer project."""

# Standard library imports for type safety.
from typing import Tuple  # For type hints in method signatures.

# Third-party imports for data handling.
import numpy as np  # For numerical operations in validation.
import pandas as pd  # For time series manipulation and moving averages.

# Local imports for project-specific utilities.
from .exceptions import ForecastingError  # Custom exception for forecasting errors.
from .logger import Logger  # Structured JSON logger for logging time series operations.


class TimeSeriesUtils:
    """Provides utilities for time series analysis and forecasting.

    Offers methods to calculate moving averages and split time series data into
    training and testing sets for forecasting models. Integrates with Logger for
    structured JSON logging and raises ForecastingError for failures, with support
    for critical logging for severe errors.
    """

    def __init__(self) -> None:
        """
        Initializes the TimeSeriesUtils with a configured logger.

        Sets up a Logger instance for structured JSON logging of time series
        operations, using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)

    def calculate_moving_average(self, series: pd.Series, window: int = 21, is_critical: bool = False) -> pd.Series:
        """
        Calculates a simple moving average for a time series.

        Computes the rolling mean of the input series using the specified window
        size. Validates inputs, logs success or failure, and raises ForecastingError
        for issues, with optional critical logging.

        Args:
            series: pandas Series containing time series data (e.g., prices).
            window: Window size for moving average. Defaults to 21.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Returns:
            pd.Series: Series containing the moving average values.

        Raises:
            ForecastingError: If input validation or moving average calculation fails.
        """
        # Validate series is a pandas Series.
        if not isinstance(series, pd.Series):
            self._logger.error("Input must be a pandas Series.")
            raise ForecastingError("Input must be a pandas Series.", is_critical=is_critical)
        # Validate window is a positive integer.
        if not isinstance(window, int) or window <= 0:
            self._logger.error("Window size must be a positive integer.")
            raise ForecastingError("Window size must be a positive integer.", is_critical=is_critical)
        # Validate series length is sufficient for window.
        if len(series) < window:
            self._logger.error(f"Series length {len(series)} is too short for window {window}.")
            raise ForecastingError(
                f"Series length {len(series)} is too short for window {window}.", is_critical=is_critical
            )
        try:
            # Calculate rolling mean with specified window.
            ma = series.rolling(window=window).mean()
            # Log successful moving average calculation.
            self._logger.info(f"Calculated {window}-day moving average for series with {len(series)} points.")
            return ma
        except Exception as e:
            # Log and raise error for calculation failure.
            self._logger.error(f"Failed to calculate moving average: {e}")
            raise ForecastingError(f"Failed to calculate moving average: {e}", is_critical=is_critical)

    def split_time_series(
        self, series: pd.Series, train_ratio: float = 0.8, is_critical: bool = True
    ) -> Tuple[pd.Series, pd.Series]:
        """
        Splits a time series into training and testing sets.

        Divides the input series into training and testing portions based on the
        specified train_ratio. Validates inputs, logs success or failure, and raises
        ForecastingError for issues, with critical logging by default due to the
        importance of data splitting in forecasting.

        Args:
            series: pandas Series containing time series data (e.g., prices).
            train_ratio: Proportion of data for training (0.0 to 1.0). Defaults to 0.8.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            Tuple[pd.Series, pd.Series]: Training and testing series.

        Raises:
            ForecastingError: If input validation or splitting fails.
        """
        # Validate series is a pandas Series.
        if not isinstance(series, pd.Series):
            self._logger.error("Input must be a pandas Series.")
            raise ForecastingError("Input must be a pandas Series.", is_critical=is_critical)
        # Validate train_ratio is a float between 0 and 1.
        if not isinstance(train_ratio, float) or not 0.0 < train_ratio < 1.0:
            self._logger.error("Train ratio must be a float between 0.0 and 1.0.")
            raise ForecastingError("Train ratio must be a float between 0.0 and 1.0.", is_critical=is_critical)
        # Validate series is not empty.
        if series.empty:
            self._logger.error("Input series is empty.")
            raise ForecastingError("Input series is empty.", is_critical=is_critical)
        try:
            # Calculate training set size.
            train_size = int(len(series) * train_ratio)
            # Split series into training and testing sets.
            train_series = series[:train_size]
            test_series = series[train_size:]
            # Validate non-empty splits.
            if train_series.empty or test_series.empty:
                self._logger.error("Splitting resulted in empty train or test series.")
                raise ForecastingError("Splitting resulted in empty train or test series.", is_critical=is_critical)
            # Log successful split with sizes.
            self._logger.info(f"Split time series: {len(train_series)} train, {len(test_series)} test.")
            return train_series, test_series
        except Exception as e:
            # Log and raise error for splitting failure.
            self._logger.critical(f"Failed to split time series: {e}")
            raise ForecastingError(f"Failed to split time series: {e}", is_critical=is_critical)