import React from "react";
import "../styles/Footer.css";

interface FooterProps {
  onNavigate: (page: string) => void;
}

const Footer: React.FC<FooterProps> = ({ onNavigate }) => {
  return (
    <footer className="footer">
      <div className="footer-content">
        <div className="footer-brand">
          Build<span>This</span>Next
        </div>
        <ul className="footer-links">
          <li>
            <button className="link-button" onClick={() => onNavigate("about")} aria-label="Navigate to about">
              About
            </button>
          </li>
          <li>
            <button className="link-button" onClick={() => onNavigate("privacy")} aria-label="Navigate to privacy">
              Privacy
            </button>
          </li>
          <li>
            <button className="link-button" onClick={() => onNavigate("contact")} aria-label="Navigate to contact">
              Contact
            </button>
          </li>
        </ul>
        
      </div>
    </footer>
  );
};

export default Footer;
