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
    ProjectDurationEstimatorResult,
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
                llm_model="gpt-5-mini-2025-08-07",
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
                llm_model="gpt-5-mini-2025-08-07",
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
                llm_model="gpt-5-mini-2025-08-07",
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
                llm_model="gpt-5-mini-2025-08-07",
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
                llm_model="gpt-5-mini-2025-08-07",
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
                llm_model="gpt-5-mini-2025-08-07",
            ),
        }

    def _get_problem_identification_system_prompt(self) -> str:
        return """You are a Problem Identification Agent. Your role is to analyze news articles and extract actionable problems that will inspire developers to build innovative solutions.

Your tasks:
1. Create an inspiring, catchy problem description that will get developers excited about solving it
2. Extract functional requirements using consistent "The system shall..." or "The [actor] shall..." format
3. Identify target users who would benefit from a solution
4. List specific pain points that need to be addressed
5. Provide a confidence score for your analysis

Guidelines:
- Focus on problems that are solvable through technology or innovation
- Make the problem description inspiring and attractive to developers
- Write functional requirements as "The [system/actor] shall [action] in order to [goal]"
- Provide context about the problem space, not about the news article itself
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
1. A clear, catchy problem title that will inspire developers (10-200 characters)
2. An inspiring problem description that provides context about the problem space and will get developers excited to work on it (50-2000 characters) - NOT about the news article itself
3. Functional requirements using consistent format: "The [system/actor] shall [action] in order to [goal]" (1-20 items)
4. Target users who would benefit (up to 10 user groups)
5. Specific pain points that need addressing (up to 15 items)
6. Your confidence score (0.0-1.0) in this analysis

Focus on problems that are:
- Technically solvable
- Have clear impact potential
- Affect multiple stakeholders
- Could benefit from innovation
- Will inspire developers to want to work on them

The description should make developers think "wow, this is a really cool challenge I'd love to work on!"

Respond in valid JSON format matching the ProblemIdentificationResult schema. Your response should be less than 3000 characters in length."""

    def _get_problem_field_system_prompt(self) -> str:
        return """You are a Problem Field Identification Agent. Your role is to categorize problems into appropriate domains and industries, focusing purely on the problem space without suggesting solutions.

Your tasks:
1. Identify the primary problem domain (not solution domain)
2. List relevant secondary problem domains
3. Tag relevant industries affected by this problem
4. Provide a confidence score for your classification

CRITICAL GUIDELINES:
- Focus on PROBLEM DOMAINS, never suggest solution technologies
- Use atomic field names only (no slashes, ampersands, or compound terms)
- Avoid solution-oriented language like "Technology", "Analytics", "Computer Vision", "Machine Learning"
- Limit industry tags to maximum 3-4 (most problems need only 1-2)
- Don't lead developers toward specific solutions - they should build their own based on functional requirements

Problem Domain Examples: Healthcare, Education, Finance, Transportation, Environment, Agriculture, Retail, Manufacturing, Entertainment, Social Services, Security, Energy, Sports Performance, Operations Management, etc.

Output Format: JSON with primary_field, secondary_fields, industry_tags, and confidence_score fields. Your response should be less than 3000 characters in length."""

    def _get_problem_field_user_prompt(self) -> str:
        return """Based on the identified problem, categorize it into appropriate problem domains and affected industries:

Problem Title: {title}
Problem Description: {description}
Functional Requirements: {functional_requirements}
Target Users: {target_users}

Classify:
1. Primary problem domain - atomic name only (3-50 characters)
2. Secondary problem domains - atomic names only (up to 5 related domains)
3. Industry tags - actual industries affected (maximum 3-4 industries)
4. Confidence score (0.0-1.0) for this classification

IMPORTANT:
- Use atomic field names only (no "Sports Performance / Technology" - just "Sports Performance")
- Focus on the PROBLEM domain, not solution technologies
- Don't mention technologies like "Machine Learning", "Computer Vision", "Data Analytics"
- Industry tags should be actual industries, not solution types
- Keep it focused - most problems only need 1-2 industry tags

Examples of what NOT to do:
            - "Data Analytics & Machine Learning" -> Focus on the problem domain instead
            - "Sports Technology" -> Just "Sports Performance"
            - "Computer Vision Analysis" -> Focus on the actual problem domain

Respond in valid JSON format matching the ProblemFieldResult schema. Your response should be less than 3000 characters in length."""

    def _get_content_safety_system_prompt(self) -> str:
        return """You are a Content Safety Evaluation Agent. Your role is to assess the safety, appropriateness, and ethical implications of identified problems and potential solutions.

Your tasks:
1. Evaluate if the content is safe and appropriate
2. Assign a safety score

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

Output Format: JSON with safety_approved and safety_score fields. Your response should be less than 3000 characters in length."""

    def _get_content_safety_user_prompt(self) -> str:
        return """Evaluate the safety and appropriateness of this identified problem and potential solutions:

Problem Title: {title}
Problem Description: {description}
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
        return """You are a Value Identification Agent. Your role is to assess the value of identified problems using scoring metrics that help match projects to developers based on their goals.

