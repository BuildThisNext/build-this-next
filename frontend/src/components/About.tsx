import React from "react";
import "../styles/About.css";

const About: React.FC = () => {
  return (
    <section className="section about-section">
      <h2 className="section-title">About BuildThisNext</h2>
      <div className="container">
        <div className="text-center mb-3xl">
         <h3 className="text-2xl font-semibold text-primary mb-lg">Hi there, I'm <a href="https://github.com/sayuni-r" target="_blank" rel="noopener noreferrer" className="text-primary hover:underline">sayuni-r</a></h3>
          <small>
            BuildThisNext is a solo project, despite what my uses of "tell us", "we", and "our" in the rest of the app might lead users to believe. This was done to maintain a credible voice throughout the app.
           </small>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-xl mt-3xl">
          <div className="card p-xl">
            <h3 className="text-xl font-semibold text-primary mb-lg">The Origin Story</h3>
            <p className="text-secondary leading-relaxed">
            I created BuildThisNext while preparing for a hackathon, facing a common dilemma: impress judges with either 
            a compelling idea or a trending technology. I realized I wasn't confident building a coherent solution with value to the users if my real goal 
            was just to namedrop a new technology. What good is a solution built with microservices, blockchain, AI, and 
            the latest JavaScript framework if users don't actually need it or want to use it? Starting with technology and retrofitting 
            ideas onto it inevitably degrades the final product - either as overengineered solutions to simple problems, or solutions 
            that completely miss real user needs. This realization led me to spend countless hours researching problems instead, 
            only to find they were either too complex for my timeframe, not original enough, or simply uninspiring. 
            The problem-finding process itself had become a significant bottleneck.
          </p>
          </div>
          
          <div className="card p-xl">
            <h3 className="text-xl font-semibold text-primary mb-lg">My Aim and Objective</h3>
            <p className="text-secondary leading-relaxed">
              My primary goal is to help developers shift from technology-driven development to problem-driven innovation. 
              I want to eliminate the friction in problem discovery so developers can focus their energy on building solutions 
              that create genuine value. By connecting developers with carefully curated problem spaces that match their 
              constraints and goals, I aim to foster more meaningful and impactful software development across the community.
            </p>
          </div>
          
          <div className="card p-xl">
            <h3 className="text-xl font-semibold text-primary mb-lg">How It Works</h3>
            
            <div className="mb-lg">
              <h4 className="text-lg font-medium text-primary mb-sm">Problem Space Curation</h4>
              <p className="text-secondary leading-relaxed mb-sm">
                BuildThisNext curates problem spaces from two primary sources. The main source involves daily collection 
                of news articles through a third-party service, which are then processed through a sophisticated pipeline 
                of specialized AI agents. Each agent focuses on a specific aspect:
                <ul className="list-disc list-inside mt-2">
                  <li><b>problem identification</b></li>
                  <li><b>field classification</b></li>
                  <li><b>value scoring</b></li>
                  <li><b>content safety evaluation</b></li>
                  <li><b>project duration estimation</b></li>
                </ul>
                This ensures problems are derived from real-world events without imposing predetermined technology 
                solutions on developers.
              </p>
              <p className="text-secondary leading-relaxed">
                The secondary source allows community contribution, where users can submit their own problem spaces with 
                detailed descriptions and functional requirements. These submissions undergo the same rigorous evaluation 
                process for <b>content safety</b> and <b>value metrics</b> before being integrated into the curated database.
              </p>
            </div>

            <div className="mb-lg">
              <h4 className="text-lg font-medium text-primary mb-sm">Intelligent Matching System</h4>
              <p className="text-secondary leading-relaxed mb-sm">
                The platform employs a <b>mixed search approach</b> to match developers with optimal problem spaces. When developers 
                complete the project form, their inputs—<b>available time</b>, <b>experience level</b>, <b>goals</b>, <b>project type preferences</b>, and 
                <b> areas of interest</b> — are used to construct a comprehensive developer profile.
              </p>
              <p className="text-secondary leading-relaxed">
                The matching process combines <b>traditional database filtering</b> with <b>semantic search</b>. 
                <ul className="list-disc list-inside mt-2">
                  <li><b>Structured attributes</b> like time constraints, skill level, and project preferences are matched using conventional query filtering.</li>
                  <li>For connotation-focused elements such as <b>industry interests</b> and <b>domain preferences</b>, the system leverages <b>embedding models</b> to perform semantic similarity matching.</li>
                </ul>
                This ensures more contextually relevant recommendations by aligning developer interests with problem space characteristics.
              </p>
            </div>

            <div>
              <h4 className="text-lg font-medium text-primary mb-sm">Result Synthesis</h4>
              <p className="text-secondary leading-relaxed">
                The final output combines both filtering mechanisms to present developers with ranked problem spaces that align 
                with their <b>technical constraints</b>, <b>personal goals</b>, and <b>domain interests</b>. Each recommended problem includes:
                <ul className="list-disc list-inside mt-2">
                  <li><b>comprehensive context</b></li>
                  <li><b>functional requirements</b></li>
                  <li><b>user research</b></li>
                </ul>
                This enables developers to make informed decisions before beginning development.
              </p>
            </div>
          </div>

        </div>

      </div>
    </section>
  );
};

export default About;