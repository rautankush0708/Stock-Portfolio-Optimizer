# src/utils/report_generator.py
# =============================================================================
# REPORT GENERATION MODULE
# This module provides the ReportGenerator class for creating Markdown, HTML, and
# LaTeX-based PDF reports in the Stock Portfolio Optimizer project. It uses Jinja2
# for HTML templating and generates LaTeX for PDF output. Integrates with Logger
# for structured logging and uses custom exceptions for error handling.
# Key features:
# 1. Generates Markdown reports with portfolio metrics and weights.
# 2. Creates HTML reports using Jinja2 templates.
# 3. Produces LaTeX-based PDF reports with tables and visualizations.
# 4. Validates inputs and logs operations with critical error logging for failures.
# =============================================================================

"""Module for generating reports in the Stock Portfolio Optimizer project."""

# Standard library imports for file operations and type safety.
import os  # For directory creation and file path operations.
from typing import Any, Dict  # For type hints in method signatures.

# Third-party imports for report generation and data handling.
import jinja2  # For rendering HTML reports from templates.
import pandas as pd  # For timestamp generation and data handling.

# Local imports for project-specific utilities.
from .errors import ConfigurationError  # Custom exception for configuration errors.
from .exceptions import ReportGenerationError  # Custom exception for report generation errors.
from .logger import Logger  # Structured JSON logger for logging report operations.


