"""Archive and jukebox indexes from the pinned client. No narrative or media assets."""

from collections import Counter

import build_systems as S
import tables as T
from pagetext import cell

INDEX_TABLES = "archive_universe, archive_universe_category, archive_illust, archive_illust_sub_category, music_box, music_box_album"


def words(en, tw, cn, ja, ko):
    return dict(zip(("en", "zh-TW", "zh-CN", "ja", "ko"), (en, tw, cn, ja, ko)))


INDEX_TITLE = words("Archive and jukebox", "圖鑑與點唱機", "图鉴与点唱机", "アーカイブとジュークボックス", "아카이브와 주크박스")
INDEX_FACT = words("48 lore entries, 87 story illustrations", "48 個世界觀項目、87 張故事插畫", "48 个世界观条目、87 张故事插画",
                   "世界観48項目、ストーリーイラスト87枚", "세계관 48개 항목과 스토리 일러스트 87장")
DESCRIPTION = words(
    "Chaos Zero Nightmare has 48 lore entries in six categories and 83 jukebox tracks.",
    "《卡厄思夢境》的世界觀圖鑑有 6 類共 48 個項目，點唱機有 83 首曲目。",
    "《卡厄思梦境》的世界观图鉴有 6 类共 48 个条目，点唱机有 83 首曲目。",
    "『カオスゼロナイトメア』の世界観アーカイブは6分類48項目、ジュークボックスは83曲。",
    "《카오스 제로 나이트메어》의 세계관 아카이브에는 6개 분류에 48개 항목이 있고 주크박스에는 83곡이 있다.")
CAVEAT = words(
    "A single story clear can unlock several illustrations. Two jukebox tracks require their matching music items.",
    "通關一次劇情可能解鎖多張插畫。點唱機有兩首曲目須持有對應的音樂道具。",
    "通关一次剧情可能解锁多张插画。点唱机有两首曲目须持有对应的音乐道具。",
    "1話のクリアで複数のイラストが解放されることがある。ジュークボックスの2曲は対応する音楽アイテムが必要。",
    "스토리 하나를 클리어하면 일러스트가 여러 장 열릴 수 있다. 주크박스의 두 곡은 해당 음악 아이템을 보유해야 한다.")
LORE = words("Lore", "世界觀", "世界观", "世界観", "세계관")
ART = words("Story illustrations", "故事插畫", "故事插画", "ストーリーイラスト", "스토리 일러스트")
GROUP = words("Category", "分類", "分类", "分類", "분류")
ENTRY = words("Entry", "項目", "条目", "項目", "항목")
GATE = words("Unlock condition", "解鎖條件", "解锁条件", "解放条件", "해금 조건")
LEVEL = words("Captain Lv. {}", "艦長等級 {}", "舰长等级 {}", "艦長レベル{}", "함장 레벨 {}")
CLEAR = words("Clear {}", "通關 {}", "通关 {}", "{}クリア", "{} 클리어")
COUNT = words("Illustrations", "張數", "张数", "枚数", "수량")
ALBUM = words("Album", "專輯", "专辑", "アルバム", "앨범")
TRACK = words("Tracks", "曲目", "曲目", "楽曲", "수록곡")
ITEM = words("Required item", "所需道具", "所需道具", "必要アイテム", "필요 아이템")
CUSTOM = words("Custom albums", "自訂專輯", "自定义专辑", "カスタムアルバム", "사용자 지정 앨범")


