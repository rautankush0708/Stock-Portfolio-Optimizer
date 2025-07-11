# src/utils/plot_utils.py
# =============================================================================
# PLOT UTILITY MODULE
# This module provides the PlotUtils class for generating Plotly visualizations
# in the Stock Portfolio Optimizer project. It supports line plots and correlation
# heatmaps, with options to save as PNG and HTML. Integrates with Logger for
# structured logging and uses custom exceptions for error handling.
# Key features:
# 1. Creates interactive line plots for time series data.
# 2. Generates correlation heatmaps for DataFrames.
# 3. Validates inputs and saves plots to specified directory.
# 4. Logs operations with critical error logging for severe failures.
# =============================================================================

"""Module for generating Plotly visualizations in the Stock Portfolio Optimizer project."""

# Standard library imports for file operations and type safety.
import os  # For directory creation and file path operations.
from typing import List, Optional  # For type hints in method signatures.

# Third-party imports for plotting and data handling.
import pandas as pd  # For DataFrame handling of plot data.
import plotly.express as px  # For creating heatmap visualizations.
import plotly.graph_objects as go  # For creating interactive line plots.

# Local imports for project-specific utilities.
from .errors import ConfigurationError  # Custom exception for configuration errors.
from .exceptions import ValidationError  # Custom exception for validation errors.
from .logger import Logger  # Structured JSON logger for logging plot operations.


