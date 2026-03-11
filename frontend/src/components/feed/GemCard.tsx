"use client";

import { useState } from "react";
import { vote } from "@/services/api";

interface Place {
  id: string;
  name: string;
  description?: string;
  category: string;
  city?: string;
  gem_score: number;
  avg_rating: number;
  review_count: number;
  photo_urls: string[];
  tags: string[];
  why_underrated?: string;
}

export default function GemCard({
  place,
  onClick,
}: {
  place: Place;
  onClick?: () => void;
}) {
  const [voted, setVoted] = useState(false);

  const handleUpvote = async (e: React.MouseEvent) => {
    e.stopPropagation();
    if (voted) return;
    try {
      await vote({ place_id: place.id, vote_type: "upvote" });
      setVoted(true);
    } catch {
      // Already voted or not logged in
    }
  };

  const gemScoreColor =
    place.gem_score >= 0.7
      ? "text-emerald-600"
      : place.gem_score >= 0.4
        ? "text-amber-600"
        : "text-gray-500";

  return (
    <div
      className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden cursor-pointer hover:shadow-md transition-shadow"
      onClick={onClick}
    >
      {/* Image */}
      {place.photo_urls.length > 0 && (
        <div className="h-48 bg-gray-200">
          <img
            src={place.photo_urls[0]}
            alt={place.name}
            className="w-full h-full object-cover"
          />
        </div>
      )}

      <div className="p-4">
        {/* Header */}
        <div className="flex items-start justify-between">
          <div>
            <h3 className="font-semibold text-lg text-gray-900">
              {place.name}
            </h3>
            <p className="text-sm text-gray-500">
              {place.category.replace("_", " ")} {place.city && `- ${place.city}`}
            </p>
          </div>
          <div className={`text-right ${gemScoreColor}`}>
            <div className="text-2xl font-bold">
              {Math.round(place.gem_score * 100)}
            </div>
            <div className="text-xs uppercase tracking-wide">Gem Score</div>
          </div>
        </div>

        {/* Description */}
        {place.description && (
          <p className="mt-2 text-sm text-gray-600 line-clamp-2">
            {place.description}
          </p>
        )}

        {/* Tags */}
        {place.tags.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1">
            {place.tags.slice(0, 4).map((tag) => (
              <span
                key={tag}
                className="px-2 py-0.5 text-xs bg-gray-100 text-gray-600 rounded-full"
              >
                {tag}
              </span>
            ))}
          </div>
        )}

        {/* Footer */}
        <div className="mt-3 flex items-center justify-between text-sm">
          <div className="flex items-center gap-3 text-gray-500">
            <span>
              {place.avg_rating.toFixed(1)} rating
            </span>
            <span>{place.review_count} reviews</span>
          </div>
          <button
            onClick={handleUpvote}
            className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
              voted
                ? "bg-emerald-100 text-emerald-700"
                : "bg-gray-100 text-gray-600 hover:bg-emerald-50 hover:text-emerald-600"
            }`}
          >
            {voted ? "Upvoted" : "Upvote"}
          </button>
        </div>
      </div>
    </div>
  );
}
