"use client";

import { useState } from "react";
import { submitPlace } from "@/services/api";

const CATEGORIES = [
  "restaurant",
  "cafe",
  "bar",
  "travel_spot",
  "experience",
  "shop",
  "art_gallery",
  "park",
  "event_venue",
  "service",
  "other",
];

export default function SubmitGemForm({
  onSuccess,
}: {
  onSuccess?: () => void;
}) {
  const [form, setForm] = useState({
    name: "",
    description: "",
    category: "restaurant",
    city: "",
    country: "",
    latitude: "",
    longitude: "",
    tags: "",
    why_underrated: "",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      await submitPlace({
        name: form.name,
        description: form.description || undefined,
        category: form.category,
        city: form.city || undefined,
        country: form.country || undefined,
        latitude: form.latitude ? parseFloat(form.latitude) : undefined,
        longitude: form.longitude ? parseFloat(form.longitude) : undefined,
        tags: form.tags
          ? form.tags.split(",").map((t) => t.trim())
          : undefined,
        why_underrated: form.why_underrated || undefined,
      });
      onSuccess?.();
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to submit");
    } finally {
      setLoading(false);
    }
  };

  const inputClass =
    "w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-transparent";

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <h2 className="text-xl font-bold text-gray-900">Submit a Hidden Gem</h2>

      {error && (
        <div className="p-3 bg-red-50 text-red-700 text-sm rounded-lg">
          {error}
        </div>
      )}

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Name *
        </label>
        <input
          type="text"
          required
          className={inputClass}
          value={form.name}
          onChange={(e) => setForm({ ...form, name: e.target.value })}
          placeholder="e.g., Tiny's Secret Garden Cafe"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Category *
        </label>
        <select
          className={inputClass}
          value={form.category}
          onChange={(e) => setForm({ ...form, category: e.target.value })}
        >
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>
              {c.replace("_", " ")}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Description
        </label>
        <textarea
          className={inputClass}
          rows={3}
          value={form.description}
          onChange={(e) => setForm({ ...form, description: e.target.value })}
          placeholder="Tell us about this place..."
        />
      </div>

      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            City
          </label>
          <input
            type="text"
            className={inputClass}
            value={form.city}
            onChange={(e) => setForm({ ...form, city: e.target.value })}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Country
          </label>
          <input
            type="text"
            className={inputClass}
            value={form.country}
            onChange={(e) => setForm({ ...form, country: e.target.value })}
          />
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Tags (comma-separated)
        </label>
        <input
          type="text"
          className={inputClass}
          value={form.tags}
          onChange={(e) => setForm({ ...form, tags: e.target.value })}
          placeholder="cozy, outdoor seating, live music"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Why is it underrated?
        </label>
        <textarea
          className={inputClass}
          rows={2}
          value={form.why_underrated}
          onChange={(e) =>
            setForm({ ...form, why_underrated: e.target.value })
          }
          placeholder="What makes this a hidden gem that people are missing?"
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full py-2.5 bg-emerald-600 text-white rounded-lg font-medium hover:bg-emerald-700 transition-colors disabled:opacity-50"
      >
        {loading ? "Submitting..." : "Submit Hidden Gem"}
      </button>
    </form>
  );
}
