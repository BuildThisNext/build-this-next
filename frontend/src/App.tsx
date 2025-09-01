import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import Header from './components/Header';
import Footer from './components/Footer';
import About from './components/About.tsx';
import Privacy from './components/Privacy';
import Contact from './components/Contact.tsx';
import ProjectForm from './components/ProjectForm';
import ProblemSpaces from './components/ProblemSpaces';
import Feedback from './components/Feedback';
import LoadingSpinner from './components/LoadingSpinner';
import UserSubmissionForm from './components/UserSubmissionForm';
import { ProblemSpacesResponse } from './types/api';

const App: React.FC = () => {
  const [formSubmitted, setFormSubmitted] = useState<boolean>(false);
  const [problemSpacesData, setProblemSpacesData] = useState<ProblemSpacesResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [currentPage, setCurrentPage] = useState<string>('home');
  const [isFormVisible, setIsFormVisible] = useState<boolean>(false);
  const projectFormRef = useRef<HTMLDivElement>(null);
  
  const handleFormSubmit = (result: ProblemSpacesResponse) => {
    setProblemSpacesData(result);
    setFormSubmitted(true);
    setIsLoading(false);
  };

  const handleFormStartSubmit = () => {
    setIsLoading(true);
  };

  const handleClaim = (problemSpaceId: string) => {
    if (problemSpacesData) {
      const updatedProblemSpaces = problemSpacesData.problem_spaces.filter(
        space => space.problem_space_id !== problemSpaceId
      );
      setProblemSpacesData({
        ...problemSpacesData,
        problem_spaces: updatedProblemSpaces,
        total_count: updatedProblemSpaces.length
      });
    }
  };

  const scrollToForm = () => {
    projectFormRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    const handleScroll = () => {
      const scrollPosition = window.scrollY;
      const windowHeight = window.innerHeight;
      
      if (scrollPosition > windowHeight * 0.7) {
        setIsFormVisible(true);
      }
    };

    window.addEventListener('scroll', handleScroll);
    
    handleScroll();
    
    return () => {
      window.removeEventListener('scroll', handleScroll);
    };
  }, []);

  const renderFormContent = () => {
    if (!formSubmitted) {
      return (
        <>
          <h2 className="section-title">Tell us your preferences</h2>
          <ProjectForm onSubmit={handleFormSubmit} onStartSubmit={handleFormStartSubmit} />
        </>
      );
    }
    
    if (isLoading) {
      return (
        <div className="loading-container">
          <LoadingSpinner 
            size="large" 
            message="Generating project ideas..." 
          />
        </div>
      );
    }
    
    return (
      <div className="results-section">
        <ProblemSpaces 
          problemSpaces={problemSpacesData?.problem_spaces || []} 
          onClaim={handleClaim}
        />
        <div className="form-actions">
          <button 
            className="secondary-button"
            onClick={() => {
              setFormSubmitted(false);
              setProblemSpacesData(null);
            }}
          >
            Try Different Preferences
          </button>
        </div>
      </div>
    );
  };

  const renderContent = () => {
    switch (currentPage) {
      case 'feedback':
        return <Feedback />;
      case 'contribute':
        return (
          <section className="section">
            <h2 className="section-title">Contribute Your Problem Space</h2>
            <div className="container">
              <p className="section-description">
                Have a great problem idea that developers should tackle? Share it with our community! 
                Our AI will analyze your submission for content safety and value, then add it to our 
                curated problem spaces for developers to discover.
              </p>
              <UserSubmissionForm />
            </div>
          </section>
        );
      case 'about':
        return (
          <section className="section">
            <div className="container">
              <About />
            </div>
          </section>
        );
      case 'privacy':
        return (
          <section className="section">
            <div className="container">
              <Privacy />
            </div>
          </section>
        );
      case 'contact':
        return (
          <section className="section">
            <div className="container">
              <Contact />
            </div>
          </section>
        );
      case 'home':
      default:
        return (
          <>
            <div className="hero-section">
              <div className="bg-grid"></div>
              <div className="hero-decoration decoration-1"></div>
              <div className="hero-decoration decoration-2"></div>
              <div className="hero-decoration decoration-3"></div>
              
              <div className="hero-content">
                <h1>Great products start with great problems.</h1>
                <p>
                  Too many developers jump straight to "Should I use React or Vue?" without asking "What problem am I solving?" We flip that script. Get matched with meaningful challenges based on your goals and constraints. The problem space is curated—the solution is entirely yours to imagine and build.
                </p>
                <p><b>Ready to innovate? Let's build something amazing!</b>
                </p>
                <button className="primary-button" onClick={scrollToForm}>
                  Start Now <span className="arrow-down">↓</span>
                </button>
              </div>
            </div>
            
            <div 
              ref={projectFormRef} 
              className={`content-section ${isFormVisible ? 'visible' : ''}`}
            >
              {renderFormContent()}
            </div>
          </>
        );
    }
  };
  
  return (
    <div className="app">
      <Header onNavigate={setCurrentPage} />
      <main className="main-content">
        {renderContent()}
      </main>
      <Footer onNavigate={setCurrentPage} />
    </div>
  );
};

export default App;