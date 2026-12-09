const colors = ['#174d3a', '#3c8062', '#75a98a'];
const channelNames = ['ActivePower A', 'ActivePower B', 'ActivePower C'];
const select = document.getElementById('buildingSelect');
let sensorChart, dailyChart, hourlyChart;

function makeDatasets(data) {
  return [
    {label: channelNames[0], data: data.a || [], borderColor: colors[0], backgroundColor: colors[0], tension: 0.25},
    {label: channelNames[1], data: data.b || [], borderColor: colors[1], backgroundColor: colors[1], tension: 0.25},
    {label: channelNames[2], data: data.c || [], borderColor: colors[2], backgroundColor: colors[2], tension: 0.25}
  ];
}

function renderBuilding(building) {
  const s = sensorData[building] || {labels: [], a: [], b: [], c: []};
  const d = dailyData[building] || {labels: [], a: [], b: [], c: []};
  const h = hourlyData[building] || {labels: [], a: [], b: [], c: []};

  if (sensorChart) sensorChart.destroy();
  if (dailyChart) dailyChart.destroy();
  if (hourlyChart) hourlyChart.destroy();

  sensorChart = new Chart(document.getElementById('sensorChart'), {
    type: 'bar',
    data: {labels: s.labels, datasets: makeDatasets(s)},
    options: {responsive: true, scales: {y: {beginAtZero: true, title: {display: true, text: 'Active power (W / raw units)'}}}}
  });

  dailyChart = new Chart(document.getElementById('dailyChart'), {
    type: 'line',
    data: {labels: d.labels, datasets: makeDatasets(d)},
    options: {responsive: true, scales: {y: {beginAtZero: true, title: {display: true, text: 'Active power (W / raw units)'}}}}
  });

  hourlyChart = new Chart(document.getElementById('hourlyChart'), {
    type: 'line',
    data: {labels: h.labels.map(x => String(x).padStart(2, '0') + ':00'), datasets: makeDatasets(h)},
    options: {responsive: true, scales: {y: {beginAtZero: true, title: {display: true, text: 'Active power (W / raw units)'}}}}
  });
}

if (select && select.value) {
  renderBuilding(select.value);
  select.addEventListener('change', () => renderBuilding(select.value));
}

const labels = buildingSummary.map(x => x.building);
new Chart(document.getElementById('buildingChart'), {
  type: 'bar',
  data: {
    labels,
    datasets: [
      {label: 'Channel A median', data: buildingSummary.map(x => x.median_a), backgroundColor: colors[0]},
      {label: 'Channel B median', data: buildingSummary.map(x => x.median_b), backgroundColor: colors[1]},
      {label: 'Channel C median', data: buildingSummary.map(x => x.median_c), backgroundColor: colors[2]}
    ]
  },
  options: {responsive: true, scales: {y: {beginAtZero: true, title: {display: true, text: 'Active power (W / raw units)'}}}}
});