def archive(lang):
    text = T.text(S.LANGS[lang][1] or "en")
    sep = " · "
    gates = T.rows("unlock_condition_state@unlock_condition_state.db")
    story_gates = T.rows("story_map@unlock_condition_state.db")
    revised = T.rows("story_map(story)@unlock_condition_state.db")
    nodes = T.rows("story_map@story_map_node.db") | T.rows("story_map(story)@story_map_node.db")

    chapters = {c["link_story_map_node_key"]: c["name"]
                for table in ("story_map", "story_map(story)")
                for c in T.rows(table + "@story_map_chapter.db").values()}

    def condition(gate):
        if gate["condition_type"] == "ACCOUNT_LEVEL":
            return LEVEL[lang].format(gate["condition_value"])
        assert gate["condition_type"] == "STORY_CLEAR"
        node = nodes[gate["condition_multiple_link"]]
        assert node["no_use"] != "YES"
        key = node["code_title"]
        if key == "story_map_node@code_title@EP":
            key = key.lower()
        code = key if key.startswith("#") else text[key]
        if node["id"] == "nw_story_node_01_01_01":
            return CLEAR[lang].format(text[node["name"]])
        chapter = text[chapters[node["id"].rsplit("_", 1)[0]]]
        return CLEAR[lang].format(f"{chapter} · {code} {text[node['name']]}")

    def line(*values):
        return "| " + " | ".join(cell(str(v)) for v in values) + " |"

    entries = T.rows("archive_universe@archive_universe.db")
    categories = T.rows("archive_universe@archive_universe_category.db")
    assert len(entries) == 48 and len(categories) == 6
    body = ["## " + LORE[lang], "", line(GROUP[lang], ENTRY[lang], GATE[lang], text["ui_archive_universe_related_contents"]),
            "| --- | --- | --- | --- |"]
    for row in entries.values():
        category = categories[row["link_archive_universe_category_id"]]
        key = row["link_unlock_condition_state_id"]
        related = row["related_link_archive_universe_id"].strip("[]").split(",")
        names = [text[entries[k.strip()]["title"]] for k in related if k.strip()]
        body.append(line(text[category["title"]], text[row["title"]], condition(story_gates.get(key) or gates[key]), sep.join(names) or "—"))

    groups = T.rows("archive_illust@archive_illust_sub_category.db")
    art = Counter()
    for row in T.rows("archive_illust@archive_illust.db").values():
        group = groups[row["link_archive_illust_sub_category_id"]]
        if group["link_archive_illust_main_category_id"] != "archive_illust_main_story":
            continue
        key, = row["link_unlock_condition_state_id"].strip("[]").split(",")
        art[text[group["title"]], condition(revised.get(key) or gates[key])] += 1
    assert sum(art.values()) == 87 and max(art.values()) > 1
    body += ["", "## " + ART[lang], "", line(GROUP[lang], GATE[lang], COUNT[lang]), "| --- | --- | --- |"]
    body += [line(group, requirement, n) for (group, requirement), n in art.items()]

    # Only the permanent story clears in Event Records. Summer item gates stay out.
    event_art = Counter()
    for row in T.rows("archive_illust@archive_illust.db").values():
        if row["link_archive_illust_sub_category_id"] == "archive_illust_sub_event_01":
            key, = row["link_unlock_condition_state_id"].strip("[]").split(",")
            if gates[key]["condition_type"] == "STORY_CLEAR":
                event_art[condition(gates[key])] += 1
    assert sum(event_art.values()) == 6
    body += ["", "### " + text[groups["archive_illust_sub_event_01"]["title"]], "",
             line(GATE[lang], COUNT[lang]), "| --- | --- |"]
    body += [line(gate, n) for gate, n in event_art.items()]

    # The other Event tab group is Trauma Code.
    trauma = Counter()
    trc_gates = T.rows("story_map(trauma)@unlock_condition_state.db")
    trc_nodes = T.rows("story_map(trauma)@story_map_node.db")
    for row in T.rows("archive_illust@archive_illust.db").values():
        if row["link_archive_illust_sub_category_id"] != "archive_illust_sub_event_02":
            continue
        key, = row["link_unlock_condition_state_id"].strip("[]").split(",")
        gate = trc_gates.get(key) or gates[key]
        assert gate["condition_type"] == "TRAUMA_STORY_CLEAR"
        node = trc_nodes[gate["condition_multiple_link"]]
        cid = node["id"].split("_")[1]
        assert cid in S.B.RELEASED and node["no_use"] == "NO"
        code = text.get(node["code_title"], node["code_title"].split("@")[-1])
        who = text[S.B.base[cid]["name"]]
        trauma[who, CLEAR[lang].format(code + " " + text[node["name"]])] += 1
    assert sum(trauma.values()) == 25
    body += ["", "## " + text[groups["archive_illust_sub_event_02"]["title"]], "",
             line(S.B.HOME[lang]["combatants"], GATE[lang], COUNT[lang]), "| --- | --- | --- |"]
    body += [line(who, gate, n) for (who, gate), n in trauma.items()]

    tracks = sorted(T.rows("music_box@music_box.db").values(), key=lambda row: int(row["sort"]))
    albums = sorted(T.rows("music_box@music_box_album.db").values(), key=lambda row: int(row["sort"]))
    body += ["", "## " + text["ui_music_box_btn_entrance"], "", line(ALBUM[lang], TRACK[lang]), "| --- | --- |"]
    custom, required = [], []
    listed = 0
    for album in albums:
        songs = [r for r in tracks if r["link_music_box_album_id"] == album["id"]]
        if album["is_user_custom_album"] == "YES":
            assert not songs
            custom.append(text[album["name"]])
            continue
        listed += len(songs)
        body.append(line(text[album["name"]], sep.join(text[r["name"]] for r in songs)))
        for song in songs:
            key = song["link_unlock_condition_state_id"]
            if key != "none":
                gate = gates[key]
                assert gate["condition_type"] == "ITEM_MUSICBOX_OWNED" and gate["condition_value"] == "1"
                item = T.rows("item_music_box@item.db")[gate["condition_multiple_link"]]
                required.append(line(text[song["name"]], text[item["name"]]))
    assert listed == len(tracks) == 83 and len(required) == 2 and len(custom) == 3
    body += ["", line(TRACK[lang], ITEM[lang]), "| --- | --- |", *required]
    body += ["", "### " + CUSTOM[lang], "", *["- " + cell(name) for name in custom]]
    sources = [S.src(INDEX_TABLES + ", story_map_chapter, story_map_node, unlock_condition_state, char_base, item_music_box"), S.text_src(lang)]
    aliases = list(INDEX_TITLE.values())
    for _, tl in S.LANGS.values():
        if tl:
            aliases.extend(T.text(tl)["top_menu@scene_name@page_archive_" + key] for key in ("illust", "universe"))
    return S.page(INDEX_TITLE[lang], DESCRIPTION[lang], CAVEAT[lang], sources, aliases, body, lang)


PAGES = {"archive": archive}
