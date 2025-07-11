 
# src/utils/evaluation_metrics.py
# =============================================================================
# EVALUATION METRICS UTILITY MODULE
# This module provides the EvaluationMetrics class for calculating model performance
# metrics in the Stock Portfolio Optimizer project. It computes metrics like RMSE,
# MAE, and MAPE for time series forecasting. Integrates with Logger for structured
# logging and uses ValidationError for consistent error handling.
# Key features:
# 1. Calculates RMSE, MAE, and MAPE for true and predicted values.
# 2. Validates inputs for consistency and numerical integrity.
# 3. Logs operations with critical error logging for severe failures.
# =============================================================================

"""Module for evaluation metrics in the Stock Portfolio Optimizer project."""

# Standard library imports for type safety.
from typing import Dict  # For type hints in method signatures.

# Third-party imports for numerical operations.
import numpy as np  # For array operations and metric calculations.

# Local imports for project-specific utilities.
from .exceptions import ValidationError  # Custom exception for validation errors.
from .logger import Logger  # Structured JSON logger for logging metrics operations.


class EvaluationMetrics:
    """Provides evaluation metrics for model performance.

    Offers methods to calculate common forecasting metrics (RMSE, MAE, MAPE) for
    comparing true and predicted values. Integrates with Logger for structured JSON
    logging and raises ValidationError for input or calculation failures, with
    support for critical logging for severe errors.
    """

    def __init__(self) -> None:
        """
        Initializes the EvaluationMetrics with a configured logger.

        Sets up a Logger instance for structured JSON logging of metrics
        operations, using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)

    def calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray, is_critical: bool = True) -> Dict[str, float]:
        """
        Calculates common evaluation metrics (RMSE, MAE, MAPE).

        Computes Root Mean Squared Error (RMSE), Mean Absolute Error (MAE), and
        Mean Absolute Percentage Error (MAPE) for true and predicted values.
        Validates inputs, logs success or failure, and raises ValidationError for
        issues, with critical logging by default due to the importance of metrics
        in model evaluation.

        Args:
            y_true: NumPy array of true values.
            y_pred: NumPy array of predicted values.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            Dict[str, float]: Dictionary containing 'rmse', 'mae', and 'mape' metrics.

        Raises:
            ValidationError: If input validation or metric calculation fails.
        """
        # Validate inputs are NumPy arrays.
        if not isinstance(y_true, np.ndarray) or not isinstance(y_pred, np.ndarray):
            self._logger.error("True and predicted values must be NumPy arrays.")
            raise ValidationError("True and predicted values must be NumPy arrays.", is_critical=is_critical)
        # Validate lengths match.
        if len(y_true) != len(y_pred):
            self._logger.error(f"Length mismatch: true ({len(y_true)}) vs predicted ({len(y_pred)}).")
            raise ValidationError(
                f"Length mismatch: true ({len(y_true)}) vs predicted ({len(y_pred)}).", is_critical=is_critical
            )
        # Validate arrays are not empty.
        if len(y_true) == 0:
            self._logger.error("Input arrays cannot be empty.")
            raise ValidationError("Input arrays cannot be empty.", is_critical=is_critical)
        try:
            # Calculate RMSE (Root Mean Squared Error).
            rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
            # Calculate MAE (Mean Absolute Error).
            mae = np.mean(np.abs(y_true - y_pred))
            # Calculate MAPE (Mean Absolute Percentage Error).
            mape = (
                np.mean(np.abs((y_true - y_pred) / y_true)) * 100
                if np.all(y_true != 0)
                else float("inf")
            )
            # Compile metrics into dictionary.
            metrics = {"rmse": rmse, "mae": mae, "mape": mape}
            # Log successful metrics calculation.
            self._logger.info(f"Calculated metrics: RMSE={rmse:.4f}, MAE={mae:.4f}, MAPE={mape:.2f}%")
            return metrics
        except Exception as e:
            # Log and raise error for calculation failure.
            self._logger.critical(f"Failed to calculate metrics: {e}")
            raise ValidationError(f"Failed to calculate metrics: {e}", is_critical=is_critical)