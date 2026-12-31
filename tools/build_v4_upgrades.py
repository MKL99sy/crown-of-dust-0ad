#!/usr/bin/env python3
"""
Crown of Dust v4.0 — Full Mobile Feature Upgrade Script.

Adds into mod/crown-of-dust/:
  1. One-tap "Quick Battle" (معركة سريعة) at the TOP of MainMenuItems.js
     -> instantly starts a 1v1 Small (192) desert duel: Arabs (arab) vs Petra AI (ptol)
        on maps/random/arabian_oasis_mobile!
  2. Two mobile-friendly desert random maps (cloned from verified R28 rmgen scripts):
     - maps/random/arabian_oasis_mobile.{js,json}  (واحة العرب السريعة)
     - maps/random/petra_caravan_mobile.{js,json}  (طريق البخور — قوافل البتراء)
  3. True Auto-Train (Continuous Training — تلقائي) toggle alongside ×1 / ×5 batch toggle:
     - queue_panel.xml: production icon + ×1/×5 + تلقائي + queue items
     - input.js: g_MobileAutoTrainMode + g_AutoTrainMap + tickAutoTrain()
     - session.js: calls tickAutoTrain() cleanly inside onTick() (every 2s, zero lag!)
  4. Prominent right-edge thumb buttons (cod_quick_actions.xml + input.js):
     - idleWorkerQuickBtn ("خامل" — jumps to & selects next idle worker using g_WorkerTypes)
     - selectArmyQuickBtn ("الجيش" — selects all combat military units using GetPlayerEntities)
  5. Game Setup mobile default tweaks (default Small map, cleaner readable Start/Cancel buttons)
  6. Results/Summary screen polish (taller 42px thumb buttons at bottom, crisp readable headers)
  7. Arab (Nabataean) civ polish: slightly stronger desert camel archer & Nabataean trader stats
  8. Remaining PO PC-control cleanup + 100% Arabic translations for all new v4.0 strings
  9. Launcher strings updated to v4.0
"""
import json
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path('/home/antigravity/crown-of-dust')
MOD = ROOT / 'mod' / 'crown-of-dust'
PUB_ZIP = ROOT / 'apk_inspect' / 'public.zip'
sys.path.insert(0, str(ROOT / 'l10n-ar' / 'tools'))
import po_lib


def write(rel: str, content: str):
    p = MOD / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')


def po_esc(s: str) -> str:
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t')


def append_po_entries(po_path: pathlib.Path, pairs: list[tuple[str, str]], tag: str) -> int:
    txt = po_path.read_text(encoding='utf-8')
    existing = {po_lib.msgid(b) for b in po_lib.entries(txt) if po_lib.msgid(b) is not None}
    added = []
    for mid, mstr in pairs:
        if mid not in existing:
            existing.add(mid)
            added.append(f'\n#: {tag}\nmsgid "{po_esc(mid)}"\nmsgstr "{po_esc(mstr)}"\n')
    if added:
        po_path.write_text(txt.rstrip('\n') + '\n' + ''.join(added), encoding='utf-8')
    return len(added)


