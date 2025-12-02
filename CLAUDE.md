# CLAUDE.md - AI Assistant Development Guide

## Project Overview

**Stock Portfolio Optimizer** is a Python-based application designed to optimize stock portfolios using modern portfolio theory, machine learning, and time series forecasting. The project emphasizes modularity, maintainability, and robust error handling with structured JSON logging.

### Key Objectives
- Portfolio optimization using mean-variance optimization and advanced algorithms
- Stock price forecasting using time series models (ARIMA, ETS, LSTM)
- Data processing and validation for financial data
- Performance evaluation and reporting
- Database integration for persistent storage (PostgreSQL)

### Technology Stack
- **Language**: Python 3.x
- **Core Libraries**:
  - pandas, numpy (data manipulation)
  - PyYAML (configuration)
  - Expected: yfinance (data fetching), scikit-learn (ML), matplotlib/plotly (visualization)
- **Database**: PostgreSQL
- **Logging**: Structured JSON logging with rotation
- **License**: Apache License 2.0

---

## Codebase Structure

```
Stock-Portfolio-Optimizer/
├── .git/                       # Git version control
├── .gitignore                  # Python-specific gitignore
├── LICENSE                     # Apache 2.0 license
├── README.md                   # Basic project description
└── src/
    └── utils/                  # Utility modules (2,658 lines total)
        ├── __init__.py         # Package initialization with module descriptions
        ├── config_manager.py   # Configuration loading (JSON/YAML)
        ├── data_processor.py   # Data cleaning and transformation
        ├── date_utils.py       # Date/time utilities
        ├── db_utils.py         # Generic database utilities
        ├── errors.py           # Core ConfigurationError exception
        ├── evaluation_metrics.py # Portfolio performance metrics
        ├── exceptions.py       # Custom exception hierarchy
        ├── helpers.py          # General helper functions
        ├── logger.py           # Structured JSON logging system
        ├── ml_utils.py         # Machine learning utilities
        ├── performance.py      # Performance measurement
        ├── plot_utils.py       # Visualization utilities
        ├── postgresql_utils.py # PostgreSQL-specific operations
        ├── report_generator.py # Report generation (Markdown/HTML)
        ├── time_series_utils.py # Time series analysis utilities
        └── validators.py       # Input and data validation
```

### Expected Future Structure
```
src/
├── data/                       # Data fetching and management
├── models/                     # ML and optimization models
├── portfolio/                  # Portfolio optimization logic
├── forecasting/                # Time series forecasting
├── visualization/              # Plotting and charting
└── utils/                      # Utility modules (current)
```

---

## Module Descriptions

### Core Infrastructure (`utils/`)

#### 1. **logger.py** - Logging System
- **Purpose**: Structured JSON logging with file rotation
- **Key Classes**: `Logger`, `JSONFormatter`
- **Features**:
  - Configurable console and file logging levels
  - Log rotation (5MB default, 3 backups)
  - JSON-formatted output for parsing
  - Support for JSON/YAML configuration files
- **Usage Pattern**:
  ```python
  from utils.logger import Logger
  logger = Logger(name=__name__)
  logger.info("Operation successful")
  logger.error("Operation failed")
  ```

#### 2. **config_manager.py** - Configuration Management
- **Purpose**: Load and validate JSON/YAML configuration files
- **Key Classes**: `ConfigManager`
- **Features**:
  - Supports JSON and YAML formats
  - Required key validation
  - Integrated error logging
- **Usage Pattern**:
  ```python
  from utils.config_manager import ConfigManager
  config = ConfigManager("config.json", "json")
  db_settings = config.get_config("database")
  config.validate_config(["database", "logging"])
  ```

#### 3. **exceptions.py** - Exception Hierarchy
- **Purpose**: Domain-specific error handling
- **Base Class**: `StockPortfolioError`
- **Custom Exceptions**:
  - `DataFetchError` - External data retrieval failures
  - `DataProcessingError` - Data transformation errors
  - `OptimizationError` - Portfolio optimization failures
  - `DatabaseError` - Database operation failures (critical by default)
  - `ValidationError` - Input validation failures
  - `ReportGenerationError` - Report creation failures
  - `ForecastingError` - Time series forecasting errors
