"""Resolve the existing monorepo packages; do not load integration fixtures."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'services/central-api'), str(ROOT/'data/pipelines/business_performance/src')]

from app.core.config import Settings
# In-memory unit fixtures never obtain configuration from a private .env file.
Settings.model_config['env_file'] = None
