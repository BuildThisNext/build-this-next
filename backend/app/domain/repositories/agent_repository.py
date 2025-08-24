"""Agent repository interfaces."""
from abc import ABC, abstractmethod
from typing import List

from ..entities.agents import (
    AgentInput,
    AgentResult,
    PipelineResult, 
    ProblemIdentificationResult,
    ProblemFieldResult,
    ContentSafetyResult,
    ValueIdentificationResult,
    SolutionTypeResult,
    AgentConfig
)


class BaseAgentRepository(ABC):
    """Base interface for all agent repositories."""
    
    @abstractmethod
    async def process(self, agent_input: AgentInput) -> AgentResult:
        """Process input through the agent and return result."""
        ...
    
    @abstractmethod
    def get_config(self) -> AgentConfig:
        """Get the current agent configuration."""
        ...
    
    @abstractmethod
    def update_config(self, config: AgentConfig) -> None:
        """Update the agent configuration."""
        ...


class ProblemIdentificationAgentRepository(BaseAgentRepository):
    """Repository interface for problem identification agent."""
    
    @abstractmethod
    async def identify_problem(
        self, 
        agent_input: AgentInput
    ) -> ProblemIdentificationResult:
        """
        Identify problems, pain points, and requirements from news article.
        
        Args:
            agent_input: Contains news article and context
            
        Returns:
            ProblemIdentificationResult with identified problems and requirements
        """
        ...


class ProblemFieldAgentRepository(BaseAgentRepository):
    """Repository interface for problem field identification agent."""
    
    @abstractmethod
    async def identify_field(
        self, 
        agent_input: AgentInput
    ) -> ProblemFieldResult:
        """
        Identify the field, industry, and technology stack for the problem.
        
        Args:
            agent_input: Contains news article and previous agent results
            
        Returns:
            ProblemFieldResult with field classification and technology stack
        """
        ...


class ContentSafetyAgentRepository(BaseAgentRepository):
    """Repository interface for content safety evaluation agent."""
    
    @abstractmethod
    async def evaluate_safety(
        self, 
        agent_input: AgentInput
    ) -> ContentSafetyResult:
        """
        Evaluate content safety and appropriateness.
        
        Args:
            agent_input: Contains news article and previous agent results
            
        Returns:
            ContentSafetyResult with safety assessment and recommendations
        """
        ...


class ValueIdentificationAgentRepository(BaseAgentRepository):
    """Repository interface for value identification agent."""
    
    @abstractmethod
    async def assess_value(
        self, 
        agent_input: AgentInput
    ) -> ValueIdentificationResult:
        """
        Assess the business and social value of the identified problem.
        
        Args:
            agent_input: Contains news article and previous agent results
            
        Returns:
            ValueIdentificationResult with value score and detailed assessment
        """
        ...


class SolutionTypeAgentRepository(BaseAgentRepository):
    """Repository interface for solution type identification agent."""
    
    @abstractmethod
    async def identify_solution_type(
        self, 
        agent_input: AgentInput
    ) -> SolutionTypeResult:
        """
        Identify the most appropriate solution type for the problem.
        
        Args:
            agent_input: Contains news article and previous agent results
            
        Returns:
            SolutionTypeResult with recommended solution types and requirements
        """
        ...


class AgentPipelineRepository(ABC):
    """Repository interface for agent pipeline orchestration."""
    
    @abstractmethod
    async def process_article(
        self, 
        agent_input: AgentInput
    ) -> PipelineResult: 
        """
        Process a single article through the entire agent pipeline.
        
        Args:
            agent_input: Input data for pipeline processing
            
        Returns:
            PipelineResult after all agents have processed
        """
        ...
    
    @abstractmethod
    async def process_batch(
        self, 
        batch_inputs: List[AgentInput]  
    ) -> List[PipelineResult]:
        """
        Process a batch of articles through the agent pipeline.
        
        Args:
            batch_inputs: List of input data for batch processing
            
        Returns:
            List of PipelineResults for each article in the batch
        """
        ...
    
    @abstractmethod
    def get_pipeline_config(self) -> dict[str, AgentConfig]:
        """Get configuration for all agents in the pipeline."""
        ...
    
    @abstractmethod
    def update_agent_config(
        self, 
        agent_type: str, 
        config: AgentConfig
    ) -> None:
        """Update configuration for a specific agent."""
        ...