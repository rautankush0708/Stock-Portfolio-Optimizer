# src/utils/logger.py
# =============================================================================
# LOGGING UTILITY MODULE
# This module provides the Logger class to configure and manage structured JSON
# logging for the Stock Portfolio Optimizer project. It supports configurable
# logging levels, file rotation, and optional configuration integration, ensuring
# robust logging for traceability and debugging.
# Key features:
# 1. Configures structured JSON logging with customizable console and file levels.
# 2. Provides convenience methods (debug, info, warning, error, critical) for logging.
# 3. Supports log file rotation to manage file size.
# 4. Lazily loads ConfigManager to avoid circular dependencies.
# 5. Validates logging levels for type safety.
# =============================================================================

"""Module for configuring structured JSON logging with customizable levels and rotation."""

# Standard library imports for logging, file operations, and type safety.
import json  # For JSON formatting of log messages.
import logging  # For core logging functionality and handlers.
import os  # For file path validation and directory creation.
import sys  # For stdout stream in console logging.
from typing import Literal, Optional  # For type-safe logging levels and optional parameters.

# Local imports for project-specific utilities.
from .errors import ConfigurationError  # Custom exception for configuration errors.


class JSONFormatter(logging.Formatter):
    """Custom formatter for structured JSON logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Formats log record as a JSON string.

        Args:
            record: The log record to format.

        Returns:
            str: JSON-formatted log message.
        """
        # Create a dictionary with essential log fields.
        log_data = {
            "time": self.formatTime(record, "%Y-%m-%d %H:%M:%S"),
            "name": record.name,
            "level": record.levelname,
            "message": record.getMessage(),
            "process": record.process,
            "thread": record.thread,
        }
        # Return JSON string with compact formatting.
        return json.dumps(log_data, separators=(",", ":"))


