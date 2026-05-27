Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = "'Inter', sans-serif";

let globalData = [];
let advancedData = [];

let barChartInstance = null;
let doughnutChartInstance = null;
let lineChartInstance = null;
let stackedBarChartInstance = null;
let scatterChartInstance = null;
let donutNeufAncienChartInstance = null;

const communeSelect = document.getElementById('commune-select');
const yearSelect = document.getElementById('year-select');
const loader = document.getElementById('loader');

const kpiPopulation = document.getElementById('kpi-population');
const kpiPrix = document.getElementById('kpi-prix');
const kpiVolume = document.getElementById('kpi-volume');

const neonColors = ['#ff007a', '#00f2fe', '#ffe600', '#00ff87', '#b983ff'];

async function initDashboard() {
    showLoader(true);
    try {
        const [res1, res2] = await Promise.all([
            fetch('/api/data'),
            fetch('/api/advanced_data')
        ]);
        
        const json1 = await res1.json();
        const json2 = await res2.json();
        
        if (json1.status === 'success' && json2.status === 'success') {
            globalData = json1.data;
            advancedData = json2.data;
            populateFilters();
            updateDashboard();
        } else {
            console.error("Erreur API");
        }
    } catch (error) {
        console.error("Erreur de connexion:", error);
    } finally {
        showLoader(false);
    }
}

function showLoader(show) {
    loader.style.display = show ? 'block' : 'none';
}

function populateFilters() {
    const communes = [...new Set(globalData.map(d => d.nom_commune))].sort();
    const annees = [...new Set(globalData.map(d => d.annee))].sort((a, b) => b - a);

    communeSelect.innerHTML = communes.map(c => `<option value="${c}">${c}</option>`).join('');
    yearSelect.innerHTML = annees.map(a => `<option value="${a}">${a}</option>`).join('');

    communeSelect.addEventListener('change', updateDashboard);
    yearSelect.addEventListener('change', updateDashboard);
}

function aggregateData(data) {
    const grouped = {};
    data.forEach(d => {
        if (!grouped[d.type_local]) {
            grouped[d.type_local] = {
                type_local: d.type_local,
                nb_transactions: 0,
                sum_prix_volume: 0,
                population: d.population
            };
        }
        grouped[d.type_local].nb_transactions += d.nb_transactions;
        if (d.mediane_prix_m2) {
            grouped[d.type_local].sum_prix_volume += (d.mediane_prix_m2 * d.nb_transactions);
        }
    });

    return Object.values(grouped).map(g => ({
        type_local: g.type_local,
        nb_transactions: g.nb_transactions,
        mediane_prix_m2: g.nb_transactions > 0 ? (g.sum_prix_volume / g.nb_transactions) : null,
        population: g.population
    }));
}

function updateDashboard() {
    const selectedCommune = communeSelect.value;
    const selectedAnnee = parseInt(yearSelect.value);

    // Filtrage des données principales
    const filteredData = globalData.filter(d => d.nom_commune === selectedCommune && d.annee === selectedAnnee);
    
    // Filtrage des données avancées (Général pour la commune, et Spécifique pour l'année)
    const advCommuneData = advancedData.filter(d => d.nom_commune === selectedCommune);
    const advFilteredData = advCommuneData.filter(d => d.annee === selectedAnnee);

    if (filteredData.length === 0) {
        resetDashboard();
        return;
    }

    const aggregatedData = aggregateData(filteredData);

    // KPIs
    const population = aggregatedData[0].population;
    kpiPopulation.textContent = population ? population.toLocaleString('fr-FR') : 'N/A';

    const totalTransactions = aggregatedData.reduce((acc, curr) => acc + curr.nb_transactions, 0);
    kpiVolume.textContent = totalTransactions.toLocaleString('fr-FR');

    let totalTransactionsWithPrice = 0;
    const sumPrixVolume = aggregatedData.reduce((acc, curr) => {
        if (curr.mediane_prix_m2) {
            totalTransactionsWithPrice += curr.nb_transactions;
            return acc + (curr.mediane_prix_m2 * curr.nb_transactions);
        }
        return acc;
    }, 0);
    
    if (totalTransactionsWithPrice > 0) {
        const prixMedianGlobal = sumPrixVolume / totalTransactionsWithPrice;
        kpiPrix.textContent = `${Math.round(prixMedianGlobal).toLocaleString('fr-FR')} €`;
    } else {
        kpiPrix.textContent = 'N/A';
    }

    // Mise à jour de tous les graphiques
    updateCharts(aggregatedData);
    updateAdvancedCharts(advCommuneData, advFilteredData);
}

function resetDashboard() {
    kpiPopulation.textContent = '--';
    kpiVolume.textContent = '--';
    kpiPrix.textContent = '-- €';
    if(barChartInstance) barChartInstance.destroy();
    if(doughnutChartInstance) doughnutChartInstance.destroy();
    if(lineChartInstance) lineChartInstance.destroy();
    if(stackedBarChartInstance) stackedBarChartInstance.destroy();
    if(scatterChartInstance) scatterChartInstance.destroy();
    if(donutNeufAncienChartInstance) donutNeufAncienChartInstance.destroy();
}

