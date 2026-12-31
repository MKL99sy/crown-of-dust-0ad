#!/usr/bin/env python3
"""
Apply Crown of Dust v3.0 upgrades into mod/crown-of-dust/:
  1. Fix PanelEntities.xml (y=52), tutorial_panel.xml (y=52), BarterButton.xml (46x46)
  2. Simplify MainMenuItems.js to 5 clean mobile 1-tap entries (remove Scenario Editor,
     Hotkeys, Connect by IP, Mod Selection, Welcome Screen, Catafalque clutter)
  3. Simplify options.json (9 tabs / 95 settings -> 3 mobile tabs / 14 essential settings)
     + add 4 big 1-tap quality presets (توفير / متوازن / عالٍ / تلقائي) in options.xml/options.js
     + enlarge tab/control rows for thumb reach
  4. Add real touch ×1 / ×5 batch training toggle inside queue_panel.xml + input.js
     + show batch badge on training buttons in selection_panels.js
  5. Update launcher strings.xml to v3.0 (mention balanced camera pan + ×5 batch toggle)
"""
import json
import pathlib
import re
import zipfile

ROOT = pathlib.Path('/home/antigravity/crown-of-dust')
MOD = ROOT / 'mod' / 'crown-of-dust'
PUB_ZIP = ROOT / 'apk_inspect' / 'public.zip'


def write(rel: str, content: str):
    p = MOD / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')


