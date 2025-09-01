import React from "react";
import { FaGithub, FaLinkedin } from 'react-icons/fa';

const Contact: React.FC = () => {
  return (
    <section className="section">
      <h2 className="section-title">Contact</h2>
      <p className="section-description">
        Use the details below to get in touch with the developer.
      </p>

      <div className="container">
        <div className="text-center mb-3xl">
          <h3 className="text-2xl font-semibold text-primary mb-lg">Email</h3>
          <p className="section-description">
            General: <a href="mailto:ranawakarasd.21@uom.lk" className="text-primary-color hover:text-primary-hover transition">ranawakarasd.21@uom.lk</a>
          </p>
        </div>

        <div className="text-center mb-3xl">
          <h3 className="text-2xl font-semibold text-primary mb-lg">Social</h3>
          <div className="flex justify-center gap-lg">
            <a 
              href="https://github.com/sayuni-r" 
              target="_blank" 
              rel="noopener noreferrer"
              aria-label="GitHub profile" 
              className="text-4xl text-primary hover:text-primary-hover transition"
            >
              <FaGithub />
            </a>
            <a 
              href="https://www.linkedin.com/in/sayuni-ranawaka" 
              target="_blank" 
              rel="noopener noreferrer"
              aria-label="LinkedIn profile" 
              className="text-4xl text-primary hover:text-primary-hover transition"
            >
              <FaLinkedin />
            </a>
          </div>
        </div>
      </div>
    </section>
  );
};

export default Contact;


