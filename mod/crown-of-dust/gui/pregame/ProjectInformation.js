/**
 * Crown of Dust — تاج الغبار (0 A.D. Release 28 Mobile Arabic Edition)
 * Keeps full attribution to Wildfire Games and Android port author rfsoftware.it.
 */
export const projectInformation = {
	"organizationName": {
		"caption": translate("WILDFIRE GAMES")
	},
	"organizationLogo": {
		"sprite": "WildfireGamesLogo"
	},
	"productLogo": {
		"sprite": "0ADLogo"
	},
	"productBuild": {
		"caption": "Crown of Dust · " + getBuildString()
	},
	"productDescription": {
		"caption": setStringTags(translate("Crown of Dust — Arabic Mobile Edition"), { "font": "sans-bold-14" }) + "\n" +
			translate("0 A.D. R28 Boiorix · Android port: rfsoftware.it")
	}
};

export const communityButtons = [
	{
		"caption": translate("Website"),
		"tooltip": translate("Click to open play0ad.com in your web browser."),
		"size": "8 100%-40 50%-4 100%-6",
		"onPress": () => {
			openURL("https://play0ad.com/");
		}
	},
	{
		"caption": translate("Donate"),
		"tooltip": translate("Help with the project expenses by donating."),
		"size": "50%+4 100%-40 100%-8 100%-6",
		"onPress": () => {
			openURL("https://play0ad.com/community/donate/");
		}
	}
];
