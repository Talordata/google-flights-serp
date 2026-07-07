from pydantic import ConfigDict, Field
from pydantic_settings import BaseSettings


DEFAULT_SERP_ENDPOINT = "https://serpapi.talordata.net/serp/v1/request"


class TalorDataSerpSettings(BaseSettings):
    model_config = ConfigDict(env_prefix="TALORDATA_", extra="ignore")

    serp_endpoint: str = DEFAULT_SERP_ENDPOINT
    serp_api_token: str = Field(default="")
    serp_timeout_seconds: float = 30.0


talordata_serp_settings = TalorDataSerpSettings()
