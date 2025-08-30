import React, { useState } from "react";
import "../styles/Feedback.css";

const Feedback: React.FC = () => {
  const [feedback, setFeedback] = useState({
    name: "",
    email: "",
    feedbackType: "suggestion",
    message: "",
  });
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    // Simulate API request with timeout
    setTimeout(() => {
      // TODO: Implement actual feedback submission
      console.log("Feedback submitted:", feedback);

      // Reset form and show success message
      setFeedback({
        name: "",
        email: "",
        feedbackType: "suggestion",
        message: "",
      });
      setIsSubmitting(false);
      setIsSubmitted(true);

      // Hide success message after 5 seconds
      setTimeout(() => {
        setIsSubmitted(false);
      }, 5000);
    }, 1000);
  };

  return (
    <div className="feedback-container">
      <h1>Share Your Feedback</h1>
      <p className="feedback-intro">
        We value your input! Help us improve BuildThisNext by sharing your
        thoughts, suggestions, or reporting issues.
      </p>

      {isSubmitted && (
        <div className="feedback-success">
          Thank you for your feedback! We appreciate your contribution.
        </div>
      )}

      <form onSubmit={handleSubmit} className="feedback-form">
        <div className="form-group">
          <label htmlFor="name">Name</label>
          <input
            type="text"
            id="name"
            value={feedback.name}
            onChange={(e) => setFeedback({ ...feedback, name: e.target.value })}
            placeholder="Your name"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="email">Email</label>
          <input
            type="email"
            id="email"
            value={feedback.email}
            onChange={(e) =>
              setFeedback({ ...feedback, email: e.target.value })
            }
            placeholder="your.email@example.com"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="feedbackType">Feedback Type</label>
          <select
            id="feedbackType"
            value={feedback.feedbackType}
            onChange={(e) =>
              setFeedback({ ...feedback, feedbackType: e.target.value })
            }
          >
            <option value="suggestion">Suggestion</option>
            <option value="bug">Bug Report</option>
            <option value="feature">Feature Request</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="message">Your Message</label>
          <textarea
            id="message"
            value={feedback.message}
            onChange={(e) =>
              setFeedback({ ...feedback, message: e.target.value })
            }
            placeholder="Please share your thoughts..."
            required
          />
        </div>

        <button
          type="submit"
          className="submit-button"
          disabled={isSubmitting}
        >
          {isSubmitting ? "Submitting..." : "Submit Feedback"}
        </button>
      </form>
    </div>
  );
};

export default Feedback;
