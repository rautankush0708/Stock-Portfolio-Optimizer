 
# src/utils/ml_utils.py
# =============================================================================
# MACHINE LEARNING UTILITY MODULE
# This module provides the MLUtils class for machine learning utilities in the
# Stock Portfolio Optimizer project. It includes methods for setting random seeds
# and creating time series sequences for forecasting models (e.g., LSTM). Integrates
# with Logger for structured logging and uses ForecastingError for consistent error
# handling.
# Key features:
# 1. Sets random seeds for reproducibility across ML libraries.
# 2. Creates input sequences and targets for time series forecasting.
# 3. Validates inputs and logs operations with critical error logging for failures.
# =============================================================================

"""Module for machine learning utilities in the Stock Portfolio Optimizer project."""

# Standard library imports for type safety.
from typing import Any, Tuple  # For type hints in method signatures.

# Third-party imports for machine learning operations.
import numpy as np  # For numerical operations and array handling.

# Local imports for project-specific utilities.
from .exceptions import ForecastingError  # Custom exception for forecasting errors.
from .logger import Logger  # Structured JSON logger for logging ML operations.


class MLUtils:
    """Provides machine learning utilities for the Stock Portfolio Optimizer.

    Offers methods to set random seeds for reproducibility and create sequences
    for time series forecasting. Integrates with Logger for structured JSON logging
    and raises ForecastingError for failures, with support for critical logging
    for severe errors.
    """

    def __init__(self) -> None:
        """
        Initializes the MLUtils with a configured logger.

        Sets up a Logger instance for structured JSON logging of ML operations,
        using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)

    def set_random_seeds(self, seed: int = 42, is_critical: bool = False) -> None:
        """
        Sets random seeds for reproducibility across ML libraries.

        Configures random seeds for Python's random module, NumPy, and TensorFlow
        to ensure consistent results in ML experiments. Validates the seed value
        and logs the operation.

        Args:
            seed: Integer random seed value. Defaults to 42.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ForecastingError: If seed validation fails or seed setting encounters an error.
        """
        # Validate seed is an integer.
        if not isinstance(seed, int):
            self._logger.error("Seed must be an integer.")
            raise ForecastingError("Seed must be an integer.", is_critical=is_critical)
        # Validate seed is non-negative.
        if seed < 0:
            self._logger.error("Seed must be non-negative.")
            raise ForecastingError("Seed must be non-negative.", is_critical=is_critical)
        try:
            # Import libraries for seed setting.
            import random
            import tensorflow as tf
            # Set seeds for random, NumPy, and TensorFlow.
            random.seed(seed)
            np.random.seed(seed)
            tf.random.set_seed(seed)
            # Log successful seed setting.
            self._logger.info(f"Set random seeds to {seed} for reproducibility.")
        except Exception as e:
            # Log and raise error for seed setting failure.
            self._logger.error(f"Failed to set random seeds: {e}")
            raise ForecastingError(f"Failed to set random seeds: {e}", is_critical=is_critical)

    def create_sequences(self, data: np.ndarray, seq_length: int, is_critical: bool = True) -> Tuple[np.ndarray, np.ndarray]:
        """
        Creates sequences for time series forecasting (e.g., for LSTM).

        Generates input sequences and corresponding target values from time series
        data for use in forecasting models. Validates inputs, logs success or failure,
        and raises ForecastingError for issues, with critical logging by default due
        to the importance of sequences in forecasting.

        Args:
            data: NumPy array of time series data (e.g., prices or returns).
            seq_length: Length of each sequence.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            Tuple[np.ndarray, np.ndarray]: Arrays of sequences (X) and targets (y).

        Raises:
            ForecastingError: If input validation or sequence creation fails.
        """
        # Validate data is a NumPy array.
        if not isinstance(data, np.ndarray):
            self._logger.error("Data must be a NumPy array.")
            raise ForecastingError("Data must be a NumPy array.", is_critical=is_critical)
        # Validate seq_length is a positive integer.
        if not isinstance(seq_length, int) or seq_length <= 0:
            self._logger.error("Sequence length must be a positive integer.")
            raise ForecastingError("Sequence length must be a positive integer.", is_critical=is_critical)
        # Validate data length is sufficient for sequence creation.
        if len(data) <= seq_length:
            self._logger.error(f"Data length {len(data)} is too short for sequence length {seq_length}.")
            raise ForecastingError(
                f"Data length {len(data)} is too short for sequence length {seq_length}.", is_critical=is_critical
            )
        try:
            # Initialize lists for sequences and targets.
            X, y = [], []
            # Create sequences and corresponding targets.
            for i in range(len(data) - seq_length):
                X.append(data[i : i + seq_length])
                y.append(data[i + seq_length])
            # Convert lists to NumPy arrays.
            X_array, y_array = np.array(X), np.array(y)
            # Log successful sequence creation with count.
            self._logger.info(f"Created {len(X)} sequences of length {seq_length}.")
            return X_array, y_array
        except Exception as e:
            # Log and raise error for sequence creation failure.
            self._logger.critical(f"Failed to create sequences: {e}")
            raise ForecastingError(f"Failed to create sequences: {e}", is_critical=is_critical)