import React, { useState } from 'react';
import './App.css';
import Header from './components/Header';
import Footer from './components/Footer';
import ProjectForm from './components/ProjectForm';
import ProblemSpaces from './components/ProblemSpaces';
import Feedback from './components/Feedback';

const App: React.FC = () => {
  const [formSubmitted, setFormSubmitted] = useState<boolean>(false);
  const [currentPage, setCurrentPage] = useState<string>('home');
  
  const handleFormSubmit = () => {
    setFormSubmitted(true);
  };

  const renderContent = () => {
    switch (currentPage) {
      case 'feedback':
        return <Feedback />;
      case 'home':
      default:
        return (
          <>
            <div className="hero-section">
              <h1>Get started on your next groundbreaking STEM project!</h1>
              <p>
                BuildThisNext helps developers and innovators discover tailored project ideas based on their skills,
                interests, and constraints. Simply input your preferences, explore dynamic problem spaces, and turn
                ideas into reality. No predefined solutions—just structured challenges designed to inspire creativity.
                Ready to innovate? Let's build something amazing!
              </p>
              <button className="primary-button">
                Start Now <span className="arrow-down">↓</span>
              </button>
            </div>
            
            {!formSubmitted ? (
              <ProjectForm onSubmit={handleFormSubmit} />
            ) : (
              <ProblemSpaces />
            )}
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
      <Footer />
    </div>
  );
};

export default App;