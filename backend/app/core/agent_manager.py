"""Agent manager to handle agent creation and configuration."""
from typing import Dict, Type
from app.domain.entities.agents import (
    AgentType, 
    AgentConfig,
)
from app.infrastructure.agents.base_agent import BaseAgent
from app.infrastructure.agents import (
    ProblemIdentificationAgent,
    ProblemFieldAgent,
    SolutionTypeAgent,
    ValueIdentificationAgent,
    ContentSafetyAgent
)
from app.core.agent_config import agent_config_manager
from app.domain.repositories.llm_repository import LLMRepository


class AgentManager:
    """Manage the lifecycle and configuration of agents."""
    
    def __init__(self, llm_repository: LLMRepository):
        self.llm_repository = llm_repository
        self.agent_configs: Dict[AgentType, AgentConfig] = agent_config_manager.get_all_configs()
        self.agents = self._create_agents()
    
    def _create_agents(self) -> Dict[AgentType, BaseAgent]:
        """Create agent instances based on the configured types."""
        agents = {}
        
        for agent_type, config in self.agent_configs.items():
            agent_class = self._get_agent_class(agent_type)
            if agent_class and config.enabled:
                agents[agent_type] = agent_class(self.llm_repository, config)
        
        return agents
    
    def _get_agent_class(self, agent_type: AgentType) -> Type[BaseAgent] | None:
        """Get the agent class for a given agent type."""
        agent_class_map = {
            AgentType.PROBLEM_IDENTIFICATION: ProblemIdentificationAgent,
            AgentType.PROBLEM_FIELD: ProblemFieldAgent,
            AgentType.SOLUTION_TYPE: SolutionTypeAgent,
            AgentType.VALUE_IDENTIFICATION: ValueIdentificationAgent,
            AgentType.CONTENT_SAFETY: ContentSafetyAgent
        }
        return agent_class_map.get(agent_type)
    
    def get_agent(self, agent_type: AgentType) -> BaseAgent | None:
        """Get an agent instance by type."""
        return self.agents.get(agent_type)
    
    def get_config(self, agent_type: AgentType) -> AgentConfig:
        """Get the configuration for an agent type."""
        return agent_config_manager.get_config(agent_type)
    
    def update_config(self, agent_type: AgentType, config: AgentConfig) -> None:
        """Update the configuration for an agent type."""
        agent_config_manager.update_config(agent_type, config)
        self.agent_configs[agent_type] = config
        
        agent_class = self._get_agent_class(agent_type)
        if agent_class:
            self.agents[agent_type] = agent_class(self.llm_repository, config)
        else:
            raise ValueError(f"Agent type {agent_type} not found in configuration")