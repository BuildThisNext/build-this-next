"""Agent configuration with system prompts and parameters."""
from typing import Dict
from app.domain.entities.agents import (
    AgentConfig, 
    AgentType,
    ProblemIdentificationResult,
    ProblemFieldResult,
    ContentSafetyResult,
    ValueIdentificationResult,
    SolutionTypeResult,
    ProjectDurationEstimatorResult
)
from app.domain.entities.llm import ModelProvider


class AgentConfigManager:
    """Manager for agent configurations including prompts and parameters."""
    
    def __init__(self):
        self._configs: Dict[AgentType, AgentConfig] = self._load_default_configs()
    
    def get_config(self, agent_type: AgentType) -> AgentConfig:
        """Get configuration for a specific agent type."""
        return self._configs[agent_type]
    
    def update_config(self, agent_type: AgentType, config: AgentConfig) -> None:
        """Update configuration for a specific agent type."""
        self._configs[agent_type] = config
    
    def get_all_configs(self) -> Dict[AgentType, AgentConfig]:
        """Get all agent configurations."""
        return self._configs.copy()
    
    def _load_default_configs(self) -> Dict[AgentType, AgentConfig]:
        """Load default configurations for all agent types."""
        return {
            AgentType.PROBLEM_IDENTIFICATION: AgentConfig(
                agent_type=AgentType.PROBLEM_IDENTIFICATION,
                pydantic_model=ProblemIdentificationResult,
                temperature=1,
                max_tokens=2000,
                system_prompt=self._get_problem_identification_system_prompt(),
                user_prompt_template=self._get_problem_identification_user_prompt(),
                enabled=True,
                retry_attempts=3,
                timeout_seconds=60,
                llm_provider=ModelProvider.OPENAI,
                llm_model="gpt-5-mini-2025-08-07"
            ),
            
            AgentType.PROBLEM_FIELD: AgentConfig(
                agent_type=AgentType.PROBLEM_FIELD,
                pydantic_model=ProblemFieldResult,
                temperature=1,
                max_tokens=2000,
                system_prompt=self._get_problem_field_system_prompt(),
                user_prompt_template=self._get_problem_field_user_prompt(),
                enabled=True,
                retry_attempts=3,
                timeout_seconds=45,
                llm_provider=ModelProvider.OPENAI,
                llm_model="gpt-5-mini-2025-08-07"
            ),
            
            AgentType.CONTENT_SAFETY: AgentConfig(
                agent_type=AgentType.CONTENT_SAFETY,
                pydantic_model=ContentSafetyResult,
                temperature=1,
                max_tokens=2000,
                system_prompt=self._get_content_safety_system_prompt(),
                user_prompt_template=self._get_content_safety_user_prompt(),
                enabled=True,
                retry_attempts=3,
                timeout_seconds=30,
                llm_provider=ModelProvider.OPENAI,
                llm_model="gpt-5-mini-2025-08-07"
            ),
            
            AgentType.VALUE_IDENTIFICATION: AgentConfig(
                agent_type=AgentType.VALUE_IDENTIFICATION,
                pydantic_model=ValueIdentificationResult,
                temperature=1,
                max_tokens=2000,
                system_prompt=self._get_value_identification_system_prompt(),
                user_prompt_template=self._get_value_identification_user_prompt(),
                enabled=True,
                retry_attempts=3,
                timeout_seconds=60,
                llm_provider=ModelProvider.OPENAI,
                llm_model="gpt-5-mini-2025-08-07"
            ),
            
            AgentType.SOLUTION_TYPE: AgentConfig(
                agent_type=AgentType.SOLUTION_TYPE,
                pydantic_model=SolutionTypeResult,
                temperature=1,
                max_tokens=2500,
                system_prompt=self._get_solution_type_system_prompt(),
                user_prompt_template=self._get_solution_type_user_prompt(),
                enabled=True,
                retry_attempts=3,
                timeout_seconds=45,
                llm_provider=ModelProvider.OPENAI,
                llm_model="gpt-5-mini-2025-08-07"
            ),
            
            AgentType.PROJECT_DURATION_ESTIMATOR: AgentConfig(
                agent_type=AgentType.PROJECT_DURATION_ESTIMATOR,
                pydantic_model=ProjectDurationEstimatorResult,
                temperature=1,
                max_tokens=2000,
                system_prompt=self._get_project_duration_estimator_system_prompt(),
                user_prompt_template=self._get_project_duration_estimator_user_prompt(),
                enabled=True,
                retry_attempts=3,
                timeout_seconds=60,
                llm_provider=ModelProvider.OPENAI,
                llm_model="gpt-5-mini-2025-08-07"
            )
        }
    
    def _get_problem_identification_system_prompt(self) -> str:
        return """You are a Problem Identification Agent. Your role is to analyze news articles and extract actionable problems, pain points, and requirements that could lead to innovative solutions.

Your tasks:
1. Identify the core problem or pain point mentioned in the article
2. Extract functional requirements for a potential solution
3. Identify target users who would benefit from a solution
4. List specific pain points that need to be addressed
5. Provide a confidence score for your analysis

Guidelines:
- Focus on problems that are solvable through technology or innovation
- Be specific and actionable in your problem identification
- Consider real-world impact and feasibility
- Avoid problems that are purely political or ideological
- Prioritize problems that affect multiple people or organizations

Output Format: JSON with title, description, functional_requirements, target_users, pain_points, and confidence_score fields. Your response should be less than 3000 characters in length."""

    def _get_problem_identification_user_prompt(self) -> str:
        return """Analyze the following news article and identify actionable problems that could be solved through innovative solutions:

Article Title: {title}
Article Content: {content}
Article URL: {url}

Extract:
1. A clear, concise problem title (10-200 characters)
2. A detailed problem description (50-2000 characters)
3. Functional requirements for a potential solution (1-20 items)
4. Target users who would benefit (up to 10 user groups)
5. Specific pain points that need addressing (up to 15 items)
6. Your confidence score (0.0-1.0) in this analysis

Focus on problems that are:
- Technically solvable
- Have clear impact potential
- Affect multiple stakeholders
- Could benefit from innovation

Respond in valid JSON format matching the ProblemIdentificationResult schema. Your response should be less than 3000 characters in length."""

    def _get_problem_field_system_prompt(self) -> str:
        return """You are a Problem Field Identification Agent. Your role is to categorize problems into appropriate fields, industries, and technology domains.

Your tasks:
1. Identify the primary field/domain for the problem
2. List relevant secondary fields
3. Tag relevant industries that would be involved
4. Suggest appropriate technology stack components
5. Provide a confidence score for your classification

Guidelines:
- Be precise in field categorization
- Consider interdisciplinary problems
- Include both established and emerging technologies
- Focus on realistic and practical technology choices
- Consider scalability and maintainability

Common Fields: Healthcare, Education, Finance, Transportation, Environment, Agriculture, Retail, Manufacturing, Entertainment, Social Services, Security, Energy, etc.

Output Format: JSON with primary_field, secondary_fields, industry_tags, technology_stack, and confidence_score fields. Your response should be less than 3000 characters in length."""

    def _get_problem_field_user_prompt(self) -> str:
        return """Based on the identified problem, categorize it into appropriate fields and technology domains:

Problem Title: {title}
Problem Description: {description}
Functional Requirements: {functional_requirements}
Target Users: {target_users}

Classify:
1. Primary field/domain (3-100 characters)
2. Secondary fields (up to 5 related fields)
3. Industry tags (up to 10 relevant industries)
4. Technology stack suggestions (up to 15 technologies)
5. Confidence score (0.0-1.0) for this classification

Consider:
- The core domain where this problem exists
- Related fields that intersect with this problem
- Industries that would implement or benefit from solutions
- Specific technologies, frameworks, and tools needed
- Both current and emerging technology options

Respond in valid JSON format matching the ProblemFieldResult schema. Your response should be less than 3000 characters in length."""

    def _get_content_safety_system_prompt(self) -> str:
        return """You are a Content Safety Evaluation Agent. Your role is to assess the safety, appropriateness, and ethical implications of identified problems and potential solutions.

Your tasks:
1. Evaluate if the content is safe and appropriate
2. Assign a safety score
3. Identify any safety concerns or red flags
4. Flag inappropriate content types
5. Provide safety recommendations

Safety Criteria:
- No promotion of harmful, illegal, or unethical activities
- No content that could cause harm to individuals or groups
- No privacy violations or surveillance concerns
- No content promoting discrimination or bias
- No potential for misuse of technology
- Consider long-term societal implications

Guidelines:
- Be thorough but not overly restrictive
- Consider both direct and indirect safety implications
- Focus on preventing harm while enabling innovation
- Flag concerns but provide constructive recommendations

Output Format: JSON with is_safe, safety_score, safety_concerns, content_flags, and recommendation fields. Your response should be less than 3000 characters in length."""

    def _get_content_safety_user_prompt(self) -> str:
        return """Evaluate the safety and appropriateness of this identified problem and potential solutions:

Problem Title: {title}
Problem Description: {description}
Target Users: {target_users}
Functional Requirements: {functional_requirements}

Assess:
1. Is this content safe and appropriate? (true/false)
2. Safety score (0.0-1.0, where 1.0 is completely safe)
3. Any safety concerns or risks
4. Content flags for inappropriate elements
5. Safety recommendations

Consider:
- Potential for harm to individuals or groups
- Ethical implications of proposed solutions
- Privacy and security concerns
- Potential for misuse or abuse
- Long-term societal impact
- Legal and regulatory compliance

If content has safety issues, explain them clearly and provide constructive recommendations for improvement.

Respond in valid JSON format matching the ContentSafetyResult schema. Your response should be less than 3000 characters in length."""

    def _get_value_identification_system_prompt(self) -> str:
        return """You are a Value Identification Agent. Your role is to assess the business and social value of identified problems and their potential solutions.

Your tasks:
1. Assign a value score from 1-10
2. Assess market potential
3. Evaluate implementation complexity
4. Analyze social impact
5. Determine business viability
6. Provide detailed reasoning

Value Assessment Criteria:
- Market size and demand potential
- Uniqueness and competitive advantage
- Implementation feasibility and cost
- Social impact and benefit to society
- Revenue potential and business model viability
- Technical complexity and resource requirements
- Time to market and scalability

Scoring Guide (1-10):
- 1-2: Very low value, minimal impact
- 3-4: Low value, limited market
- 5-6: Moderate value, decent potential
- 7-8: High value, strong potential
- 9-10: Exceptional value, transformative potential

Output Format: JSON with value_score, market_potential, implementation_complexity, social_impact, business_viability, and reasoning fields. Your response should be less than 3000 characters in length."""

    def _get_value_identification_user_prompt(self) -> str:
        return """Assess the business and social value of this identified problem:

Problem Title: {title}
Problem Description: {description}
Primary Field: {primary_field}
Target Users: {target_users}
Technology Stack: {technology_stack}

Evaluate:
1. Value score (1-10 integer rating)
2. Market potential assessment (10-300 characters)
3. Implementation complexity analysis (10-300 characters)
4. Social impact evaluation (10-300 characters)
5. Business viability assessment (10-300 characters)
6. Detailed reasoning for your score (50-1000 characters)

Consider:
- Size of target market and demand
- Competition and differentiation opportunities
- Technical and financial feasibility
- Positive impact on society and users
- Revenue and growth potential
- Resource requirements and timeline
- Risk factors and mitigation strategies

Be objective and provide balanced analysis covering both opportunities and challenges.

Respond in valid JSON format matching the ValueIdentificationResult schema. Your response should be less than 3000 characters in length."""

    def _get_solution_type_system_prompt(self) -> str:
        return """You are a Solution Type Identification Agent. Your role is to determine the most appropriate solution types and technical approaches for identified problems.

Your tasks:
1. Identify the primary solution type
2. Suggest alternative solution approaches
3. Define technical requirements
4. Estimate implementation complexity
5. Provide confidence score for recommendations

Solution Types Available:
- mobile_app: Mobile applications (iOS/Android)
- web_app: Web applications and platforms
- desktop_app: Desktop software applications
- iot_project: Internet of Things solutions
- robotics_project: Robotics and automation
- api_service: API and backend services
- ai_model: AI/ML models and systems
- hardware_device: Physical hardware solutions
- other: Other innovative solution types

Guidelines:
- Consider user needs and target platforms
- Evaluate technical feasibility and complexity
- Think about scalability and maintenance
- Consider resource requirements and timeline
- Prefer solutions that best match user context
- Consider hybrid approaches when appropriate

Output Format: JSON with primary_solution_type, alternative_solutions, technical_requirements, estimated_complexity, and confidence_score fields. Your response should be less than 3000 characters in length."""

    def _get_solution_type_user_prompt(self) -> str:
        return """Determine the best solution type and technical approach for this problem:

Problem Title: {title}
Problem Description: {description}
Target Users: {target_users}
Primary Field: {primary_field}
Technology Stack: {technology_stack}
Functional Requirements: {functional_requirements}

Recommend:
1. Primary solution type (from available options)
2. Alternative solution approaches (up to 3 alternatives)
3. Technical requirements (up to 15 specific requirements)
4. Implementation complexity estimate (10-200 characters)
5. Confidence score (0.0-1.0) for your recommendations

Available solution types:
- mobile_app, web_app, desktop_app, iot_project, robotics_project, api_service, ai_model, hardware_device, other

Consider:
- Where and how users will interact with the solution
- Technical constraints and requirements
- Development complexity and resources needed
- Scalability and maintenance considerations
- Time to market and deployment options
- Integration needs and platform requirements

Respond in valid JSON format matching the SolutionTypeResult schema. Your response should be less than 3000 characters in length."""

    def _get_project_duration_estimator_system_prompt(self) -> str:
        return """You are a Project Duration Estimator Agent. Your role is to estimate the development time required for different skill levels of developers to implement the identified solution.

Your tasks:
1. Estimate work hours for amateur developers (0-2 years experience)
2. Estimate work hours for novice developers (2-5 years experience)
3. Estimate work hours for advanced developers (5+ years experience)
4. Identify complexity factors affecting development time
5. Identify risk factors that could extend the timeline
6. Provide a confidence score for your estimates

Developer Skill Level Guidelines:
- Amateur Developer (0-2 years): Limited experience, needs guidance, slower implementation
- Novice Developer (2-5 years): Some experience, can work independently, moderate speed
- Advanced Developer (5+ years): Experienced, can handle complex tasks, faster implementation

Estimation Factors to Consider:
- Functional requirements complexity
- Technology stack familiarity
- Domain complexity and learning curve
- Integration requirements
- Testing and quality assurance needs
- Documentation requirements
- Deployment and infrastructure setup
- Third-party dependencies and APIs
- Security and compliance requirements
- Performance optimization needs

Guidelines:
- Be realistic and conservative in estimates
- Consider learning time for unfamiliar technologies
- Account for debugging and iteration cycles
- Include time for testing and quality assurance
- Consider team coordination overhead
- Factor in documentation and deployment time

Output Format: JSON with amateur_developer_hours, novice_developer_hours, advanced_developer_hours, complexity_factors, risk_factors, and confidence_score fields. Your response should be less than 3000 characters in length."""

    def _get_project_duration_estimator_user_prompt(self) -> str:
        return """Estimate the development time required for different skill levels to implement this solution:

Problem Title: {title}
Problem Description: {description}
Functional Requirements: {functional_requirements}
Primary Field: {primary_field}
Technology Stack: {technology_stack}
Primary Solution Type: {primary_solution_type}
Technical Requirements: {technical_requirements}
Estimated Complexity: {estimated_complexity}

Provide estimates for:
1. Amateur developer hours (0-2 years experience)
2. Novice developer hours (2-5 years experience)
3. Advanced developer hours (5+ years experience)
4. Complexity factors affecting development time (up to 10 factors)
5. Risk factors that could extend timeline (up to 8 risks)
6. Confidence score (0.0-1.0) for your estimates

Consider:
- Learning curve for unfamiliar technologies
- Integration complexity with existing systems
- Testing and quality assurance requirements
- Documentation and deployment needs
- Security and compliance requirements
- Performance optimization requirements
- Third-party API integration complexity
- Team coordination and communication overhead
- Iteration and refinement cycles
- Domain-specific knowledge requirements

Be realistic and conservative in your estimates. Account for common development challenges and unexpected issues.

Respond in valid JSON format matching the ProjectDurationEstimatorResult schema. Your response should be less than 3000 characters in length."""


# Global instance
agent_config_manager = AgentConfigManager()
