import React from "react";

const Privacy: React.FC = () => {
  return (
    <section>
      <h2 className="section-title">Privacy Policy</h2>
      <p className="section-description">
        We respect your privacy. We don’t collect personal information when you use this site,
        except for the feedback you voluntarily submit.
      </p>
      <p className="section-description">
        <b>What we collect</b>: Feedback content you provide (and any information you include in it).
      </p>
      <p className="section-description">
        <b>How we use it</b>: To review product quality, improve features, and maintain content
        safety. We do not use your data for advertising.
      </p>
      <p className="section-description">
        <b>Sharing</b>: We do not sell, rent, or share your data with advertisers or third parties.
      </p>
      <p className="section-description">
        <b>Security & retention</b>: Feedback is stored securely and retained only as long as
        necessary for the purposes above.
      </p>
      <p className="section-description">
        <b>Contact</b>: If you have questions or want your feedback removed, please reach out via
        the Contact page.
      </p>
    </section>
  );
};

export default Privacy;


