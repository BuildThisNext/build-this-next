import React from "react";

const Privacy: React.FC = () => {
  return (
    <section className="section">
      <h2 className="section-title">Privacy Policy</h2>
      <div className="container">
        <p className="section-description">
          We respect your privacy. We don't collect personal information when you use this site,
          except for the feedback you voluntarily submit.
        </p>
        
        <div className="max-w-4xl mx-auto mt-3xl">
          <div className="card p-xl mb-lg">
            <h3 className="text-xl font-semibold text-primary mb-lg">What we collect</h3>
            <p className="text-secondary leading-relaxed">
              Feedback content you provide (and any information you include in it).
            </p>
          </div>
          
          <div className="card p-xl mb-lg">
            <h3 className="text-xl font-semibold text-primary mb-lg">How we use it</h3>
            <p className="text-secondary leading-relaxed">
              To review product quality, improve features, and maintain content
              safety. We do not use your data for advertising.
            </p>
          </div>
          
          <div className="card p-xl mb-lg">
            <h3 className="text-xl font-semibold text-primary mb-lg">Sharing</h3>
            <p className="text-secondary leading-relaxed">
              We do not sell, rent, or share your data with advertisers or third parties.
            </p>
          </div>
          
          <div className="card p-xl mb-lg">
            <h3 className="text-xl font-semibold text-primary mb-lg">Security & retention</h3>
            <p className="text-secondary leading-relaxed">
              Feedback is stored securely and retained only as long as
              necessary for the purposes above.
            </p>
          </div>
          
          <div className="card p-xl">
            <h3 className="text-xl font-semibold text-primary mb-lg">Contact</h3>
            <p className="text-secondary leading-relaxed">
              If you have questions or want your feedback removed, please reach out via
              the <a href="#contact" className="text-primary-color hover:text-primary-hover transition">Contact page</a>.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
};

export default Privacy;


