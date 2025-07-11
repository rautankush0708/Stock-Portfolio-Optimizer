# src/utils/performance.py
# =============================================================================
# PERFORMANCE MONITORING MODULE
# This module provides the PerformanceMonitor class for tracking system resource
# usage and execution time in the Stock Portfolio Optimizer project. It monitors
# CPU, memory, disk I/O, and network I/O, logging metrics to a JSON file. Integrates
# with Logger for structured logging and uses ConfigurationError for error handling.
# Key features:
# 1. Monitors system resources (CPU, memory, disk, network) for tasks.
# 2. Tracks execution time for tasks.
# 3. Logs performance data to a JSON file.
# 4. Validates inputs and logs operations with critical error logging for failures.
# =============================================================================

"""Module for monitoring system resources in the Stock Portfolio Optimizer project."""

# Standard library imports for system operations and data handling.
import json  # For writing performance data to JSON files.
import os  # For directory creation and file path operations.
import time  # For measuring execution time.
from typing import Any, Dict  # For type hints in method signatures.

# Third-party imports for system resource monitoring.
import psutil  # For monitoring CPU, memory, disk, and network usage.

# Local imports for project-specific utilities.
from .errors import ConfigurationError  # Custom exception for configuration errors.
from .logger import Logger  # Structured JSON logger for logging performance operations.


class PerformanceMonitor:
    """Monitors system resource usage and execution time.

    Provides methods to start and stop monitoring for tasks, capturing CPU, memory,
    disk I/O, and network I/O metrics. Logs performance data to a JSON file and
    integrates with Logger for structured JSON logging, raising ConfigurationError
    for configuration or file-related failures with critical logging support.
    """

    def __init__(self, log_file: str = "logs/performance.json") -> None:
        """
        Initializes the PerformanceMonitor with a log file path.

        Sets up the log file directory, configures a Logger for structured logging,
        and initializes attributes for tracking performance data.

        Args:
            log_file: Path to save performance logs. Defaults to 'logs/performance.json'.

        Raises:
            ConfigurationError: If log directory creation or validation fails.
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)
        # Validate log_file is a non-empty string.
        if not isinstance(log_file, str) or not log_file.strip():
            self._logger.error("Log file path must be a non-empty string.")
            raise ConfigurationError("Log file path must be a non-empty string.", is_critical=True)
        # Store log file path.
        self._log_file = log_file
        # Get directory from log file path.
        log_dir = os.path.dirname(log_file)
        # Create log directory if it exists and is non-empty.
        if log_dir and not os.path.exists(log_dir):
            try:
                # Create directory for performance logs.
                os.makedirs(log_dir)
                self._logger.info(f"Created performance log directory: {log_dir}")
            except Exception as e:
                # Log and raise error for directory creation failure.
                self._logger.critical(f"Failed to create log directory {log_dir}: {e}")
                raise ConfigurationError(f"Failed to create log directory {log_dir}: {e}", is_critical=True)
        # Initialize start time for monitoring.
        self._start_time: float = 0.0
        # Initialize dictionary for performance data.
        self._performance_data: Dict[str, Any] = {}

    def start_monitoring(self, task_name: str, is_critical: bool = False) -> None:
        """
        Starts monitoring system resources for a task.

        Captures initial CPU, memory, disk I/O, and network I/O metrics, and records
        the start time for the task. Validates inputs and logs the start of monitoring.

        Args:
            task_name: Name of the task being monitored.
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Raises:
            ConfigurationError: If task name validation fails.
        """
        # Validate task_name is a non-empty string.
        if not isinstance(task_name, str) or not task_name.strip():
            self._logger.error("Task name must be a non-empty string.")
            raise ConfigurationError("Task name must be a non-empty string.", is_critical=is_critical)
        # Record start time for the task.
        self._start_time = time.time()
        try:
            # Collect initial system metrics.
            self._performance_data = {
                "task_name": task_name,
                "start_time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "cpu_percent": psutil.cpu_percent(interval=1),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_io": psutil.disk_io_counters().read_bytes + psutil.disk_io_counters().write_bytes,
                "network_io": psutil.net_io_counters().bytes_sent + psutil.net_io_counters().bytes_recv,
            }
            # Log start of monitoring.
            self._logger.info(f"Started monitoring for task: {task_name}")
        except Exception as e:
            # Log and raise error for monitoring start failure.
            self._logger.error(f"Failed to start monitoring for {task_name}: {e}")
            raise ConfigurationError(f"Failed to start monitoring for {task_name}: {e}", is_critical=is_critical)

    def stop_monitoring(self, is_critical: bool = False) -> Dict[str, Any]:
        """
        Stops monitoring and logs performance data.

        Captures final system metrics, calculates execution time, and appends data
        to the log file in JSON format. Returns the collected performance metrics.

        Args:
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to False.

        Returns:
            Dict[str, Any]: Dictionary containing performance metrics.

        Raises:
            ConfigurationError: If performance data logging fails.
        """
        try:
            # Update performance data with final metrics.
            self._performance_data.update({
                "end_time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "execution_time_seconds": time.time() - self._start_time,
                "cpu_percent_final": psutil.cpu_percent(interval=1),
                "memory_percent_final": psutil.virtual_memory().percent,
                "disk_io_final": psutil.disk_io_counters().read_bytes + psutil.disk_io_counters().write_bytes,
                "network_io_final": psutil.net_io_counters().bytes_sent + psutil.net_io_counters().bytes_recv,
            })
            # Write performance data to log file.
            with open(self._log_file, "a", encoding="utf-8") as f:
                json.dump(self._performance_data, f)
                f.write("\n")
            # Log successful completion of monitoring.
            self._logger.info(f"Stopped monitoring. Performance data logged to {self._log_file}")
            return self._performance_data
        except Exception as e:
            # Log and raise error for logging failure.
            self._logger.error(f"Failed to log performance data: {e}")
            raise ConfigurationError(f"Failed to log performance data: {e}", is_critical=is_critical)