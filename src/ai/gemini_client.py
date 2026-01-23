"""Gemini Client Module
Client for interacting with Vertex AI Gemini API

Notes:
- Supports reading `GOOGLE_API_KEY` from environment for simple setups.
- Service account credentials via `GOOGLE_APPLICATION_CREDENTIALS` are
    recommended for full Vertex AI access; API key support may be limited.
"""
from typing import Dict, Optional, Any, List
import os
import logging
import json
import time
from google.cloud import aiplatform
from google.cloud.aiplatform_v1beta1.types import content as gapic_content_types
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig, Part
from ..config.settings import settings

logger = logging.getLogger(__name__)


class GeminiClient:
    """Client for Vertex AI Gemini API with retry logic and error handling"""
    
    def __init__(
        self,
        project_id: Optional[str] = None,
        location: Optional[str] = None,
        model_name: Optional[str] = None
    ):
        """
        Initialize Gemini client
        
        Args:
            project_id: GCP project ID (default from settings)
            location: GCP region (default from settings)
            model_name: Gemini model name (default from settings)
        """
        self.project_id = project_id or settings.GCP_PROJECT_ID
        self.location = location or settings.GCP_LOCATION
        self.model_name = model_name or settings.GEMINI_MODEL
        
        logger.info(
            f"Initializing Gemini client: project={self.project_id}, "
            f"location={self.location}, model={self.model_name}"
        )
        # If a GOOGLE_API_KEY is provided in environment or settings, make it available
        api_key = os.environ.get('GOOGLE_API_KEY') or getattr(settings, 'GOOGLE_API_KEY', None)
        if api_key:
            # Export into environment for downstream libraries; note this may not
            # enable all Vertex AI features which commonly require service account
            # credentials. Recommend using a service account JSON via
            # GOOGLE_APPLICATION_CREDENTIALS for production.
            os.environ['GOOGLE_API_KEY'] = api_key
            logger.warning(
                "GOOGLE_API_KEY detected in environment; using API key. "
                "Service account credentials (GOOGLE_APPLICATION_CREDENTIALS) are recommended for full Vertex AI access."
            )

        # Initialize Vertex AI
        vertexai.init(project=self.project_id, location=self.location)
        
        # Initialize model
        self.model = GenerativeModel(self.model_name)
        
        # Generation config
        self.generation_config = GenerationConfig(
            temperature=settings.GEMINI_TEMPERATURE,
            max_output_tokens=settings.GEMINI_MAX_OUTPUT_TOKENS,
            top_p=settings.GEMINI_TOP_P,
            top_k=settings.GEMINI_TOP_K
        )
        
        logger.info("Gemini client initialized successfully")
    
    def generate_content(
        self,
        prompt: str,
        max_retries: int = 3,
        retry_delay: int = 2,
        parse_json: bool = True
    ) -> Dict[str, Any]:
        """
        Generate content using Gemini with retry logic
        
        Args:
            prompt: Input prompt
            max_retries: Maximum number of retry attempts
            retry_delay: Delay between retries in seconds
            parse_json: Whether to parse response as JSON
            
        Returns:
            Generated content (parsed as dict if parse_json=True)
            
        Raises:
            Exception: If generation fails after all retries
        """
        logger.info("Generating content with Gemini")
        logger.debug(f"Prompt length: {len(prompt)} characters")
        
        last_exception = None
        
        for attempt in range(1, max_retries + 1):
            try:
                logger.debug(f"Generation attempt {attempt}/{max_retries}")
                
                # Generate content
                response = self.model.generate_content(
                    prompt,
                    generation_config=self.generation_config
                )
                
                # Extract text from response
                if not response or not response.text:
                    raise ValueError("Empty response from Gemini")
                
                response_text = response.text.strip()
                logger.info(f"Received response: {len(response_text)} characters")
                
                # Parse JSON if requested
                if parse_json:
                    try:
                        # Log first 500 chars for debugging
                        logger.debug(f"Response preview (first 500 chars):\n{response_text[:500]}")
                        
                        # Try to extract JSON from markdown code blocks
                        json_text = self._extract_json(response_text)
                        
                        # Log extracted JSON preview
                        logger.debug(f"Extracted JSON preview (first 500 chars):\n{json_text[:500]}")
                        
                        result = json.loads(json_text)
                        logger.info("Successfully parsed JSON response")
                        return result
                    except json.JSONDecodeError as e:
                        logger.error(f"Failed to parse JSON response: {e}")
                        logger.error(f"Full response text:\n{response_text}")
                        logger.error(f"Extracted JSON text:\n{json_text if 'json_text' in locals() else 'N/A'}")
                        # Attempt salvage parsing for truncated or malformed JSON
                        salvaged = self._salvage_json(json_text if 'json_text' in locals() else response_text)
                        if salvaged is not None:
                            logger.warning("JSON salvage succeeded; returning recovered content")
                            return salvaged
                        # Return raw response with error indicator
                        return {
                            'error': 'JSON parse error',
                            'raw_response': response_text,
                            'parse_error': str(e)
                        }
                else:
                    return {'text': response_text}
                
            except Exception as e:
                last_exception = e
                logger.warning(
                    f"Attempt {attempt}/{max_retries} failed: {type(e).__name__}: {e}"
                )
                
                if attempt < max_retries:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    logger.error(f"All {max_retries} attempts failed")
        
        # If all retries failed
        raise Exception(
            f"Failed to generate content after {max_retries} attempts. "
            f"Last error: {last_exception}"
        )
    
    def _extract_json(self, text: str) -> str:
        """
        Extract JSON from response text, handling markdown code blocks and extra text
        
        Args:
            text: Response text that may contain JSON
            
        Returns:
            Extracted JSON string
        """
        import re
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # First, try to find JSON in markdown code blocks with optional whitespace
        # Pattern: ```json (optional whitespace) { content } ``` 
        match = re.search(r'```\s*json\s*\n([\s\S]*?)\n\s*```', text, re.MULTILINE)
        if match:
            logger.debug("Extracted JSON from ```json code block with regex")
            return match.group(1).strip()
        
        # Try generic code blocks: ``` { content } ```
        match = re.search(r'```\s*\n([\s\S]*?)\n\s*```', text, re.MULTILINE)
        if match:
            logger.debug("Extracted JSON from ``` code block with regex")
            return match.group(1).strip()
        
        # Simple approach: if starts with ``` remove it
        if text.startswith('```'):
            # Remove first line (```json or ```)
            lines = text.split('\n', 1)
            if len(lines) > 1:
                text = lines[1]
            # Remove last ``` if exists
            if text.rstrip().endswith('```'):
                text = text.rstrip()[:-3].rstrip()
            logger.debug("Extracted JSON by removing ``` markers")
            return text.strip()
        
        # Try to find JSON object boundaries
        # Look for outermost { ... }
        first_brace = text.find('{')
        if first_brace != -1:
            # Find matching closing brace
            brace_count = 0
            for i in range(first_brace, len(text)):
                if text[i] == '{':
                    brace_count += 1
                elif text[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        logger.debug("Extracted JSON by finding { } boundaries")
                        return text[first_brace:i+1]
        
        # Try to find JSON array boundaries
        # Look for outermost [ ... ]
        first_bracket = text.find('[')
        if first_bracket != -1:
            bracket_count = 0
            for i in range(first_bracket, len(text)):
                if text[i] == '[':
                    bracket_count += 1
                elif text[i] == ']':
                    bracket_count -= 1
                    if bracket_count == 0:
                        logger.debug("Extracted JSON by finding [ ] boundaries")
                        return text[first_bracket:i+1]
        
        logger.warning("Could not extract JSON from response, returning as-is")
        return text

    def _salvage_json(self, text: str) -> Optional[Any]:
        """
        Attempt to salvage usable JSON from truncated or malformed content.
        Strategy:
        - Strip markdown fences
        - Truncate to last complete JSON boundary for top-level object/array
        - If still failing and content is an array, extract complete objects individually
        """
        cleaned = self._strip_markdown(text)
        # Try truncating to complete JSON
        truncated = self._truncate_to_complete_json(cleaned)
        for candidate in [truncated, cleaned]:
            if candidate:
                try:
                    return json.loads(candidate)
                except Exception:
                    pass
        # Fallback: extract objects from array and assemble
        objs = self._extract_objects_from_array(cleaned)
        if objs:
            return objs
        return None

    def _strip_markdown(self, text: str) -> str:
        """Remove ```json and ``` fences and leading/trailing whitespace."""
        t = text.strip()
        if t.startswith("```"):
            # Drop first fence line
            parts = t.split("\n", 1)
            t = parts[1] if len(parts) > 1 else ""
        if t.rstrip().endswith("```"):
            t = t.rstrip()[:-3].rstrip()
        # Also remove leading 'json' language hint if present
        if t.lower().startswith("json\n"):
            t = t[5:]
        return t.strip()

    def _truncate_to_complete_json(self, text: str) -> Optional[str]:
        """
        Truncate text to the last position where JSON braces/brackets are balanced,
        respecting quotes and escapes. Returns None if no valid start found.
        """
        start_idx_obj = text.find('{')
        start_idx_arr = text.find('[')
        if start_idx_obj == -1 and start_idx_arr == -1:
            return None
        start_idx = start_idx_obj if (start_idx_obj != -1 and (start_idx_obj < start_idx_arr or start_idx_arr == -1)) else start_idx_arr
        stack = []
        in_string = False
        escape = False
        last_complete_end = None
        last_safe_comma = None  # Track last safe position (after comma outside strings)
        
        for i in range(start_idx, len(text)):
            ch = text[i]
            if in_string:
                if escape:
                    escape = False
                elif ch == '\\':
                    escape = True
                elif ch == '"':
                    in_string = False
                continue
            else:
                if ch == '"':
                    in_string = True
                    continue
                if ch in '{[':
                    stack.append(ch)
                elif ch in '}]':
                    if not stack:
                        # Unexpected close, stop
                        break
                    open_ch = stack.pop()
                    if (open_ch == '{' and ch != '}') or (open_ch == '[' and ch != ']'):
                        # Mismatched, stop
                        break
                    if not stack:
                        last_complete_end = i
                elif ch == ',' and stack:
                    # Safe comma position - could truncate here if string breaks after
                    last_safe_comma = i
        
        if last_complete_end is not None:
            return text[start_idx:last_complete_end+1]
        
        # If no complete end but we have a safe comma, try truncating at last safe comma
        # and closing remaining braces
        if last_safe_comma and stack:
            truncated = text[start_idx:last_safe_comma]
            # Try to close remaining braces
            for bracket in reversed(stack):
                if bracket == '{':
                    truncated += '}'
                elif bracket == '[':
                    truncated += ']'
            try:
                # Test if this parses
                json.loads(truncated)
                return truncated
            except:
                pass
        
        return None

    def _extract_objects_from_array(self, text: str) -> List[Dict[str, Any]]:
        """Extract complete JSON objects from an array-like text, ignoring incomplete tail."""
        results: List[Dict[str, Any]] = []
        # Find first array bracket
        start = text.find('[')
        if start == -1:
            # Try to treat as sequence of objects without brackets
            start = text.find('{')
            if start == -1:
                return results
        i = start
        in_string = False
        escape = False
        depth = 0
        obj_start = None
        while i < len(text):
            ch = text[i]
            if in_string:
                if escape:
                    escape = False
                elif ch == '\\':
                    escape = True
                elif ch == '"':
                    in_string = False
            else:
                if ch == '"':
                    in_string = True
                elif ch == '{':
                    if depth == 0:
                        obj_start = i
                    depth += 1
                elif ch == '}':
                    if depth > 0:
                        depth -= 1
                        if depth == 0 and obj_start is not None:
                            obj_text = text[obj_start:i+1]
                            try:
                                obj = json.loads(obj_text)
                                results.append(obj)
                            except Exception:
                                pass
                            obj_start = None
                # If array end reached and we're not in a string, we can stop
                elif ch == ']':
                    if depth == 0:
                        break
            i += 1
        return results
    
    def generate_test_scenarios(
        self,
        prompt: str,
        max_retries: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Generate test scenarios using Gemini
        
        Args:
            prompt: Complete prompt for test scenario generation
            max_retries: Maximum retry attempts
            
        Returns:
            List of test scenario dictionaries
        """
        logger.info("Generating test scenarios")
        
        result = self.generate_content(
            prompt=prompt,
            max_retries=max_retries,
            parse_json=True
        )
        
        # Handle different response formats
        if 'error' in result:
            logger.error("Error in test scenario generation")
            # Try one more time with reduced output tokens if truncation suspected
            if 'Unterminated string' in result.get('parse_error', ''):
                logger.warning("Retrying with reduced output tokens due to truncation...")
                original_max_tokens = self.generation_config.max_output_tokens
                self.generation_config.max_output_tokens = 4096
                result = self.generate_content(
                    prompt=prompt + "\n\nIMPORTANT: Keep responses concise. Generate 5-8 scenarios only.",
                    max_retries=1,
                    parse_json=True
                )
                self.generation_config.max_output_tokens = original_max_tokens
                if 'error' not in result:
                    logger.info("Retry with reduced tokens succeeded")
        
        if 'error' in result:
            return []
        
        # Response might be array or object with test_scenarios key
        if isinstance(result, list):
            return result
        elif 'test_scenarios' in result:
            return result['test_scenarios']
        else:
            logger.warning("Unexpected response format for test scenarios")
            return []
    
    def generate_impact_analysis(
        self,
        prompt: str,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Generate impact analysis using Gemini
        
        Args:
            prompt: Complete prompt for impact analysis
            max_retries: Maximum retry attempts
            
        Returns:
            Impact analysis dictionary
        """
        logger.info("Generating impact analysis")
        
        result = self.generate_content(
            prompt=prompt,
            max_retries=max_retries,
            parse_json=True
        )
        
        # Handle different response formats
        if 'error' in result:
            logger.error("Error in impact analysis generation")
            # Try one more time with reduced output tokens if truncation suspected
            if 'Unterminated string' in result.get('parse_error', ''):
                logger.warning("Retrying impact analysis with reduced output tokens...")
                original_max_tokens = self.generation_config.max_output_tokens
                self.generation_config.max_output_tokens = 4096
                result = self.generate_content(
                    prompt=prompt + "\n\nIMPORTANT: Keep analysis concise and focused on top 3-5 changes only.",
                    max_retries=1,
                    parse_json=True
                )
                self.generation_config.max_output_tokens = original_max_tokens
                if 'error' not in result:
                    logger.info("Retry with reduced tokens succeeded")
        
        if 'error' in result:
            return {}
        
        # Response might have impact_analysis key or be the analysis itself
        if 'impact_analysis' in result:
            return result['impact_analysis']
        else:
            return result
    
    def generate_combined(
        self,
        prompt: str,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Generate both test scenarios and impact analysis in one call
        
        Args:
            prompt: Complete combined prompt
            max_retries: Maximum retry attempts
            
        Returns:
            Dictionary with both test_scenarios and impact_analysis
        """
        logger.info("Generating combined output (test scenarios + impact analysis)")
        
        result = self.generate_content(
            prompt=prompt,
            max_retries=max_retries,
            parse_json=True
        )
        
        # Handle salvage returning a list instead of dict
        if isinstance(result, list):
            logger.warning("Salvage returned a list; wrapping in dict structure")
            result = {
                'test_scenarios': result,
                'impact_analysis': {}
            }
        
        # Validate response structure
        if 'error' in result:
            logger.error("Error in combined generation")
            return {
                'test_scenarios': [],
                'impact_analysis': {},
                'error': result.get('error')
            }
        
        # Ensure both keys exist
        if 'test_scenarios' not in result:
            result['test_scenarios'] = []
        if 'impact_analysis' not in result:
            result['impact_analysis'] = {}
        
        return result

    def generate_it_impact_analysis(
        self,
        prompt: str,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Generate IT-focused impact analysis using Gemini.

        Returns a dict with keys `it_impact_analysis` (list) and `overall_it_assessment` (dict),
        or an error structure when generation/parsing fails.
        """
        logger.info("Generating IT impact analysis with Gemini")
        result = self.generate_content(
            prompt=prompt,
            max_retries=max_retries,
            parse_json=True
        )

        if isinstance(result, dict) and 'error' in result:
            logger.error("Error in IT impact generation")
            return {
                'error': result.get('error'),
                'raw_response': result.get('raw_response'),
                'it_impact_analysis': [],
                'overall_it_assessment': {}
            }

        # Normalize result
        it_impacts = []
        overall = {}

        if isinstance(result, list):
            it_impacts = result
        elif isinstance(result, dict):
            # Prefer explicit key
            it_impacts = result.get('it_impact_analysis') or result.get('it_impacts') or result.get('impact_analysis') or []
            overall = result.get('overall_it_assessment') or result.get('overall_assessment') or {}

        # Ensure list/dict types
        if not isinstance(it_impacts, list):
            it_impacts = [it_impacts]
        if not isinstance(overall, dict):
            overall = {}

        return {
            'it_impact_analysis': it_impacts,
            'overall_it_assessment': overall
        }
    
    def generate_it_impact_analysis(
        self,
        prompt: str,
        max_retries: int = 3
    ) -> Dict[str, Any]:
        """
        Generate IT-focused impact analysis using Gemini
        
        Args:
            prompt: Complete prompt for IT impact analysis
            max_retries: Maximum retry attempts
            
        Returns:
            IT impact analysis dictionary
        """
        logger.info("Generating IT impact analysis")
        
        result = self.generate_content(
            prompt=prompt,
            max_retries=max_retries,
            parse_json=True
        )
        
        # Handle different response formats
        if 'error' in result:
            logger.error("Error in IT impact analysis generation")
            # Try one more time with reduced output tokens if truncation suspected
            if 'Unterminated string' in result.get('parse_error', ''):
                logger.warning("Retrying IT impact analysis with reduced output tokens...")
                original_max_tokens = self.generation_config.max_output_tokens
                self.generation_config.max_output_tokens = 4096
                result = self.generate_content(
                    prompt=prompt + "\n\nIMPORTANT: Keep analysis concise and focused on top 3-5 IT impacts only.",
                    max_retries=1,
                    parse_json=True
                )
                self.generation_config.max_output_tokens = original_max_tokens
                if 'error' not in result:
                    logger.info("Retry with reduced tokens succeeded")
        
        if 'error' in result:
            return {}
        
        # Response might have it_impact_analysis key or be the analysis itself
        if 'it_impact_analysis' in result:
            return result
        else:
            return {'it_impact_analysis': result}

    def count_tokens(self, text: str) -> int:
        """
        Estimate token count for text
        
        Args:
            text: Input text
            
        Returns:
            Approximate token count
        """
        # Rough estimation: 1 token ≈ 4 characters
        return len(text) // 4
    
    def validate_prompt_length(self, prompt: str) -> bool:
        """
        Validate that prompt is within acceptable length
        
        Args:
            prompt: Input prompt
            
        Returns:
            True if valid, False if too long
        """
        token_count = self.count_tokens(prompt)
        max_input_tokens = 30000  # Gemini 1.5 Pro supports up to 2M tokens
        
        if token_count > max_input_tokens:
            logger.warning(
                f"Prompt too long: {token_count} tokens (max: {max_input_tokens})"
            )
            return False
        
        logger.debug(f"Prompt token count: {token_count}")
        return True