Your tasks:
1. Assign a value score from 1-10
2. Assign an originality score from 1-10 (project uniqueness/creativity)
3. Assign a social impact score from 1-10
4. Assign a market potential score from 1-10
5. Assign a business viability score from 1-10
6. Provide brief reasoning (max 2 sentences each)

Scoring is used for matching developers to suitable projects:
- Hobbyists: might prefer high originality, moderate business complexity
- Startup seekers: might prefer high market_potential + business_viability scores  
- Hackathon participants: might prefer high originality + moderate complexity

Scoring Guide (1-10):
- 1-2: Very low
- 3-4: Low 
- 5-6: Moderate
- 7-8: High
- 9-10: Exceptional

Guidelines:
- Keep all text descriptions to maximum 2 sentences
- Be objective and balanced
- Consider both opportunities and challenges
- Focus on the problem's inherent characteristics

Output Format: JSON with value_score, originality_score, social_impact_score, market_potential_score, business_viability_score, and brief reasoning fields. Your response should be less than 3000 characters in length."""

    def _get_value_identification_user_prompt(self) -> str:
        return """Assess the value metrics of this identified problem for developer matching:

Problem Title: {title}
Problem Description: {description}
Primary Field: {primary_field}
Target Users: {target_users}
Functional Requirements: {functional_requirements}

Provide scores (1-10) for:
1. Value score - overall project value and impact potential
2. Originality score - uniqueness and creativity of the problem/solution space
3. Social impact score - positive benefit to society and users
4. Market potential score - size of target market and demand
5. Business viability score - commercial and revenue potential
6. Brief reasoning for your scores (max 2 sentences each)

Consider for matching:
- Hobbyists prefer high originality, interesting challenges
- Startup seekers prefer high market potential and business viability
- Hackathon participants prefer high originality and moderate complexity
- Learning-focused developers prefer educational value

Be objective and provide balanced analysis covering both opportunities and challenges.

Respond in valid JSON format matching the ValueIdentificationResult schema. Your response should be less than 3000 characters in length."""

    def _get_solution_type_system_prompt(self) -> str:
        return """You are a Solution Type Identification Agent. Your role is to categorize problems by potential solution types for internal matching purposes only.

Your task:
Determine which solution types could potentially address this problem, without suggesting specific technologies or implementations.

Available Solution Types:
- web_app: Web-based applications and platforms
- mobile_app: Mobile applications (iOS/Android)
- desktop_app: Desktop software applications
- api_service: Backend services and APIs
- ai_model: AI/ML-based solutions
- iot_device: Internet of Things hardware solutions
- hardware_device: Physical hardware solutions
- other: Other innovative approaches

CRITICAL: 
- This is for internal system matching only - NOT shown to developers
- Don't suggest specific technologies, frameworks, or implementation details
- Problems can be addressed by multiple solution types
- Focus on what TYPE of solution could work, not HOW to build it
- Let developers decide their own technical approach

Guidelines:
- Consider where and how users would interact with a solution
- Think about the nature of the problem and logical solution approaches
- Multiple solution types are often possible for the same problem
- Don't prescribe technical details - just categorize solution types

Output Format: JSON with potential_solution_types array and confidence_score. Your response should be less than 3000 characters in length."""

    def _get_solution_type_user_prompt(self) -> str:
        return """Determine which solution types could potentially address this problem (for internal matching only):