- **Logging**: Automatic ERROR or CRITICAL level logging

#### 4. **errors.py** - Core Errors
- **Purpose**: Prevent circular dependencies
- **Exception**: `ConfigurationError` (used by logger and config_manager)

#### 5. **data_processor.py** - Data Processing
- **Purpose**: Clean and transform financial data
- **Key Classes**: `DataProcessor`
- **Features**:
  - Handle missing values and duplicates
  - Calculate daily returns
  - Normalize data (min-max scaling)
  - DataFrame validation

#### 6. **validators.py** - Input Validation
- **Purpose**: Validate inputs before processing
- **Key Classes**: `Validator`
- **Features**:
  - Stock ticker validation
  - DataFrame structure validation
  - Portfolio weight validation (non-negative, sum to 1.0)

#### 7. **Database Utilities**
- **db_utils.py**: Generic database operations
- **postgresql_utils.py**: PostgreSQL-specific implementations

#### 8. **Other Utilities**
- **date_utils.py**: Date/time handling for financial data
- **evaluation_metrics.py**: Portfolio performance metrics (Sharpe ratio, returns, etc.)
- **ml_utils.py**: Machine learning helper functions
- **performance.py**: Performance benchmarking
- **plot_utils.py**: Visualization and charting
- **report_generator.py**: Markdown/HTML report generation
- **time_series_utils.py**: Time series analysis helpers
- **helpers.py**: General-purpose helper functions

---

## Development Conventions

### 1. Code Style

#### File Headers
Every module MUST include a comprehensive header:
```python
# src/module_name.py
# =============================================================================
# MODULE TITLE
# Brief description of module purpose and functionality.
# Key features:
# 1. Feature one
# 2. Feature two
# 3. Feature three
# =============================================================================

"""Module docstring describing purpose."""
```

#### Import Organization
Organize imports in three sections with comments:
```python
# Standard library imports for [purpose].
import json
import os
from typing import Any, Dict, List, Optional

# Third-party imports for [purpose].
import pandas as pd
import numpy as np

# Local imports for project-specific utilities.
from .logger import Logger
from .exceptions import CustomError
```

#### Inline Comments
- **Every significant line** should have an inline comment explaining its purpose
- Comments should be descriptive and explain the "why," not just the "what"
- Use format: `variable = value  # Explanation of what this does and why.`

#### Type Hints
- **REQUIRED** for all function signatures
- Use `typing` module: `Optional`, `List`, `Dict`, `Any`, etc.
- Return type hints are mandatory: `-> None`, `-> Dict[str, Any]`, etc.

#### Docstrings
All classes and methods must have comprehensive docstrings:
```python
def method_name(self, param1: str, param2: int = 5) -> Dict[str, Any]:
    """
    Brief description of method purpose.

    Longer description explaining what the method does, including any
    important implementation details or usage notes.

    Args:
        param1: Description of param1.
        param2: Description of param2. Defaults to 5.

    Returns:
        Description of return value and its structure.

    Raises:
        CustomError: When and why this exception is raised.
    """
```

### 2. Error Handling

#### Exception Strategy
1. **Use domain-specific exceptions** from `exceptions.py`
2. **Never use bare `Exception`** - always use the appropriate custom exception
3. **Log before raising** - exceptions automatically log, but add context if needed
4. **Critical errors** should set `is_critical=True` for CRITICAL logging

```python
# Good
try:
    data = fetch_data(ticker)
except Exception as error:
    logger.error(f"Failed to fetch data for {ticker}: {error}")
    raise DataFetchError(f"Could not retrieve data for {ticker}: {error}")

# Bad
try:
    data = fetch_data(ticker)
except Exception:
    raise Exception("Error fetching data")
```

#### Validation Pattern
Always validate inputs before processing:
```python
def process_portfolio(tickers: List[str], weights: List[float]) -> pd.DataFrame:
    """Process portfolio with validated inputs."""
    # Validate inputs first
    validator = Validator()
    validator.validate_tickers(tickers)
    validator.validate_weights(weights)

    # Proceed with processing
    # ...
```

### 3. Logging Strategy

#### Logger Initialization
```python
class MyClass:
    def __init__(self) -> None:
        """Initialize with logger."""
        self._logger = Logger(name=__name__)
```

