#!/usr/bin/env python3
"""
Apply Phase B mobile-first UI redesign + fix all 6 clipping/overlap bugs in
mod/crown-of-dust/, using real files extracted from public.zip.
"""
import json
import pathlib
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
        # 1. FIX ALL 6 SESSION HUD CLIPPING / OVERLAP BUGS + MOBILE POLISH
        # ------------------------------------------------------------------
        write('gui/session/TopPanel.xml', '''<?xml version="1.0" encoding="utf-8"?>
<object name="topPanel"
	type="image"
	sprite="topPanel"
	size="-3 0 100%+3 48"
>
	<include directory="gui/session/top_panel/"/>
	<include directory="gui/session/top_panel/IconButtons/"/>
</object>
''')

        write('gui/session/top_panel/MenuButton.xml', '''<?xml version="1.0" encoding="utf-8"?>
<object type="button"
	name="menuButton"
	hotkey="session.gui.menu.toggle"
	size="100%-200 4 100%-8 44"
	style="StoneButtonFancy"
	tooltip_style="sessionToolTip"
	z="100"
>
	<object size="0 -4 100% 0" type="image" sprite="horizontalThinBorder" ghost="true"/>
	<translatableAttribute id="caption">Menu</translatableAttribute>
</object>
''')

        # Move below 48px TopPanel with bigger thumb target
        write('gui/session/GameSpeedControl.xml', '''<?xml version="1.0" encoding="utf-8"?>
<object
	name="gameSpeed"
	type="dropdown"
	style="ModernDropDown"
	size="100%-396 52 100%-216 84"
	hidden="true"
	tooltip_style="sessionToolTip"
	dropdown_size="320"
>
	<translatableAttribute id="tooltip">Choose game speed</translatableAttribute>
</object>
''')

        # Wider container (52px vs 46px button), positioned below 48px TopPanel, fixed progress slider size
        write('gui/session/ResearchProgress.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<object name="researchStartedButtons"
	size="100%-60 52 100%-8 500"
>
	<repeat count="10">
		<object name="researchStartedButton[n]" hidden="true" style="iconButton" type="button" size="0 0 46 46" tooltip_style="sessionToolTipBottom">
			<object name="researchStartedIcon[n]" ghost="true" type="image" size="3 3 43 43"/>
			<object name="researchStartedProgressSlider[n]" type="image" sprite="queueProgressSlider" ghost="true" size="3 3 43 43"/>
			<object name="researchStartedTimeRemaining[n]" ghost="true" style="iconButtonProgress" type="text"/>
			<object name="researchPausedIcon[n]" ghost="true" type="image" sprite="stretched:session/icons/stop.png" size="3 3 43 43"/>
		</object>
	</repeat>
</object>
''')

        # Wider container (52px vs 46px button) so group icons are never clipped
        write('gui/session/session_objects/selection_group_icons.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<object name="unitGroupPanel"
	size="0 50%-252 52 50%+228"
>
	<repeat count="10">
		<object name="unitGroupButton[n]" size="0 0 46 46" type="button" style="iconButton" tooltip_style="sessionToolTipBottomBold">
			<translatableAttribute id="tooltip">Click to select grouped units, double-click to focus the grouped units and right-click to disband the group.</translatableAttribute>
			<object name="unitGroupIcon[n]" size="3 3 43 43" type="image" sprite="groupsIcon" ghost="true"/>
			<object name="unitGroupLabel[n]" type="text" style="largeCenteredOutlinedText" ghost="true"/>
		</object>
	</repeat>
</object>
''')

        # Taller panel (52px tall vs 46px buttons) + wider alert container (150px fits 3x46px)
        write('gui/session/selection_panels_left/alert_panel.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<object name="unitAlertPanel"
	style="TranslucentPanel"
	size="4 100%-56 100%-4 100%-4"
	type="text"
>
	<object size="100%-150 2 100% 100%">
		<repeat count="3">
			<object name="unitAlertButton[n]" hidden="true" style="iconButton" type="button" size="0 0 46 46" tooltip_style="sessionToolTipBottomBold" z="100">
				<object name="unitAlertIcon[n]" type="image" ghost="true" size="3 3 43 43"/>
			</object>
		</repeat>
	</object>
</object>
''')

        write('gui/session/selection_panels_left/stance_panel.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<object name="unitStancePanel"
	style="TranslucentPanel"
	size="4 100%-56 100%-4 100%-4"
	type="text"
>
	<object size="2 2 100% 100%">
		<repeat count="5">
			<object name="unitStanceButton[n]" hidden="true" style="iconButton" type="button" size="0 0 46 46" tooltip_style="sessionToolTipBottomBold" z="100">
				<object name="unitStanceIcon[n]" type="image" ghost="true" size="3 3 43 43"/>
				<object name="unitStanceSelection[n]" hidden="true" type="image" ghost="true" size="3 3 43 43" sprite="stretched:session/icons/corners.png"/>
			</object>
		</repeat>
	</object>
</object>
''')

        # Fix queue_panel button size (was 2 2 40 40 = 38px with 3 3 42 42 icon overflowing!)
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
	<object size="56 5 100% 100%">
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

        # Center unitResearchPairIcon for 46px buttons
        write('gui/session/selection_panels_right/research_panel.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<object name="unitResearchPanel"
	size="6 100%-96 100% 100%"
>
	<object>
		<repeat count="20">
			<object name="unitResearchButton[n]" hidden="true" style="iconButton" type="button" size="0 0 46 46" tooltip_style="sessionToolTipBottom">
				<object name="unitResearchIcon[n]" type="image" ghost="true" size="3 3 43 43"/>
				<object name="unitResearchUnchosenIcon[n]" type="image" hidden="true" ghost="true" size="3 3 43 43" sprite="stretched:session/icons/tech_pair_would_be_unavailable.png"/>
			</object>
		</repeat>
		<repeat count="10">
			<object name="unitResearchPair[n]" hidden="true" size="0 0 46 92">
				<object name="unitResearchPairIcon[n]" type="image" ghost="true" size="12 36 34 56" sprite="stretched:session/icons/vertical_pair.png"/>
			</object>
		</repeat>
	</object>
</object>
''')

        # Bigger in-game pause/menu dropdown buttons for thumb reach
        write('gui/session/Menu.xml', '''<?xml version="1.0" encoding="utf-8"?>
<object name="menuButtonPanel"
	style="StonePanelThinBorder"
	type="image"
	z="70"
	size="100%-224 48 100% 48"
>
	<repeat count="15">
		<object
			type="button"
			size="6 6 100%-6 46"
			style="StoneButtonFancy"
			tooltip_style="sessionToolTip"
			hidden="true"
		/>
	</repeat>
</object>
''')

        # ------------------------------------------------------------------
        # 2. MAIN MENU MOBILE-FIRST REDESIGN (CROWN OF DUST IDENTITY)
        # ------------------------------------------------------------------
        write('gui/pregame/menupanel.xml', '''<?xml version="1.0" encoding="utf-8"?>
<object>

	<object name="pgToolTip" style="TranslucentPanel" type="text" hidden="true" size="100%-340 24 100%-12 220" ghost="true"/>

	<object name="mainMenu" type="image" style="MainMenuPanel" size="28 -2 348 100%+2" z="50">
		<object name="mainMenuButtons" size="12 108 100%-12 430" z="60">
			<repeat count="10">
				<object name="mainMenuButton[n]" type="button" style="StoneButtonFancy" tooltip_style="pgToolTip"/>
			</repeat>
		</object>

		<object name="MainMenuPanelRightBorderTop" type="image" sprite="MainMenuPanelRightBorder" ghost="true" size="100%-2 0 100% 100%"/>
		<object name="MainMenuPanelRightBorderBottom" type="image" sprite="MainMenuPanelRightBorder" ghost="true" size="100%-2 0 100% 100%"/>

		<include file="gui/pregame/ProjectInformation.xml"/>
	</object>

	<object name="submenu" type="image" style="SubmenuPanel" size="28 0 348 0%" hidden="true">
		<object name="submenuButtons" type="image" size="8 6 100%-8 100%-6" tooltip_style="pgToolTip">
			<repeat count="30">
				<object type="button" style="StoneButtonFancy" tooltip_style="pgToolTip"/>
			</repeat>
		</object>
	</object>

	<object name="closeMenuButton" type="button" hotkey="cancel"/>

</object>
''')

        # Larger thumb-friendly main menu buttons (36px tall, 5px gap — fits cleanly on 720p @ gui.scale 1.15)
        mmh = read_pub('gui/pregame/MainMenuItemHandler.js')
        mmh = mmh.replace(
            'MainMenuItemHandler.prototype.ButtonHeight = 28;',
            'MainMenuItemHandler.prototype.ButtonHeight = 36;'
        ).replace(
            'MainMenuItemHandler.prototype.Margin = 4;',
            'MainMenuItemHandler.prototype.Margin = 5;'
        ).replace(
            'MainMenuItemHandler.prototype.MenuSpeed = 1.2;',
            'MainMenuItemHandler.prototype.MenuSpeed = 1.6;'
        )
        assert 'ButtonHeight = 36;' in mmh
        write('gui/pregame/MainMenuItemHandler.js', mmh)

        write('gui/pregame/ProjectInformation.xml', '''<?xml version="1.0" encoding="utf-8"?>
<object>
	<object name="productLogo" type="image" ghost="true" size="50%-108 6 50%+108 100"/>

	<object type="image" style="TranslucentPanelThinBorder" size="12 100%-178 100%-12 100%-78">
		<object name="productDescription" font="sans-12" type="text" textcolor="white" size="10 6 100%-10 100%-44" ghost="true"/>

		<object name="communityButtons">
			<repeat count="10">
				<object type="button" style="StoneButton" tooltip_style="pgToolTip" hidden="true"/>
			</repeat>
		</object>
	</object>

	<object size="4 100%-72 100%-4 100%-38" ghost="true">
		<object name="organizationLogo" type="image" ghost="true" size="50%-14 0 50%+14 26"/>
		<object name="organizationName" type="text" style="MediumTitleText" ghost="true" size="50%-140 24 50%+140 38"/>
	</object>

	<object type="text" name="productBuild" style="MediumTitleText" ghost="true" size="50%-140 100%-30 50%+140 100%-4"/>
</object>
''')

        write('gui/pregame/ProjectInformation.js', '''/**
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
		"caption": setStringTags(translate("Crown of Dust — Arabic Mobile Edition"), { "font": "sans-bold-14" }) + "\\n" +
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
''')

        # Custom Crown of Dust main-menu background with subtle drift
        write('gui/pregame/backgrounds/crown_of_dust.xml', '''<?xml version="1.0" encoding="utf-8"?>
<sprites>
	<sprite name="background-crown-of-dust">
		<image
			texture="pregame/backgrounds/cod_background.png"
			fixed_h_aspect_ratio="1.7778"
			round_coordinates="false"
		/>
	</sprite>
</sprites>
''')

        write('gui/pregame/backgrounds/background.js', '''export const backgrounds = {
	"crown_of_dust": [
		{
			"offset": (time, width) => 0.03 * width * Math.cos(0.03 * time),
			"sprite": "background-crown-of-dust",
			"tiling": true,
		}
	]
};
''')

        # ------------------------------------------------------------------
        # 3. GAME SETUP MOBILE DEFAULT: Small (192 tiles) map size
        # ------------------------------------------------------------------
        ms = json.loads(read_pub('simulation/data/settings/map_sizes.json'))
        for entry in ms['Data']:
            entry.pop('Default', None)
            if entry['Tiles'] == 192:
                entry['Default'] = True
        write('simulation/data/settings/map_sizes.json', json.dumps(ms, indent='\t', ensure_ascii=False) + '\n')

        # ------------------------------------------------------------------
        # 4. LOADING SCREEN TIPS (translated via ar.public-gui-other.po)
        # ------------------------------------------------------------------
        cod_tips = [
            "Crown of Dust Tip: Pinch with two fingers to zoom smoothly, and drag with one finger to pan the battlefield.",
            "Crown of Dust Tip: Double-tap a unit to select all visible units of the same type.",
            "Crown of Dust Tip: Press and hold for 0.38s then drag to draw a selection box around your army.",
            "Crown of Dust Tip: Tap quickly with two fingers to deselect everything or cancel building placement.",
            "Crown of Dust Tip: When placing a building or wall, drag the preview and double-tap to confirm.",
            "Crown of Dust Tip: Start with Small maps for smooth 60 FPS battles and lower battery usage on phones.",
            "Crown of Dust Tip: Arabs (Nabataeans) excel at desert trade routes and fast camel cavalry.",
            "Crown of Dust Tip: Build Markets far apart to maximize Nabataean caravan trade profits.",
            "Crown of Dust Tip: Keep your Civilians gathering food and wood early to reach Town Phase quickly.",
            "Crown of Dust Tip: Adjust UI Scale and shadow quality in Settings to match your screen and temperature.",
            "\"From the red sandstone canyons of Petra, caravans carried frankincense across three empires.\" — Crown of Dust",
            "\"Save your match from the in-game Menu before switching apps.\" — Crown of Dust",
        ]
        orig_quotes = read_pub('gui/text/quotes.txt').strip()
        # Append only if not already present (idempotent)
        existing_lines = set(orig_quotes.splitlines())
        new_lines = [t for t in cod_tips if t not in existing_lines]
        combined = orig_quotes + '\n' + '\n'.join(new_lines) + '\n' if new_lines else orig_quotes + '\n'
        write('gui/text/quotes.txt', combined)
        # Save list of new English tip strings for PO injection
        (ROOT / 'tools' / 'cod_tips.json').write_text(json.dumps(cod_tips, ensure_ascii=False, indent=2), encoding='utf-8')

    print('Mobile UI overlay written cleanly to', MOD)


if __name__ == '__main__':
    main()
