import React, { useState } from "react";
import "../styles/Feedback.css";
import { apiService } from "../services/api";
import { FeedbackRequest } from "../types/api";

const Feedback: React.FC = () => {
  const [feedback, setFeedback] = useState({
    name: "",
    email: "",
    feedbackType: "suggestion",
    message: "",
  });
  const [isSubmitted, setIsSubmitted] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      const feedbackRequest: FeedbackRequest = {
        name: feedback.name,
        email: feedback.email,
        feedback_type: feedback.feedbackType,
        message: feedback.message,
      };

      await apiService.submitFeedback(feedbackRequest);

      setFeedback({
        name: "",
        email: "",
        feedbackType: "suggestion",
        message: "",
      });
      setIsSubmitted(true);

      setTimeout(() => {
        setIsSubmitted(false);
      }, 5000);
    } catch (error) {
      console.error("Failed to submit feedback:", error);
      setError(error instanceof Error ? error.message : "Failed to submit feedback");
    } finally {
      setIsSubmitting(false);
    }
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

      {error && (
        <div className="feedback-error">
          Error: {error}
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
