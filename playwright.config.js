const { defineConfig, devices } = require("@playwright/test");

module.exports = defineConfig({
	testDir: "./e2e",
	fullyParallel: true,
	reporter: "list",
	use: {
		baseURL: "http://127.0.0.1:4000/mapa-crime-sp/",
		trace: "retain-on-failure"
	},
	projects: [
		{
			name: "chromium",
			use: { ...devices["Desktop Chrome"] }
		}
	],
	webServer: {
		command: "bundle exec jekyll serve --host 127.0.0.1 --port 4000 --baseurl /mapa-crime-sp",
		url: "http://127.0.0.1:4000/mapa-crime-sp/",
		reuseExistingServer: !process.env.CI,
		timeout: 120000
	}
});
