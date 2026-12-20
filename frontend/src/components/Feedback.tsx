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
    <section className="section">
      <h2 className="section-title">Share Your Feedback</h2>
      <div className="container">
        <p className="section-description">
          We value your input! Help us improve BuildThisNext by sharing your
          thoughts, suggestions, or reporting issues.
        </p>

        {isSubmitted && (
          <div className="card p-lg mb-lg bg-success text-white text-center">
            <p className="font-semibold">Thank you for your feedback! We appreciate your contribution.</p>
          </div>
        )}

        {error && (
          <div className="card p-lg mb-lg bg-error text-white text-center">
            <p className="font-semibold">Error: {error}</p>
          </div>
        )}

        <div className="card p-xl max-w-2xl mx-auto">
          <form onSubmit={handleSubmit} className="feedback-form">
            <div className="form-group">
              <label htmlFor="name" className="form-label">Name <span className="text-error">*</span></label>
              <input
                type="text"
                id="name"
                className="form-input"
                value={feedback.name}
                onChange={(e) => setFeedback({ ...feedback, name: e.target.value })}
                placeholder="Your name"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="email" className="form-label">Email <span className="text-error">*</span></label>
              <input
                type="email"
                id="email"
                className="form-input"
                value={feedback.email}
                onChange={(e) =>
                  setFeedback({ ...feedback, email: e.target.value })
                }
                placeholder="your.email@example.com"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="feedbackType" className="form-label">Feedback Type <span className="text-error">*</span></label>
              <select
                id="feedbackType"
                className="form-input"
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
              <label htmlFor="message" className="form-label">Your Message <span className="text-error">*</span></label>
              <textarea
                id="message"
                className="form-input"
                style={{ minHeight: '120px', resize: 'vertical' }}
                value={feedback.message}
                onChange={(e) =>
                  setFeedback({ ...feedback, message: e.target.value })
                }
                placeholder="Please share your thoughts..."
                required
              />
            </div>

            <div className="text-center mt-xl">
              <button
                type="submit"
                className="btn btn-primary"
                disabled={isSubmitting}
              >
                {isSubmitting ? "Submitting..." : "Submit Feedback"}
              </button>
            </div>
          </form>
        </div>
      </div>
    </section>
  );
};

export default Feedback;
