var mymap = L.map('mapid', {
	center: [-23.6824, -46.5957],
	zoom: 10
});

var crimeLayers = {
	"Furto de Celular": L.markerClusterGroup(),
	"Furto de Veículo": L.markerClusterGroup(),
	"Homicídio": L.markerClusterGroup(),
	"Latrocínio": L.markerClusterGroup(),
	"Lesão Seguida de Morte": L.markerClusterGroup(),
	"Morte por Intervenção Policial": L.markerClusterGroup(),
	"Roubo de Celular": L.markerClusterGroup(),
	"Roubo de Veículo": L.markerClusterGroup()
};

var crimeIcons = {
	"Furto de Celular": "./img/furto.png",
	"Furto de Veículo": "./img/furtoveiculo.png",
	"Homicídio": "./img/homicidio.png",
	"Latrocínio": "./img/latrocinio.jpg",
	"Lesão Seguida de Morte": "./img/lesaomorte.png",
	"Morte por Intervenção Policial": "./img/mortepolicial.jpg",
	"Roubo de Veículo": "./img/rouboveiculo.png"
};

L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
	maxZoom: 19,
	attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}).addTo(mymap);

function escapeHtml(value) {
	return String(value || "").replace(/[&<>"']/g, function (character) {
		return {
			"&": "&amp;",
			"<": "&lt;",
			">": "&gt;",
			'"': "&quot;",
			"'": "&#39;"
		}[character];
	});
}

function addCrime(row) {
	var type = row.tipo;
	if (!row.latitude || !row.longitude || !row.latitude.trim() || !row.longitude.trim()) {
		return;
	}
	var latitude = Number(row.latitude);
	var longitude = Number(row.longitude);

	if (type === "Roubo de Veiculo") {
		type = "Roubo de Veículo";
	}
	if (!crimeLayers[type] || !isFinite(latitude) || !isFinite(longitude)) {
		return;
	}

	var markerOptions = {};
	if (crimeIcons[type]) {
		markerOptions.icon = L.icon({
			iconUrl: crimeIcons[type],
			iconSize: [28, 45]
		});
	}

	var marker = L.marker([latitude, longitude], markerOptions);
	marker.bindPopup(
		"<p><strong>" + escapeHtml(type) + "</strong></p>" +
		"<p><strong>Data:</strong> " + escapeHtml(row.data_ocorrencia) + "</p>" +
		"<p><strong>Endereço:</strong> " + escapeHtml(row.endereco) + "</p>"
	);
	crimeLayers[type].addLayer(marker);
	return true;
}

var mapStatus = document.getElementById("map-status");

d3.csv("data/massa.csv", function (error, rows) {
	if (error) {
		mapStatus.textContent = "Não foi possível carregar os dados do mapa.";
		console.error("Erro ao carregar os dados do mapa:", error);
		return;
	}

	var loadedCount = 0;
	rows.forEach(function (row) {
		if (addCrime(row)) {
			loadedCount += 1;
		}
	});
	Object.keys(crimeLayers).forEach(function (type) {
		crimeLayers[type].addTo(mymap);
	});
	L.control.layers(null, crimeLayers).addTo(mymap);
	mapStatus.textContent = loadedCount + " ocorrências carregadas.";
});