#### Logging Levels
- **DEBUG**: Detailed diagnostic information (config values, intermediate results)
- **INFO**: General operational events (successful operations, progress)
- **WARNING**: Potentially harmful situations (deprecated features, recoverable issues)
- **ERROR**: Error events that might still allow continued execution
- **CRITICAL**: Severe errors that may cause termination (database failures)

#### What to Log
```python
# Log operation start for complex operations
self._logger.info(f"Starting portfolio optimization for {len(tickers)} tickers")

# Log configuration loading
self._logger.debug(f"Retrieved configuration value for key: {key}")

# Log validation success
self._logger.info("Configuration validation passed successfully")

# Log errors before raising
self._logger.error(f"Configuration file not found: {path}")
raise ConfigurationError(f"Configuration file not found: {path}")
```

### 4. Configuration Management

#### Configuration Files
- Support both JSON and YAML formats
- Store in project root or `config/` directory
- Example structure:
```json
{
  "database": {
    "host": "localhost",
    "port": 5432,
    "name": "portfolio_db"
  },
  "logging": {
    "console_level": 20,
    "file_level": 10,
    "log_file": "logs/app.log"
  },
  "portfolio": {
    "risk_free_rate": 0.02,
    "optimization_method": "mean_variance"
  }
}
```

#### Loading Configurations
```python
config = ConfigManager("config.json", "json")
config.validate_config(["database", "logging", "portfolio"])
db_config = config.get_config("database")
```

### 5. Data Processing Patterns

#### DataFrame Operations
```python
# Always validate DataFrames before processing
processor = DataProcessor()
validator = Validator()

# Validate structure
validator.validate_dataframe(df, required_columns=["Date", "Close"])

# Clean data
df_clean = processor.clean_data(df, handle_missing="interpolate")

# Calculate returns
df_returns = processor.calculate_returns(df_clean, price_column="Close")

# Normalize if needed
df_normalized = processor.normalize_data(df_returns, columns=["Returns"])
```

#### Error Handling in Data Operations
```python
try:
    df_clean = processor.clean_data(df)
    logger.info(f"Successfully cleaned data with {len(df_clean)} rows")
except DataProcessingError as error:
    logger.error(f"Data cleaning failed: {error}")
    raise
```

---

## Key Patterns to Follow

### 1. Dependency Management
- **Avoid circular imports**: Use lazy imports when necessary
- `errors.py` is separate to prevent circular dependencies between logger, config_manager, and exceptions
- Import `ConfigManager` inside methods if needed to avoid cycles

### 2. Class Initialization
```python
def __init__(self, required_param: str, optional_param: int = 10) -> None:
    """
    Initialize ClassName with parameters.

    Args:
        required_param: Description.
        optional_param: Description. Defaults to 10.

    Raises:
        ConfigurationError: If initialization fails.
    """
    # Initialize logger first
    self._logger = Logger(name=__name__)

    # Store parameters
    self._required_param = required_param
    self._optional_param = optional_param

    # Initialize internal state
    self._data: Dict[str, Any] = {}

    # Perform initialization operations
    self._initialize()
```

### 3. Private vs Public Methods
- Use `_private_method` for internal implementation details
- Use `public_method` for external API
- Private attributes: `self._internal_state`
- Public attributes: Avoid exposing directly, use properties

### 4. File Operations
```python
# Always use context managers
with open(file_path, "r", encoding="utf-8") as file:
    content = file.read()

# Always check file existence before operations
if not os.path.exists(file_path):
    raise ConfigurationError(f"File not found: {file_path}")
```

### 5. Validation Before Processing
```python
# Pattern: Validate -> Process -> Return
def process_data(self, data: pd.DataFrame) -> pd.DataFrame:
    """Process data after validation."""
    # Step 1: Validate
    validator = Validator()
    validator.validate_dataframe(data, required_columns=["Close"])

    # Step 2: Process
    processed = self._transform_data(data)

    # Step 3: Log and return
    self._logger.info(f"Processed {len(processed)} rows")
    return processed
```

---

## Testing Guidelines

