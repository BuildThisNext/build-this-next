import React from "react";
import "../styles/Header.css";

interface HeaderProps {
  onNavigate: (page: string) => void;
}

const Header: React.FC<HeaderProps> = ({ onNavigate }) => {
  return (
    <header className="header">
      <nav className="nav">
        <ul className="nav-links">
          <li>
            <a href="#" onClick={() => onNavigate("home")}>
              Home
            </a>
          </li>
          <li>
            <a href="#" onClick={() => onNavigate("about")}>
              About
            </a>
          </li>
          <li>
            <a href="#" onClick={() => onNavigate("feedback")}>
              Feedback
            </a>
          </li>
        </ul>
      </nav>
      <div className="contribute-button-container">
        <button className="contribute-button">Contribute your idea</button>
      </div>
    </header>
  );
};

export default Header;
