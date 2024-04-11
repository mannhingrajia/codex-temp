import L from 'leaflet';

const GroundTruth = {
    green: {
        "lat": 49.258777305555554,
        "long": -123.24260088888889
    },
    blue: {
        "lat": 49.258631972222226,
        "long": -123.24228380555556
    },
    red: {
        "lat": 49.258781472222225,
        "long": -123.24232672222222
    },
    orange: {
        "lat": 49.2586105,
        "long": -123.24265483333333
    },

    // Icons for different marker colors
    blueIcon: new L.Icon({
        iconUrl: "/blue_marker.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
    }),

    redIcon: new L.Icon({
        iconUrl: "/red_marker.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
    }),

    greenIcon: new L.Icon({
        iconUrl: "/green_marker.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
    }),
    
    orangeIcon: new L.Icon({
        iconUrl: "/orange_marker.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
    })
};

export default GroundTruth;
