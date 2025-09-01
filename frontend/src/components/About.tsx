import React from "react";

const About: React.FC = () => {
  return (
    <section className="section">
      <h2 className="section-title">About BuildThisNext</h2>
      <div className="container">
        <p className="section-description">
          BuildThisNext is a platform that connects developers with meaningful problem spaces. 
          Instead of jumping straight into technical decisions, we help you identify real problems 
          worth solving based on your goals and constraints.
        </p>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-xl mt-3xl">
          <div className="card p-xl">
            <h3 className="text-xl font-semibold text-primary mb-lg">Our Mission</h3>
            <p className="text-secondary leading-relaxed">
              We believe great products start with great problems. Too many developers focus on 
              technology choices before understanding what problem they're solving. We flip that script.
            </p>
          </div>
          
          <div className="card p-xl">
            <h3 className="text-xl font-semibold text-primary mb-lg">How It Works</h3>
            <p className="text-secondary leading-relaxed">
              Our AI analyzes news articles and user submissions to identify problem spaces. 
              You tell us your preferences, and we match you with challenges that align with 
              your goals and constraints.
            </p>
          </div>
        </div>
        
        <div className="text-center mt-3xl">
          <h3 className="text-2xl font-semibold text-primary mb-lg">The Story</h3>
          <p className="section-description max-w-4xl mx-auto">
            This project was born from the frustration of seeing developers spend more time 
            debating frameworks than understanding user needs. We built this platform to help 
            developers focus on what matters most: solving real problems that create value.
          </p>
        </div>
      </div>
    </section>
  );
};

export default About;


