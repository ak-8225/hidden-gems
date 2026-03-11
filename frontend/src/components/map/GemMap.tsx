"use client";

import { useCallback, useState } from "react";
import Map, { Marker, Popup, NavigationControl } from "react-map-gl";
import { useStore } from "@/store/useStore";
import "mapbox-gl/dist/mapbox-gl.css";

interface Place {
  id: string;
  name: string;
  category: string;
  latitude?: number;
  longitude?: number;
  gem_score: number;
  avg_rating: number;
}

export default function GemMap({ places }: { places: Place[] }) {
  const { mapCenter, mapZoom, setMapCenter, setMapZoom, setSelectedPlace } =
    useStore();
  const [popupPlace, setPopupPlace] = useState<Place | null>(null);

  const onMove = useCallback(
    (evt: { viewState: { latitude: number; longitude: number; zoom: number } }) => {
      setMapCenter({
        lat: evt.viewState.latitude,
        lng: evt.viewState.longitude,
      });
      setMapZoom(evt.viewState.zoom);
    },
    [setMapCenter, setMapZoom]
  );

  const markerColor = (score: number) =>
    score >= 0.7 ? "#059669" : score >= 0.4 ? "#d97706" : "#6b7280";

  return (
    <Map
      initialViewState={{
        latitude: mapCenter.lat,
        longitude: mapCenter.lng,
        zoom: mapZoom,
      }}
      onMove={onMove}
      style={{ width: "100%", height: "100%" }}
      mapStyle="mapbox://styles/mapbox/light-v11"
      mapboxAccessToken={process.env.NEXT_PUBLIC_MAPBOX_TOKEN}
    >
      <NavigationControl position="top-right" />

      {places
        .filter((p) => p.latitude && p.longitude)
        .map((place) => (
          <Marker
            key={place.id}
            latitude={place.latitude!}
            longitude={place.longitude!}
            onClick={(e) => {
              e.originalEvent.stopPropagation();
              setPopupPlace(place);
            }}
          >
            <div
              className="w-6 h-6 rounded-full border-2 border-white shadow-md cursor-pointer"
              style={{ backgroundColor: markerColor(place.gem_score) }}
            />
          </Marker>
        ))}

      {popupPlace && popupPlace.latitude && popupPlace.longitude && (
        <Popup
          latitude={popupPlace.latitude}
          longitude={popupPlace.longitude}
          onClose={() => setPopupPlace(null)}
          closeOnClick={false}
          anchor="bottom"
        >
          <div className="p-2">
            <h4 className="font-semibold">{popupPlace.name}</h4>
            <p className="text-xs text-gray-500">
              {popupPlace.category.replace("_", " ")}
            </p>
            <p className="text-sm mt-1">
              Gem Score: {Math.round(popupPlace.gem_score * 100)}
            </p>
            <button
              className="mt-2 text-xs text-emerald-600 hover:underline"
              onClick={() => {
                setSelectedPlace(popupPlace as any);
                setPopupPlace(null);
              }}
            >
              View Details
            </button>
          </div>
        </Popup>
      )}
    </Map>
  );
}
