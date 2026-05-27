const loader = document.getElementById('loader');
const toggleBtn = document.getElementById('toggle-heatmap');

const map = L.map('map').setView([43.5297, 5.4474], 13);

// Mode clair par defaut (Positron)
L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
    subdomains: 'abcd',
    maxZoom: 20
}).addTo(map);

let markersLayer = L.layerGroup().addTo(map);
let heatLayer = null;
let isHeatmapActive = false;
let globalMapData = [];

function showLoader(show) {
    loader.style.display = show ? 'block' : 'none';
}

async function loadMapData() {
    showLoader(true);
    try {
        const response = await fetch('/api/map_data');
        const json = await response.json();
        
        if (json.status === 'success') {
            globalMapData = json.data;
            drawMarkers();
        } else {
            console.error('Erreur API:', json.message);
        }
    } catch (error) {
        console.error('Erreur:', error);
    } finally {
        showLoader(false);
    }
}

function drawMarkers() {
    markersLayer.clearLayers();
    
    globalMapData.forEach(item => {
        let markerColor = '#3b82f6'; 
        if (item.type_local === 'Appartement') markerColor = '#ff007a';
        else if (item.type_local === 'Maison') markerColor = '#00ff87';
        else if (item.type_local === 'Local industriel. commercial ou assimile') markerColor = '#ffe600';
        
        const circle = L.circleMarker([item.latitude, item.longitude], {
            radius: 5,
            fillColor: markerColor,
            color: markerColor,
            weight: 1,
            opacity: 0.8,
            fillOpacity: 0.5
        });

        const prixStr = item.valeur_fonciere ? item.valeur_fonciere.toLocaleString('fr-FR') + ' EUR' : 'Inconnu';
        const surfaceStr = item.surface_reelle_bati ? item.surface_reelle_bati + ' m2' : 'Inconnue';

        circle.bindPopup('<div class="custom-popup" style="color: #333;"><h4 style="color: var(--accent-color); border-bottom: 1px solid #ccc;">' + (item.type_local || 'Inconnu') + '</h4><p><strong>Prix :</strong> ' + prixStr + '</p><p><strong>Surface :</strong> ' + surfaceStr + '</p></div>');
        
        markersLayer.addLayer(circle);
    });
}

function drawHeatmap() {
    if (heatLayer) map.removeLayer(heatLayer);
    
    const heatData = globalMapData.map(item => {
        let intensity = item.valeur_fonciere ? Math.min(item.valeur_fonciere / 1000000, 1) : 0.1;
        return [item.latitude, item.longitude, intensity];
    });
    
    heatLayer = L.heatLayer(heatData, {
        radius: 20,
        blur: 15,
        maxZoom: 15,
        gradient: {0.4: 'blue', 0.65: 'lime', 1: 'red'}
    });
    
    heatLayer.addTo(map);
}

toggleBtn.addEventListener('click', () => {
    isHeatmapActive = !isHeatmapActive;
    
    if (isHeatmapActive) {
        map.removeLayer(markersLayer);
        drawHeatmap();
        toggleBtn.textContent = '📍 Activer Marqueurs';
        toggleBtn.style.background = '#10b981'; // Vert
    } else {
        if (heatLayer) map.removeLayer(heatLayer);
        markersLayer.addTo(map);
        toggleBtn.textContent = '🔥 Activer Heatmap';
        toggleBtn.style.background = 'var(--accent-color)'; // Bleu
    }
});

const legend = L.control({ position: 'bottomright' });
legend.onAdd = function (map) {
    const div = L.DomUtil.create('div', 'info legend glass-panel');
    div.style.padding = '10px';
    div.style.borderRadius = '8px';
    div.style.color = '#333';
    div.style.backgroundColor = 'rgba(255, 255, 255, 0.8)';
    div.style.fontSize = '0.9rem';

    const categories = [
        { name: 'Appartement', color: '#ff007a' },
        { name: 'Maison', color: '#00ff87' },
        { name: 'Local Commercial', color: '#ffe600' },
        { name: 'Autre', color: '#3b82f6' }
    ];

    let labels = ['<strong style="display:block; margin-bottom:8px;">Legende</strong>'];
    for (let i = 0; i < categories.length; i++) {
        labels.push(
            '<i style="background:' + categories[i].color + '; width: 12px; height: 12px; display: inline-block; border-radius: 50%; margin-right: 8px;"></i> ' +
            categories[i].name
        );
    }
    div.innerHTML = labels.join('<br>');
    return div;
};
legend.addTo(map);

document.addEventListener('DOMContentLoaded', loadMapData);
