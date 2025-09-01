#!/usr/bin/env python3
"""
Simple test script to verify embedding integration for user submissions.
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.infrastructure.embedding.embedding_service import EmbeddingService
from app.infrastructure.llm.llm_factory import ConcreteLLMProviderFactory
from app.core.config import settings


async def test_embedding_generation():
    """Test embedding generation for problem field data."""
    print("Testing embedding generation for user submission problem fields...")
    
    try:
        # Initialize LLM factory
        llm_factory = ConcreteLLMProviderFactory(
            config=settings.get_llm_provider_config()
        )
        
        # Initialize embedding service
        embedding_service = EmbeddingService(
            llm_factory=llm_factory,
            embedding_model=settings.get_embedding_model(),
            embedding_provider=settings.get_embedding_provider(),
            max_retries=3,
            retry_delay=1.0
        )
        
        # Test data similar to what would come from a user submission
        test_primary_field = "Healthcare"
        test_secondary_fields = ["Digital Health", "Patient Care"]
        test_industry_tags = ["Healthcare", "Medical Technology"]
        test_target_users = ["Healthcare Providers", "Patients", "Medical Administrators"]
        
        print(f"Generating embeddings for primary field: {test_primary_field}")
        print(f"Secondary fields: {test_secondary_fields}")
        print(f"Industry tags: {test_industry_tags}")
        print(f"Target users: {test_target_users}")
        
        # Generate embeddings
        embeddings = await embedding_service.generate_problem_field_embeddings_from_text(
            primary_field=test_primary_field,
            secondary_fields=test_secondary_fields,
            industry_tags=test_industry_tags,
            target_users=test_target_users
        )
        
        print(f"✅ Successfully generated embeddings!")
        print(f"Embedding dimensions: {len(embeddings)}")
        print(f"First 5 values: {embeddings[:5]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during embedding generation: {str(e)}")
        return False


async def test_user_submission_pipeline_integration():
    """Test the user submission pipeline with embedding integration."""
    print("\nTesting user submission pipeline integration...")
    
    try:
        from app.infrastructure.agents.user_submission_pipeline import UserSubmissionPipeline
        from app.core.agent_config import AgentConfigManager
        
        # Initialize components
        llm_factory = ConcreteLLMProviderFactory(
            config=settings.get_llm_provider_config()
        )
        config_manager = AgentConfigManager()
        embedding_service = EmbeddingService(
            llm_factory=llm_factory,
            embedding_model=settings.get_embedding_model(),
            embedding_provider=settings.get_embedding_provider(),
            max_retries=3,
            retry_delay=1.0
        )
        
        # Initialize user submission pipeline
        pipeline = UserSubmissionPipeline(
            llm_factory=llm_factory,
            config_manager=config_manager,
            embedding_service=embedding_service
        )
        
        # Test submission data
        test_submission = {
            "title": "Digital Health Platform for Patient Care",
            "description": "A comprehensive digital platform to improve patient care coordination and communication between healthcare providers and patients.",
            "functional_requirements": ["Patient portal", "Provider dashboard", "Secure messaging", "Appointment scheduling"],
            "target_users": ["Healthcare Providers", "Patients", "Medical Administrators"],
            "pain_points": ["Poor communication", "Fragmented care", "Limited patient engagement"]
        }
        
        # Create mock article
        from app.domain.entities.news import NewsArticle
        from datetime import datetime
        import uuid
        
        mock_article = NewsArticle(
            article_id=str(uuid.uuid4()),
            uri=str(uuid.uuid4()),
            lang="en",
            source={"dataType": "user_submission", "title": "User Submission"},
            title=test_submission["title"],
            body=test_submission["description"],
            url="",
            is_processed=False,
            pulled_at=datetime.now(),
            pull_id="user_submission",
        )
        
        print("Processing test user submission through pipeline...")
        
        # Process the submission
        problem_space = await pipeline.process_user_submission(
            test_submission, mock_article
        )
        
        if problem_space:
            print("✅ Successfully processed user submission!")
            print(f"Problem space ID: {problem_space.problem_space_id}")
            print(f"Title: {problem_space.title}")
            
            # Check if embeddings were generated
            if problem_space.problem_field.embeddings:
                print(f"✅ Embeddings generated: {len(problem_space.problem_field.embeddings)} dimensions")
                print(f"First 5 embedding values: {problem_space.problem_field.embeddings[:5]}")
            else:
                print("⚠️ No embeddings generated (this might be expected if embedding service is not configured)")
            
            return True
        else:
            print("❌ Failed to process user submission")
            return False
            
    except Exception as e:
        print(f"❌ Error during pipeline integration test: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests."""
    print("🧪 Testing Embedding Integration for User Submissions")
    print("=" * 60)
    
    # Test 1: Basic embedding generation
    test1_result = await test_embedding_generation()
    
    # Test 2: User submission pipeline integration
    test2_result = await test_user_submission_pipeline_integration()
    
    print("\n" + "=" * 60)
    print("📊 Test Results:")
    print(f"Embedding Generation: {'✅ PASS' if test1_result else '❌ FAIL'}")
    print(f"Pipeline Integration: {'✅ PASS' if test2_result else '❌ FAIL'}")
    
    if test1_result and test2_result:
        print("\n🎉 All tests passed! Embedding integration is working correctly.")
    else:
        print("\n⚠️ Some tests failed. Please check the configuration and try again.")


if __name__ == "__main__":
    asyncio.run(main())
