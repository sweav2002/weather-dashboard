// static/app.js

let currentWindow = "day";
const REFRESH_MS = 60 * 1000;  // refresh once every minute

document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("#controls button").forEach(btn => {
        btn.addEventListener("click", () => {
            currentWindow = btn.dataset.window;
            loadData();
        });
    });

    loadData();  
    setInterval(loadData, REFRESH_MS);  // refresh every minute for the new data files
});

async function loadData() {
    document.getElementById("window-label").textContent =
        `Current window: last ${currentWindow}`;

    const seriesResp = await fetch(`/api/series/${currentWindow}`);
    const seriesData = await seriesResp.json();

    const extremesResp = await fetch(`/api/extremes/${currentWindow}`);
    const extremesData = await extremesResp.json();

    renderCharts(seriesData);
    renderExtremes(extremesData);
}

function renderCharts(data) {
    const stations = Object.keys(data.stations);

    // Helper to build traces for both stations for one metric
    function buildTraces(metric) {
        return stations.map(station => {
            const ts = data.stations[station][metric];
            return {
                x: ts.map(p => p.dt),
                y: ts.map(p => p.value),
                name: station,
                mode: "lines",
                type: "scatter"
            };
        });
    }

    // temp chart
    Plotly.newPlot("temp-chart", buildTraces("temperature"), {
        title: "Temperature (°F) by Station",
        xaxis: { title: "Time" },
        yaxis: { title: "Temperature (°F)" }
    });

    // wind speed chart
    Plotly.newPlot("wind-chart", buildTraces("wind_speed"), {
        title: "Wind Speed (mph) by Station",
        xaxis: { title: "Time" },
        yaxis: { title: "Wind Speed (mph)" }
    });

    // wind direction chart
    Plotly.newPlot("winddir-chart", buildTraces("wind_dir"), {
        title: "Wind Direction (°) by Station",
        xaxis: { title: "Time" },
        yaxis: { title: "Direction (°)" }
    });

    // illuminance chart
    Plotly.newPlot("lux-chart", buildTraces("lux"), {
        title: "Illuminance (Lux) by Station",
        xaxis: { title: "Time" },
        yaxis: { title: "Lux" }
    });

    // rain amount chart
    Plotly.newPlot("rain-chart", buildTraces("rain"), {
        title: "Rain Increment (in) by Station",
        xaxis: { title: "Time" },
        yaxis: { title: "Rain (inches)" }
    });
}

// creates the extremes table
function renderExtremes(data) {
    const tbody = document.querySelector("#extremes-table tbody");
    tbody.innerHTML = "";

    for (const [station, metrics] of Object.entries(data.stations)) {
        for (const [field, meta] of Object.entries(metrics)) {
            const row = document.createElement("tr");

            const stationCell = document.createElement("td");
            stationCell.textContent = station;

            const metricCell = document.createElement("td");
            metricCell.textContent = meta.label;

            const minCell = document.createElement("td");
            if (meta.min) {
                minCell.textContent = `${meta.min.value.toFixed(2)} @ ${meta.min.dt}`;
            } else {
                minCell.textContent = "N/A";
            }

            const maxCell = document.createElement("td");
            if (meta.max) {
                maxCell.textContent = `${meta.max.value.toFixed(2)} @ ${meta.max.dt}`;
            } else {
                maxCell.textContent = "N/A";
            }

            row.appendChild(stationCell);
            row.appendChild(metricCell);
            row.appendChild(minCell);
            row.appendChild(maxCell);
            tbody.appendChild(row);
        }
    }
}