### Test Structure (Future)
```
tests/
├── unit/
│   ├── test_config_manager.py
│   ├── test_logger.py
│   ├── test_data_processor.py
│   └── test_validators.py
├── integration/
│   ├── test_database.py
│   └── test_portfolio_optimization.py
└── conftest.py
```

### Testing Conventions
1. Use `pytest` as the testing framework
2. Test file naming: `test_<module_name>.py`
3. Test function naming: `test_<function>_<scenario>`
4. Use fixtures for common setup
5. Test both success and failure cases
6. Validate exception types and messages

---

## Git Workflow

### Branch Naming
- Feature branches: `claude/<feature-name>-<session-id>`
- Current branch: `claude/claude-md-mioejrio13xqg2xc-01PSgi8yVrd5WZe56oAB2YYc`

### Commit Messages
- Use descriptive, concise messages
- Format: `<verb> <description>`
- Examples:
  - `Add DataProcessor class for data cleaning`
  - `Fix validation error in ConfigManager`
  - `Update logging configuration for file rotation`
  - `Refactor exception hierarchy for clarity`

### Development Workflow
1. Work on designated feature branch
2. Make incremental commits with clear messages
3. Push changes when ready: `git push -u origin <branch-name>`
4. Create pull requests for review

---

## AI Assistant Instructions

### When Adding New Features

1. **Understand Context First**
   - Read related existing modules before implementing
   - Follow established patterns (headers, imports, docstrings)
   - Maintain consistency with existing code style

2. **Module Creation Checklist**
   - [ ] Add comprehensive file header with description and key features
   - [ ] Organize imports in three sections with comments
   - [ ] Add module-level docstring
   - [ ] Import and use `Logger` for all operations
   - [ ] Import appropriate exceptions from `exceptions.py`
   - [ ] Add type hints to all functions and methods
   - [ ] Add comprehensive docstrings (Args, Returns, Raises)
   - [ ] Add inline comments for all significant lines
   - [ ] Implement proper error handling with custom exceptions
   - [ ] Log operations at appropriate levels

3. **Code Quality Standards**
   - **Verbosity is valued**: Comprehensive comments and documentation
   - **No shortcuts**: Full docstrings, type hints, and error handling
   - **Consistency**: Match style of existing modules exactly
   - **Logging**: Log all significant operations and errors
   - **Validation**: Validate all inputs before processing

4. **Error Handling Requirements**
   - Use domain-specific exceptions from `exceptions.py`
   - Log errors before raising exceptions
   - Provide descriptive error messages with context
   - Use `is_critical=True` for severe errors

5. **Testing Considerations**
   - Write testable code with clear separation of concerns
   - Avoid side effects in functions when possible
   - Use dependency injection for testability
   - Consider edge cases and error scenarios

### When Modifying Existing Code

1. **Read First, Edit Second**
   - Read the entire module before making changes
   - Understand the purpose and patterns
   - Preserve existing style and conventions

2. **Maintain Consistency**
   - Keep the same level of documentation
   - Preserve comment density and style
   - Match existing type hint patterns
   - Use the same logging approach

3. **Backward Compatibility**
   - Don't change public APIs without discussion
   - Preserve existing function signatures
   - Add new parameters as optional when possible

### When Debugging

1. **Use Structured Logging**
   - Add DEBUG-level logs to trace execution
   - Log variable values and state changes
   - Use logger instead of print statements

2. **Exception Analysis**
   - Check exception types and inheritance
   - Verify logging is working correctly
   - Ensure error messages are descriptive

3. **Data Validation**
   - Verify input data types and formats
   - Check for edge cases (empty lists, None values)
   - Validate DataFrame structures and columns

---

## Common Pitfalls to Avoid

1. **Don't use bare exceptions**
   ```python
   # Bad
   raise Exception("Error occurred")

   # Good
   raise DataProcessingError("Failed to process data: invalid format")
   ```

2. **Don't skip validation**
   ```python
   # Bad
   def process(data):
       return data.mean()

   # Good
   def process(data: pd.DataFrame) -> float:
       validator = Validator()
       validator.validate_dataframe(data, required_columns=["value"])
       return data["value"].mean()
   ```