class ReportGenerator:
    """Generates Markdown, HTML, and PDF reports for the Stock Portfolio Optimizer.

    Provides methods to create reports in various formats, using Jinja2 for HTML
    templating and LaTeX for PDF output. Integrates with Logger for structured JSON
    logging and raises custom exceptions for configuration or generation failures,
    with support for critical logging for severe errors.
    """

    def __init__(self, template_dir: str = "templates", output_dir: str = "reports") -> None:
        """
        Initializes the ReportGenerator with template and output directories.

        Sets up directories for templates and report outputs, configures a Logger,
        and initializes a Jinja2 environment for HTML templating.

        Args:
            template_dir: Directory containing Jinja2 templates. Defaults to 'templates'.
            output_dir: Directory to save reports. Defaults to 'reports'.

        Raises:
            ConfigurationError: If directory creation or validation fails.
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name = __name__)
        # Validate template_dir is a non-empty string.
        if not isinstance(template_dir, str) or not template_dir.strip():
            self._logger.error("Template directory must be a non-empty string.")
            raise ConfigurationError("Template directory must be a non-empty string.", is_critical = True)
        # Validate output_dir is a non-empty string.
        if not isinstance(output_dir, str) or not output_dir.strip():
            self._logger.error("Output directory must be a non-empty string.")
            raise ConfigurationError("Output directory must be a non-empty string.", is_critical = True)
        # Store directories.
        self._template_dir = template_dir
        self._output_dir = output_dir
        # Create directories if they do not exist.
        for directory in [template_dir, output_dir]:
            if not os.path.exists(directory):
                try:
                    # Create directory for templates or reports.
                    os.makedirs(directory)
                    self._logger.info(f"Created directory: {directory}")
                except Exception as e:
                    # Log and raise error for directory creation failure.
                    self._logger.critical(f"Failed to create directory {directory}: {e}")
                    raise ConfigurationError(f"Failed to create directory {directory}: {e}", is_critical = True)
        try:
            # Initialize Jinja2 environment with template directory.
            self._env = jinja2.Environment(loader = jinja2.FileSystemLoader(template_dir))
        except Exception as e:
            # Log and raise error for Jinja2 environment setup failure.
            self._logger.critical(f"Failed to initialize Jinja2 environment: {e}")
            raise ConfigurationError(f"Failed to initialize Jinja2 environment: {e}", is_critical = True)

    def generate_markdown_report(self, data: Dict[str, Any], output_file: str = "report.md",
                                 is_critical: bool = False) -> None:
        """
        Generates a Markdown report.

        Creates a Markdown file with portfolio metrics and weights. Validates inputs,
        logs success or failure, and raises ReportGenerationError for issues, with
        optional critical logging.

        Args:
            data: Dictionary containing report data (e.g., metrics, weights).
            output_file: Output file name for the Markdown report. Defaults to 'report.md'.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ReportGenerationError: If input validation or report generation fails.
        """
        # Validate data is a dictionary.
        if not isinstance(data, dict):
            self._logger.error("Data must be a dictionary.")
            raise ReportGenerationError("Data must be a dictionary.", is_critical = is_critical)
        # Validate output_file is a non-empty string.
        if not isinstance(output_file, str) or not output_file.strip():
            self._logger.error("Output file name must be a non-empty string.")
            raise ReportGenerationError("Output file name must be a non-empty string.", is_critical = is_critical)
        try:
            # Prepare output path.
            output_path = os.path.join(self._output_dir, output_file)
            # Write Markdown content.
            with open(output_path, "w", encoding = "utf-8") as f:
                f.write("# Stock Portfolio Optimizer Report\n\n")
                f.write("## Summary\n")
                f.write(f"**Date Generated**: {pd.Timestamp.now()}\n")
                f.write("## Portfolio Metrics\n")
                # Write portfolio metrics if available.
                for metric, value in data.get("portfolio_metrics", {}).items():
                    f.write(f"- **{metric.replace('_', ' ').title()}**: {value:.4f}\n")
                f.write("## Optimal Weights\n")
                # Write weights if available.
                for asset, weight in data.get("weights", {}).items():
                    f.write(f"- **{asset}**: {weight:.4f}\n")
            # Log successful report generation.
            self._logger.info(f"Markdown report generated: {output_path}")
        except Exception as e:
            # Log and raise error for report generation failure.
            self._logger.error(f"Failed to generate Markdown report: {e}")
            raise ReportGenerationError(f"Failed to generate Markdown report: {e}", is_critical = is_critical)

    def generate_html_report(
            self,
            data: Dict[str, Any],
            template_name: str = "report_template.html",
            output_file: str = "report.html",
            is_critical: bool = False,
    ) -> None:
        """
        Generates an HTML report using a Jinja2 template.

        Renders an HTML report with data using a specified Jinja2 template. Validates
        inputs, logs success or failure, and raises ReportGenerationError for issues,
        with optional critical logging.

        Args:
            data: Dictionary containing report data (e.g., metrics, weights, plot paths).
            template_name: Name of the Jinja2 template. Defaults to 'report_template.html'.
            output_file: Output file name for the HTML report. Defaults to 'report.html'.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ReportGenerationError: If input validation or HTML generation fails.
        """
        # Validate data is a dictionary.
        if not isinstance(data, dict):
            self._logger.error("Data must be a dictionary.")
            raise ReportGenerationError("Data must be a dictionary.", is_critical = is_critical)
        # Validate template_name is a non-empty string.
        if not isinstance(template_name, str) or not template_name.strip():
            self._logger.error("Template name must be a non-empty string.")
            raise ReportGenerationError("Template name must be a non-empty string.", is_critical = is_critical)
        # Validate output_file is a non-empty string.
        if not isinstance(output_file, str) or not output_file.strip():
            self._logger.error("Output file name must be a non-empty string.")
            raise ReportGenerationError("Output file name must be a non-empty string.", is_critical = is_critical)
        try:
            # Load and render Jinja2 template with data.
            template = self._env.get_template(template_name)
            html_content = template.render(data = data, timestamp = pd.Timestamp.now())
            # Write HTML content to file.
            output_path = os.path.join(self._output_dir, output_file)
            with open(output_path, "w", encoding = "utf-8") as f:
                f.write(html_content)
            # Log successful report generation.
            self._logger.info(f"HTML report generated: {output_path}")
        except Exception as e:
            # Log and raise error for HTML generation failure.
            self._logger.error(f"Failed to generate HTML report: {e}")
            raise ReportGenerationError(f"Failed to generate HTML report: {e}", is_critical = is_critical)

    def generate_pdf_report(self, data: Dict[str, Any], output_file: str = "report.tex",
                            is_critical: bool = False) -> None:
        """
        Generates a LaTeX-based PDF report.

        Creates a LaTeX file with portfolio metrics, weights, and visualizations.
        Validates inputs, logs success or failure, and raises ReportGenerationError
        for issues, with optional critical logging.

        Args:
            data: Dictionary containing report data (e.g., metrics, weights).
            output_file: Output file name for the LaTeX report. Defaults to 'report.tex'.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ReportGenerationError: If input validation or LaTeX generation fails.
        """
        # Validate data is a dictionary.
        if not isinstance(data, dict):
            self._logger.error("Data must be a dictionary.")
            raise ReportGenerationError("Data must be a dictionary.", is_critical = is_critical)
        # Validate output_file is a non-empty string.
        if not isinstance(output_file, str) or not output_file.strip():
            self._logger.error("Output file name must be a non-empty string.")
            raise ReportGenerationError("Output file name must be a non-empty string.", is_critical = is_critical)
        try:
            # Generate LaTeX content.
            latex_content = self._generate_latex_content(data)
            # Write LaTeX content to file.
            output_path = os.path.join(self._output_dir, output_file)
            with open(output_path, "w", encoding = "utf-8") as f:
                f.write(latex_content)
            # Log successful report generation.
            self._logger.info(f"LaTeX report generated: {output_path}")
        except Exception as e:
            # Log and raise error for LaTeX generation failure.
            self._logger.error(f"Failed to generate LaTeX report: {e}")
            raise ReportGenerationError(f"Failed to generate LaTeX report: {e}", is_critical = is_critical)

    def _generate_latex_content(self, data: Dict[str, Any], is_critical: bool = False) -> str:
        """
        Generates LaTeX content for the PDF report.

        Creates a LaTeX string with portfolio metrics, weights, asset metrics, and
        visualization references. Validates inputs, logs success or failure, and
        raises ReportGenerationError for issues, with optional critical logging.

        Args:
            data: Dictionary containing report data (e.g., metrics, weights).
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Returns:
            str: LaTeX content string for the report.

        Raises:
            ReportGenerationError: If input validation or LaTeX content generation fails.
        """
        # Validate data is a dictionary.
        if not isinstance(data, dict):
            self._logger.error("Data must be a dictionary.")
            raise ReportGenerationError("Data must be a dictionary.", is_critical = is_critical)
        try:
            # Define LaTeX template with robust formatting.
            latex_template = r"""
