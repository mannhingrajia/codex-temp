import React, { useState, useEffect } from 'react';
import L from 'leaflet';
import GroundTruth from '../GroundTruth/GroundTruth';
import 'leaflet/dist/leaflet.css';
import 'leaflet-imageoverlay-rotated/Leaflet.ImageOverlay.Rotated';
import './LeafletMap.css';

/**
 * LeafletMap Component
 *
 * Displays a Leaflet map with markers and image overlays.
 *
 * @param {string} selectedKey - The selected key from Sidebar component.
 * @param {function} refreshLocalStorage - Function to rerender Sidebar component's keys.
 */
const LeafletMap = ({ selectedKey, onNewKeysAdded}) => {
  // Constants for default GPS coordinates, zoom level, and rounding precision
  const defaultGPS = [49.258757, -123.242287];
  const defaultZoom = 20;
  const maxZoom = 21;
  const latLongRoundTo = 5;

  // State for storing image data and initializing Leaflet map
  const [imageData, setImageData] = useState({
    topleft: L.latLng(49.25868283986185, -123.24263336865387),
    topright: L.latLng(49.25858548588092, -123.24254499362105),
    bottomleft: L.latLng(49.258633054703665, -123.24276138875041),
    predict: L.latLng(49.25868283986185, -123.24263336865387),
    composite_image: '',
    predict_count: -1,
  });

    // Icons for different marker colors
  const blueIcon = new L.Icon({
    iconUrl: process.env.PUBLIC_URL + "/blue_marker.png",
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
  });

  const redIcon = new L.Icon({
    iconUrl: process.env.PUBLIC_URL + "/red_marker.png",
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
  });

  const greenIcon = new L.Icon({
    iconUrl: process.env.PUBLIC_URL + "/green_marker.png",
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
  });

  const orangeIcon = new L.Icon({
    iconUrl: process.env.PUBLIC_URL + "/orange_marker.png",
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
  });

  // useEffect for setting imageData to selected prediction
  useEffect(() => {
    const storedImageData = localStorage.getItem(selectedKey);
    if (storedImageData) {
      setImageData(JSON.parse(storedImageData));
    }
  }, [selectedKey]);

  // useEffect for creating ws connection and receiving data
  useEffect(() => {
    let socket = null;

    const connect = () => {
      socket = new WebSocket('ws://localhost:6002');
      console.log('connecting to ws://localhost:6002');
      socket.onopen = () => {
        console.log('Connected to the server.');
      };
      socket.onerror = (error) => {
        console.log(`WebSocket error: ${error}`);
      };

      socket.onmessage = (event) => {
        console.log('Received data from websocket');
        const imagedata = JSON.parse(event.data);

        setImageData((prevData) => ({
          ...prevData,
          topleft: L.latLng(imagedata.top_left_gps_lat, imagedata.top_left_gps_long),
          topright: L.latLng(imagedata.top_right_gps_lat, imagedata.top_right_gps_long),
          bottomleft: L.latLng(imagedata.bottom_left_gps_lat, imagedata.bottom_left_gps_long),
          predict: L.latLng(imagedata.predict_gps_lat, imagedata.predict_gps_long),
          composite_image: imagedata.composite_image,
          predict_count: imagedata.predict_count,
        }));
      };

      socket.onclose = () => {
        console.log('WebSocket connection closed. Reconnecting...');
        setTimeout(connect, 1000); // reconnect after 1 second
      };
    };

    connect();

    return () => {
      socket.close();
    }
  }, []);

  // useEffect for adding markers and image overlays
  useEffect(() => {
    const map = L.map('map').setView(defaultGPS, defaultZoom);

    try {
      L.tileLayer('http://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: '&copy; <a href="http://www.esri.com/">Esri</a>',
        maxZoom,
      }).addTo(map);

      // Inside the LeafletMap component
      map.on('click', (e) => {
        const lat = e.latlng.lat;
        const lng = e.latlng.lng;

        // Copy the coordinates to the clipboard
        const coordinateString = `${lat}, ${lng}`;
        navigator.clipboard.writeText(coordinateString)
          .then(() => {
            console.log(`Coordinates (${coordinateString}) copied to clipboard`);
          })
          .catch((error) => {
            console.error('Failed to copy coordinates to clipboard: ', error);
          });

        // Display a popup with the coordinates
        L.popup()
          .setLatLng(e.latlng)
          .setContent(`✓ Copied: ${lat.toFixed(latLongRoundTo)}, ${lng.toFixed(latLongRoundTo)}`)
          .openOn(map);
      });

      if (imageData.predict_count != -1) {
        console.log("Adding image");
        console.log("Top right: " + imageData.topright);
        console.log("Top left: " + imageData.topleft)
        console.log("Bottom left: " + imageData.bottomleft);
        console.log("Prediction: " + imageData.predict)
        console.log("Prediction count: " + imageData.predict_count);

        try {
          // base64 encoded image string turned into an HTMLImageElement
          var image_base64String = imageData.composite_image;
          var image_html = new Image();
          image_html.src = "data:image/jpeg;base64," + image_base64String;

          // Overlay composite image and add pin on predicted gps point
          L.imageOverlay.rotated(image_html, imageData.topleft, imageData.topright, imageData.bottomleft).addTo(map);
        } catch (error) {
          console.log(error);
        }

        // Add current imageData to localStorage and trigger Sidebar component to rerender keys
        localStorage.setItem(imageData.predict_count, JSON.stringify(imageData));
        onNewKeysAdded();
      }

      if (process.env.REACT_APP_SHOW_GROUND_TRUTH === "True") {
        L.marker([GroundTruth.blue.lat, GroundTruth.blue.long], { icon: blueIcon }).addTo(map);
        L.marker([GroundTruth.red.lat, GroundTruth.red.long], { icon: redIcon }).addTo(map);
        L.marker([GroundTruth.green.lat, GroundTruth.green.long], { icon: greenIcon }).addTo(map);
        L.marker([GroundTruth.orange.lat, GroundTruth.orange.long], { icon: orangeIcon }).addTo(map);
      }

      // Cleanup function
      return () => {
        map.remove();
      };
    } catch (error) {
      console.log(error);
    }
  }, [imageData]);

  // useEffect for clearing localStorage on dismount
  useEffect(() => {
    return () => {
      localStorage.clear();
    };
  }, []);

  return <div id="map" className="map-container"></div>;
};

export default LeafletMap;