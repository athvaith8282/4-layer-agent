# AI Agent Orchestration System

A sophisticated multi-agent AI system that orchestrates specialized agents to handle complex user queries through structured reasoning, tool calling, and iterative problem-solving.

## 🌟 Features

- **Multi-Agent Architecture**: Specialized agents for perception, memory, decision-making, and action execution
- **Tool Registry System**: Dynamic tool registration and execution with support for both functions and class methods
- **Structured Reasoning**: Step-by-step problem decomposition and solution planning
- **Memory Management**: Persistent storage and recall of user preferences and context
- **Async Tool Execution**: Full async/await support for all operations
- **Beautiful Logging**: Colored, structured logging with Loguru
- **LLM Integration**: Seamless integration with Google Gemini API
- **Schema Validation**: Pydantic models for type-safe data handling

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Perception    │    │     Memory      │    │    Decision     │
│   (Intent       │    │   (Context &     │    │   (Planning &    │
│   Extraction)   │    │   Preferences)   │    │   Strategy)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │    Actioner     │
                    │   (Execution)   │
                    └─────────────────┘
```

### Agent Responsibilities

1. **Perception Agent** (`perception.py`): Extracts intent and facts from user queries
2. **Memory Agent** (`memory.py`): Manages user preferences and context storage
3. **Decision Agent** (`decide.py`): Creates execution plans based on intent and memory
4. **Action Agent** (`actioner.py`): Executes plans and generates final outputs

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- UV package manager
- Google Gemini API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd session_5
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Set up environment variables**
   ```bash
   # Create .env file
   echo "GEMINI_API_KEY=your_api_key_here" > .env
   ```

4. **Run the system**
   ```bash
   uv run python main.py
   ```

## 📁 Project Structure

```
session_5/
├── main.py                 # Main orchestration loop
├── perception.py           # Intent extraction agent
├── memory.py              # Memory management agent
├── decide.py              # Planning and decision agent
├── actioner.py            # Code generation agent
├── llm.py                 # LLM integration (Gemini)
├── utils.py               # Tool registry and decorators
├── prompts.py             # Prompt templates
├── schemas.py             # Pydantic data models
├── logging_config.py      # Loguru logging configuration
├── my_tools.py            # Example tools (AST parsing, linting)
├── pyproject.toml         # Project dependencies
└── README.md              # This file
```

## 🔧 Core Components

### Tool Registry System

The system includes a powerful tool registry that supports both standalone functions and class methods:

```python
from utils import ToolRegistry, tool

# Register standalone function
@tool(name="my_function", description="Does something useful")
def my_function(param: str) -> str:
    return f"Processed: {param}"

# Register class method
class MyClass:
    @tool()
    def my_method(self, data: dict) -> str:
        return f"Class processed: {data}"

# Usage
registry = ToolRegistry()
registry.register_function(my_function)
registry.register_class_method(MyClass(), "my_method")
```

### Agent Workflow

1. **Perception**: Extract intent from user query
2. **Memory**: Check for stored preferences and context
3. **Decision**: Create execution plan
4. **Action**: Execute plan and generate output
5. **Iteration**: Continue until completion or max iterations

### Logging System

Beautiful, colored logging with Loguru:

```python
from logging_config import setup_logging, get_logger

# Configure logging
setup_logging(level="INFO")
logger = get_logger(__name__)

# Use throughout your code
logger.info("Operation completed")
logger.warning("Something to be aware of")
logger.error("An error occurred")
```

## 🛠️ Available Tools

### Built-in Tools

- **`extract_facts`**: Extracts intent and facts from user queries
- **`memory_store`**: Stores user preferences and context
- **`memory_recall`**: Retrieves stored information
- **`ask_user_perference`**: Interactive user preference collection
- **`decider`**: Creates execution plans
- **`take_action`**: Executes plans and generates code

### Example Tools (`my_tools.py`)

- **`ast_parse`**: Parse Python code into AST
- **`pylint_check`**: Analyze code for linting issues

## 📝 Usage Examples

### Basic Usage

```python
# The system automatically orchestrates agents
# Just run main.py and provide your query
python main.py

# Example interaction:
# Enter your query: Write a Python function to check if a number is odd or even
# The system will:
# 1. Extract intent (perception)
# 2. Check memory for preferences
# 3. Create a plan (decision)
# 4. Generate the code (action)
```

### Custom Tool Development

```python
from utils import tool
from pydantic import BaseModel

class MyInput(BaseModel):
    data: str

@tool(
    name="custom_processor",
    description="Processes custom data"
)
async def custom_processor(input_data: MyInput) -> str:
    # Your processing logic here
    return f"Processed: {input_data.data}"
```

## 🔍 Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your_gemini_api_key

# Optional
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### Logging Configuration

```python
from logging_config import setup_logging

# Basic setup
setup_logging(level="INFO")

# With file logging
setup_logging(level="DEBUG", log_file="logs/app.log")
```

## 🧪 Testing

The system includes comprehensive error handling and logging for debugging:

```bash
# Run with debug logging
LOG_LEVEL=DEBUG uv run python main.py

# Check logs
tail -f logs/app.log
```

## 📊 System Flow

```mermaid
graph TD
    A[User Query] --> B[Perception Agent]
    B --> C[Memory Agent]
    C --> D[Decision Agent]
    D --> E[Action Agent]
    E --> F{Complete?}
    F -->|No| G[Update Context]
    G --> B
    F -->|Yes| H[Final Answer]
```

## 🎯 Key Features

### 1. **Structured Reasoning**
- Step-by-step problem decomposition
- Self-checking mechanisms
- Iterative refinement

### 2. **Tool Integration**
- Dynamic tool registration
- Async/await support
- Schema validation

### 3. **Memory Management**
- Persistent context storage
- User preference tracking
- Interactive preference collection

### 4. **Beautiful Logging**
- Colored terminal output
- Structured log formatting
- File rotation and compression

### 5. **LLM Integration**
- Google Gemini API integration
- Structured output generation
- Error handling and retries

## 🔧 Development

### Adding New Agents

1. Create agent file (e.g., `new_agent.py`)
2. Define Pydantic models for input/output
3. Implement agent logic with `@tool()` decorator
4. Register in `main.py`

### Adding New Tools

1. Use `@tool()` decorator
2. Define proper type hints
3. Register with ToolRegistry
4. Test with the system

## 📚 Dependencies

- **google-genai**: Google Gemini API integration
- **pydantic**: Data validation and serialization
- **loguru**: Beautiful logging
- **mcp**: Model Context Protocol support
- **pylint**: Code analysis tools

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your improvements
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google Gemini API for LLM capabilities
- Loguru for beautiful logging
- Pydantic for data validation
- The open-source community for inspiration

---

**Built with ❤️ using Python, Pydantic, Loguru, and Google Gemini API**
