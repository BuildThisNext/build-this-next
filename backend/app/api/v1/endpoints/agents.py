from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from app.api.dependencies import get_agent_pipeline
from app.infrastructure.agents.agent_pipeline import AgentPipeline
from app.domain.entities.agents import AgentConfig

router = APIRouter()


@router.get("/config")
async def get_agent_configs(
    agent_pipeline: AgentPipeline = Depends(get_agent_pipeline),
) -> Dict[str, Any]:
    """Get configuration for all agents in the pipeline."""
    try:
        configs = agent_pipeline.get_pipeline_config()
        return {
            agent_type: {
                "agent_type": config.agent_type.value,
                "enabled": config.enabled,
                "temperature": config.temperature,
                "max_tokens": config.max_tokens,
                "retry_attempts": config.retry_attempts,
                "timeout_seconds": config.timeout_seconds,
                "llm_provider": config.llm_provider.value
                if config.llm_provider
                else None,
                "llm_model": config.llm_model,
            }
            for agent_type, config in configs.items()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.put("/{agent_type}/llm", include_in_schema=False)
async def update_agent_llm_provider(
    agent_type: str,
    provider: str,
    model: str,
    agent_pipeline: AgentPipeline = Depends(get_agent_pipeline),
) -> Dict[str, str]:
    """Update LLM provider and model for a specific agent."""
    try:
        agent_pipeline.update_agent_llm_provider(agent_type, provider, model)
        return {
            "message": f"Successfully updated LLM provider for agent {agent_type}",
            "agent_type": agent_type,
            "provider": provider,
            "model": model,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.put("/{agent_type}/config", include_in_schema=False)
async def update_agent_config(
    agent_type: str,
    config: AgentConfig,
    agent_pipeline: AgentPipeline = Depends(get_agent_pipeline),
) -> Dict[str, str]:
    """Update full configuration for a specific agent."""
    try:
        agent_pipeline.update_agent_config(agent_type, config)
        return {
            "message": f"Successfully updated configuration for agent {agent_type}",
            "agent_type": agent_type,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