class Logger:
    """Configures and manages structured JSON logging for the application."""

    def __init__(
        self,
        name: str = "stock_portfolio_optimizer",
        console_level: int = logging.INFO,
        file_level: int = logging.DEBUG,
        log_file: Optional[str] = "logs/app.log",
        max_bytes: int = 5 * 1024 * 1024,  # 5MB default
        backup_count: int = 3,
        config_path: Optional[str] = None,
        config_type: str = "json",
    ) -> None:
        """
        Initializes the logger with specified name, levels, and optional file rotation.

        Args:
            name: Logger name, typically __name__. Defaults to 'stock_portfolio_optimizer'.
            console_level: Logging level for console output. Defaults to logging.INFO.
            file_level: Logging level for file output. Defaults to logging.DEBUG.
            log_file: Path to the log file. Defaults to 'logs/app.log'. If None, file logging is disabled.
            max_bytes: Maximum log file size before rotation. Defaults to 5MB.
            backup_count: Number of backup log files to keep. Defaults to 3.
            config_path: Path to configuration file for logging settings. Defaults to None.
            config_type: Type of configuration file ('json' or 'yaml'). Defaults to 'json'.

        Raises:
            ConfigurationError: If log file directory creation fails or logging levels are invalid.
        """
        # Initialize logger with the provided name.
        self._logger = logging.getLogger(name)
        # Store config parameters for lazy loading.
        self._config_path = config_path
        self._config_type = config_type
        self._config_manager = None  # Lazy-loaded ConfigManager.

        # Validate logging levels.
        valid_levels = {logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR, logging.CRITICAL}
        if console_level not in valid_levels or file_level not in valid_levels:
            raise ConfigurationError(f"Invalid logging level: console_level={console_level}, file_level={file_level}")

        # Load logging settings from configuration if provided.
        if config_path:
            from .config_manager import ConfigManager  # Lazy import to avoid circular dependency.
            self._config_manager = ConfigManager(config_path, config_type)
            logging_config = self._config_manager.get_config("logging") or {}
            console_level = logging_config.get("console_level", console_level)
            file_level = logging_config.get("file_level", file_level)
            log_file = logging_config.get("log_file", log_file)
            max_bytes = logging_config.get("max_bytes", max_bytes)
            backup_count = logging_config.get("backup_count", backup_count)

        # Set the logger's base level to the most verbose level.
        self._logger.setLevel(min(console_level, file_level) if log_file else console_level)

        # Clear existing handlers to prevent duplicate logging.
        if self._logger.handlers:
            self._logger.handlers.clear()

        # Configure JSON formatter for structured logging.
        formatter = JSONFormatter()

        # Set up console handler with specified level.
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(console_level)
        console_handler.setFormatter(formatter)
        self._logger.addHandler(console_handler)

        # Set up file handler with rotation if log_file is provided.
        if log_file:
            try:
                log_dir = os.path.dirname(log_file)
                if log_dir and not os.path.exists(log_dir):
                    # Create log directory if it does not exist.
                    os.makedirs(log_dir)
                file_handler = logging.handlers.RotatingFileHandler(log_file, maxBytes=max_bytes, backupCount=backup_count)
                file_handler.setLevel(file_level)
                file_handler.setFormatter(formatter)
                self._logger.addHandler(file_handler)
            except OSError as error:
                # Handle errors in creating log directory or file.
                raise ConfigurationError(f"Failed to create log file or directory: {error}")

        # Log initialization details for traceability.
        self._logger.info(
            f"Logger initialized for {name} with console level {logging.getLevelName(console_level)} "
            f"and file level {logging.getLevelName(file_level) if log_file else 'None'}"
        )

    def get_logger(self) -> logging.Logger:
        """
        Returns the configured logger instance.

        Returns:
            logging.Logger: The configured logger instance.
        """
        # Return the configured logger for use in other modules.
        return self._logger

    def debug(self, message: str) -> None:
        """
        Logs a message at the DEBUG level.

        Args:
            message: The message to log.
        """
        # Log the message with DEBUG level for detailed diagnostic information.
        self._logger.debug(message)

    def info(self, message: str) -> None:
        """
        Logs a message at the INFO level.

        Args:
            message: The message to log.
        """
        # Log the message with INFO level for general operational information.
        self._logger.info(message)

    def warning(self, message: str) -> None:
        """
        Logs a message at the WARNING level.

        Args:
            message: The message to log.
        """
        # Log the message with WARNING level for potentially harmful situations.
        self._logger.warning(message)

    def error(self, message: str) -> None:
        """
        Logs a message at the ERROR level.

        Args:
            message: The message to log.
        """
        # Log the message with ERROR level for serious issues.
        self._logger.error(message)

    def critical(self, message: str) -> None:
        """
        Logs a message at the CRITICAL level.

        Args:
            message: The message to log.
        """
        # Log the message with CRITICAL level for severe error conditions.
        self._logger.critical(message)


def setup_logging(
    name: str = "stock_portfolio_optimizer",
    console_level: int = logging.INFO,
    file_level: int = logging.DEBUG,
    log_file: Optional[str] = "logs/app.log",
    max_bytes: int = 5 * 1024 * 1024,  # 5MB default
    backup_count: int = 3,
    config_path: Optional[str] = None,
    config_type: str = "json",
) -> logging.Logger:
    """
    Configures and returns a logger with specified levels and file rotation.

    Args:
        name: Logger name, typically __name__. Defaults to 'stock_portfolio_optimizer'.
        console_level: Logging level for console output. Defaults to logging.INFO.
        file_level: Logging level for file output. Defaults to logging.DEBUG.
        log_file: Path to the log file. Defaults to 'logs/app.log'. If None, file logging is disabled.
        max_bytes: Maximum log file size before rotation. Defaults to 5MB.
        backup_count: Number of backup log files to keep. Defaults to 3.
        config_path: Path to configuration file for logging settings. Defaults to None.
        config_type: Type of configuration file ('json' or 'yaml'). Defaults to 'json'.

    Returns:
        logging.Logger: The configured logger instance.

    Raises:
        ConfigurationError: If log file directory creation fails or logging levels are invalid.
    """
    # Create and return a logger instance using the Logger class for compatibility.
    logger_instance = Logger(name, console_level, file_level, log_file, max_bytes, backup_count, config_path, config_type)
    return logger_instance.get_logger()