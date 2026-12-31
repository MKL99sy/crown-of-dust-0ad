export const mainMenuItems = [
	{
		"caption": translate("Quick Battle"),
		"tooltip": translate("Jump straight into a fast 1v1 desert duel as the Arabs (Nabataeans)."),
		"onPress": () => {
			Engine.SwitchGuiPage("page_autostart.xml", {
				"attribs": {
					"mapType": "random",
					"map": "maps/random/arabian_oasis_mobile",
					"script": "arabian_oasis_mobile.js",
					"settings": {
						"Size": 192,
						"Seed": Math.floor(Math.random() * 65535),
						"CircularMap": true,
						"PopCap": 150,
						"StartingResources": 500,
						"CheatsEnabled": false,
						"VictoryConditions": ["conquest_civic_centers"],
						"PlayerData": [
							{
								"Name": Engine.ConfigDB_GetValue("user", "playername.singleplayer") || Engine.GetSystemUsername() || "Commander",
								"Civ": "arab",
								"Team": 0
							},
							{
								"Name": "Petra AI",
								"Civ": "ptol",
								"Team": 1,
								"AI": "petra",
								"AIDiff": 1,
								"AIBehavior": "balanced"
							}
						]
					}
				},
				"playerAssignments": {
					"local": {
						"player": 1,
						"name": Engine.ConfigDB_GetValue("user", "playername.singleplayer") || Engine.GetSystemUsername() || "Commander"
					}
				},
				"storeReplay": true
			});
		}
	},
	{
		"caption": translate("Matches"),
		"tooltip": translate("Start a new single-player game."),
		"onPress": () => {
			Engine.SwitchGuiPage("page_gamesetup.xml");
		}
	},
	{
		"caption": translate("Continue Campaign"),
		"tooltip": translate("Relive history through historical military campaigns."),
		"onPress": () => {
			try
			{
				Engine.SwitchGuiPage(CampaignRun.getCurrentRun().getMenuPath());
			}
			catch (err)
			{
				error("Error opening campaign run:");
				error(err.toString());
			}
		},
		"enabled": () => CampaignRun.hasCurrentRun()
	},
	{
		"caption": translate("Load Game"),
		"tooltip": translate("Load a saved game."),
		"onPress": async () => {
			const gameId = await Engine.OpenChildPage("page_loadgame.xml");
			if (!gameId)
				return;
			const metadata = Engine.StartSavedGame(gameId);
			if (!metadata)
			{
				error("Could not load saved game");
				return;
			}
			Engine.SwitchGuiPage("page_loading.xml", {
				"attribs": metadata.initAttributes,
				"playerAssignments": {
					"local": {
						"player": metadata.playerID,
						"name": Engine.ConfigDB_GetValue("user", "playername.singleplayer") || Engine.GetSystemUsername()
					}
				},
				"savedGUIData": metadata.gui
			});
		}
	},
	{
		"caption": translate("Learn to Play"),
		"tooltip": translate("Learn how to play, start the tutorial, discover the technology trees, and the history behind the civilizations."),
		"submenu": [
			{
				"caption": translate("Tutorial"),
				"tooltip": translate("Start the introductory tutorial."),
				"onPress": () => {
					Engine.SwitchGuiPage("page_autostart.xml", {
						"attribs": {
							"mapType": "scenario",
							"map": "maps/tutorials/introductory_tutorial",
							"settings": { "CheatsEnabled": true },
						},
						"playerAssignments": {
							"local": {
								"player": 1,
								"name": Engine.ConfigDB_GetValue("user", "playername.singleplayer") || Engine.GetSystemUsername()
							}
						},
						"storeReplay": true
					});
				}
			},
			{
				"caption": translate("Tips and Tricks"),
				"tooltip": translate("Discover simple tips, tricks, and game mechanics."),
				"onPress": Engine.OpenChildPage.bind(null, "page_tips.xml", { "tipScrolling": true })
			},
			{
				"caption": translate("Civilization Overview"),
				"tooltip": translate("Learn about the civilizations featured in 0 A.D."),
				"onPress": () => { pageLoop("page_civinfo.xml"); }
			},
			{
				"caption": translate("Structure Tree"),
				"tooltip": translate("View the structure tree of civilizations featured in 0 A.D."),
				"onPress": () => { pageLoop("page_structree.xml"); }
			},
			{
				"caption": translate("Manual"),
				"tooltip": translate("Open the 0 A.D. Game Manual."),
				"onPress": () => { Engine.OpenChildPage("page_manual.xml"); }
			}
		]
	},
	{
		"caption": translate("Options"),
		"tooltip": translate("Adjust game settings."),
		"onPress": () => { Engine.OpenChildPage("page_options.xml"); }
	},
	{
		"caption": translate("Exit"),
		"tooltip": translate("Exit 0 A.D."),
		"onPress": async () => {
			const buttonIndex = await messageBox(
				400, 200,
				translate("Are you sure you want to quit 0 A.D.?"),
				translate("Confirmation"),
				[translate("No"), translate("Yes")]);
			if (buttonIndex === 1)
				Engine.Exit();
		}
	}
];