function updateCharts(data) {
    const labels = data.map(d => d.type_local);
    const prices = data.map(d => d.mediane_prix_m2);
    const volumes = data.map(d => d.nb_transactions);

    const ctxBar = document.getElementById('barChart').getContext('2d');
    if (barChartInstance) barChartInstance.destroy();
    barChartInstance = new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Prix Médian (€/m²)',
                data: prices,
                backgroundColor: neonColors.map(c => c + '90'),
                borderColor: neonColors,
                borderWidth: 2,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false }, ticks: { color: '#e2e8f0', font: { weight: '600' } } }
            }
        }
    });

    const ctxDoughnut = document.getElementById('doughnutChart').getContext('2d');
    if (doughnutChartInstance) doughnutChartInstance.destroy();
    doughnutChartInstance = new Chart(ctxDoughnut, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: volumes,
                backgroundColor: neonColors,
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false, cutout: '65%',
            plugins: { legend: { position: 'bottom', labels: { color: '#e2e8f0' } } }
        }
    });
}

function updateAdvancedCharts(allYearsData, currentYearData) {
    // 1. Line Chart (Évolution Temporelle sur toutes les années pour la commune)
    const timeData = {};
    allYearsData.forEach(d => {
        if(d.annee && d.mois) {
            const key = `${d.annee}-${String(d.mois).padStart(2, '0')}`;
            if(!timeData[key]) timeData[key] = 0;
            timeData[key]++;
        }
    });
    const timeKeys = Object.keys(timeData).sort();
    const timeValues = timeKeys.map(k => timeData[k]);

    const ctxLine = document.getElementById('lineChart').getContext('2d');
    if (lineChartInstance) lineChartInstance.destroy();
    lineChartInstance = new Chart(ctxLine, {
        type: 'line',
        data: {
            labels: timeKeys,
            datasets: [{
                label: 'Volume de Ventes',
                data: timeValues,
                borderColor: neonColors[1],
                backgroundColor: neonColors[1] + '40',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false }, ticks: { maxTicksLimit: 10, color: '#94a3b8' } }
            }
        }
    });

    // 2. Stacked Bar Chart (Typologie par nombre de pièces)
    const piecesData = {};
    currentYearData.forEach(d => {
        if(d.nombre_pieces_principales > 0 && d.type_local) {
            let p = d.nombre_pieces_principales;
            if(p > 5) p = 5; // Regrouper T5+
            const label = `T${p}${p===5?'+':''}`;
            if(!piecesData[label]) piecesData[label] = { 'Appartement': 0, 'Maison': 0 };
            if(piecesData[label][d.type_local] !== undefined) {
                piecesData[label][d.type_local]++;
            }
        }
    });
    
    const pieceLabels = ['T1', 'T2', 'T3', 'T4', 'T5+'];
    const apparts = pieceLabels.map(l => piecesData[l] ? piecesData[l]['Appartement'] : 0);
    const maisons = pieceLabels.map(l => piecesData[l] ? piecesData[l]['Maison'] : 0);

    const ctxStacked = document.getElementById('stackedBarChart').getContext('2d');
    if (stackedBarChartInstance) stackedBarChartInstance.destroy();
    stackedBarChartInstance = new Chart(ctxStacked, {
        type: 'bar',
        data: {
            labels: pieceLabels,
            datasets: [
                { label: 'Appartement', data: apparts, backgroundColor: neonColors[0] },
                { label: 'Maison', data: maisons, backgroundColor: neonColors[3] }
            ]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            scales: {
                x: { stacked: true, grid: { display: false }, ticks: { color: '#94a3b8' } },
                y: { stacked: true, grid: { color: 'rgba(255,255,255,0.05)' } }
            },
            plugins: { legend: { labels: { color: '#e2e8f0' } } }
        }
    });

    // 3. Scatter Chart (Terrain vs Prix pour Maisons)
    const scatterData = currentYearData
        .filter(d => d.type_local === 'Maison' && d.surface_terrain > 0 && d.valeur_fonciere > 0)
        .map(d => ({ x: d.surface_terrain, y: d.valeur_fonciere }));
    
    const ctxScatter = document.getElementById('scatterChart').getContext('2d');
    if (scatterChartInstance) scatterChartInstance.destroy();
    scatterChartInstance = new Chart(ctxScatter, {
        type: 'scatter',
        data: {
            datasets: [{
                label: 'Maisons',
                data: scatterData,
                backgroundColor: neonColors[2] + '90',
                borderColor: neonColors[2],
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false,
            scales: {
                x: { 
                    title: { display: true, text: 'Surface Terrain (m²)', color: '#94a3b8' },
                    grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' }
                },
                y: { 
                    title: { display: true, text: 'Prix (€)', color: '#94a3b8' },
                    grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' }
                }
            },
            plugins: { legend: { display: false } }
        }
    });

    // 4. Doughnut Chart (Neuf vs Ancien)
    let neuf = 0;
    let ancien = 0;
    currentYearData.forEach(d => {
        if(d.nature_mutation === "Vente en l'état futur d'achèvement") neuf++;
        else ancien++;
    });

    const ctxDonutNeuf = document.getElementById('donutNeufAncienChart').getContext('2d');
    if (donutNeufAncienChartInstance) donutNeufAncienChartInstance.destroy();
    donutNeufAncienChartInstance = new Chart(ctxDonutNeuf, {
        type: 'doughnut',
        data: {
            labels: ['Ancien (Vente)', 'Neuf (VEFA)'],
            datasets: [{
                data: [ancien, neuf],
                backgroundColor: [neonColors[4], neonColors[0]],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true, maintainAspectRatio: false, cutout: '70%',
            plugins: { legend: { position: 'bottom', labels: { color: '#e2e8f0' } } }
        }
    });
}

document.addEventListener('DOMContentLoaded', initDashboard);