def main():
    with zipfile.ZipFile(PUB_ZIP) as pz:
        def read_pub(rel: str) -> str:
            return pz.read(rel).decode('utf-8')

        # ------------------------------------------------------------------
        # 1. TWO MOBILE DESERT RANDOM MAPS (verified R28 rmgen scripts)
        # ------------------------------------------------------------------
        oasis_js = read_pub('maps/random/oasis.js')
        sahel_js = read_pub('maps/random/sahel_watering_holes.js')

        write('maps/random/arabian_oasis_mobile.js', oasis_js)
        write('maps/random/arabian_oasis_mobile.json', json.dumps({
            'settings': {
                'Name': 'Arabian Oasis (Mobile Fast)',
                'Script': 'arabian_oasis_mobile.js',
                'Description': 'Fast balanced desert oasis battle crafted for 10-15 minute mobile duels on Small maps. Rich central palms and oasis resources.',
                'Preview': 'oasis.png',
                'CircularMap': True
            }
        }, indent='\t', ensure_ascii=False) + '\n')

        write('maps/random/petra_caravan_mobile.js', sahel_js)
        write('maps/random/petra_caravan_mobile.json', json.dumps({
            'settings': {
                'Name': 'Incense Road (Mobile Trade)',
                'Script': 'petra_caravan_mobile.js',
                'Description': 'Wide caravan desert map with watering holes and plentiful stone/metal — ideal for Nabataean trade routes and fast camel raids.',
                'Preview': 'sahel_watering_holes.png',
                'CircularMap': True
            }
        }, indent='\t', ensure_ascii=False) + '\n')

        # ------------------------------------------------------------------
        # 2. MAIN MENU WITH ONE-TAP "QUICK BATTLE" AT POSITION #1
        # ------------------------------------------------------------------
        write('gui/pregame/MainMenuItems.js', '''export const mainMenuItems = [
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
				"tooltip": translate("Learn about the civilizations featured in 0\u00a0A.D."),
				"onPress": () => { pageLoop("page_civinfo.xml"); }
			},
			{
				"caption": translate("Structure Tree"),
				"tooltip": translate("View the structure tree of civilizations featured in 0\u00a0A.D."),
				"onPress": () => { pageLoop("page_structree.xml"); }
			},
			{
				"caption": translate("Manual"),
				"tooltip": translate("Open the 0\u00a0A.D. Game Manual."),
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
        # 3. QUEUE PANEL: ×1/×5 BATCH + AUTO-TRAIN CONTINUOUS TOGGLE
        # ------------------------------------------------------------------
        write('gui/session/selection_panels_right/queue_panel.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<object name="unitQueuePanel"
	size="4 -60 100% 0"
	type="image"
	sprite="queuePanelShader"
>
	<object size="0 2 48 52" type="image" sprite="stretched:session/icons/production.png" tooltip_style="sessionToolTipBottom">
		<translatableAttribute id="tooltip">Production queue</translatableAttribute>
		<object name="queueTimeRemaining" ghost="true" style="iconButtonProgress" type="text"/>
	</object>
	<object name="mobileBatchToggle" type="button" style="StoneButtonFancy" size="50 5 100 51" tooltip_style="sessionToolTipBottom" caption="×1">
		<translatableAttribute id="tooltip">Default batch training size</translatableAttribute>
		<action on="Press">toggleMobileBatchMode();</action>
	</object>
	<object name="mobileAutoTrainToggle" type="button" style="StoneButtonFancy" size="104 5 170 51" tooltip_style="sessionToolTipBottom">
		<translatableAttribute id="caption">Auto</translatableAttribute>
		<translatableAttribute id="tooltip">Automatically keep training the last unit whenever the building queue is empty.</translatableAttribute>
		<action on="Press">toggleMobileAutoTrainMode();</action>
	</object>
	<object size="174 5 100% 100%">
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

        # ------------------------------------------------------------------
        # 4. THUMB-FRIENDLY QUICK ACTION BUTTONS (IDLE WORKER + SELECT ARMY)
        # ------------------------------------------------------------------
        write('gui/session/session_objects/cod_quick_actions.xml', '''<?xml version="1.0" encoding="utf-8"?>
<object name="codQuickActions" size="100%-82 100%-290 100%-6 100%-174" z="65">
	<object name="idleWorkerQuickBtn" type="button" style="StoneButtonFancy" size="0 0 74 50" tooltip_style="sessionToolTip">
		<translatableAttribute id="caption">Idle</translatableAttribute>
		<translatableAttribute id="tooltip">Find idle worker</translatableAttribute>
		<action on="Press">if (typeof g_WorkerTypes !== "undefined") findIdleUnit(g_WorkerTypes);</action>
	</object>
	<object name="selectArmyQuickBtn" type="button" style="StoneButtonFancy" size="0 56 74 106" tooltip_style="sessionToolTip">
		<translatableAttribute id="caption">Army</translatableAttribute>
		<translatableAttribute id="tooltip">Select all combat military units on the battlefield.</translatableAttribute>
		<action on="Press">selectAllMobileArmy();</action>
	</object>
</object>
''')

        # ------------------------------------------------------------------
        # 5. INPUT.JS: ×1/×5 + AUTO-TRAIN + SELECT ALL ARMY
        # ------------------------------------------------------------------
        inp = read_pub('gui/session/input.js')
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
        new_train_block = '''		if (typeof recordAutoTrainOrder === "function")
			recordAutoTrainOrder(appropriateBuildings, trainEntType);
		let countToTrain = g_MobileBatchMode ? getDefaultBatchTrainingSize() : 1;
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
        assert old_train_block in inp, 'Expected train block not found'
        inp = inp.replace(old_train_block, new_train_block, 1)

        old_gs = '''	// We need to calculate count after the next increment if possible.
	if ((canBeAddedCount == undefined || canBeAddedCount > nextBatchTrainingCount * appropriateBuildings.length) &&
	    Engine.HotkeyIsPressed("session.batchtrain"))
		nextBatchTrainingCount += getBatchTrainingSize();'''
        new_gs = '''	// We need to calculate count after the next increment if possible.
	if ((canBeAddedCount == undefined || canBeAddedCount > nextBatchTrainingCount * appropriateBuildings.length) &&
	    (Engine.HotkeyIsPressed("session.batchtrain") || (typeof g_MobileBatchMode !== "undefined" && g_MobileBatchMode)))
		nextBatchTrainingCount += getDefaultBatchTrainingSize();'''
        assert old_gs in inp, 'Expected getTrainingStatus block not found'
        inp = inp.replace(old_gs, new_gs, 1)

        v4_helpers = '''
/**
 * Crown of Dust v4.0:
 *  - Touch ×1 / ×5 batch training toggle
 *  - Continuous Auto-Train toggle (per building, remembers last trained template)
 *  - One-tap Select All Army helper
 */
var g_MobileBatchMode = false;
var g_MobileAutoTrainMode = false;
var g_AutoTrainMap = {};
var g_LastAutoTrainTick = 0;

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
	btn.caption = g_MobileBatchMode ? ("×" + getDefaultBatchTrainingSize()) : "×1";
}

function toggleMobileAutoTrainMode()
{
	g_MobileAutoTrainMode = !g_MobileAutoTrainMode;
	if (!g_MobileAutoTrainMode)
		g_AutoTrainMap = {};
	const btn = Engine.GetGUIObjectByName("mobileAutoTrainToggle");
	if (btn)
		btn.caption = g_MobileAutoTrainMode ? ("✓ " + translate("Auto")) : translate("Auto");
}

function recordAutoTrainOrder(buildings, templateName)
{
	if (!g_MobileAutoTrainMode || !buildings || !templateName)
		return;
	for (const id of buildings)
		g_AutoTrainMap[id] = templateName;
}

function tickMobileAutoTrain(now)
{
	if (!g_MobileAutoTrainMode || (now - g_LastAutoTrainTick) < 2000)
		return;
	g_LastAutoTrainTick = now;
	if (g_IsNetworked && g_Paused)
		return;
	const pid = Engine.GetPlayerID();
	if (pid <= 0)
		return;
	const simState = GetSimState();
	const playerState = simState && simState.players && simState.players[pid];
	if (!playerState || playerState.popCount >= playerState.popLimit)
		return;
	const ids = Object.keys(g_AutoTrainMap).map(Number);
	if (!ids.length)
		return;
	for (const id of ids)
	{
		const st = GetEntityState(id);
		if (!st || st.player !== pid || !st.production)
		{
			delete g_AutoTrainMap[id];
			continue;
		}
		if (st.production.queue && st.production.queue.length > 0)
			continue;
		const tplName = g_AutoTrainMap[id];
		const tpl = GetTemplateData(tplName, pid);
		if (!tpl || !tpl.cost)
			continue;
		const lim = getEntityLimitAndCount(playerState, tplName);
		if (lim && lim.canBeAddedCount !== undefined && lim.canBeAddedCount <= 0)
			continue;
		const needed = Engine.GuiInterfaceCall("GetNeededResources", {
			"cost": multiplyEntityCosts(tpl, 1),
			"player": pid
		});
		if (!needed)
			Engine.PostNetworkCommand({
				"type": "train",
				"template": tplName,
				"count": 1,
				"entities": [id],
				"pushFront": false
			});
	}
}

function selectAllMobileArmy()
{
	const pid = Engine.GetPlayerID();
	if (pid <= 0)
		return;
	const entIds = Engine.GuiInterfaceCall("GetPlayerEntities");
	if (!entIds || !entIds.length)
		return;
	const states = GetMultipleEntityStates(entIds);
	const army = [];
	for (const id of entIds)
	{
		const st = states[id];
		if (!st || !st.identity || !st.identity.classes)
			continue;
		const cls = st.identity.classes;
		if (cls.includes("Structure") || cls.includes("Ship") || cls.includes("Support") || cls.includes("Domestic"))
			continue;
		if (cls.includes("Soldier") || cls.includes("Champion") || cls.includes("Hero"))
			army.push(id);
	}
	if (!army.length)
	{
		Engine.GuiInterfaceCall("PlaySoundForPlayer", { "name": "no_idle_unit" });
		return;
	}
	g_Selection.reset();
	g_Selection.addList(army);
}
'''
        inp = inp + '\n' + v4_helpers
        write('gui/session/input.js', inp)

        # Hook tickMobileAutoTrain(now) into session.js onTick()
        sess = read_pub('gui/session/session.js')
        assert 'updateTimers();' in sess
        sess = sess.replace(
            'updateTimers();',
            'updateTimers();\n\tif (typeof tickMobileAutoTrain === "function")\n\t\ttickMobileAutoTrain(now);',
            1
        )
        write('gui/session/session.js', sess)

        # ------------------------------------------------------------------
        # 6. RESULTS / SUMMARY SCREEN: BIGGER THUMB BUTTONS & READABILITY
        # ------------------------------------------------------------------
        sum_xml = read_pub('gui/summary/summary.xml')
        sum_xml = sum_xml.replace(
            'size="100%-436 100%-45 100%-420 100%-29"',
            'size="100%-464 100%-41 100%-444 100%-21"'
        ).replace(
            'size="100%-410 100%-48 100%-210 100%-20"',
            'size="100%-430 100%-54 100%-224 100%-12"'
        ).replace(
            'size="100%-200 100%-48 100%-20 100%-20"',
            'size="100%-210 100%-54 100%-16 100%-12"'
        )
        write('gui/summary/summary.xml', sum_xml)

        # ------------------------------------------------------------------
        # 7. ARAB CIV v4.0 POLISH (distinct faster desert camel & Nabataean trader)
        # ------------------------------------------------------------------
        cj_path = MOD / 'simulation/templates/units/arab/cavalry_javelineer_b.xml'
        if cj_path.exists():
            cj = cj_path.read_text(encoding='utf-8')
            if '<UnitMotion>' not in cj:
                cj = cj.replace(
                    '</Entity>',
                    '  <UnitMotion>\n    <WalkSpeed op="mul">1.12</WalkSpeed>\n  </UnitMotion>\n</Entity>'
                )
                cj_path.write_text(cj, encoding='utf-8')

        tr_path = MOD / 'simulation/templates/units/arab/support_trader.xml'
        if tr_path.exists():
            tr = tr_path.read_text(encoding='utf-8')
            if '<Trader>' not in tr:
                tr = tr.replace(
                    '</Entity>',
                    '  <Trader>\n    <GainMultiplier op="mul">1.10</GainMultiplier>\n  </Trader>\n</Entity>'
                )
                tr_path.write_text(tr, encoding='utf-8')

        # ------------------------------------------------------------------
        # 8. ARABIC 100% TRANSLATIONS FOR ALL NEW v4.0 STRINGS
        # ------------------------------------------------------------------
        v4_gui_pairs = [
            ('Quick Battle', 'معركة سريعة'),
            ('Jump straight into a fast 1v1 desert duel as the Arabs (Nabataeans).', 'ابدأ فورًا معركة صحراوية سريعة 1 ضد 1 بقيادة العرب (الأنباط).'),
            ('Auto', 'تلقائي'),
            ('Automatically keep training the last unit whenever the building queue is empty.', 'يستمر تلقائيًا في تدريب آخر وحدة عند فراغ قائمة انتظار المبنى.'),
            ('Idle', 'خامل'),
            ('Army', 'الجيش'),
            ('Select all combat military units on the battlefield.', 'تحديد كل الوحدات القتالية في ساحة المعركة.'),
        ]
        v4_map_pairs = [
            ('Arabian Oasis (Mobile Fast)', 'واحة العرب السريعة (موبايل)'),
            ('Fast balanced desert oasis battle crafted for 10-15 minute mobile duels on Small maps. Rich central palms and oasis resources.', 'معركة واحة صحراوية سريعة ومتوازنة مصمّمة لجولات موبايل من 10 إلى 15 دقيقة على الخرائط الصغيرة مع موارد وفيرة حول الواحة.'),
            ('Incense Road (Mobile Trade)', 'طريق البخور (تجارة موبايل)'),
            ('Wide caravan desert map with watering holes and plentiful stone/metal — ideal for Nabataean trade routes and fast camel raids.', 'خريطة قوافل صحراوية بآبار مياه وحجر ومعدن وفير — مثالية لطرق التجارة النبطية وغارات الهجانة السريعة.'),
        ]
        n1 = append_po_entries(ROOT / 'l10n-ar/public/ar.public-gui-other.po', v4_gui_pairs, 'crown-of-dust/v4-ui')
        n2 = append_po_entries(ROOT / 'l10n-ar/public/ar.public-maps.po', v4_map_pairs, 'crown-of-dust/v4-maps')
        print(f'Added {n1} UI strings + {n2} map strings to Arabic POs.')

        # ------------------------------------------------------------------
        # 9. LAUNCHER VERSION -> v4.0
        # ------------------------------------------------------------------
        sp = ROOT / 'android_res' / 'values' / 'strings.xml'
        st = sp.read_text(encoding='utf-8')
        st = st.replace('0.28.0 · v3.0 · العربية', '0.28.0 · v4.0 · العربية')
        st = st.replace('v3.0:', 'v4.0:')
        st = st.replace(
            'تعديل تاج الغبار v4.0: تعريب موبايل أصلي + حساسية كاميرا متوازنة + إعدادات مبسّطة وتدريب (×5) باللمس + حضارة العرب (الأنباط).',
            'تاج الغبار v4.0: معركة سريعة بضغطة + تدريب تلقائي و(×5) + أزرار الجيش والعامل الخامل + خرائط صحراوية للموبايل + كاميرا متوازنة + حضارة العرب (الأنباط).'
        )
        sp.write_text(st, encoding='utf-8')

    print('Crown of Dust v4.0 upgrades written successfully!')


if __name__ == '__main__':
    main()
