"""Write `systems/controls.md` in every language: the PC client's default keys and how a turn is played.

  python3 -I pipeline/controls.py

The facts and sentences are here, not in a table of the client: the build's `keyboard_list` table has
not been read, so the keys come from the official update notices and from screens of the PC client
(SOURCES.md, "Controls"). Needs no cache. `build_systems.py` writes the page too and takes TITLE and
FACT for the system index.
"""

import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "src" / "content" / "docs"
PINS = json.loads((ROOT / "records" / "pins.json").read_text())
VERIFIED = "2026-12-23"  # the day the page was last read against its sources
FOLDERS = {"en": "", "zh-TW": "zh-tw", "zh-CN": "zh-cn", "ja": "ja", "ko": "ko"}
ORDER = list(FOLDERS)
STOVE = "https://page.onstove.com/chaoszeronightmare"

TITLE = dict(zip(ORDER, ("Controls", "操作方法", "操作方法", "操作方法", "조작법")))
FACT = dict(zip(ORDER, ("Cards 1–8, Ego Skills F1–F3, end turn E (2026-05-05)", "卡牌 1–8、自我意識技能 F1–F3、結束回合 E（2026-05-05）", "卡牌 1–8、自我意识技能 F1–F3、结束回合 E（2026-05-05）",
                        "カード 1〜8、エゴスキル F1〜F3、ターン終了 E（2026-05-05）", "카드 1–8, 에고 스킬 F1–F3, 턴 종료 E (2026-05-05)")))
ALIASES = ["Keybinds", "Keyboard shortcuts", "Default keys", "How to play", "快捷鍵", "鍵位", "按鍵", "快捷键", "键位", "按键",
           "ショートカットキー", "キー設定", "キーボード操作", "단축키", "조작키"]
DESC = dict(zip(ORDER, (
    "PC keys of Chaos Zero Nightmare on 2026-05-05: 1 to 8 use a card, F1 to F3 an Ego Skill, E ends the turn.",
    "《卡厄思夢境》PC 版按鍵（2026-05-05）：1 至 8 使用卡牌，F1 至 F3 施放自我意識技能，E 結束回合。",
    "《卡厄思梦境》PC 版按键（2026-05-05）：1 至 8 使用卡牌，F1 至 F3 施放自我意识技能，E 结束回合。",
    "『カオスゼロナイトメア』PC版のキー（2026-05-05）：1〜8がカード、F1〜F3がエゴスキル、Eがターン終了。",
    "《카오스 제로 나이트메어》 PC 단축키(2026-05-05)는 1~8이 카드 사용, F1~F3이 에고 스킬, E가 턴 종료다.")))
APPLIES = dict(zip(ORDER, (
    "Chaos Zero Nightmare, global service: PC client screens of 2026-05-05, update notices to 2026-12-23, client data build {b}",
    "《卡厄思夢境》國際服：2026-05-05 的 PC 客戶端畫面、至 2026-12-23 的更新公告、客戶端資料 build {b}",
    "《卡厄思梦境》国际服：2026-05-05 的 PC 客户端画面、至 2026-12-23 的更新公告、客户端数据 build {b}",
    "『カオスゼロナイトメア』グローバル版：2026-05-05 の PC クライアント画面、2026-12-23 までのアップデートのお知らせ、クライアントデータ build {b}",
    "《카오스 제로 나이트메어》 글로벌 서비스: 2026-05-05의 PC 클라이언트 화면, 2026-12-23까지의 업데이트 공지, 클라이언트 데이터 build {b}")))
CAVEAT = dict(zip(ORDER, (
    "The battle keys are from a screen of 2026-05-05; the updates of 2026-09-30, 2026-10-01 and 2026-11-11 added or moved keys. With Show Keybinds on, the battle screen shows the keys in use.",
    "戰鬥按鍵取自 2026-05-05 的畫面；2026-09-30、2026-10-01、2026-11-11 的更新新增或移動了部分按鍵。開啟「顯示快捷鍵」後，戰鬥畫面會標出實際的按鍵。",
    "战斗按键取自 2026-05-05 的画面；2026-09-30、2026-10-01、2026-11-11 的更新新增或移动了部分按键。开启 Show Keybinds 后，战斗画面会标出实际的按键。",
    "戦闘のキーは 2026-05-05 の画面のもの。2026-09-30、2026-10-01、2026-11-11 のアップデートで追加・変更されたキーがある。ショートカットの表示をオンにすると、戦闘画面に実際のキーが出る。",
    "전투 단축키는 2026-05-05 화면의 것이며, 2026-09-30, 2026-10-01, 2026-11-11 업데이트에서 일부 키가 추가되거나 바뀌었다. 단축키 표시를 켜면 전투 화면에 실제 키가 표시된다.")))