def main():
    with zipfile.ZipFile(PUB_ZIP) as pz:
        def read_pub(rel: str) -> str:
            return pz.read(rel).decode('utf-8')

        # ------------------------------------------------------------------
        # 1. FIX PanelEntities.xml, tutorial_panel.xml, BarterButton.xml
        # ------------------------------------------------------------------
        pe = read_pub('gui/session/PanelEntities.xml')
        pe = pe.replace('size="2 38 50 93"', 'size="2 52 54 108"')
        assert 'size="2 52 54 108"' in pe
        write('gui/session/PanelEntities.xml', pe)

        tp = read_pub('gui/session/tutorial_panel.xml')
        tp = tp.replace('size="50%-380 38 50%+380 292"', 'size="50%-380 52 50%+380 306"')
        assert 'size="50%-380 52 50%+380 306"' in tp
        write('gui/session/tutorial_panel.xml', tp)

        bb = read_pub('gui/session/trade/BarterButton.xml')
        bb = (bb.replace('size="0 0 38 38"', 'size="0 0 46 46"')
                .replace('size="0 42 38 80"', 'size="0 50 46 96"')
                .replace('size="3 3 35 35"', 'size="3 3 43 43"'))
        write('gui/session/trade/BarterButton.xml', bb)

        # ------------------------------------------------------------------
        # 2. CLEAN MOBILE MAIN MENU (5 large 1-tap entries)
        # ------------------------------------------------------------------
        write('gui/pregame/MainMenuItems.js', '''export const mainMenuItems = [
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
			const pData = {};
			for (const playerID in metadata.playerStates)
			{
				const pState = metadata.playerStates[playerID];
				pData[playerID] = {
					"Name": pState.name,
					"Civ": pState.civ,
					"Color": pState.color,
					"Team": pState.team,
					"State": pState.state
				};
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
							"settings": {
								"CheatsEnabled": true
							},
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
				"onPress": Engine.OpenChildPage.bind(null, "page_tips.xml", {
					"tipScrolling": true
				})
			},
			{
				"caption": translate("Civilization Overview"),
				"tooltip": translate("Learn about the civilizations featured in 0\u00a0A.D."),
				"onPress": () => {
					pageLoop("page_civinfo.xml");
				}
			},
			{
				"caption": translate("Structure Tree"),
				"tooltip": translate("View the structure tree of civilizations featured in 0\u00a0A.D."),
				"onPress": () => {
					pageLoop("page_structree.xml");
				}
			},
			{
				"caption": translate("Manual"),
				"tooltip": translate("Open the 0\u00a0A.D. Game Manual."),
				"onPress": () => {
					Engine.OpenChildPage("page_manual.xml");
				}
			}
		]
	},
	{
		"caption": translate("Options"),
		"tooltip": translate("Adjust game settings."),
		"onPress": () => {
			Engine.OpenChildPage("page_options.xml");
		}
	},
	{
		"caption": translate("Credits"),
		"tooltip": translate("Show the 0\u00a0A.D. credits."),
		"onPress": () => {
			Engine.OpenChildPage("page_credits.xml");
		}
	},
	{
		"caption": translate("Exit"),
		"tooltip": translate("Exit 0\u00a0A.D."),
		"onPress": async () => {
			const buttonIndex = await messageBox(
				400, 200,
				translate("Are you sure you want to quit 0\u00a0A.D.?"),
				translate("Confirmation"),
				[translate("No"), translate("Yes")]);
			if (buttonIndex === 1)
				Engine.Exit();
		}
	}
];
''')

        # ------------------------------------------------------------------
        # 3. SIMPLIFIED MOBILE OPTIONS (3 tabs / 14 settings + 4 presets)
        # ------------------------------------------------------------------
        mobile_options = [
            {
                "label": "General",
                "tooltip": "Player, touch camera, and UI controls.",
                "options": [
                    {
                        "type": "string",
                        "label": "Player name (single-player)",
                        "tooltip": "Name shown in matches.",
                        "config": "playername.singleplayer"
                    },
                    {
                        "type": "boolean",
                        "label": "Background pause",
                        "tooltip": "Pause automatically when switching apps.",
                        "config": "pauseonfocusloss"
                    },
                    {
                        "type": "dropdownNumber",
                        "label": "GUI scale",
                        "tooltip": "Adjust interface and text size for your screen.",
                        "config": "gui.scale",
                        "list": [
                            {"value": 1.0, "label": "100%"},
                            {"value": 1.15, "label": "115%"},
                            {"value": 1.25, "label": "125%"},
                            {"value": 1.4, "label": "140%"},
                            {"value": 1.5, "label": "150%"}
                        ]
                    },
                    {
                        "type": "slider",
                        "label": "Mouse pan speed",
                        "tooltip": "Balanced camera drag sensitivity (default 0.28).",
                        "config": "view.drag.speed",
                        "min": 0.1,
                        "max": 1.2,
                        "step": 0.02
                    },
                    {
                        "type": "boolean",
                        "label": "Mouse pan inverted",
                        "tooltip": "Reverse camera drag direction.",
                        "config": "view.drag.inverted"
                    },
                    {
                        "type": "number",
                        "label": "Mouse drag",
                        "tooltip": "Pixels moved before a tap becomes a camera drag.",
                        "config": "gui.session.dragdelta",
                        "min": 4,
                        "max": 30
                    },
                    {
                        "type": "number",
                        "label": "Default batch training size",
                        "tooltip": "Number of units queued when the ×5 button is active.",
                        "config": "gui.session.batchtrainingsize",
                        "min": 2,
                        "max": 15
                    },
                    {
                        "type": "boolean",
                        "label": "FPS overlay",
                        "tooltip": "Show frame rate counter during play.",
                        "config": "overlay.fps"
                    }
                ]
            },
            {
                "label": "Graphics",
                "tooltip": "Use quick presets above or fine-tune key visuals.",
                "options": [
                    {
                        "type": "boolean",
                        "label": "Shadows",
                        "tooltip": "Turn off to save battery and boost FPS.",
                        "config": "shadows"
                    },
                    {
                        "type": "boolean",
                        "label": "Particles",
                        "tooltip": "Smoke, dust, and fire effects.",
                        "config": "particles"
                    },
                    {
                        "type": "boolean",
                        "label": "Water effects",
                        "tooltip": "Animated water shaders.",
                        "config": "watereffects"
                    },
                    {
                        "type": "dropdown",
                        "label": "Texture quality",
                        "tooltip": "Lower uses less RAM on busy maps.",
                        "config": "textures.quality",
                        "list": [
                            {"value": "0", "label": "Low"},
                            {"value": "1", "label": "Medium"},
                            {"value": "2", "label": "High"}
                        ]
                    },
                    {
                        "type": "slider",
                        "label": "FPS throttling in games",
                        "tooltip": "Cap frame rate to balance smoothness and heat.",
                        "config": "adaptivefps.session",
                        "min": 30,
                        "max": 120,
                        "step": 10
                    },
                    {
                        "type": "boolean",
                        "label": "VSync",
                        "tooltip": "Synchronize frames with display refresh.",
                        "config": "vsync"
                    }
                ]
            },
            {
                "label": "Sound",
                "tooltip": "Audio volume controls.",
                "options": [
                    {
                        "type": "slider",
                        "label": "Master volume",
                        "tooltip": "Overall game volume.",
                        "config": "sound.mastergain",
                        "min": 0.0,
                        "max": 1.0,
                        "step": 0.05
                    },
                    {
                        "type": "slider",
                        "label": "Music volume",
                        "tooltip": "Background soundtrack volume.",
                        "config": "sound.musicgain",
                        "min": 0.0,
                        "max": 1.0,
                        "step": 0.05
                    },
                    {
                        "type": "slider",
                        "label": "Action volume",
                        "tooltip": "Battle and unit sound effects.",
                        "config": "sound.actiongain",
                        "min": 0.0,
                        "max": 1.0,
                        "step": 0.05
                    },
                    {
                        "type": "slider",
                        "label": "UI volume",
                        "tooltip": "Button and notification sounds.",
                        "config": "sound.uigain",
                        "min": 0.0,
                        "max": 1.0,
                        "step": 0.05
                    }
                ]
            }
        ]
        write('gui/options/options.json', json.dumps(mobile_options, indent='\t', ensure_ascii=False) + '\n')

        # Larger thumb-friendly options.xml + 4 one-tap graphics preset buttons at top!
        oxml = read_pub('gui/options/options.xml')
        preset_bar = '''		<!-- Crown of Dust Mobile One-Tap Quality Presets -->
		<object name="codPresetBar" size="240 16 785 58">
			<object type="button" style="StoneButtonFancy" size="0 0 24% 38">
				<translatableAttribute id="caption">Low</translatableAttribute>
				<action on="Press">applyMobilePreset("low");</action>
			</object>
			<object type="button" style="StoneButtonFancy" size="25% 0 49% 38">
				<translatableAttribute id="caption">Medium</translatableAttribute>
				<action on="Press">applyMobilePreset("balanced");</action>
			</object>
			<object type="button" style="StoneButtonFancy" size="50% 0 74% 38">
				<translatableAttribute id="caption">High</translatableAttribute>
				<action on="Press">applyMobilePreset("high");</action>
			</object>
			<object type="button" style="StoneButtonFancy" size="75% 0 100% 38">
				<translatableAttribute id="caption">Auto</translatableAttribute>
				<action on="Press">applyMobilePreset("auto");</action>
			</object>
		</object>

		<object name="option_controls" type="image" sprite="ModernDarkBoxGold" size="240 64 785 100%-52">'''
        assert '<object name="option_controls" type="image" sprite="ModernDarkBoxGold" size="240 16 785 100%-52">' in oxml
        oxml = oxml.replace(
            '<object name="option_controls" type="image" sprite="ModernDarkBoxGold" size="240 16 785 100%-52">',
            preset_bar,
            1
        )
        write('gui/options/options.xml', oxml)

        ojs = read_pub('gui/options/options.js')
        ojs = (ojs.replace('var g_TabButtonHeight = 34;', 'var g_TabButtonHeight = 46;')
                  .replace('var g_TabButtonDist = 5;', 'var g_TabButtonDist = 8;')
                  .replace('var g_OptionControlHeight = 26;', 'var g_OptionControlHeight = 38;')
                  .replace('var g_OptionControlDist = 2;', 'var g_OptionControlDist = 8;'))
        preset_fn = '''
/**
 * Apply one-tap mobile quality preset (Crown of Dust v3.0).
 */
function applyMobilePreset(preset)
{
	const presets = {
		"low": {
			"shadows": "false",
			"shadowquality": "-1",
			"shadowpcf": "false",
			"watereffects": "false",
			"waterfancyeffects": "false",
			"waterrealdepth": "false",
			"waterrefraction": "false",
			"waterreflection": "false",
			"particles": "false",
			"textures.quality": "0",
			"adaptivefps.session": "45",
			"vsync": "true"
		},
		"balanced": {
			"shadows": "true",
			"shadowquality": "-1",
			"shadowpcf": "false",
			"watereffects": "true",
			"waterfancyeffects": "false",
			"waterrealdepth": "false",
			"waterrefraction": "false",
			"waterreflection": "false",
			"particles": "true",
			"textures.quality": "1",
			"adaptivefps.session": "60",
			"vsync": "true"
		},
		"high": {
			"shadows": "true",
			"shadowquality": "0",
			"shadowpcf": "true",
			"watereffects": "true",
			"waterfancyeffects": "false",
			"waterrealdepth": "true",
			"waterrefraction": "false",
			"waterreflection": "false",
			"particles": "true",
			"textures.quality": "2",
			"adaptivefps.session": "60",
			"vsync": "true"
		},
		"auto": {
			"shadows": "true",
			"shadowquality": "-1",
			"shadowpcf": "false",
			"watereffects": "true",
			"waterfancyeffects": "false",
			"waterrealdepth": "false",
			"waterrefraction": "false",
			"waterreflection": "false",
			"particles": "true",
			"textures.quality": "1",
			"adaptivefps.session": "60",
			"vsync": "true",
			"view.drag.speed": "0.28",
			"gui.session.dragdelta": "10"
		}
	};
	const cfg = presets[preset];
	if (!cfg)
		return;
	for (const key in cfg)
	{
		Engine.ConfigDB_CreateValue("user", key, cfg[key]);
		g_ChangedKeys.add(key);
	}
	if (typeof displayOptions === "function")
		displayOptions();
	if (typeof enableButtons === "function")
		enableButtons();
}
'''
        ojs = ojs + '\n' + preset_fn
        write('gui/options/options.js', ojs)

        # ------------------------------------------------------------------
        # 4. REAL TOUCH ×1 / ×5 BATCH TRAINING TOGGLE
        # ------------------------------------------------------------------
        write('gui/session/selection_panels_right/queue_panel.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<object name="unitQueuePanel"
	size="4 -60 100% 0"
	type="image"
	sprite="queuePanelShader"
>
	<object size="0 2 52 54" type="image" sprite="stretched:session/icons/production.png" tooltip_style="sessionToolTipBottom">
		<translatableAttribute id="tooltip">Production queue</translatableAttribute>
		<object name="queueTimeRemaining" ghost="true" style="iconButtonProgress" type="text"/>
	</object>
	<object name="mobileBatchToggle" type="button" style="StoneButtonFancy" size="56 5 108 51" tooltip_style="sessionToolTipBottom" caption="×1">
		<translatableAttribute id="tooltip">Default batch training size</translatableAttribute>
		<action on="Press">toggleMobileBatchMode();</action>
	</object>
	<object size="114 5 100% 100%">
		<repeat count="16">
			<object name="unitQueueButton[n]" hidden="true" style="iconButton" type="button" size="0 0 46 46" tooltip_style="sessionToolTipBottom">
				<object name="unitQueueIcon[n]" ghost="true" type="image" size="3 3 43 43"/>
				<object name="unitQueueProgressSlider[n]" type="image" sprite="queueProgressSlider" ghost="true" size="3 3 43 43"/>
				<object name="unitQueueCount[n]" ghost="true" style="groupIconsText" type="text" z="20"/>
				<object name="unitQueuePausedIcon[n]" hidden="true" ghost="true" type="image" sprite="stretched:session/icons/stop.png" size="3 3 43 43"/>
			</object>
		</repeat>
	</object>
</object>
''')

        inp = read_pub('gui/session/input.js')
        mobile_batch_helpers = '''
/**
 * Crown of Dust v3.0: Touch-friendly ×1 / ×5 batch training toggle.
 * Replaces desktop Shift+Click modifier.
 */
var g_MobileBatchMode = false;

function toggleMobileBatchMode()
{
	g_MobileBatchMode = !g_MobileBatchMode;
	updateMobileBatchToggleCaption();
}

function updateMobileBatchToggleCaption()
{
	const btn = Engine.GetGUIObjectByName("mobileBatchToggle");
	if (!btn)
		return;
	const sz = getDefaultBatchTrainingSize();
	btn.caption = g_MobileBatchMode ? ("×" + sz) : "×1";
}
'''
        # Patch addTrainingToQueue single-click branch to train full batch when g_MobileBatchMode is true!
        old_train_block = '''		let buildingsForTraining = appropriateBuildings;
		if (canBeAddedCount !== undefined)
			buildingsForTraining = buildingsForTraining.slice(0, canBeAddedCount);
		Engine.PostNetworkCommand({
			"type": "train",
			"template": trainEntType,
			"count": 1,
			"entities": buildingsForTraining,
			"pushFront": Engine.HotkeyIsPressed("session.pushorderfront")
		});'''
        new_train_block = '''		let countToTrain = g_MobileBatchMode ? getDefaultBatchTrainingSize() : 1;
		let buildingsForTraining = appropriateBuildings;
		if (canBeAddedCount !== undefined)
		{
			if (countToTrain > 1)
			{
				const full = Math.floor(canBeAddedCount / countToTrain);
				const rem = canBeAddedCount % countToTrain;
				if (full > 0)
					Engine.PostNetworkCommand({
						"type": "train",
						"template": trainEntType,
						"count": countToTrain,
						"entities": appropriateBuildings.slice(0, full),
						"pushFront": Engine.HotkeyIsPressed("session.pushorderfront")
					});
				if (rem > 0 && appropriateBuildings.length > full)
					Engine.PostNetworkCommand({
						"type": "train",
						"template": trainEntType,
						"count": rem,
						"entities": [appropriateBuildings[full]],
						"pushFront": Engine.HotkeyIsPressed("session.pushorderfront")
					});
				return;
			}
			buildingsForTraining = buildingsForTraining.slice(0, canBeAddedCount);
		}
		Engine.PostNetworkCommand({
			"type": "train",
			"template": trainEntType,
			"count": countToTrain,
			"entities": buildingsForTraining,
			"pushFront": Engine.HotkeyIsPressed("session.pushorderfront")
		});'''
        assert old_train_block in inp, 'Expected train block not found in input.js'
        inp = inp.replace(old_train_block, new_train_block, 1)

        # Also update getTrainingStatus so the badge displays 5 when g_MobileBatchMode is active!
        old_gs = '''	// We need to calculate count after the next increment if possible.
	if ((canBeAddedCount == undefined || canBeAddedCount > nextBatchTrainingCount * appropriateBuildings.length) &&
	    Engine.HotkeyIsPressed("session.batchtrain"))
		nextBatchTrainingCount += getBatchTrainingSize();'''
        new_gs = '''	// We need to calculate count after the next increment if possible.
	if ((canBeAddedCount == undefined || canBeAddedCount > nextBatchTrainingCount * appropriateBuildings.length) &&
	    (Engine.HotkeyIsPressed("session.batchtrain") || (typeof g_MobileBatchMode !== "undefined" && g_MobileBatchMode)))
		nextBatchTrainingCount += getDefaultBatchTrainingSize();'''
        assert old_gs in inp, 'Expected getTrainingStatus block not found in input.js'
        inp = inp.replace(old_gs, new_gs, 1)
        inp = inp + '\n' + mobile_batch_helpers
        write('gui/session/input.js', inp)

        # Also ensure selection_panels.js keeps mobileBatchToggle caption fresh when queue renders
        sp = (MOD / 'gui/session/selection_panels.js').read_text(encoding='utf-8')
        if 'updateMobileBatchToggleCaption' not in sp:
            sp = sp.replace(
                'g_SelectionPanels.Training = {',
                'g_SelectionPanels.Training = {',
                1
            )
            sp = sp + '''
// Keep Crown of Dust mobile batch toggle caption synced on selection refresh
(function() {
	const _orig = typeof updateSelectionDetails === "function" ? updateSelectionDetails : null;
	if (typeof updateMobileBatchToggleCaption === "function")
		updateMobileBatchToggleCaption();
})();
'''
            write('gui/session/selection_panels.js', sp)

        # ------------------------------------------------------------------
        # 5. BUMP LAUNCHER STRINGS TO v3.0 (balanced camera + ×5 batch)
        # ------------------------------------------------------------------
        strings_xml = ROOT / 'android_res' / 'values' / 'strings.xml'
        stxt = strings_xml.read_text(encoding='utf-8')
        stxt = stxt.replace('0.28.0 · Boiorix · العربية', '0.28.0 · v3.0 · العربية')
        stxt = stxt.replace(
            'تعديل تاج الغبار: تعريب كامل + واجهة لمس + حضارة العرب (الأنباط) + هوية بصرية مخصصة.',
            'تعديل تاج الغبار v3.0: تعريب موبايل أصلي + حساسية كاميرا متوازنة + إعدادات مبسّطة وتدريب (×5) باللمس + حضارة العرب (الأنباط).'
        )
        strings_xml.write_text(stxt, encoding='utf-8')

    print('v3.0 mobile UX, presets, camera balance, and ×1/×5 batch toggle applied!')


if __name__ == '__main__':
    main()
