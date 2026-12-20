import React, { useState } from "react";
import "../styles/Header.css";

interface HeaderProps {
  onNavigate: (page: string) => void;
}

const Header: React.FC<HeaderProps> = ({ onNavigate }) => {
  const [activeLink, setActiveLink] = useState("home");

  const handleNavigation = (page: string) => {
    setActiveLink(page);
    onNavigate(page);
  };

  return (
    <header className="header">
      <button 
        className="logo" 
        onClick={() => handleNavigation("home")}
        aria-label="Navigate to home"
      >
        Build<span>This</span>Next
      </button>
      <nav className="nav">
        <ul className="nav-links">
          <li>
            <button
              onClick={() => handleNavigation("home")}
              className={`nav-button ${activeLink === "home" ? "active" : ""}`}
              aria-label="Navigate to home"
            >
              Home
            </button>
          </li>
          <li>
            <button
              onClick={() => handleNavigation("about")}
              className={`nav-button ${activeLink === "about" ? "active" : ""}`}
              aria-label="Navigate to about"
            >
              About
            </button>
          </li>
          <li>
            <button
              onClick={() => handleNavigation("feedback")}
              className={`nav-button ${activeLink === "feedback" ? "active" : ""}`}
              aria-label="Navigate to feedback"
            >
              Feedback
            </button>
          </li>
        </ul>
      </nav>
      <div className="contribute-button-container">
        <button 
          className="contribute-button"
          onClick={() => handleNavigation("contribute")}
          aria-label="Navigate to contribute page"
        >
          <span className="contribute-text">Contribute your idea</span>
          <span className="contribute-icon">+</span>
        </button>
      </div>
    </header>
  );
};

export default Header;