# (url, title in each language); FOOT names the ones a footnote links.
SOURCES = {
    "u0408": (STOVE + "/en/view/12945661", ("04/08 (Wed) Update",) * 5),
    "screen": (STOVE + "/kr/view/13246291", ("PC battle screen and Keybinds tab, player post (STOVE, Korean, 2026-05-05)", "PC 戰鬥畫面與快捷鍵設定畫面，玩家貼文（STOVE，韓文，2026-05-05）", "PC 战斗画面与快捷键设置画面，玩家帖子（STOVE，韩文，2026-05-05）",
               "PC版の戦闘画面とショートカット設定画面、プレイヤーの投稿（STOVE、韓国語、2026-05-05）", "PC 전투 화면과 단축키 설정 화면, 플레이어 글 (STOVE, 2026-05-05)")),
    "map": (STOVE + "/kr/view/13476791", ("Player post on the keybinds in battle (STOVE, Korean, 2026-05-28)", "戰鬥快捷鍵的玩家貼文（STOVE，韓文，2026-05-28）", "战斗快捷键的玩家帖子（STOVE，韩文，2026-05-28）",
            "戦闘のショートカットについてのプレイヤーの投稿（STOVE、韓国語、2026-05-28）", "전투 단축키에 관한 플레이어 글 (STOVE, 2026-05-28)")),
    "tab": (STOVE + "/kr/view/13196804", ("Keybinds tab, player post (STOVE, Korean, 2026-04-30)", "快捷鍵設定畫面，玩家貼文（STOVE，韓文，2026-04-30）", "快捷键设置画面，玩家帖子（STOVE，韩文，2026-04-30）",
            "ショートカット設定画面、プレイヤーの投稿（STOVE、韓国語、2026-04-30）", "단축키 설정 화면, 플레이어 글 (STOVE, 2026-04-30)")),
    "u0429": (STOVE + "/tw/view/13169143", ("4/29(週三)更新資訊",) * 5),
    "u0930": (STOVE + "/en/view/14555091", ("09/30 (Wed) Update Notice",) * 5),
    "u1001": (STOVE + "/tw/view/14559716", ("【公告】10月1日(週四)免維護更新公告",) * 5),
    "fixed": (STOVE + "/kr/view/14584697", ("Player post on the fixed keyboard shortcuts (STOVE, Korean, 2026-10-15)", "鍵盤快捷鍵固定不可改，玩家貼文（STOVE，韓文，2026-10-15）", "键盘快捷键固定不可改，玩家帖子（STOVE，韩文，2026-10-15）",
              "キーボードのショートカットが固定であることについてのプレイヤーの投稿（STOVE、韓国語、2026-10-15）", "키보드 단축키 고정에 관한 플레이어 글 (STOVE, 2026-10-15)")),
    "u1111": (STOVE + "/en/view/14625528", ("11/11(Wed) Update Notice",) * 5),
    "u1202": (STOVE + "/en/view/14659038", ("12/02(Wed) Update Notice",) * 5),
    "client": (PINS["host"] + PINS["build"] + "/main/manifest.ssra.zst", (f"Client data build {PINS['build_number']}: constant_metagame, text",) * 5),
    "pryd": ("https://www.prydwen.gg/chaos-zero-nightmare/guides/combat-explained", ("Prydwen: Combat Basics",) * 5),
    "gwt": ("https://gamewith.net/chaoszeronightmare/70884", ("GameWith: Tenacity and Ravage Guide",) * 5),
    "gwe": ("https://gamewith.net/chaoszeronightmare/70809", ("GameWith: Ego Skill Guide",) * 5),
    "gws": ("https://gamewith.net/chaoszeronightmare/70806", ("GameWith: Stress Management Guide",) * 5),
    "gwc": ("https://gamewith.net/chaoszeronightmare/70803", ("GameWith: Chaos Manifestation",) * 5),
    "gamerch": ("https://gamerch.com/chaoszeronightmare/947157", ("カオゼロ攻略Wiki（Gamerch）: 戦闘画面",) * 5),
    "pf": ("https://www.playforum.net/news/articleView.html?idxno=632939", ("플레이포럼: '카제나' 덱빌딩에 낯선 당신을 위한 전투 핵심 3분 요약",) * 5),
    "dc": ("https://gall.dcinside.com/mgallery/board/view/?id=chaoszero&no=347847", ("디시인사이드: 뉴비용 카제나 전투 기본편 (2026-01-25)",) * 5),
}
FOOT = ["map", "fixed", "pf", "gamerch", "gwt", "gwc", "pryd", "gws"]

