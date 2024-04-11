import React, { useState, useEffect } from 'react';
import L from 'leaflet';
import 'leaflet-easybutton';
import GroundTruth from '../GroundTruth/GroundTruth';
import 'leaflet/dist/leaflet.css';
import 'leaflet-imageoverlay-rotated/Leaflet.ImageOverlay.Rotated';
import './LeafletMap.css';

/**
 * LeafletMap Component
 *
 * Displays a Leaflet map with markers and image overlays.
 */
const LeafletMap = ({ selectedPrediction, allPredictions, onHome }) => {
  // Constants for default GPS coordinates, zoom level, and rounding precision
  const ubcGPS = [49.25868283986185, -123.24263336865387];
  const compGPS = [34.17570790086403, -118.47996855274964];
  const defaultGPS = compGPS; // CHANGE THIS LINE WHEN WE MOVE TO LA FOR COMP
  const defaultZoom = 19;
  const maxZoom = 20;
  const latLongRoundTo = 5;

  function calculateBearing(start_point, end_point) {
    const lat1 = start_point.lat;
    const lon1 = start_point.lng;
    const lat2 = end_point.lat;
    const lon2 = end_point.lng;

    const y = Math.sin(lon2 - lon1) * Math.cos(lat2);
    const x = Math.cos(lat1) * Math.sin(lat2) - Math.sin(lat1) * Math.cos(lat2) * Math.cos(lon2 - lon1);
    let bearing = (Math.atan2(y, x) * 180) / Math.PI;
    bearing = (bearing + 180 + 90) % 360;

    return bearing;
  }

  // useEffect for adding markers and image overlays
  useEffect(() => {
    const prediction = selectedPrediction !== null ? allPredictions.find(prediction => prediction.predict_count === selectedPrediction) : null;
    const view = selectedPrediction !== null ? [prediction.predict.lat, prediction.predict.lng] : defaultGPS;

    try {
      const map = L.map('map').setView(view, defaultZoom);

      L.tileLayer('http://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: '&copy; <a href="http://www.esri.com/">Esri</a>',
        maxZoom,
      }).addTo(map);

      L.easyButton(
        `<div style="padding-top: 3px;">
            <img src="/house-solid.png" style="width: 16px;" />
        </div>`,
        function(btn, map) {
          onHome(); // Reset selected prediction

          if (map.getCenter().lat !== defaultGPS[0] && map.getCenter().lng !== defaultGPS[1]) {
            map.flyTo(defaultGPS, defaultZoom, {
              animate: true,
              duration: 0.4
            });
          }
        }
      ).addTo(map);

      // Copy coords on click and display popup
      map.on('click', (e) => {
        const lat = e.latlng.lat;
        const lng = e.latlng.lng;
        const coordinateString = `${lat}, ${lng}`;
        navigator.clipboard.writeText(coordinateString)
          .then(() => {
            console.log(`Coordinates (${coordinateString}) copied to clipboard`);
          })
          .catch((error) => {
            console.error('Failed to copy coordinates to clipboard: ', error);
          });

        L.popup()
          .setLatLng(e.latlng)
          .setContent(`✓ Copied: ${lat.toFixed(latLongRoundTo)}, ${lng.toFixed(latLongRoundTo)}`)
          .openOn(map);
      });

      if (process.env.REACT_APP_SHOW_GROUND_TRUTH === "True") {
        L.marker([GroundTruth.blue.lat, GroundTruth.blue.long], { icon: GroundTruth.blueIcon }).addTo(map);
        L.marker([GroundTruth.red.lat, GroundTruth.red.long], { icon: GroundTruth.redIcon }).addTo(map);
        L.marker([GroundTruth.green.lat, GroundTruth.green.long], { icon: GroundTruth.greenIcon }).addTo(map);
        L.marker([GroundTruth.orange.lat, GroundTruth.orange.long], { icon: GroundTruth.orangeIcon }).addTo(map);
      }

      if (prediction !== null) {
        console.log(`Showing prediction ${prediction.predict_count}`);
        let image = new Image();
        image.src = "data:image/jpeg;base64," + prediction.composite_image;
        L.imageOverlay.rotated(image, prediction.top_left, prediction.top_right, prediction.bottom_left).addTo(map);

        // Display path on map using circles
        for (let i = 0; i < prediction.path.length; i++) {
          L.circle(prediction.path[i], {
            fillOpacity: 1,
            radius: 0.3
          }).addTo(map);
        }

        if (prediction.path.length > 1) {
          const bearing = calculateBearing(prediction.path[prediction.path.length - 2], prediction.path[prediction.path.length - 1]);
          L.marker(prediction.path[prediction.path.length - 1], {
            icon: L.divIcon({
              className: 'plane',
              iconAnchor: [0, 25],
              html: `<img src=${"/airplane.png"} style="transform-origin: left center; transform: rotate(${bearing}deg);" width="50" height="50">`
            })
          }).addTo(map);
        }
      }

      // Cleanup function
      return () => {
        map.remove();
      };
    } catch (error) {
      console.log(error);
    }
  }, [selectedPrediction]);

  return <div id="map" className="map-container"></div>;
};

export default LeafletMap;