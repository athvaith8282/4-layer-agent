# from utils import tool
# import ast
# import tempfile
# from pylint.lint import Run
# from pylint.reporters.text import TextReporter
# import io
# import sys
# import logging

# # Set up logging
# logging.basicConfig(level=logging.DEBUG)
# logger = logging.getLogger(__name__)


# @tool(
#     name="ast_parse",
#     description="Returns AST tree dump of a given code"
# )
# def ast_parse(code: str) -> str:
#     """
#     Parse Python code and return its AST tree dump.
    
#     Args:
#         code: Python code string to parse
        
#     Returns:
#         AST tree dump as string
#     """
#     try:
#         tree = ast.parse(code)
#         return ast.dump(tree)
#     except Exception as e:
#         return f"Error while parsing {e}"


# @tool(
#     name="pylint_check", 
#     description="Checks the given code for pylint errors and returns detailed analysis"
# )
# def pylint_check(code_str: str) -> str:
#     """
#     Analyze Python code for linting issues using pylint.
    
#     Args:
#         code_str: Python code string to analyze
        
#     Returns:
#         Pylint analysis results or error message
#     """
#     try:
#         # Write the code string to a temp file
#         with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as tmp:
#             tmp.write(code_str)
#             tmp_path = tmp.name

#         # Create an in-memory buffer
#         pylint_output = io.StringIO()
#         reporter = TextReporter(output=pylint_output)

#         # Run pylint (quietly)
#         Run([tmp_path, "--score=y"], reporter=reporter, exit=False)

#         # Get the string result
#         result = pylint_output.getvalue().strip()
#         logger.debug(f"Pylint raw output: {repr(result)}")
#         logger.debug(f"Result length: {len(result)}")
#         pylint_output.close()
#         return result or "✅ No issues found."
#     except Exception as e:
#         return f"❌ Error Occurred: {e}"


# if __name__ == "__main__":
#     # Test the tools
#     print("Testing tools...")
    
#     # Test ast_parse
#     test_code = "def hello():\n    print('world')"
#     print(f"AST Parse result: {ast_parse(test_code)}")
    
#     # Test pylint_check
#     print(f"Pylint check result: {pylint_check(test_code)}") 