# Game words: the client's text and the notices of that language; Simplified Chinese keeps the
# English name where BWIKI has none.
BODY = {
    "en": """## Battle keys

| Action | PC key | Dated | On the screen |
| --- | --- | --- | --- |
| Use a card | 1, 2, 3 … 8 | 2026-05-05 | The number is above the card; 1 is the leftmost card |
| Use an Ego Skill | F1, F2, F3 | 2026-05-05 | Three portraits at the lower left, from top to bottom |
| End the turn | E | 2026-05-05 | Round button with a check mark, lower right |
| [Prayer](/systems/captain-unlocks/) (undo, redraw Ego Skills) | K | 2026-05-05 | Hourglass button above the end-turn button |
| Open the Draw Pile | A | 2026-05-05 | Pile at the left, with the number of cards in it |
| Open the Graveyard | S | 2026-05-05 | Pile at the right |
| Pick option 1, 2 … when a choice opens | 1, 2 … | 2026-05-05 | |
| Move the selection | Arrow keys | 2026-05-05 | |
| Confirm | Enter | 2026-05-05 | |
| Cancel; open the battle menu | Esc | 2026-05-05 | Three bars, upper right |
| Auto-Combat | R | 2026-11-11 | |
| Fast-forward | Ctrl | 2026-11-11 | |

On 2026-05-28 an Ego Skill that needs no target took F1 to F3 and then Enter.[^map] When a card opened a choice of cards, such as cards to discard, the number keys did not pick one.[^map]

Later updates added more battle shortcuts (2026-09-30), moved Alt to Q and Q to End (2026-10-01) and added R and Ctrl (2026-11-11). The keys cannot be changed.[^fixed] Auto-Combat does not work in Story battles; Fast-forward does, except in the tutorial.

## Other keys

| Action | PC key | Dated |
| --- | --- | --- |
| Auto-Proceed | R | 2026-11-11 |
| Fast-forward | Ctrl | 2026-11-11 |
| Quick Menu | Q | 2026-11-11 |
| Story Skip | Z | 2026-11-11 |

Since 2026-09-30 shortcuts also work on the way through Chaos, in Unidentified Areas and for lobby menus, and shortcut functions support the mouse too.

## Show the keys

On PC, open the menu, then Settings, then the Keybinds tab (keyboard icon). Show Keybinds is off by default; when it is on, the battle screen shows each key beside its button. The keys work either way. The mobile client has no Keybinds tab.

## Controller

Controllers work on PC and Google Play Games (PC) since 2026-12-02. The left stick moves a cursor and the confirm button selects what is under it. With a controller connected, Options > Keybinds gains a Controller tab that lists the function of each button and holds the switch Enable Controller (on by default).

## A turn, step by step

| Step | What happens | Key (PC) |
| --- | --- | --- |
| 1. Turn start | 3 AP and [5 cards](/systems/gear-battle/); the hand holds at most 10 | |
| 2. Read the enemies | The number beside an enemy's HP bar is its Action Count; the icon shows what it will do (sword: attack, shield: defend)[^gamerch] | |
| 3. Use cards | A card costs the AP printed at its upper left. Every card used lowers the Action Count by 1; at 0 that enemy acts at once, during your turn | 1 to 8 |
| 4. Use Ego Skills | They cost EP, not AP. Three of up to six are on offer, and each can be used once per battle, and again after its combatant recovers from a Mental Breakdown[^pf] | F1 to F3 |
| 5. End the turn | Unspent AP is lost.[^gamerch] Cards without Retain go to the Graveyard, and the enemies that have not acted yet act | E |

EP comes from using cards and defeating enemies, plus 0.5 per turn, up to 7. When the Draw Pile is empty, the Graveyard is shuffled back into it; Exhausted cards stay out.

## What to watch for

| On the screen | What it means |
| --- | --- |
| Action Count 1 | The next card makes this enemy act |
| Action Count shows × | This enemy has already acted this turn[^gamerch] |
| The bar under an enemy's HP runs out ([Tenacity](/enemies/)) | Ravage: 1 AP back, the enemy's Action Count +1, less Stress for the combatant who caused it. Attack Cards of the enemy's weak Attribute cut Tenacity most. The bar refills on the next turn[^gwt] |
| A combatant's Stress reaches 100 | [Mental Breakdown](/systems/roster-mental-breakdown/): the team's maximum HP drops, the combatant's Ego Skill is disabled and their cards turn into Breakdown Cards |
| Breakdown Cards in the hand | Use them to recover: [5 the first time, 1 more each time after](/systems/gear-battle/). The combatant's Ego Skill then costs 4 EP less[^pryd] |
| A card glows at its upper left (in Chaos) | Using it brings an Epiphany[^gwc] |

Stress rises at the end of a turn[^gws] and when a combatant loses HP; a hit that a Shield blocks in full adds none.

## Prayer

| Prayer | Hourglasses |
| --- | --- |
| Undo the Last Action | 1 |
| EP Skill Redraw | 2 |
| Undo Current Turn | 3 |

## In Chaos

- The route forks: choose the next area. Battles give Credits, battles with elite monsters also equipment.[^gwc]
- An [Unidentified Area](/systems/explore/) offers numbered options, each with its own result.
- A Safe Zone restores HP and Stress, or sells cards as training.[^gwc]
- The deck and equipment of a run are kept as [Save Data](/systems/save-data/), whose points have a limit.
""",
    "zh-TW": """## 戰鬥按鍵

| 動作 | PC 按鍵 | 依據日期 | 畫面位置 |
| --- | --- | --- | --- |
| 使用卡牌 | 1、2、3 … 8 | 2026-05-05 | 數字標在卡牌上方，最左邊的卡牌是 1 |
| 施放自我意識技能 | F1、F2、F3 | 2026-05-05 | 左下角三個頭像，由上到下 |
| 結束回合 | E | 2026-05-05 | 右下角有勾號的圓形按鈕 |
| [祈願](/zh-tw/systems/captain-unlocks/)（還原行動、重抽自我意識技能） | K | 2026-05-05 | 結束回合按鈕上方的沙漏按鈕 |
| 查看抽牌堆 | A | 2026-05-05 | 左側的牌堆，旁邊是剩餘張數 |
| 查看墳墓 | S | 2026-05-05 | 右側的牌堆 |
| 出現選項時選第 1、2 … 項 | 1、2 … | 2026-05-05 | |
| 移動選取位置 | 方向鍵 | 2026-05-05 | |
| 確認 | Enter | 2026-05-05 | |
| 取消；開啟戰鬥選單 | Esc | 2026-05-05 | 右上角的三條線 |
| 自動戰鬥 | R | 2026-11-11 | |
| 加速 | Ctrl | 2026-11-11 | |

2026-05-28 時，不需指定目標的自我意識技能要先按 F1 至 F3，再按 Enter 才會施放。[^map]卡牌效果要求選擇卡牌時（例如選擇要丟棄的卡牌），數字鍵沒有作用。[^map]

之後的更新增加了戰鬥中的快捷鍵（2026-09-30），把 Alt 改為 Q、Q 改為 End（2026-10-01），並加入 R 與 Ctrl（2026-11-11）。按鍵不能更改。[^fixed]故事戰鬥不能使用自動戰鬥，但可以加速；教學期間不能加速。

## 其他按鍵

| 動作 | PC 按鍵 | 依據日期 |
| --- | --- | --- |
| 自動進行 | R | 2026-11-11 |
| 加速 | Ctrl | 2026-11-11 |
| 快捷選單 | Q | 2026-11-11 |
| 跳過故事 | Z | 2026-11-11 |

2026-09-30 起，在卡厄思中前進、在「未知區域」與大廳的各選單也能用快捷鍵，快捷鍵功能也支援滑鼠操作。

## 顯示按鍵

在 PC 上開啟選單，進入設定，選「設定快捷鍵」分頁（鍵盤圖示）。「顯示快捷鍵」預設關閉；開啟後，戰鬥畫面會在各按鈕旁標出按鍵。關閉時按鍵一樣有效。手機版沒有「設定快捷鍵」分頁。

## 遊戲手把

2026-12-02 起，PC 與 Google Play Games（PC）可以使用遊戲手把。左類比搖桿移動游標，確認鍵選取游標所在的項目。連接手把後，「選項＞設定快捷鍵」會多出遊戲手把分頁，列出每個按鈕的功能，也可以在此關閉手把輸入（預設開啟）。

## 一回合的流程

| 步驟 | 內容 | 按鍵（PC） |
| --- | --- | --- |
| 1. 回合開始 | 獲得 3 AP，抽 [5 張卡牌](/zh-tw/systems/gear-battle/)；手牌最多 10 張 | |
| 2. 看敵人 | 敵人 HP 條旁的數字是行動次數；圖示是牠接下來的行動（劍是攻擊，盾是防禦）[^gamerch] | |
| 3. 使用卡牌 | 消耗卡牌左上角標示的 AP。每使用一張卡牌，行動次數減 1；減到 0，該敵人立刻在你的回合中行動 | 1 至 8 |
| 4. 施放自我意識技能 | 消耗 EP，不消耗 AP。最多六個技能中會出現三個，每個在一場戰鬥中只能用一次；戰鬥員從崩潰恢復後可以再用[^pf] | F1 至 F3 |
| 5. 結束回合 | 剩餘的 AP 不會留到下一回合。[^gamerch]沒有「保留」的卡牌進入墳墓，接著還沒行動的敵人行動 | E |

使用卡牌、擊敗敵人都會累積 EP，每回合另外增加 0.5，上限 7。抽牌堆用完時，墳墓的卡牌會洗回抽牌堆；已消滅的卡牌不會回來。

## 看到什麼、代表什麼

| 畫面 | 意思 |
| --- | --- |
| 行動次數是 1 | 再用一張卡牌，這名敵人就會行動 |
| 行動次數顯示 × | 這名敵人本回合已經行動過[^gamerch] |
| 敵人 HP 下方的[韌性](/zh-tw/enemies/)條歸零 | 擊破：恢復 1 AP，敵人的行動次數加 1，造成擊破的戰鬥員壓力減少。用敵人弱點屬性的攻擊卡牌削減最多。韌性在下一回合恢復[^gwt] |
| 戰鬥員的壓力達到 100 | [崩潰](/zh-tw/systems/roster-mental-breakdown/)：隊伍的最大 HP 降低，該戰鬥員不能施放自我意識技能，卡牌變成崩潰卡牌 |
| 手牌中有崩潰卡牌 | 使用崩潰卡牌來恢復：[第一次 5 張，之後每次多 1 張](/zh-tw/systems/gear-battle/)。恢復後，該戰鬥員的自我意識技能少消耗 4 EP[^pryd] |
| 卡牌左上角發光（卡厄思中） | 使用這張卡牌會出現靈光一閃[^gwc] |

回合結束時[^gws]與戰鬥員損失 HP 時，壓力會上升；護盾完全擋下的攻擊不會增加壓力。

## 祈願

| 祈願 | 沙漏 |
| --- | --- |
| 「還原最後行動」 | 1 |
| 「重新抽取EP技能」 | 2 |
| 「還原目前回合」 | 3 |

## 在卡厄思中

- 路線有分岔：選擇下一個區域。戰鬥給信用點數，精英怪物的戰鬥還給裝備。[^gwc]
- [「未知區域」](/zh-tw/systems/explore/)會列出有編號的選項，各有不同結果。
- 安全區域可以恢復 HP 與壓力，或以訓練購買卡牌。[^gwc]
- 一次探索的牌組與裝備會留作[存檔資料](/zh-tw/systems/save-data/)，其點數有上限。
""",
    "zh-CN": """## 战斗按键

| 动作 | PC 按键 | 依据日期 | 画面位置 |
| --- | --- | --- | --- |
| 使用卡牌 | 1、2、3 … 8 | 2026-05-05 | 数字标在卡牌上方，最左边的卡牌是 1 |
| 施放自我意识技能 | F1、F2、F3 | 2026-05-05 | 左下角三个头像，由上到下 |
| 结束回合 | E | 2026-05-05 | 右下角有勾号的圆形按钮 |
| [Prayer](/zh-cn/systems/captain-unlocks/)（还原行动、重抽自我意识技能） | K | 2026-05-05 | 结束回合按钮上方的沙漏按钮 |
| 查看抽牌堆 | A | 2026-05-05 | 左侧的牌堆，旁边是剩余张数 |
| 查看墓地 | S | 2026-05-05 | 右侧的牌堆 |
| 出现选项时选第 1、2 … 项 | 1、2 … | 2026-05-05 | |
| 移动选取位置 | 方向键 | 2026-05-05 | |
| 确认 | Enter | 2026-05-05 | |
| 取消；打开战斗菜单 | Esc | 2026-05-05 | 右上角的三条线 |
| 自动战斗 | R | 2026-11-11 | |
| 加速 | Ctrl | 2026-11-11 | |

2026-05-28 时，不需指定目标的自我意识技能要先按 F1 至 F3，再按 Enter 才会施放。[^map]卡牌效果要求选择卡牌时（例如选择要丢弃的卡牌），数字键不起作用。[^map]

之后的更新增加了战斗中的快捷键（2026-09-30），把 Alt 改为 Q、Q 改为 End（2026-10-01），并加入 R 与 Ctrl（2026-11-11）。按键不能更改。[^fixed]剧情战斗不能使用自动战斗，但可以加速；教学期间不能加速。

## 其他按键

| 动作 | PC 按键 | 依据日期 |
| --- | --- | --- |
| 自动进行 | R | 2026-11-11 |
| 加速 | Ctrl | 2026-11-11 |
| 快捷菜单 | Q | 2026-11-11 |
| 跳过剧情 | Z | 2026-11-11 |

2026-09-30 起，在卡厄思中前进、在 Unidentified Area 与大厅的各菜单也能用快捷键，快捷键功能也支持鼠标操作。

## 显示按键

在 PC 上打开菜单，进入设置，选 Keybinds 标签页（键盘图标）。Show Keybinds 默认关闭；开启后，战斗画面会在各按钮旁标出按键。关闭时按键一样有效。手机版没有 Keybinds 标签页。

## 手柄

2026-12-02 起，PC 与 Google Play Games（PC）可以使用手柄。左摇杆移动光标，确认键选取光标所在的项目。连接手柄后，Options > Keybinds 会多出 Controller 标签页，列出每个按钮的功能，也可以在此关闭手柄输入（默认开启）。

## 一回合的流程

| 步骤 | 内容 | 按键（PC） |
| --- | --- | --- |
| 1. 回合开始 | 获得 3 AP，抽 [5 张卡牌](/zh-cn/systems/gear-battle/)；手牌最多 10 张 | |
| 2. 看敌人 | 敌人 HP 条旁的数字是行动计数；图标是它接下来的行动（剑是攻击，盾是防御）[^gamerch] | |
| 3. 使用卡牌 | 消耗卡牌左上角标示的 AP。每使用一张卡牌，行动计数减 1；减到 0，该敌人立刻在你的回合中行动 | 1 至 8 |
| 4. 施放自我意识技能 | 消耗 EP，不消耗 AP。最多六个技能中会出现三个，每个在一场战斗中只能用一次；战斗员从崩溃恢复后可以再用[^pf] | F1 至 F3 |
| 5. 结束回合 | 剩余的 AP 不会留到下一回合。[^gamerch]没有「保留」的卡牌进入墓地，接着还没行动的敌人行动 | E |

使用卡牌、击败敌人都会累积 EP，每回合另外增加 0.5，上限 7。抽牌堆用完时，墓地的卡牌会洗回抽牌堆；已消耗的卡牌不会回来。

## 看到什么、代表什么

| 画面 | 意思 |
| --- | --- |
| 行动计数是 1 | 再用一张卡牌，这名敌人就会行动 |
| 行动计数显示 × | 这名敌人本回合已经行动过[^gamerch] |
| 敌人 HP 下方的[韧性](/zh-cn/enemies/)条归零 | 击破：恢复 1 AP，敌人的行动计数加 1，造成击破的战斗员压力减少。用敌人弱点属性的攻击卡牌削减最多。韧性在下一回合恢复[^gwt] |
| 战斗员的压力达到 100 | [崩溃](/zh-cn/systems/roster-mental-breakdown/)：队伍的最大 HP 降低，该战斗员不能施放自我意识技能，卡牌变成崩溃卡牌 |
| 手牌中有崩溃卡牌 | 使用崩溃卡牌来恢复：[第一次 5 张，之后每次多 1 张](/zh-cn/systems/gear-battle/)。恢复后，该战斗员的自我意识技能少消耗 4 EP[^pryd] |
| 卡牌左上角发光（卡厄思中） | 使用这张卡牌会出现灵光一闪[^gwc] |

回合结束时[^gws]与战斗员损失 HP 时，压力会上升；护盾完全挡下的攻击不会增加压力。

## Prayer

| Prayer | 沙漏 |
| --- | --- |
| Undo the Last Action | 1 |
| EP Skill Redraw | 2 |
| Undo Current Turn | 3 |

## 在卡厄思中

- 路线有分岔：选择下一个区域。战斗给信用点数，精英怪物的战斗还给装备。[^gwc]
- [Unidentified Area](/zh-cn/systems/explore/) 会列出有编号的选项，各有不同结果。
- Safe Zone 可以恢复 HP 与压力，或通过训练购买卡牌。[^gwc]
- 一次探索的牌组与装备会留作[存档](/zh-cn/systems/save-data/)，其点数有上限。
""",
    "ja": """## 戦闘のキー

| 操作 | PCのキー | 時点 | 画面の位置 |
| --- | --- | --- | --- |
| カードを使う | 1、2、3 … 8 | 2026-05-05 | 数字はカードの上に出る。左端のカードが 1 |
| エゴスキルを使う | F1、F2、F3 | 2026-05-05 | 左下の 3 つの顔アイコン、上から順 |
| ターンを終了する | E | 2026-05-05 | 右下のチェックマークの丸いボタン |
| [祈願](/ja/systems/captain-unlocks/)（行動の巻き戻し、エゴスキルの引き直し） | K | 2026-05-05 | ターン終了ボタンの上の砂時計のボタン |
| 山札を見る | A | 2026-05-05 | 左のカードの束。横の数字は残り枚数 |
| 墓地を見る | S | 2026-05-05 | 右のカードの束 |
| 選択肢が出たときに 1、2 … 番目を選ぶ | 1、2 … | 2026-05-05 | |
| 選択位置を動かす | 矢印キー | 2026-05-05 | |
| 決定 | Enter | 2026-05-05 | |
| 取り消し、戦闘メニューを開く | Esc | 2026-05-05 | 右上の三本線 |
| 自動戦闘 | R | 2026-11-11 | |
| 倍速 | Ctrl | 2026-11-11 | |

2026-05-28 には、対象を指定しないエゴスキルは F1〜F3 のあとに Enter を押すと発動した。[^map]カードの効果でカードを選ぶとき（捨てるカードの選択など）は、数字キーが効かなかった。[^map]

その後のアップデートで戦闘中のショートカットが増え（2026-09-30）、Alt が Q に、Q が End に変わり（2026-10-01）、R と Ctrl が加わった（2026-11-11）。キーは変更できない。[^fixed]ストーリー戦闘では自動戦闘を使えないが、倍速は使える。チュートリアル中は倍速も使えない。

## その他のキー

| 操作 | PCのキー | 時点 |
| --- | --- | --- |
| 自動進行 | R | 2026-11-11 |
| 倍速 | Ctrl | 2026-11-11 |
| クイックメニュー | Q | 2026-11-11 |
| ストーリースキップ | Z | 2026-11-11 |

2026-09-30 から、カオスを進むとき、「未確認エリア」、ロビーの各メニューでもショートカットが使え、ショートカットの機能はマウス操作にも対応する。

## キーを表示する

PCでメニューを開き、設定の「ショートカット設定」タブ（キーボードのアイコン）を選ぶ。ショートカットの表示は初期設定でオフ。オンにすると、戦闘画面の各ボタンの横にキーが出る。オフでもキーは効く。モバイル版に「ショートカット設定」タブはない。

## ゲームパッド

2026-12-02 から、PC と Google Play Games（PC）でゲームパッドを使える。左スティックでカーソルを動かし、決定ボタンでカーソルの位置の項目を選ぶ。ゲームパッドをつなぐと「オプション > ショートカット設定」にゲームパッドのタブが増え、各ボタンの機能が並ぶ。ゲームパッドの入力はここでオフにできる（初期設定はオン）。

## 1ターンの流れ

| 手順 | 内容 | キー（PC） |
| --- | --- | --- |
| 1. ターン開始 | AP 3 を得て[カードを 5 枚](/ja/systems/gear-battle/)引く。手札は最大 10 枚 | |
| 2. 敵を見る | 敵の HP バーの横の数字が行動カウント。アイコンは次の行動（剣は攻撃、盾は防御）[^gamerch] | |
| 3. カードを使う | カードの左上に書かれた AP を消費する。カードを 1 枚使うごとに行動カウントが 1 減り、0 になった敵はこちらのターン中にすぐ行動する | 1〜8 |
| 4. エゴスキルを使う | AP ではなく EP を消費する。最大 6 つのうち 3 つが並び、それぞれ 1 戦闘に 1 回使える。戦闘員が崩壊から回復すると、もう一度使える[^pf] | F1〜F3 |
| 5. ターン終了 | 残った AP は次のターンに持ち越せない。[^gamerch]「保存」のないカードは墓地に行き、行動を終えていない敵が行動する | E |

EP はカードを使うか敵を倒すとたまり、ターンごとに 0.5 増える。上限は 7。山札がなくなると墓地のカードが山札に戻る。消滅したカードは戻らない。

## 画面の見方

| 画面 | 意味 |
| --- | --- |
| 行動カウントが 1 | 次にカードを使うと、その敵が行動する |
| 行動カウントが × | その敵はこのターンの行動を終えている[^gamerch] |
| 敵の HP の下の[強靭度](/ja/enemies/)がなくなる | 撃破：AP が 1 戻り、敵の行動カウントが 1 増え、撃破した戦闘員のストレスが減る。敵の弱点属性の攻撃カードが強靭度を最も多く削る。強靭度は次のターンに戻る[^gwt] |
| 戦闘員のストレスが 100 になる | [崩壊](/ja/systems/roster-mental-breakdown/)：チームの最大 HP が下がり、その戦闘員はエゴスキルを使えず、カードが崩壊カードに替わる |
| 手札に崩壊カードがある | 崩壊カードを使って回復する。[初回は 5 枚、以後は 1 回ごとに 1 枚増える](/ja/systems/gear-battle/)。回復後、その戦闘員のエゴスキルの消費 EP が 4 減る[^pryd] |
| カードの左上が光る（カオスの中） | そのカードを使うとヒラメキが起こる[^gwc] |

ターン終了時[^gws]と、戦闘員が HP を失ったときにストレスが増える。シールドで完全に防いだ攻撃では増えない。

## 祈願

| 祈願 | 砂時計 |
| --- | --- |
| 最後の行動を巻き戻す | 1 |
| エゴスキルをもう一度引く | 2 |
| ターンを巻き戻す | 3 |

## カオスの中

- ルートが分かれ、次のエリアを選ぶ。戦闘でクレジット、エリートとの戦闘では装備も手に入る。[^gwc]
- [「未確認エリア」](/ja/systems/explore/)では番号のついた選択肢が並び、結果はそれぞれ違う。
- セーフティエリアでは HP とストレスを回復するか、訓練でカードを買う。[^gwc]
- 1 回の探査のデッキと装備は[セーブデータ](/ja/systems/save-data/)として残り、そのポイントには上限がある。
""",
    "ko": """## 전투 단축키

| 동작 | PC 키 | 기준일 | 화면 위치 |
| --- | --- | --- | --- |
| 카드 사용 | 1, 2, 3 … 8 | 2026-05-05 | 숫자는 카드 위에 표시되며, 맨 왼쪽 카드가 1이다 |
| 에고 스킬 사용 | F1, F2, F3 | 2026-05-05 | 왼쪽 아래의 초상화 3개, 위에서부터 차례로 |
| 턴 종료 | E | 2026-05-05 | 오른쪽 아래의 체크 표시 원형 버튼 |
| [기원](/ko/systems/captain-unlocks/) (행동 되돌리기, 에고 스킬 다시 뽑기) | K | 2026-05-05 | 턴 종료 버튼 위의 모래시계 버튼 |
| 뽑을 카드 보기 | A | 2026-05-05 | 왼쪽의 카드 더미. 옆의 숫자는 남은 장수 |
| 무덤 보기 | S | 2026-05-05 | 오른쪽의 카드 더미 |
| 선택지가 나오면 1번, 2번 … 선택 | 1, 2 … | 2026-05-05 | |
| 선택 위치 이동 | 방향키 | 2026-05-05 | |
| 확인 | Enter | 2026-05-05 | |
| 취소, 전투 메뉴 열기 | Esc | 2026-05-05 | 오른쪽 위의 세 줄 |
| 자동 전투 | R | 2026-11-11 | |
| 배속 | Ctrl | 2026-11-11 | |

2026-05-28에는 대상을 지정하지 않는 에고 스킬을 쓸 때 F1~F3을 누른 뒤 Enter를 눌러야 했다.[^map] 카드 효과로 카드를 고를 때(버릴 카드 선택 등)는 숫자 키가 작동하지 않았다.[^map]

이후 업데이트에서 전투 중 단축키가 늘었고(2026-09-30), Alt가 Q로, Q가 End로 바뀌었으며(2026-10-01), R과 Ctrl이 추가되었다(2026-11-11). 키는 바꿀 수 없다.[^fixed] 스토리 전투에서는 자동 전투를 쓸 수 없지만 배속은 쓸 수 있다. 튜토리얼 중에는 배속도 적용되지 않는다.

## 그 밖의 키

| 동작 | PC 키 | 기준일 |
| --- | --- | --- |
| 자동 진행 | R | 2026-11-11 |
| 배속 | Ctrl | 2026-11-11 |
| 퀵 메뉴 | Q | 2026-11-11 |
| 스토리 스킵 | Z | 2026-11-11 |

2026-09-30부터 카오스를 진행할 때, 미확인 구역, 로비의 각 메뉴에서도 단축키가 작동하며, 단축키 기능은 마우스 조작도 지원한다.

## 키 표시하기

PC에서 메뉴를 열고 설정의 [단축키 설정] 탭(키보드 아이콘)을 고른다. [단축키 표시]는 기본값이 OFF이며, ON으로 바꾸면 전투 화면의 각 버튼 옆에 키가 표시된다. OFF여도 키는 작동한다. 모바일 클라이언트에는 [단축키 설정] 탭이 없다.

## 게임패드

2026-12-02부터 PC와 Google Play Games(PC)에서 게임패드를 쓸 수 있다. 왼쪽 스틱으로 커서를 움직이고 확인 버튼으로 커서 위치의 항목을 고른다. 게임패드를 연결하면 [옵션 > 단축키 설정]에 게임패드 탭이 생겨 버튼별 기능이 표시되고, 여기서 게임패드 입력을 끌 수 있다(기본값은 ON).

## 한 턴의 흐름

| 단계 | 내용 | 키 (PC) |
| --- | --- | --- |
| 1. 턴 시작 | AP 3을 얻고 [카드 5장](/ko/systems/gear-battle/)을 뽑는다. 핸드는 최대 10장 | |
| 2. 적 확인 | 적 HP 바 옆의 숫자가 행동 카운트이고, 아이콘은 다음 행동이다(검은 공격, 방패는 방어)[^gamerch] | |
| 3. 카드 사용 | 카드 왼쪽 위에 적힌 AP를 쓴다. 카드를 한 장 쓸 때마다 행동 카운트가 1 줄고, 0이 된 적은 내 턴 중에 바로 행동한다 | 1–8 |
| 4. 에고 스킬 사용 | AP가 아니라 EP를 쓴다. 최대 6개 중 3개가 나오며, 각각 전투마다 한 번 쓸 수 있다. 전투원이 붕괴에서 회복하면 다시 쓸 수 있다[^pf] | F1–F3 |
| 5. 턴 종료 | 남은 AP는 다음 턴으로 넘어가지 않는다.[^gamerch] 보존이 없는 카드는 무덤으로 가고, 행동하지 않은 적이 행동한다 | E |

EP는 카드를 쓰거나 적을 처치하면 쌓이고 턴마다 0.5씩 늘며, 최대 7이다. 뽑을 카드가 없으면 무덤의 카드가 뽑을 카드로 돌아간다. 소멸한 카드는 돌아오지 않는다.

## 화면 읽기

| 화면 | 의미 |
| --- | --- |
| 행동 카운트가 1 | 다음 카드를 쓰면 그 적이 행동한다 |
| 행동 카운트가 × | 그 적은 이번 턴에 이미 행동했다[^gamerch] |
| 적 HP 아래의 [강인도](/ko/enemies/)가 0이 된다 | 격파: AP 1 회복, 적의 행동 카운트 +1, 격파한 전투원의 스트레스 감소. 적의 약점 속성 공격 카드가 강인도를 가장 많이 깎는다. 강인도는 다음 턴에 회복된다[^gwt] |
| 전투원의 스트레스가 100이 된다 | [붕괴](/ko/systems/roster-mental-breakdown/): 팀의 최대 HP가 줄고, 그 전투원은 에고 스킬을 쓸 수 없으며 카드가 붕괴 카드로 바뀐다 |
| 핸드에 붕괴 카드가 있다 | 붕괴 카드를 써서 회복한다. [처음에는 5장, 이후 매번 1장씩 늘어난다](/ko/systems/gear-battle/). 회복하면 그 전투원의 에고 스킬 EP 소모가 4 줄어든다[^pryd] |
| 카드 왼쪽 위가 빛난다 (카오스 안) | 그 카드를 쓰면 번뜩임이 일어난다[^gwc] |

턴이 끝날 때[^gws]와 전투원이 HP를 잃을 때 스트레스가 오른다. 실드가 완전히 막은 공격으로는 오르지 않는다.

## 기원

| 기원 | 모래시계 |
| --- | --- |
| 마지막 행동 되돌리기 | 1 |
| EP 스킬 다시 뽑기 | 2 |
| 현재 턴 되돌리기 | 3 |

## 카오스에서

- 경로가 갈라지며 다음 구역을 고른다. 전투는 크레딧을, 엘리트와의 전투는 장비도 준다.[^gwc]
- [미확인 구역](/ko/systems/explore/)에는 번호가 붙은 선택지가 나오며 결과가 각각 다르다.
- 안전 구역에서는 HP와 스트레스를 회복하거나 훈련으로 카드를 산다.[^gwc]
- 한 번의 탐사에서 만든 덱과 장비는 [세이브 데이터](/ko/systems/save-data/)로 남으며, 포인트에는 상한이 있다.
""",
}


def page(lang):
    q = lambda s: json.dumps(s, ensure_ascii=False)
    n = ORDER.index(lang)
    aliases = [a for a in dict.fromkeys(ALIASES + [TITLE[x] for x in ORDER]) if a != TITLE[lang]]
    out = ["---", f"title: {q(TITLE[lang])}", f"description: {q(DESC[lang])}", f"appliesTo: {q(APPLIES[lang].format(b=PINS['build_number']))}",
           f"caveat: {q(CAVEAT[lang])}", f"lastVerified: {VERIFIED}", "aliases:", *[f"  - {q(a)}" for a in aliases], "sources:"]
    for url, titles in SOURCES.values():
        out += [f"  - title: {q(titles[n])}", f"    url: {url}"]
    notes = [f"[^{k}]: [{SOURCES[k][1][n]}]({SOURCES[k][0]})" for k in FOOT]
    return "\n".join(out + ["---", "", BODY[lang].rstrip("\n"), "", *notes, ""])


def main():
    for lang, folder in FOLDERS.items():
        (DOCS / folder / "systems" / "controls.md").write_text(page(lang), encoding="utf-8")
    print("wrote systems/controls.md x", len(FOLDERS))


if __name__ == "__main__":
    main()
