"""Stands in for the unpublished secret_keys.py that adsorb_agent.py imports: keys come from the environment."""
import os

openapi_key = os.environ.get("OPENAI_API_KEY", "")
anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
deepseek_key = os.environ.get("DEEPSEEK_API_KEY", "")
