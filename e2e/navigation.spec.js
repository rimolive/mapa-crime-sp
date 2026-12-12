const { test, expect } = require("@playwright/test");

const navigationItems = [
	{
		label: "Mapa",
		path: "/",
		content: "O mapa abaixo mostra dados de criminalidade"
	},
	{
		label: "Análise",
		path: "/analise",
		content: "Período do dia que ocorreram os crimes"
	},
	{
		label: "Relatórios",
		path: "/relatorio",
		content: "2003"
	},
	{
		label: "Desenvolvedor",
		path: "/desenvolvedor",
		content: "Todos os dados foram extraídos"
	},
	{
		label: "Sobre",
		path: "/sobre",
		content: "Este projeto visa mostrar os dados de criminalidade"
	}
];

for (const item of navigationItems) {
	test(`navigates to ${item.label}`, async ({ page }) => {
		await page.goto("./");
		await page.getByRole("navigation").getByRole("link", { name: item.label }).click();

		await expect(page).toHaveURL((url) => url.pathname === `/mapa-crime-sp${item.path}`);
		await expect(page.getByRole("navigation").getByRole("link", { name: item.label }))
			.toHaveAttribute("aria-current", "page");
		await expect(page.locator("body")).toContainText(item.content);
	});
}

test("loads the map data and renders selected crime markers", async ({ page }) => {
	const pageErrors = [];
	let successfulTileResponses = 0;
	page.on("pageerror", (error) => pageErrors.push(error.message));
	page.on("response", (response) => {
		if (response.url().startsWith("https://tile.openstreetmap.org/") && response.ok()) {
			successfulTileResponses += 1;
		}
	});

	await page.goto("./");
	await expect(page.locator("#mapid.leaflet-container")).toBeVisible();
	await expect(page.locator("#map-status")).toContainText(/ocorrências carregadas/);
	await expect(page.locator(".leaflet-control-layers")).toBeVisible();
	await expect.poll(() => successfulTileResponses).toBeGreaterThan(0);

	await page.locator(".leaflet-control-layers-toggle").click();
	const vehicleTheftLayer = page
		.locator(".leaflet-control-layers-overlays label")
		.filter({ hasText: "Furto de Veículo" });
	await vehicleTheftLayer.locator("input").check();
	await expect.poll(() => page.locator("#mapid .leaflet-marker-icon").count()).toBeGreaterThan(0);
	expect(pageErrors).toEqual([]);
});
