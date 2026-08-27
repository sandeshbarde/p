// Geospatial Store & Interactive Well Map Engine with Live GPS Geolocation

let wellMap = null;
let radiusCircle = null;
let wellMarkers = {};
let userLiveMarker = null;
let userLiveAccuracyCircle = null;
let targetWellData = { latitude: 16.2450, longitude: 82.3520, name: "ONGC-KG-DWN-98/2-TARGET-09" };

function initWellMap(wellsData) {
  if (wellMap) return;

  const targetWell = wellsData.active_well || targetWellData;
  targetWellData = targetWell;
  
  // Initialize Leaflet Map centered on Target Well
  wellMap = L.map('map-container', {
    zoomControl: true,
    attributionControl: false
  }).setView([targetWell.latitude, targetWell.longitude], 12);

  // CartoDB DarkMatter Tiles
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    maxZoom: 18,
    subdomains: 'abcd'
  }).addTo(wellMap);

  // Draw 10km search radius buffer circle
  radiusCircle = L.circle([targetWell.latitude, targetWell.longitude], {
    color: '#D4AF37',
    fillColor: '#D4AF37',
    fillOpacity: 0.08,
    weight: 1.5,
    dashArray: '4, 6',
    radius: 10000
  }).addTo(wellMap);

  // Plot Target Well with pulsing active rig icon
  const activeIcon = L.divIcon({
    className: 'rig-pulse-marker',
    html: `
      <div style="background: linear-gradient(135deg, #06b6d4, #3b82f6); width: 22px; height: 22px; border-radius: 50%; border: 2.5px solid #ffffff; box-shadow: 0 0 14px #06b6d4; display: flex; align-items: center; justify-content: center;">
        <div style="width: 6px; height: 6px; background: white; border-radius: 50%;"></div>
      </div>
    `,
    iconSize: [22, 22],
    iconAnchor: [11, 11]
  });

  const activeMarker = L.marker([targetWell.latitude, targetWell.longitude], { icon: activeIcon }).addTo(wellMap);
  activeMarker.bindPopup(`
    <div style="padding: 6px; font-family: sans-serif;">
      <div style="color: #38bdf8; font-weight: bold; font-size: 13px;">${targetWell.name} (ACTIVE RIG)</div>
      <div style="color: #94a3b8; font-size: 11px; margin-top: 2px;">Rig: ${targetWell.rig}</div>
      <div style="color: #f59e0b; font-weight: 600; font-size: 11px; margin-top: 4px;">Depth: ${targetWell.current_depth_m}m MD (${targetWell.current_formation})</div>
      <div style="font-size: 11px; color: #10b981; margin-top: 2px;">Status: ${targetWell.status}</div>
    </div>
  `).openPopup();
  wellMarkers["TARGET-09"] = activeMarker;

  // Plot Offset Wells
  (wellsData.offset_wells || []).forEach(w => {
    let pinColor = '#3b82f6';
    if (w.id === 'WELL-07') pinColor = '#ef4444';
    else if (w.id === 'WELL-11') pinColor = '#f59e0b';
    else if (w.id === 'WELL-15') pinColor = '#3b82f6';

    const offsetIcon = L.divIcon({
      html: `
        <div style="background: ${pinColor}; width: 14px; height: 14px; border-radius: 50%; border: 2px solid #ffffff; box-shadow: 0 0 8px ${pinColor}; display: flex; align-items: center; justify-content: center;">
        </div>
      `,
      iconSize: [14, 14],
      iconAnchor: [7, 7]
    });

    const marker = L.marker([w.latitude, w.longitude], { icon: offsetIcon }).addTo(wellMap);
    marker.bindPopup(`
      <div style="padding: 6px; font-family: sans-serif;">
        <div style="color: #ffffff; font-weight: bold; font-size: 12px;">${w.name}</div>
        <div style="color: #94a3b8; font-size: 11px;">Distance: ${w.distance_km} km | TD: ${w.current_depth_m}m</div>
        <div style="color: #f87171; font-weight: 600; font-size: 11px; margin-top: 4px;">⚠️ Hazard: ${w.key_hazard || 'None recorded'}</div>
      </div>
    `);

    // Draw trajectory link
    L.polyline([[targetWell.latitude, targetWell.longitude], [w.latitude, w.longitude]], {
      color: pinColor,
      weight: 1,
      opacity: 0.35,
      dashArray: '3, 6'
    }).addTo(wellMap);

    wellMarkers[w.id] = marker;
  });

  // Radius slider listener
  const slider = document.getElementById('radius-slider');
  if (slider) {
    slider.addEventListener('input', (e) => {
      const radiusKm = parseFloat(e.target.value);
      document.getElementById('radius-val').innerText = `${radiusKm} km`;
      if (radiusCircle) {
        radiusCircle.setRadius(radiusKm * 1000);
      }
    });
  }
}

