import React from "react";
import { FaGithub, FaLinkedin } from 'react-icons/fa';

const Contact: React.FC = () => {
  return (
    <section>
      <h2 className="section-title">Contact</h2>
      <p className="section-description">
        Use the details below to get in touch with the developer.
      </p>

      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h3 style={{ marginBottom: '1rem', fontSize: '1.5rem', color: 'var(--text-color)' }}>Email</h3>
        <p className="section-description">
          General: <a href="mailto:ranawakarasd.21@uom.lk">ranawakarasd.21@uom.lk</a><br />
        </p>
      </div>

      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h3 style={{ marginBottom: '1rem', fontSize: '1.5rem', color: 'var(--text-color)' }}>Social</h3>
        <div className="section-description">
          <a 
            href="https://github.com/sayuni-r" 
            target="_blank" 
            rel="noopener noreferrer"
            aria-label="GitHub profile" 
            style={{ margin: '0 1rem', color: 'var(--text-color)', fontSize: '2rem' }}
          >
            <FaGithub />
          </a>
          <a 
            href="https://www.linkedin.com/in/sayuni-ranawaka" 
            target="_blank" 
            rel="noopener noreferrer"
            aria-label="LinkedIn profile" 
            style={{ margin: '0 1rem', color: 'var(--text-color)', fontSize: '2rem' }}
          >
            <FaLinkedin />
          </a>
        </div>
      </div>


    </section>
  );
};

export default Contact;