\documentclass[a4paper,12pt]{article}
\usepackage[utf8]{inputenc}
\usepackage{geometry}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{noto}
\geometry{margin=1in}

\title{Stock Portfolio Optimization Report}
\author{Stock Portfolio Optimizer}
\date{\today}

\begin{document}

\maketitle

\section{Summary}
Generated on \today.

\section{Portfolio Metrics}
\begin{tabular}{lr}
\toprule
Metric & Value \\
\midrule
Portfolio Return & {portfolio_return:.4f} \\
Portfolio Volatility & {portfolio_vol:.4f} \\
Sharpe Ratio & {sharpe_ratio:.4f} \\
\bottomrule
\end{tabular}

\section{Optimal Weights}
\begin{tabular}{ll}
\toprule
Ticker & Weight \\
\midrule
{weights_table}
\bottomrule
\end{tabular}

\section{Asset Metrics}
\begin{tabular}{lrrrrrr}
\toprule
Ticker & 1-Day Return & Sharpe Ratio & Sortino Ratio & VaR (95\%) & CVaR (95\%) & Beta \\
\midrule
{asset_metrics_table}
\bottomrule
\end{tabular}

\section{Visualizations}
\begin{figure}[h]
    \centering
    \includegraphics[width=0.8\textwidth]{../plots/cumulative_returns.png}
    \caption{Cumulative Returns}
\end{figure}
\begin{figure}[h]
    \centering
    \includegraphics[width=0.8\textwidth]{../plots/correlation_heatmap.png}
    \caption{Correlation Heatmap}
\end{figure}

\end{document}
"""
            # Generate weights table rows.
            weights_table = "\n".join(
                [f"{ticker} & {weight:.4f} \\\\" for ticker, weight in data.get("weights", {}).items()]
            ) or "No weights available & 0.0000 \\\\"
            # Generate asset metrics table rows, excluding benchmark.
            asset_metrics_table = "\n".join(
                [
                    f"{ticker} & {metrics.get('1_day_return', 0):.4f} & {metrics.get('sharpe_ratio', 0):.4f} & "
                    f"{metrics.get('sortino_ratio', 0):.4f} & {metrics.get('var_95', 0):.4f} & "
                    f"{metrics.get('cvar_95', 0):.4f} & {metrics.get('beta', 0):.4f} \\\\"
                    for ticker, metrics in data.get("metrics", {}).items()
                    if ticker != "benchmark"
                ]
            ) or "No asset metrics available & 0.0000 & 0.0000 & 0.0000 & 0.0000 & 0.0000 & 0.0000 \\\\"
            # Format LaTeX with portfolio metrics.
            formatted_latex = latex_template.format(
                portfolio_return = data.get("portfolio_metrics", {}).get("portfolio_return", 0.0),
                portfolio_vol = data.get("portfolio_metrics", {}).get("portfolio_volatility", 0.0),
                sharpe_ratio = data.get("portfolio_metrics", {}).get("sharpe_ratio", 0.0),
                weights_table = weights_table,
                asset_metrics_table = asset_metrics_table,
            )
            # Log successful LaTeX content generation.
            self._logger.debug("Generated LaTeX content successfully.")
            return formatted_latex
        except Exception as e:
            # Log and raise error for LaTeX content generation failure.
            self._logger.error(f"Failed to generate LaTeX content: {e}")
            raise ReportGenerationError(f"Failed to generate LaTeX content: {e}", is_critical = is_critical)
