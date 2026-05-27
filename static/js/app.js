Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = "'Inter', sans-serif";

let globalData = [];
let barChartInstance = null;
let doughnutChartInstance = null;

const communeSelect = document.getElementById('commune-select');
const yearSelect = document.getElementById('year-select');
const loader = document.getElementById('loader');

const kpiPopulation = document.getElementById('kpi-population');
const kpiPrix = document.getElementById('kpi-prix');
const kpiVolume = document.getElementById('kpi-volume');

async function initDashboard() {
    showLoader(true);
    try {
        const response = await fetch('/api/data');
        const json = await response.json();
        
        if (json.status === 'success') {
            globalData = json.data;
            populateFilters();
            updateDashboard();
        } else {
            console.error("Erreur API:", json.message);
            alert("Erreur lors de la récupération des données.");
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

    const filteredData = globalData.filter(d => d.nom_commune === selectedCommune && d.annee === selectedAnnee);

    if (filteredData.length === 0) {
        resetDashboard();
        return;
    }

    const aggregatedData = aggregateData(filteredData);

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

    updateCharts(aggregatedData);
}

function resetDashboard() {
    kpiPopulation.textContent = '--';
    kpiVolume.textContent = '--';
    kpiPrix.textContent = '-- €';
    if(barChartInstance) barChartInstance.destroy();
    if(doughnutChartInstance) doughnutChartInstance.destroy();
}

function updateCharts(data) {
    const labels = data.map(d => d.type_local);
    const prices = data.map(d => d.mediane_prix_m2);
    const volumes = data.map(d => d.nb_transactions);

    const neonColors = ['#ff007a', '#00f2fe', '#ffe600', '#00ff87', '#b983ff'];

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
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.05)' }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#e2e8f0', font: { weight: '600' } }
                }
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
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: { 
                    position: 'bottom',
                    labels: { color: '#e2e8f0', font: { size: 14 } }
                }
            }
        }
    });
}

document.addEventListener('DOMContentLoaded', initDashboard);