3. **Don't forget type hints**
   ```python
   # Bad
   def calculate_returns(prices):
       return prices.pct_change()

   # Good
   def calculate_returns(prices: pd.Series) -> pd.Series:
       """Calculate percentage returns from price series."""
       return prices.pct_change()
   ```

4. **Don't use print for logging**
   ```python
   # Bad
   print(f"Processing {len(data)} records")

   # Good
   logger.info(f"Processing {len(data)} records")
   ```

5. **Don't create circular dependencies**
   - Keep `errors.py` minimal with only `ConfigurationError`
   - Use lazy imports when necessary
   - Plan import dependencies carefully

---

## Performance Considerations

1. **Logging Performance**
   - DEBUG logs may impact performance in tight loops
   - Use file logging for detailed diagnostics
   - Consider log rotation settings for large applications

2. **Data Processing**
   - Use pandas vectorized operations over loops
   - Consider memory usage for large DataFrames
   - Use chunking for very large datasets

3. **Database Operations**
   - Use connection pooling for multiple queries
   - Batch insert/update operations when possible
   - Index frequently queried columns

---

## Configuration Examples

### Logging Configuration
```json
{
  "logging": {
    "console_level": 20,
    "file_level": 10,
    "log_file": "logs/app.log",
    "max_bytes": 5242880,
    "backup_count": 3
  }
}
```

### Database Configuration
```yaml
database:
  host: localhost
  port: 5432
  name: portfolio_db
  user: ${DB_USER}
  password: ${DB_PASSWORD}
```

---

## Quick Reference

### Import Patterns
```python
# Logging
from utils.logger import Logger
logger = Logger(name=__name__)

# Configuration
from utils.config_manager import ConfigManager
config = ConfigManager("config.json", "json")

# Exceptions
from utils.exceptions import (
    DataFetchError, DataProcessingError, OptimizationError,
    DatabaseError, ValidationError, ReportGenerationError,
    ForecastingError
)
from utils.errors import ConfigurationError

# Data Processing
from utils.data_processor import DataProcessor
from utils.validators import Validator
```

### Common Operations
```python
# Load and validate configuration
config = ConfigManager("config.json", "json")
config.validate_config(["database", "logging"])
db_config = config.get_config("database")

# Process and validate data
processor = DataProcessor()
validator = Validator()
validator.validate_dataframe(df, required_columns=["Close"])
df_clean = processor.clean_data(df, handle_missing="interpolate")
df_returns = processor.calculate_returns(df_clean)

# Error handling
try:
    result = risky_operation()
    logger.info("Operation successful")
except OperationError as error:
    logger.error(f"Operation failed: {error}")
    raise DataProcessingError(f"Processing failed: {error}")
```

---

## Project Status

### Implemented
- ✅ Core utilities module structure
- ✅ Logging system with JSON formatting and rotation
- ✅ Configuration management for JSON/YAML
- ✅ Exception hierarchy with domain-specific errors
- ✅ Data processing utilities
- ✅ Input validation framework
- ✅ Database utilities (PostgreSQL)
- ✅ Basic helper functions

### In Progress
- 🔄 Portfolio optimization algorithms
- 🔄 Time series forecasting models
- 🔄 Data fetching from external sources
- 🔄 Visualization and plotting
- 🔄 Report generation

### Planned
- ⏳ Unit and integration tests
- ⏳ API/CLI interface
- ⏳ Documentation website
- ⏳ Example configurations and notebooks
- ⏳ CI/CD pipeline
- ⏳ Package distribution (PyPI)

---

## Resources

### Documentation
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [Python Logging](https://docs.python.org/3/library/logging.html)
- [PyYAML Documentation](https://pyyaml.org/wiki/PyYAMLDocumentation)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [NumPy Documentation](https://numpy.org/doc/)

### Code Style
- [PEP 8](https://pep8.org/) - Style Guide for Python Code
- [PEP 257](https://peps.python.org/pep-0257/) - Docstring Conventions
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

---

## Contact & Contribution

This project follows the Apache 2.0 license. When contributing:
- Follow all conventions in this guide
- Maintain code quality and documentation standards
- Write tests for new features
- Update this CLAUDE.md if adding new patterns or conventions

---

**Last Updated**: 2025-12-02
**Version**: 1.0.0
**Maintained for**: AI Assistants (Claude, GPT, etc.)
