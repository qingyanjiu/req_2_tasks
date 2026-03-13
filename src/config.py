import yaml
from pathlib import Path
from typing import Optional
from pydantic import BaseModel


class LLMConfig(BaseModel):
    model: str = "gpt-4"
    temperature: float = 0.7
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 8192  # 增加输出token限制


class Config(BaseModel):
    llm: LLMConfig = LLMConfig()
    max_retries: int = 3
    code_output_dir: str = "./output"
    log_level: str = "INFO"


def load_config(config_path: Optional[str] = None) -> Config:
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config.yaml"

    config_file = Path(config_path)
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            return Config(**data) if data else Config()
    return Config()


config = load_config()
