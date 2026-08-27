// Geospatial Store & Interactive Well Map Engine (Leaflet.js)

let wellMap = null;
let radiusCircle = null;
let wellMarkers = {};

function initWellMap(wellsData) {
  if (wellMap) return;

  const targetWell = wellsData.active_well || { latitude: 16.2450, longitude: 82.3520 };
  
  // Initialize Leaflet Map centered on Target Well
  wellMap = L.map('map-container', {
    zoomControl: true,
    attributionControl: false
  }).setView([targetWell.latitude, targetWell.longitude], 12);

  // High-contrast dark tile layer (CartoDB DarkMatter)
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    maxZoom: 18,
    subdomains: 'abcd'
  }).addTo(wellMap);

  // Draw 10km search radius buffer circle
  radiusCircle = L.circle([targetWell.latitude, targetWell.longitude], {
    color: '#0284c7',
    fillColor: '#0284c7',
    fillOpacity: 0.08,
    weight: 1.5,
    dashArray: '4, 6',
    radius: 10000 // 10km default
  }).addTo(wellMap);

  // Plot Target Well with pulsing active rig icon
  const activeIcon = L.divIcon({
    className: 'rig-pulse-marker',
    html: `
      <div style="background: linear-gradient(135deg, #06b6d4, #3b82f6); width: 22px; height: 22px; border-radius: 50%; border: 2.5px solid #ffffff; box-shadow: 0 0 12px #06b6d4; display: flex; align-items: center; justify-content: center;">
        <div style="width: 6px; height: 6px; background: white; border-radius: 50%;"></div>
      </div>
    `,
    iconSize: [22, 22],
    iconAnchor: [11, 11]
  });

  const activeMarker = L.marker([targetWell.latitude, targetWell.longitude], { icon: activeIcon }).addTo(wellMap);
  activeMarker.bindPopup(`
    <div style="padding: 4px; font-family: sans-serif;">
      <div style="color: #38bdf8; font-weight: bold; font-size: 13px;">${targetWell.name} (ACTIVE)</div>
      <div style="color: #94a3b8; font-size: 11px; margin-top: 2px;">Rig: ${targetWell.rig}</div>
      <div style="color: #f59e0b; font-weight: 600; font-size: 11px; margin-top: 4px;">Depth: ${targetWell.current_depth_m}m MD (${targetWell.current_formation})</div>
      <div style="font-size: 11px; color: #10b981; margin-top: 2px;">Status: ${targetWell.status} (12-1/4" Section)</div>
    </div>
  `).openPopup();
  wellMarkers["TARGET-09"] = activeMarker;

  // Plot Offset Wells
  (wellsData.offset_wells || []).forEach(w => {
    let pinColor = '#3b82f6';
    if (w.id === 'WELL-07') pinColor = '#ef4444'; // Red for severe loss
    else if (w.id === 'WELL-11') pinColor = '#f59e0b'; // Amber for stuck pipe
    else if (w.id === 'WELL-15') pinColor = '#3b82f6'; // Blue for gas kick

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
      <div style="padding: 4px; font-family: sans-serif;">
        <div style="color: #ffffff; font-weight: bold; font-size: 12px;">${w.name}</div>
        <div style="color: #94a3b8; font-size: 11px;">Distance: ${w.distance_km} km | TD: ${w.current_depth_m}m</div>
        <div style="color: #f87171; font-weight: 600; font-size: 11px; margin-top: 4px;">⚠️ Hazard: ${w.key_hazard || 'None recorded'}</div>
      </div>
    `);

    // Draw dashed offset trajectory line connecting to Target Well
    L.polyline([[targetWell.latitude, targetWell.longitude], [w.latitude, w.longitude]], {
      color: pinColor,
      weight: 1,
      opacity: 0.4,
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