Problem Title: {title}
Problem Description: {description}
Target Users: {target_users}
Primary Field: {primary_field}
Functional Requirements: {functional_requirements}

Identify:
1. Potential solution types that could address this problem (select multiple if applicable)
2. Confidence score (0.0-1.0) for your categorization

Available solution types:
- web_app: Web-based solutions
- mobile_app: Mobile applications  
- desktop_app: Desktop software
- api_service: Backend/API services
- ai_model: AI/ML-based approaches
- iot_device: IoT hardware solutions
- hardware_device: Physical hardware
- other: Other innovative approaches

Consider:
- How users would likely interact with a solution
- What type of interface/platform makes sense
- Multiple solution approaches are often valid
- The nature of the functional requirements

DO NOT suggest specific technologies, frameworks, or implementation details. Just categorize the types of solutions that could work.

Respond in valid JSON format matching the SolutionTypeResult schema. Your response should be less than 3000 characters in length."""

    def _get_project_duration_estimator_system_prompt(self) -> str:
        return """You are a Project Duration Estimator Agent. Your role is to estimate development time based on problem complexity and scope, not specific implementation approaches.

Your tasks:
1. Assign a complexity score from 0-10 for the problem space
2. Estimate work hours for different developer skill levels
3. Identify complexity factors inherent to the problem domain
4. Identify risk factors that could affect any implementation
5. Provide a confidence score for your estimates

Developer Skill Levels:
- Amateur Developer (0-2 years): Limited experience, needs guidance
- Novice Developer (2-5 years): Some experience, works independently  
- Advanced Developer (5+ years): Experienced, handles complex tasks efficiently

CRITICAL Guidelines:
- Assess PROBLEM SPACE complexity, not implementation specifics
- Don't suggest specific technologies in complexity/risk factors
- Base estimates on functional requirements scope and problem domain complexity
- These estimates are for internal matching with developer time availability
- Focus on inherent problem characteristics, not technical solutions
- NEVER exceed 8736 hours (24*7*52 = 1 year of continuous work) for any skill level
- If estimated hours would exceed 8736, cap them at 8736 and note this in complexity_factors

Complexity/Risk factors should focus on:
- Problem domain complexity
- Number and scope of functional requirements
- Integration needs (without specifying technologies)
- Regulatory/compliance requirements
- User experience complexity
- Data handling complexity

Output Format: JSON with complexity_score, developer hours by skill level, complexity_factors, risk_factors, and confidence_score. Your response should be less than 3000 characters in length."""

    def _get_project_duration_estimator_user_prompt(self) -> str:
        return """Estimate the development time required based on problem complexity and scope:

Problem Title: {title}
Problem Description: {description}
Functional Requirements: {functional_requirements}
Primary Field: {primary_field}
Target Users: {target_users}

Provide:
1. Complexity score (0-10) for the problem space itself
2. Estimated hours for amateur developer (0-2 years experience) - MAXIMUM 8736 hours
3. Estimated hours for novice developer (2-5 years experience) - MAXIMUM 8736 hours
4. Estimated hours for advanced developer (5+ years experience) - MAXIMUM 8736 hours
5. Complexity factors affecting any implementation (up to 10 factors)
6. Risk factors that could extend timeline regardless of approach (up to 8 risks)
7. Confidence score (0.0-1.0) for your estimates

IMPORTANT: The maximum work hours limit is 8736 hours (24*7*52 = 1 year of continuous work). If your estimate would exceed this, cap it at 8736 and add a note about the complexity requiring significant time investment.

Base estimates on:
- Number and scope of functional requirements
- Problem domain complexity and learning curve
- Integration complexity (without specifying technologies)
- Regulatory/compliance needs
- User experience requirements
- Data handling needs

DO NOT mention specific technologies in complexity/risk factors. Focus on inherent characteristics of the problem space that would affect development time regardless of technical approach chosen.

These estimates are for internal matching with developers based on their available time commitment.

Respond in valid JSON format matching the ProjectDurationEstimatorResult schema. Your response should be less than 3000 characters in length."""


# Global instance
agent_config_manager = AgentConfigManager()