class PlotUtils:
    """Utility class for generating and saving Plotly visualizations.

    Provides methods to create line plots and correlation heatmaps using Plotly,
    with options to save as PNG and HTML files. Integrates with Logger for structured
    JSON logging and raises custom exceptions for input or configuration failures,
    with support for critical logging for severe errors.
    """

    def __init__(self, output_dir: str = "plots") -> None:
        """
        Initializes the PlotUtils with an output directory for plots.

        Sets up the output directory for saving plots and configures a Logger for
        structured logging. Creates the output directory if it does not exist.

        Args:
            output_dir: Directory to save plots. Defaults to 'plots'.

        Raises:
            ConfigurationError: If output directory creation or validation fails.
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)
        # Validate output_dir is a non-empty string.
        if not isinstance(output_dir, str) or not output_dir.strip():
            self._logger.error("Output directory must be a non-empty string.")
            raise ConfigurationError("Output directory must be a non-empty string.", is_critical=True)
        # Store output directory.
        self._output_dir = output_dir
        # Create output directory if it does not exist.
        if not os.path.exists(output_dir):
            try:
                # Create directory for plot output.
                os.makedirs(output_dir)
                self._logger.info(f"Created plot output directory: {output_dir}")
            except Exception as e:
                # Log and raise error for directory creation failure.
                self._logger.critical(f"Failed to create plot directory {output_dir}: {e}")
                raise ConfigurationError(f"Failed to create plot directory {output_dir}: {e}", is_critical=True)

    def plot_line(
        self,
        df: pd.DataFrame,
        x_col: str,
        y_cols: List[str],
        title: str,
        output_name: Optional[str] = None,
        is_critical: bool = False,
    ) -> go.Figure:
        """
        Creates an interactive line plot using Plotly.

        Generates a line plot for specified columns in a DataFrame, with options
        to save as PNG and HTML. Validates inputs, logs success or failure, and
        raises ValidationError for issues, with optional critical logging.

        Args:
            df: DataFrame containing data to plot.
            x_col: Column name for x-axis.
            y_cols: List of column names for y-axis.
            title: Plot title.
            output_name: File name to save the plot (PNG and HTML). Defaults to None.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Returns:
            go.Figure: Plotly figure object for the line plot.

        Raises:
            ValidationError: If input validation or plotting fails.
        """
        # Validate df is a pandas DataFrame.
        if not isinstance(df, pd.DataFrame):
            self._logger.error("Input must be a pandas DataFrame.")
            raise ValidationError("Input must be a pandas DataFrame.", is_critical=is_critical)
        # Validate df is not empty.
        if df.empty:
            self._logger.error("DataFrame cannot be empty.")
            raise ValidationError("DataFrame cannot be empty.", is_critical=is_critical)
        # Validate x_col is a non-empty string.
        if not isinstance(x_col, str) or not x_col.strip():
            self._logger.error("X-axis column name must be a non-empty string.")
            raise ValidationError("X-axis column name must be a non-empty string.", is_critical=is_critical)
        # Validate y_cols is a non-empty list of non-empty strings.
        if not isinstance(y_cols, list) or not y_cols or not all(isinstance(col, str) and col.strip() for col in y_cols):
            self._logger.error("Y-axis columns must be a non-empty list of non-empty strings.")
            raise ValidationError("Y-axis columns must be a non-empty list of non-empty strings.", is_critical=is_critical)
        # Validate output_name if provided.
        if output_name is not None and (not isinstance(output_name, str) or not output_name.strip()):
            self._logger.error("Output name must be a non-empty string if provided.")
            raise ValidationError("Output name must be a non-empty string if provided.", is_critical=is_critical)
        # Validate title is a non-empty string.
        if not isinstance(title, str) or not title.strip():
            self._logger.error("Title must be a non-empty string.")
            raise ValidationError("Title must be a non-empty string.", is_critical=is_critical)
        # Check for missing columns.
        missing_cols = [col for col in [x_col] + y_cols if col not in df.columns]
        if missing_cols:
            self._logger.error(f"Missing columns for plotting: {missing_cols}")
            raise ValidationError(f"Missing columns: {missing_cols}", is_critical=is_critical)
        try:
            # Initialize Plotly figure.
            fig = go.Figure()
            # Add line traces for each y-column.
            for y_col in y_cols:
                fig.add_trace(go.Scatter(x=df[x_col], y=df[y_col], mode="lines", name=y_col))
            # Update layout with title and labels.
            fig.update_layout(title=title, xaxis_title=x_col, yaxis_title="Value", template="plotly_dark")
            # Save plot if output_name is provided.
            if output_name:
                # Save as PNG.
                fig.write_image(os.path.join(self._output_dir, f"{output_name}.png"))
                # Save as HTML.
                fig.write_html(os.path.join(self._output_dir, f"{output_name}.html"))
                # Log successful plot saving.
                self._logger.info(f"Saved line plot: {output_name}")
            return fig
        except Exception as e:
            # Log and raise error for plotting failure.
            self._logger.error(f"Failed to create line plot: {e}")
            raise ValidationError(f"Failed to create line plot: {e}", is_critical=is_critical)

    def plot_heatmap(self, df: pd.DataFrame, title: str, output_name: Optional[str] = None, is_critical: bool = False) -> go.Figure:
        """
        Creates a correlation heatmap using Plotly.

        Generates a heatmap of the correlation matrix for the input DataFrame,
        with options to save as PNG and HTML. Validates inputs, logs success or
        failure, and raises ValidationError for issues, with optional critical logging.

        Args:
            df: DataFrame with numerical data to compute correlations.
            title: Plot title.
            output_name: File name to save the plot (PNG and HTML). Defaults to None.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Returns:
            go.Figure: Plotly figure object for the heatmap.

        Raises:
            ValidationError: If input validation or heatmap creation fails.
        """
        # Validate df is a pandas DataFrame.
        if not isinstance(df, pd.DataFrame):
            self._logger.error("Input must be a pandas DataFrame.")
            raise ValidationError("Input must be a pandas DataFrame.", is_critical=is_critical)
        # Validate df is not empty.
        if df.empty:
            self._logger.error("DataFrame cannot be empty.")
            raise ValidationError("DataFrame cannot be empty.", is_critical=is_critical)
        # Validate title is a non-empty string.
        if not isinstance(title, str) or not title.strip():
            self._logger.error("Title must be a non-empty string.")
            raise ValidationError("Title must be a non-empty string.", is_critical=is_critical)
        # Validate output_name if provided.
        if output_name is not None and (not isinstance(output_name, str) or not output_name.strip()):
            self._logger.error("Output name must be a non-empty string if provided.")
            raise ValidationError("Output name must be a non-empty string if provided.", is_critical=is_critical)
        try:
            # Compute correlation matrix.
            corr_matrix = df.corr()
            # Create heatmap with correlation values.
            fig = px.imshow(corr_matrix, text_auto=True, color_continuous_scale="RdBu_r", title=title)
            # Update layout with dark theme.
            fig.update_layout(template="plotly_dark")
            # Save plot if output_name is provided.
            if output_name:
                # Save as PNG.
                fig.write_image(os.path.join(self._output_dir, f"{output_name}.png"))
                # Save as HTML.
                fig.write_html(os.path.join(self._output_dir, f"{output_name}.html"))
                # Log successful plot saving.
                self._logger.info(f"Saved heatmap: {output_name}")
            return fig
        except Exception as e:
            # Log and raise error for heatmap creation failure.
            self._logger.error(f"Failed to create heatmap: {e}")
            raise ValidationError(f"Failed to create heatmap: {e}", is_critical=is_critical)
