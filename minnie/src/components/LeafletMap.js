import React, { useState, useEffect } from 'react';
import L from 'leaflet';
import GroundTruth from './GroundTruth';
import 'leaflet/dist/leaflet.css';
import 'leaflet-imageoverlay-rotated/Leaflet.ImageOverlay.Rotated';
import '../App.css';

const LeafletMap = () => {
  const defaultGPS = [49.258757, -123.242287];
  const defaultZoom = 20;
  const maxZoom = 21;
  const latLongRoundTo = 5;

  const [imageData, setImageData] = useState({
    image_count: 0,
    red_gps: [49.258617694444446, -123.24263055555555],
    blue_gps: [49.25860086111111, -123.24267594444444],
    topleft: L.latLng(49.25868283986185, -123.24263336865387),
    topright: L.latLng(49.25858548588092, -123.24254499362105),
    bottomleft: L.latLng(49.258633054703665, -123.24276138875041),
    image: null,
  });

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

        // base64 encoded image string turned into an HTMLImageElement
        var image_base64String = imagedata.composite_image;
        var img = new Image();
        img.src = "data:image/jpeg;base64," + image_base64String;

        setImageData((prevData) => ({
          ...prevData,
          red_gps: [imagedata.ref1_gps_lat, imagedata.ref1_gps_long],
          blue_gps: [imagedata.ref2_gps_lat, imagedata.ref2_gps_long],
          topleft: L.latLng(imagedata.top_left_gps_lat, imagedata.top_left_gps_long),
          topright: L.latLng(imagedata.top_right_gps_lat, imagedata.top_right_gps_long),
          bottomleft: L.latLng(imagedata.bottom_left_gps_lat, imagedata.bottom_left_gps_long),
          image_count: imagedata.image_count,
          image: img,
        }));
      };

      socket.onclose = () => {
        console.log('WebSocket connection closed. Reconnecting...');
        setTimeout(connect, 1000); // reconnect after 1 second
      };
    };

    connect();
  }, []);

  // useEffect for adding markers and image overlays
  useEffect(() => {
    const map = L.map('map').setView(defaultGPS, defaultZoom);

    try {
      L.tileLayer('http://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: '&copy; <a href="http://www.esri.com/">Esri</a>',
        maxZoom,
      }).addTo(map);

      map.on('click', (e) => {
        const lat = e.latlng.lat;
        const long = e.latlng.lng;
        L.popup()
          .setLatLng(e.latlng)
          .setContent(`Latitude: ${lat.toFixed(latLongRoundTo)} | Longitude: ${long.toFixed(latLongRoundTo)}`)
          .openOn(map);
      });

      if (imageData.image_count !== 0) {
        console.log("adding image");

        console.log(imageData.topright);
        console.log(imageData.bottomleft);
        console.log(imageData.image_count);

        try {
          let overlay = L.imageOverlay.rotated(imageData.image, imageData.topleft, imageData.topright, imageData.bottomleft).addTo(map);
          console.log(overlay);
        } catch (error) {
          console.log(error);
        }
      }

      console.log(process.env.REACT_APP_SHOW_GROUND_TRUTH)
      if (process.env.REACT_APP_SHOW_GROUND_TRUTH === "True") {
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

  return <div id="map" className="map-container"></div>;
};

export default LeafletMap;
