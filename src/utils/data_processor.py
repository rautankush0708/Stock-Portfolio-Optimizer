# src/utils/data_processor.py
# =============================================================================
# DATA PROCESSING UTILITY MODULE
# This module provides the DataProcessor class for cleaning and transforming data
# in the Stock Portfolio Optimizer project. It supports handling missing values,
# calculating daily returns, and normalizing data. Integrates with Logger for
# structured logging and uses DataProcessingError for consistent error handling.
# Key features:
# 1. Cleans DataFrames by handling duplicates and missing values.
# 2. Calculates daily returns for price columns.
# 3. Normalizes specified columns using min-max scaling.
# 4. Validates inputs and logs operations with critical error logging for failures.
# =============================================================================

"""Module for data cleaning and transformation in the Stock Portfolio Optimizer project."""

# Standard library imports for type safety.
from typing import List, Optional  # For type hints in method signatures.

# Third-party imports for data processing.
import numpy as np  # For numerical operations and array handling.
import pandas as pd  # For DataFrame manipulation and calculations.

# Local imports for project-specific utilities.
from .exceptions import DataProcessingError  # Custom exception for data processing errors.
from .logger import Logger  # Structured JSON logger for logging data operations.


class DataProcessor:
    """Handles data cleaning and transformation for the Stock Portfolio Optimizer.

    Provides methods for cleaning DataFrames, calculating daily returns, and
    normalizing data. Integrates with Logger for structured JSON logging and raises
    DataProcessingError for failures, with support for critical logging for severe errors.
    """

    def __init__(self) -> None:
        """
        Initializes the DataProcessor with a configured logger.

        Sets up a Logger instance for structured JSON logging of data processing
        operations, using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)

    def clean_data(self, df: pd.DataFrame, fill_method: str = "ffill", is_critical: bool = True) -> pd.DataFrame:
        """
        Cleans a DataFrame by handling missing values and duplicates.

        Removes duplicates and fills missing values using the specified method.
        Validates inputs, logs success or failure, and raises DataProcessingError
        for issues, with critical logging by default due to the importance of clean data.

        Args:
            df: Input pandas DataFrame to clean.
            fill_method: Method to fill missing values ('ffill', 'interpolate'). Defaults to 'ffill'.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            pd.DataFrame: Cleaned DataFrame with duplicates removed and missing values filled.

        Raises:
            DataProcessingError: If input validation or cleaning fails.
        """
        # Validate df is a pandas DataFrame.
        if not isinstance(df, pd.DataFrame):
            self._logger.error("Input must be a pandas DataFrame.")
            raise DataProcessingError("Input must be a pandas DataFrame.", is_critical=is_critical)
        # Validate df is not empty.
        if df.empty:
            self._logger.error("Input DataFrame is empty.")
            raise DataProcessingError("Input DataFrame is empty.", is_critical=is_critical)
        # Validate fill_method is a supported string.
        if not isinstance(fill_method, str) or fill_method not in ["ffill", "interpolate"]:
            self._logger.error(f"Unsupported fill method: {fill_method}")
            raise DataProcessingError(f"Unsupported fill method: {fill_method}", is_critical=is_critical)
        try:
            # Create a copy to avoid modifying the original.
            df_cleaned = df.copy()
            # Remove duplicate rows.
            df_cleaned = df_cleaned.drop_duplicates()
            # Apply fill method for missing values.
            if fill_method == "ffill":
                df_cleaned = df_cleaned.ffill().bfill()
            else:  # interpolate
                df_cleaned = df_cleaned.interpolate(method="linear")
            # Check for remaining missing values.
            if df_cleaned.isna().any().any():
                self._logger.warning("Some missing values remain after cleaning.")
            # Log successful cleaning.
            self._logger.info(f"Data cleaning completed: {len(df_cleaned)} rows, method={fill_method}")
            return df_cleaned
        except Exception as e:
            # Log and raise error for cleaning failure.
            self._logger.critical(f"Data cleaning failed: {e}")
            raise DataProcessingError(f"Data cleaning failed: {e}", is_critical=is_critical)

    def calculate_daily_returns(self, df: pd.DataFrame, price_col: str, is_critical: bool = True) -> pd.DataFrame:
        """
        Calculates daily returns for a price column.

        Computes percentage changes for the specified price column, filling NaN
        values with 0. Validates inputs, logs success or failure, and raises
        DataProcessingError for issues, with critical logging by default due to the
        importance of returns in financial analysis.

        Args:
            df: pandas DataFrame with price data.
            price_col: Column name containing price data.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            pd.DataFrame: DataFrame with a new 'daily_return' column.

        Raises:
            DataProcessingError: If input validation or daily returns calculation fails.
        """
        # Validate df is a pandas DataFrame.
        if not isinstance(df, pd.DataFrame):
            self._logger.error("Input must be a pandas DataFrame.")
            raise DataProcessingError("Input must be a pandas DataFrame.", is_critical=is_critical)
        # Validate price_col is a non-empty string.
        if not isinstance(price_col, str) or not price_col.strip():
            self._logger.error("Price column name must be a non-empty string.")
            raise DataProcessingError("Price column name must be a non-empty string.", is_critical=is_critical)
        # Validate price_col exists in DataFrame.
        if price_col not in df.columns:
            self._logger.error(f"Price column '{price_col}' not found.")
            raise DataProcessingError(f"Price column '{price_col}' not found.", is_critical=is_critical)
        try:
            # Calculate daily returns using percentage change.
            df_copy = df.copy()
            df_copy["daily_return"] = df_copy[price_col].pct_change().fillna(0)
            # Log successful calculation.
            self._logger.info(f"Calculated daily returns for column '{price_col}'.")
            return df_copy
        except Exception as e:
            # Log and raise error for calculation failure.
            self._logger.critical(f"Failed to calculate daily returns: {e}")
            raise DataProcessingError(f"Failed to calculate daily returns: {e}", is_critical=is_critical)

    def normalize_data(self, df: pd.DataFrame, columns: List[str], is_critical: bool = True) -> pd.DataFrame:
        """
        Normalizes specified columns in a DataFrame (min-max scaling).

        Applies min-max scaling to specified columns, handling cases with no variance.
        Validates inputs, logs success or failure, and raises DataProcessingError for
        issues, with critical logging by default due to the importance of normalized data.

        Args:
            df: pandas DataFrame to normalize.
            columns: List of column names to normalize.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            pd.DataFrame: DataFrame with normalized columns.

        Raises:
            DataProcessingError: If input validation or normalization fails.
        """
        # Validate df is a pandas DataFrame.
        if not isinstance(df, pd.DataFrame):
            self._logger.error("Input must be a pandas DataFrame.")
            raise DataProcessingError("Input must be a pandas DataFrame.", is_critical=is_critical)
        # Validate columns is a non-empty list of strings.
        if not isinstance(columns, list) or not columns or not all(isinstance(col, str) for col in columns):
            self._logger.error("Columns must be a non-empty list of strings.")
            raise DataProcessingError("Columns must be a non-empty list of strings.", is_critical=is_critical)
        # Check for missing columns.
        missing_cols = [col for col in columns if col not in df.columns]
        if missing_cols:
            self._logger.error(f"Missing columns for normalization: {missing_cols}")
            raise DataProcessingError(f"Missing columns: {missing_cols}", is_critical=is_critical)
        try:
            # Create a copy to avoid modifying the original.
            df_normalized = df.copy()
            # Normalize each specified column.
            for col in columns:
                col_min = df_normalized[col].min()
                col_max = df_normalized[col].max()
                # Handle case with no variance.
                if col_max == col_min:
                    self._logger.warning(f"Column {col} has no variance, setting to 0.")
                    df_normalized[col] = 0
                else:
                    # Apply min-max scaling.
                    df_normalized[col] = (df_normalized[col] - col_min) / (col_max - col_min)
            # Log successful normalization.
            self._logger.info(f"Normalized columns: {columns}")
            return df_normalized
        except Exception as e:
            # Log and raise error for normalization failure.
            self._logger.critical(f"Failed to normalize data: {e}")
            raise DataProcessingError(f"Failed to normalize data: {e}", is_critical=is_critical)