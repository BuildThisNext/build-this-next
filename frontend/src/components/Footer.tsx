import React from "react";
import "../styles/Footer.css";

const Footer: React.FC = () => {
  return (
    <footer className="footer">
      <div className="footer-content">
        <div className="footer-brand">
          Build<span>This</span>Next
        </div>
        <ul className="footer-links">
          <li>
            <a href="#">About</a>
          </li>
          <li>
            <a href="#">Privacy</a>
          </li>
          <li>
            <a href="#">Terms</a>
          </li>
          <li>
            <a href="#">Contact</a>
          </li>
        </ul>
        <div className="footer-social">
          <a href="#" className="social-icon">
            <span>G</span>
          </a>
          <a href="#" className="social-icon">
            <span>T</span>
          </a>
          <a href="#" className="social-icon">
            <span>L</span>
          </a>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
