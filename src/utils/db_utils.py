# src/utils/db_utils.py
# =============================================================================
# DATABASE UTILITY MODULE
# This module provides the DatabaseUtils class for database operations in the
# Stock Portfolio Optimizer project. It includes methods for executing and fetching
# SQL queries, with robust error handling and structured logging. Integrates with
# Logger for traceability and uses DatabaseError for consistent error handling.
# Key features:
# 1. Executes SQL queries with parameterized inputs.
# 2. Fetches query results as lists.
# 3. Validates inputs and logs operations with critical error logging for failures.
# 4. Ensures proper cursor management and transaction commits.
# =============================================================================

"""Module for database operations in the Stock Portfolio Optimizer project."""

# Standard library imports for type safety.
from typing import Any, List, Tuple  # For type hints in method signatures.

# Local imports for project-specific utilities.
from .exceptions import DatabaseError  # Custom exception for database errors.
from .logger import Logger  # Structured JSON logger for logging database operations.


class DatabaseUtils:
    """Provides general database utilities for the Stock Portfolio Optimizer.

    Offers methods to execute SQL queries and fetch results, ensuring proper
    cursor management and transaction handling. Integrates with Logger for
    structured JSON logging and raises DatabaseError for failures, with critical
    logging by default due to the severity of database errors.
    """

    def __init__(self) -> None:
        """
        Initializes the DatabaseUtils with a configured logger.

        Sets up a Logger instance for structured JSON logging of database
        operations, using the module's name for traceability.

        Args:
            None

        Raises:
            None
        """
        # Initialize logger with module-specific name for logging events.
        self._logger = Logger(name=__name__)

    def execute_query(self, connection: Any, query: str, params: Tuple[Any, ...] = (), is_critical: bool = True) -> None:
        """
        Executes a database query with optional parameters.

        Executes the provided SQL query on the given database connection, committing
        the transaction. Validates inputs, logs success or failure, and raises
        DatabaseError for issues, with critical logging by default due to the
        severity of database failures.

        Args:
            connection: Database connection object (e.g., from sqlite3 or psycopg2).
            query: SQL query string to execute.
            params: Tuple of query parameters for safe execution. Defaults to ().
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Raises:
            DatabaseError: If the connection, query, or params are invalid, or query execution fails.
        """
        # Validate connection object.
        if not hasattr(connection, "cursor"):
            self._logger.error("Invalid database connection object.")
            raise DatabaseError("Invalid database connection object.", is_critical=is_critical)
        # Validate query is a non-empty string.
        if not isinstance(query, str) or not query.strip():
            self._logger.error("Query must be a non-empty string.")
            raise DatabaseError("Query must be a non-empty string.", is_critical=is_critical)
        # Validate params is a tuple.
        if not isinstance(params, tuple):
            self._logger.error("Params must be a tuple.")
            raise DatabaseError("Params must be a tuple.", is_critical=is_critical)
        try:
            # Create cursor for query execution.
            cursor = connection.cursor()
            # Execute query with parameters.
            cursor.execute(query, params)
            # Commit transaction to save changes.
            connection.commit()
            # Log successful query execution with truncated query.
            self._logger.info(f"Executed query successfully: {query[:50]}...")
            # Close cursor to free resources.
            cursor.close()
        except Exception as e:
            # Log and raise error for query execution failures.
            self._logger.critical(f"Failed to execute query: {e}")
            raise DatabaseError(f"Failed to execute query: {e}", is_critical=is_critical)

    def fetch_query(self, connection: Any, query: str, params: Tuple[Any, ...] = (), is_critical: bool = True) -> List[Any]:
        """
        Fetches results from a database query.

        Executes the provided SQL query and returns all results as a list.
        Validates inputs, logs success or failure with row count, and raises
        DatabaseError for issues, with critical logging by default due to the
        severity of database failures.

        Args:
            connection: Database connection object (e.g., from sqlite3 or psycopg2).
            query: SQL query string to execute.
            params: Tuple of query parameters for safe execution. Defaults to ().
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Returns:
            List[Any]: List of query results (rows) fetched from the database.

        Raises:
            DatabaseError: If the connection, query, or params are invalid, or query execution fails.
        """
        # Validate connection object.
        if not hasattr(connection, "cursor"):
            self._logger.error("Invalid database connection object.")
            raise DatabaseError("Invalid database connection object.", is_critical=is_critical)
        # Validate query is a non-empty string.
        if not isinstance(query, str) or not query.strip():
            self._logger.error("Query must be a non-empty string.")
            raise DatabaseError("Query must be a non-empty string.", is_critical=is_critical)
        # Validate params is a tuple.
        if not isinstance(params, tuple):
            self._logger.error("Params must be a tuple.")
            raise DatabaseError("Params must be a tuple.", is_critical=is_critical)
        try:
            # Create cursor for query execution.
            cursor = connection.cursor()
            # Execute query with parameters.
            cursor.execute(query, params)
            # Fetch all results from the query.
            results = cursor.fetchall()
            # Log successful fetch with row count and truncated query.
            self._logger.info(f"Fetched {len(results)} rows from query: {query[:50]}...")
            # Close cursor to free resources.
            cursor.close()
            return results
        except Exception as e:
            # Log and raise error for query fetch failures.
            self._logger.critical(f"Failed to fetch query results: {e}")
            raise DatabaseError(f"Failed to fetch query results: {e}", is_critical=is_critical)
