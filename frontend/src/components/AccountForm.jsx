import { useState } from "react";
import { generateBrief } from "../api.js";

const initialForm = {
  company_name: "",
  website: "",
  product_area: "",
  raw_notes: "",
};

function AccountForm({ token, onGenerated, onGenerationStateChange }) {
  const [formData, setFormData] = useState(initialForm);
  const [errors, setErrors] = useState({});
  const [submitError, setSubmitError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setFormData((current) => ({ ...current, [name]: value }));
    if (errors[name]) {
      setErrors((current) => ({ ...current, [name]: "" }));
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const validationErrors = validate(formData);
    setErrors(validationErrors);
    setSubmitError("");

    if (Object.keys(validationErrors).length > 0) {
      return;
    }

    if (!token) {
      setSubmitError("Login is required before generating briefs.");
      return;
    }

    setIsSubmitting(true);
    onGenerationStateChange(true);
    try {
      const brief = await generateBrief({
        company_name: formData.company_name.trim(),
        website: formData.website.trim(),
        product_area: formData.product_area.trim(),
        raw_notes: formData.raw_notes.trim(),
      }, token);
      onGenerated(brief);
    } catch (error) {
      setSubmitError(error.message || "Brief generation failed.");
    } finally {
      setIsSubmitting(false);
      onGenerationStateChange(false);
    }
  }

  return (
    <form className="account-form" onSubmit={handleSubmit}>
      <label>
        <span>Company Name</span>
        <input
          name="company_name"
          type="text"
          value={formData.company_name}
          onChange={handleChange}
          placeholder="Acme Health"
          aria-invalid={Boolean(errors.company_name)}
        />
        {errors.company_name ? <small>{errors.company_name}</small> : null}
      </label>

      <label>
        <span>Website</span>
        <input
          name="website"
          type="url"
          value={formData.website}
          onChange={handleChange}
          placeholder="https://acmehealth.example"
        />
      </label>

      <label>
        <span>Product Area</span>
        <input
          name="product_area"
          type="text"
          value={formData.product_area}
          onChange={handleChange}
          placeholder="Developer platform, edge compute, API security"
          aria-invalid={Boolean(errors.product_area)}
        />
        {errors.product_area ? <small>{errors.product_area}</small> : null}
      </label>

      <label>
        <span>Raw Account Notes</span>
        <textarea
          name="raw_notes"
          value={formData.raw_notes}
          onChange={handleChange}
          placeholder="Paste account research notes, call notes, CRM snippets, or discovery context."
          rows={12}
          aria-invalid={Boolean(errors.raw_notes)}
        />
        {errors.raw_notes ? <small>{errors.raw_notes}</small> : null}
      </label>

      {submitError ? <div className="form-error">{submitError}</div> : null}

      <button type="submit" className="primary-button" disabled={isSubmitting}>
        {isSubmitting ? "Generating..." : "Generate Brief"}
      </button>
    </form>
  );
}

function validate(formData) {
  const nextErrors = {};

  if (!formData.company_name.trim()) {
    nextErrors.company_name = "Company name is required.";
  }

  if (!formData.product_area.trim()) {
    nextErrors.product_area = "Product area is required.";
  }

  if (!formData.raw_notes.trim()) {
    nextErrors.raw_notes = "Raw account notes are required.";
  }

  return nextErrors;
}

export default AccountForm;
