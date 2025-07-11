# src/utils/postgresql_utils.py
# =============================================================================
# POSTGRESQL UTILITY MODULE
# This module provides the PostgreSQLUtils class, extending DatabaseUtils, for
# PostgreSQL-specific database operations in the Stock Portfolio Optimizer project.
# It handles connection management, table creation, and query execution, with robust
# error handling and structured logging. Integrates with Logger for traceability
# and uses DatabaseError for consistent error handling.
# Key features:
# 1. Establishes and manages PostgreSQL database connections.
# 2. Creates tables with specified schemas.
# 3. Extends DatabaseUtils for query execution and fetching.
# 4. Validates inputs and logs operations with critical error logging for failures.
# =============================================================================

"""Module for PostgreSQL-specific database operations in the Stock Portfolio Optimizer."""

# Standard library imports for type safety.
from typing import Any, Dict, Optional  # For type hints in method signatures.

# Third-party imports for database connectivity.
import psycopg2  # For PostgreSQL database connections and operations.

# Local imports for project-specific utilities.
from .exceptions import DatabaseError  # Custom exception for database errors.
from .logger import Logger  # Structured JSON logger for logging database operations.
from .db_utils import DatabaseUtils  # Base class for general database utilities.


class PostgreSQLUtils(DatabaseUtils):
    """Provides PostgreSQL-specific utilities for the Stock Portfolio Optimizer.

    Extends DatabaseUtils to handle PostgreSQL connections, table creation, and
    query operations. Manages connection lifecycle, validates inputs, and logs
    operations with critical error logging by default for database failures.
    """

    def __init__(self, db_config: Dict[str, Any]) -> None:
        """
        Initializes PostgreSQLUtils with database configuration.

        Sets up the parent DatabaseUtils class and establishes a PostgreSQL
        connection using the provided configuration. Stores the connection for
        query operations and logs initialization events.

        Args:
            db_config: Dictionary with PostgreSQL connection parameters (host, port, dbname, user, password).

        Raises:
            DatabaseError: If the configuration is invalid or connection fails.
        """
        # Initialize parent DatabaseUtils class for inherited functionality.
        super().__init__()
        # Validate db_config is a dictionary.
        if not isinstance(db_config, dict):
            self._logger.error("Database config must be a dictionary.")
            raise DatabaseError("Database config must be a dictionary.", is_critical=True)
        # Validate required configuration keys.
        required_keys = {"host", "port", "dbname", "user", "password"}
        missing_keys = [key for key in required_keys if key not in db_config]
        if missing_keys:
            self._logger.error(f"Missing database config keys: {missing_keys}")
            raise DatabaseError(f"Missing database config keys: {missing_keys}", is_critical=True)
        # Store database configuration.
        self._db_config = db_config
        # Initialize connection as None until connected.
        self._connection: Optional[Any] = None
        # Establish PostgreSQL connection.
        self._connect()

    def _connect(self) -> None:
        """Establishes a connection to the PostgreSQL database.

        Uses the stored configuration to connect to the PostgreSQL database.
        Logs success or failure, raising DatabaseError for connection issues
        with critical logging due to the severity of connection failures.

        Raises:
            DatabaseError: If the connection fails.
        """
        try:
            # Establish connection using psycopg2 with config parameters.
            self._connection = psycopg2.connect(**self._db_config)
            # Log successful connection.
            self._logger.info("Connected to PostgreSQL database successfully.")
        except Exception as e:
            # Log and raise error for connection failures.
            self._logger.critical(f"Failed to connect to PostgreSQL: {e}")
            raise DatabaseError(f"Failed to connect to PostgreSQL: {e}", is_critical=True)

    def close_connection(self) -> None:
        """Closes the PostgreSQL database connection.

        Closes the active connection if it exists, logs the operation, and sets
        the connection to None. No exceptions are raised for idempotent operation.

        Args:
            None

        Raises:
            None
        """
        # Check if connection exists before closing.
        if self._connection is not None:
            # Close the connection to free resources.
            self._connection.close()
            # Log successful closure.
            self._logger.info("PostgreSQL connection closed successfully.")
            # Set connection to None to indicate closed state.
            self._connection = None

    def create_table(self, table_name: str, schema: Dict[str, str], is_critical: bool = True) -> None:
        """
        Creates a table in the PostgreSQL database with the specified schema.

        Constructs and executes a CREATE TABLE query using the provided table name
        and schema dictionary. Validates inputs, logs success or failure, and raises
        DatabaseError for issues, with critical logging by default due to the
        severity of table creation failures.

        Args:
            table_name: Name of the table to create.
            schema: Dictionary mapping column names to their SQL data types (e.g., {"id": "INTEGER", "ticker": "TEXT"}).
            is_critical: If True, logs errors at CRITICAL level; otherwise, ERROR level. Defaults to True.

        Raises:
            DatabaseError: If the connection is invalid, inputs are invalid, or table creation fails.
        """
        # Validate connection is active.
        if self._connection is None:
            self._logger.error("No active database connection.")
            raise DatabaseError("No active database connection.", is_critical=is_critical)
        # Validate table name is a non-empty string.
        if not isinstance(table_name, str) or not table_name.strip():
            self._logger.error("Table name must be a non-empty string.")
            raise DatabaseError("Table name must be a non-empty string.", is_critical=is_critical)
        # Validate schema is a dictionary with string values.
        if not isinstance(schema, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in schema.items()):
            self._logger.error("Schema must be a dictionary with string keys and values.")
            raise DatabaseError("Schema must be a dictionary with string keys and values.", is_critical=is_critical)
        # Construct SQL query for table creation.
        columns = ", ".join([f"{col} {sql_type}" for col, sql_type in schema.items()])
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns})"
        # Execute query using inherited method.
        self.execute_query(self._connection, query, is_critical=is_critical)
        # Log successful table creation or verification.
        self._logger.info(f"Table '{table_name}' created or verified successfully.")
