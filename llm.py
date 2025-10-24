import asyncio
import os
import logging
from typing import Optional, Dict, Any, Union
from google import genai
from concurrent.futures import TimeoutError
from functools import partial
from dotenv import load_dotenv
import sys

# Load environment variables from .env file
load_dotenv()

# Configure logging with Loguru
from logging_config import get_logger
logger = get_logger(__name__)

# Initialize client with error handling
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")
    client = genai.Client(api_key=api_key)
    logger.info("Gemini client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Gemini client: {e}")
    client = None


class LLMError(Exception):
    """Custom exception for LLM-related errors"""
    pass

class LLMTimeoutError(LLMError):
    """Exception raised when LLM request times out"""
    pass

async def generate_with_timeout(
    prompt: str, 
    schema: Optional[Any] = None, 
    timeout: int = 30,
    model: str = "gemini-2.5-flash",
    max_retries: int = 3
) -> Any:
    """
    Generate content with timeout and retry logic
    
    Args:
        prompt: The input prompt for the LLM
        schema: Optional JSON schema for structured output
        timeout: Timeout in seconds
        model: Model name to use
        max_retries: Maximum number of retry attempts
    
    Returns:
        LLM response
        
    Raises:
        LLMTimeoutError: When request times out
        LLMError: For other LLM-related errors
    """
    if client is None:
        raise LLMError("Gemini client not initialized")
    
    logger.info(f"Starting LLM generation with model: {model}")
    
    for attempt in range(max_retries + 1):
        try:
            # Prepare the generation parameters
            generation_params = {
                "model": model,
                "contents": prompt
            }
            
            if schema:
                generation_params["config"] = {
                    "response_mime_type": "application/json",
                    "response_schema": schema,
                }
            
            # Convert the synchronous generate_content call to run in a thread
            loop = asyncio.get_event_loop()
            response = await asyncio.wait_for(
                loop.run_in_executor(
                    None, 
                    lambda: client.models.generate_content(**generation_params)
                ),
                timeout=timeout
            )
            
            logger.info("LLM generation completed successfully")
            return response
            
        except TimeoutError:
            logger.warning(f"LLM generation timed out (attempt {attempt + 1}/{max_retries + 1})")
            if attempt == max_retries:
                raise LLMTimeoutError(f"LLM generation timed out after {max_retries + 1} attempts")
            await asyncio.sleep(1)  # Brief delay before retry
            
        except Exception as e:
            logger.error(f"Error in LLM generation (attempt {attempt + 1}/{max_retries + 1}): {e}")
            if attempt == max_retries:
                raise LLMError(f"LLM generation failed after {max_retries + 1} attempts: {e}")
            await asyncio.sleep(1)  # Brief delay before retry


# Convenience functions for common use cases
async def generate_text(prompt: str, timeout: int = 30) -> str:
    """Generate plain text response"""
    response = await generate_with_timeout(prompt, timeout=timeout)
    return response.text if hasattr(response, 'text') else str(response)


async def generate_json(prompt: str, schema: Any, timeout: int = 10) -> Dict[str, Any]:
    """Generate JSON response with schema validation"""
    response = await generate_with_timeout(prompt, schema=schema, timeout=timeout)
    return response.text if hasattr(response, 'text') else str(response)


async def generate_batch(prompts: list[str], timeout: int = 10, max_concurrent: int = 5) -> list[Any]:
    """Generate responses for multiple prompts concurrently"""
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def generate_single(prompt: str) -> Any:
        async with semaphore:
            return await generate_with_timeout(prompt, timeout=timeout)
    
    tasks = [generate_single(prompt) for prompt in prompts]
    return await asyncio.gather(*tasks, return_exceptions=True)


# Health check function
async def health_check() -> bool:
    """Check if the LLM service is available"""
    try:
        await generate_with_timeout("Hello", timeout=5)
        return True
    except Exception:
        return False