function selectOffsetWell(wellId) {
  if (wellMarkers[wellId]) {
    wellMarkers[wellId].openPopup();
    wellMap.panTo(wellMarkers[wellId].getLatLng());
  }
}

function centerOnActiveRig() {
  if (wellMap && targetWellData) {
    wellMap.setView([targetWellData.latitude, targetWellData.longitude], 12);
    if (wellMarkers["TARGET-09"]) wellMarkers["TARGET-09"].openPopup();
  }
}

// --- Live GPS Geolocation API Implementation ---
function locateUserLiveLocation() {
  const statusEl = document.getElementById('geo-status-text');
  if (!navigator.geolocation) {
    if (statusEl) statusEl.innerText = "Geolocation not supported on this device";
    alert("Geolocation is not supported by your browser.");
    return;
  }

  if (statusEl) {
    statusEl.innerText = "Acquiring GPS Satellite Signal...";
    statusEl.className = "text-[10px] text-amber-300 font-mono animate-pulse";
  }

  navigator.geolocation.getCurrentPosition(
    (position) => {
      const lat = position.coords.latitude;
      const lng = position.coords.longitude;
      const accuracy = position.coords.accuracy;

      if (userLiveMarker) wellMap.removeLayer(userLiveMarker);
      if (userLiveAccuracyCircle) wellMap.removeLayer(userLiveAccuracyCircle);

      // Create live user marker
      const userIcon = L.divIcon({
        html: `
          <div style="background: #10b981; width: 20px; height: 20px; border-radius: 50%; border: 3px solid #ffffff; box-shadow: 0 0 16px #10b981; display: flex; align-items: center; justify-content: center;">
            <div style="width: 6px; height: 6px; background: white; border-radius: 50%;"></div>
          </div>
        `,
        iconSize: [20, 20],
        iconAnchor: [10, 10]
      });

      userLiveMarker = L.marker([lat, lng], { icon: userIcon }).addTo(wellMap);
      userLiveAccuracyCircle = L.circle([lat, lng], {
        radius: accuracy,
        color: '#10b981',
        fillColor: '#10b981',
        fillOpacity: 0.15,
        weight: 1
      }).addTo(wellMap);

      // Calculate distance to active rig
      const dKm = calculateDistanceKm(lat, lng, targetWellData.latitude, targetWellData.longitude);

      userLiveMarker.bindPopup(`
        <div style="padding: 6px; font-family: sans-serif;">
          <div style="color: #10b981; font-weight: bold; font-size: 13px;">📍 YOUR LIVE LOCATION</div>
          <div style="color: #94a3b8; font-size: 11px; margin-top: 2px;">Coordinates: ${lat.toFixed(4)}°N, ${lng.toFixed(4)}°E</div>
          <div style="color: #f59e0b; font-weight: bold; font-size: 11px; margin-top: 4px;">Distance to ONGC Active Rig: ${dKm.toFixed(1)} km</div>
          <div style="color: #38bdf8; font-size: 10px; margin-top: 2px;">GPS Accuracy: ±${Math.round(accuracy)}m</div>
        </div>
      `).openPopup();

      wellMap.setView([lat, lng], 13);

      if (statusEl) {
        statusEl.innerText = `📍 Live GPS: ${lat.toFixed(3)}°N, ${lng.toFixed(3)}°E (${dKm.toFixed(0)}km from Rig)`;
        statusEl.className = "text-[10px] text-emerald-400 font-mono font-bold";
      }
    },
    (err) => {
      console.warn("GPS error:", err);
      if (statusEl) {
        statusEl.innerText = "GPS Access Denied / Defaulting to KG Basin";
        statusEl.className = "text-[10px] text-red-400 font-mono";
      }
      alert("Unable to retrieve location. Please allow browser location access.");
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
  );
}

function calculateDistanceKm(lat1, lon1, lat2, lon2) {
  const R = 6371; // Earth radius in km
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
            Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
            Math.sin(dLon / 2) * Math.sin(dLon / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}
