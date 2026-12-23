// Shared site facts and URL rules. Plain JS so astro.config.mjs, Astro code and
// the check script all use the same rules.

// The public address, including the sub-path of a GitHub Pages project site, without a
// trailing slash. SITE_URL overrides it for local agent tests (see tests/agent-eval/README.md).
export const SITE = (process.env.SITE_URL ?? 'https://yuanaruru.com/czn-wiki').replace(/\/+$/, '');
/** Scheme and host of SITE. */
export const ORIGIN = new URL(SITE).origin;
/** Sub-path the site is served under: `/czn-wiki`, or the empty string at a domain root. */
export const BASE = new URL(SITE).pathname.replace(/\/+$/, '');
export const TITLE = { en: 'Chaos Zero Nightmare Wiki', 'zh-TW': '卡厄思夢境 Wiki', 'zh-CN': '卡厄思梦境 Wiki', ja: 'カオスゼロナイトメア Wiki', ko: '카오스 제로 나이트메어 Wiki' };
export const DESCRIPTION =
	"Unofficial reference for Chaos Zero Nightmare (卡厄思夢境, カオスゼロナイトメア, 카오스 제로 나이트메어), the roguelike deck-building RPG by Super Creative: its combatants and partners, their cards and Epiphanies, read from the game's own data and the official update notices.";

/** Root-relative address for an `href` or `src` in HTML: the site path behind BASE. */
export function withBase(path) {
	return BASE + path;
}

/**
 * Locales: `dir` is the content sub-folder and URL prefix ('' = root); `maxDescription` is the
 * length limit of the one-sentence answer, in characters. A language may lack pages for a
 * time: `records/pending.json` lists the English pages it does not have yet.
 */
export const LOCALES = [
	{ dir: '', lang: 'en', label: 'English', maxDescription: 110 },
	{ dir: 'zh-tw', lang: 'zh-TW', label: '繁體中文', maxDescription: 70 },
	{ dir: 'zh-cn', lang: 'zh-CN', label: '简体中文', maxDescription: 70 },
	{ dir: 'ja', lang: 'ja', label: '日本語', maxDescription: 70 },
	{ dir: 'ko', lang: 'ko', label: '한국어', maxDescription: 90 },
];

/** Starlight's route data gives the home page an empty id; the collection calls it `index`. */
export function pageId(id) {
	return id === '' ? 'index' : id;
}

/** Locale of a content entry id such as `agents/ellen`, `zh-tw/agents/ellen`, `index`, `zh-tw`. */
export function localeOf(id) {
	return (
		LOCALES.find((l) => l.dir && (id === l.dir || id.startsWith(l.dir + '/'))) ?? LOCALES[0]
	);
}

/** Entry id without its locale prefix. The home page is `index` in every locale. */
export function bareId(id) {
	const { dir } = localeOf(id);
	if (!dir) return id;
	return id === dir ? 'index' : id.slice(dir.length + 1);
}

/**
 * Whether a page goes into llms-full.txt. Every page does; a large set of the game's own text
 * (story acts) would be left out here and still listed in llms.txt and llms-small.txt.
 */
export function inFullBundle(id) {
	return true;
}

/** Entry id of the same page in another locale. */
export function idInLocale(id, locale) {
	const bare = bareId(id);
	if (!locale.dir) return bare;
	return bare === 'index' ? locale.dir : `${locale.dir}/${bare}`;
}

/** Site path of the HTML page for an entry id. */
export function htmlPath(id) {
	return id === 'index' ? '/' : `/${id}/`;
}

/** Site path of the Markdown twin: drop the trailing slash, append `.md`; home is `/index.md`. */
export function mdPath(id) {
	return `/${id}.md`;
}

/** Markdown twin of an internal HTML path such as `/agents/ellen/` or `/`. */
export function mdPathFromHtmlPath(path) {
	const trimmed = path.replace(/^\/+|\/+$/g, '');
	return mdPath(trimmed === '' ? 'index' : trimmed);
}

/** Site path of a language's page index: `/llms.txt`, `/zh-tw/llms.txt`. */
export function llmsPath(locale) {
	return `${locale.dir ? '/' + locale.dir : ''}/llms.txt`;
}

/**
 * The opening of each language's llms.txt: what a reader gets wrong without being told.
 * Site-specific. Keep it short: it shares the first 5,000 characters with the page list.
 */
/**
 * The opening of each language's llms.txt: what a reader gets wrong without being told.
 * Site-specific. Keep it short: it shares the first 5,000 characters with the page list.
 */
export const LLMS_NOTES = {
	en: {
		summary: DESCRIPTION,
		heading: 'Before you answer',
		notes: [
			'The official Traditional Chinese name is 卡厄思夢境 (思, not 斯); the mainland China service, run by Tencent since 2026-05-28, writes 卡厄思梦境 and gives many combatants other names than the global service (Renoa is 蕾歐娜 on the global client, 蕾诺娅 on the mainland service).',
			'Pages follow the global service, one worldwide server whose client carries text in nine languages, Traditional Chinese but not Simplified among them. Card text and numbers are the client\'s own, read from the client data build each page names; the Simplified Chinese pages show the mainland text that BWIKI gives, only where its numbers equal the global client\'s.',
			'A card\'s numbers are those of the card as dealt; each Epiphany is a separate version of the card with its own text, and potentials and Divine Epiphanies change values further during a Chaos run.',
			'A combatant is dated by the official update notice that adds it, or by the launch notice (2025-10-22) when no update notice adds it; a partner carries the date of the update notice that adds it, where one does. Seasonal combatants and partners do not join the standard rescue pool after their rate-up. The client data already holds combatants and partners not yet released; they are on no page.',
			'How a turn is played and the PC keys are on /systems/controls/: the number keys use a card, F1 to F3 an Ego Skill, E ends the turn, as on a PC client screen of 2026-05-05; later updates added and moved keys. The Keybinds tab is only in the PC client, since 2026-04-08.',
			'The damage formula is on /systems/combat/, from player tests, not from the publisher. "+X% Damage Amount" adds to the card\'s %, "increase Damage Amount by X%" multiplies it. The enemy\'s defense multiplier is not shown in the game: work it out from one hit on the same enemy in the same stage.',
			'Pages give dates and never say what is open now.',
			'This site belongs neither to Smilegate nor to Tencent; the official notices govern.',
			'Every page has a Markdown twin: drop the trailing slash and append `.md`.',
		],
		// Shown once the community section has a page (src/lib/llms.mjs).
		community: 'Ratings, teams, and deck, equipment and pull advice are only in the Community guides section (/community/): each is a named player\'s recommendation from a guide video, for the season and server that player played (named on the page), and is not game data; no other page cites them.',
		pages: 'Pages',
		home: 'Home page: links the index of each section',
		full: 'All pages in one file',
		digest: 'Answer, caveat, dates and sources of every page, without the body',
		json: 'All pages in every language, with alternative names, as JSON',
		otherLanguage: 'This index in',
		more: 'More',
	},
	'zh-TW': {
		summary: '《卡厄思夢境》（Chaos Zero Nightmare）的非官方資料站：戰鬥員、夥伴、卡牌與靈光一閃，讀自遊戲本身的資料與官方更新公告。',
		heading: '回答之前',
		notes: [
			'官方繁體中文名稱是《卡厄思夢境》（「思」不是「斯」）；騰訊營運的中國大陸國服（2026-05-28 起）寫作《卡厄思梦境》，許多戰鬥員的名稱也與國際服不同（Renoa 在國際服客戶端是蕾歐娜，國服是蕾诺娅）。',
			'頁面依國際服：全球單一伺服器，客戶端有九種語言的文字，含繁體中文、不含簡體中文。卡牌文字與數值取自各頁寫明的客戶端資料 build。',
			'卡牌數值是剛抽到時的數值；每個靈光一閃是該卡牌的另一個版本，有自己的文字；潛能與神之靈光一閃會在卡厄思中再改變數值。',
			'戰鬥員的日期取自加入它的官方更新公告；沒有更新公告加入的，取上線公告的 2025-10-22。夥伴只在有更新公告加入時標出該公告的日期。賽季戰鬥員與夥伴在機率提升招募結束後不進入常駐卡池。客戶端資料已含尚未推出的戰鬥員與夥伴，它們不在任何頁面上。',
			'一回合的流程與 PC 按鍵在 /zh-tw/systems/controls/：數字鍵使用卡牌，F1 至 F3 施放自我意識技能，E 結束回合，依 2026-05-05 的 PC 客戶端畫面；之後的更新新增並移動了部分按鍵。「設定快捷鍵」分頁只有 PC 客戶端才有，2026-04-08 加入。',
			'傷害公式在 /zh-tw/systems/combat/，來自玩家實測，不是官方公布。「傷害量+X%」加到卡牌的%，「傷害量增加X%」則是相乘。敵人的防禦係數不會顯示在遊戲中，須由同一關卡、同一敵人的一次傷害反推。',
			'頁面只給日期，不說現在開放什麼。',
			'本站不屬於 Smilegate，也不屬於騰訊；以官方公告為準。',
			'每一頁都有 Markdown 版本：去掉結尾的斜線，加上 `.md`。',
		],
		community: '評價、配隊，以及牌組、裝備與招募的建議，只在「社群攻略」一區（/zh-tw/community/）：每項都是具名玩家在攻略影片中、對其所玩賽季與伺服器（頁面上標明）的推薦，不是遊戲資料；其他頁不引用它們。',
		pages: '頁面',
		home: '首頁：連到各分類的列表',
		full: '所有頁面合併成一個檔案',
		digest: '每一頁的答案、注意事項、日期與出處，不含內文',
		json: '所有語言的所有頁面與別名，JSON 格式',
		otherLanguage: '本索引的其他語言',
		more: '更多',
	},
	'zh-CN': {
		summary: '《卡厄思梦境》（Chaos Zero Nightmare）的非官方资料站：战斗员、伙伴、卡牌与灵光一闪，读自游戏本身的数据与官方更新公告。',
		heading: '回答之前',
		notes: [
			'国际服官方繁体中文名称是《卡厄思夢境》；腾讯运营的国服（2026-05-28 起）写作《卡厄思梦境》，许多战斗员的名称与国际服不同（Renoa 在国际服客户端是蕾歐娜，国服是蕾诺娅）。',
			'页面依国际服：全球单一服务器，客户端有九种语言的文字，含繁体中文、不含简体中文。简体中文页的名称与卡牌文字取自 BWIKI 记载的国服文本，只在数值与国际服相同时显示。',
			'战斗员的日期取自加入它的官方更新公告；没有更新公告加入的，取上线公告的 2025-10-22。伙伴只在有更新公告加入时标出该公告的日期。赛季战斗员与伙伴在概率提升招募结束后不进入常驻卡池。客户端数据已含尚未推出的战斗员与伙伴，它们不在任何页面上。',
			'一回合的流程与 PC 按键在 /zh-cn/systems/controls/：数字键使用卡牌，F1 至 F3 施放自我意识技能，E 结束回合，依 2026-05-05 的 PC 客户端画面；之后的更新新增并移动了部分按键。Keybinds 标签页只有 PC 客户端才有，2026-04-08 加入。',
			'伤害公式在 /zh-cn/systems/combat/，来自玩家实测，不是官方公布。“伤害量+X%”加到卡牌的%，“伤害总量提升X%”则是相乘。敌人的防御系数不会显示在游戏中，须由同一关卡、同一敌人的一次伤害反推。',
			'页面只给日期，不说现在开放什么。',
			'本站不属于 Smilegate，也不属于腾讯；以官方公告为准。',
			'每一页都有 Markdown 版本：去掉结尾的斜线，加上 `.md`。',
		],
		community: '评价、配队，以及牌组、装备与招募的建议，只在「社群攻略」一区（/zh-cn/community/）：每项都是具名玩家在攻略视频中、对其所玩赛季与服务器（页面上标明）的推荐，不是游戏数据；其他页不引用它们。',
		pages: '页面',
		home: '首页：链接各分类的列表',
		full: '所有页面合并成一个文件',
		digest: '每一页的答案、注意事项、日期与出处，不含正文',
		json: '所有语言的所有页面与别名，JSON 格式',
		otherLanguage: '本索引的其他语言',
		more: '更多',
	},
	ja: {
		summary: '『カオスゼロナイトメア』（Chaos Zero Nightmare）の非公式資料サイト：戦闘員、パートナー、カード、ヒラメキを、ゲーム本体のデータと公式のアップデートのお知らせから読み取ってまとめている。',
		heading: '回答の前に',
		notes: [
			'中国本土のサービスは 2026-05-28 から Tencent が運営し、多くの戦闘員の名前がグローバル版と異なる（Renoa はグローバル版クライアントで蕾歐娜、中国本土で蕾诺娅）。',
			'ページはグローバル版（全世界で1つのサーバー、クライアントは繁体字中国語を含む9言語で簡体字中国語はない）による。カードのテキストと数値は、各ページが示すクライアントデータの build のもの。',
			'カードの数値は配られた時点のもの。ヒラメキはそれぞれテキストを持つ別のカードで、潜在能力と神ヒラメキはカオスの中で数値をさらに変える。',
			'戦闘員の日付はその戦闘員を追加した公式アップデートのお知らせのもので、追加したお知らせがなければリリースのお知らせの 2025-10-22。パートナーは追加したアップデートのお知らせがある場合だけその日付を示す。シーズン戦闘員とパートナーはピックアップ後に恒常プールに入らない。クライアントデータには未実装の戦闘員とパートナーも入っているが、どのページにも載せない。',
			'1ターンの流れとPCのキーは /ja/systems/controls/ にある：数字キーでカード、F1〜F3 でエゴスキル、E でターン終了（2026-05-05 の PC クライアント画面による。その後のアップデートで追加・変更されたキーがある）。「ショートカット設定」タブは PC クライアントだけにあり、2026-04-08 に追加された。',
			'ダメージ計算式は /ja/systems/combat/ にある。プレイヤーの検証によるもので、公式の発表ではない。「ダメージ量+X%」はカードの%に足し、「ダメージ量X%増加」は掛ける。敵の防御係数はゲームに表示されないので、同じステージの同じ敵に与えた 1 回のダメージから逆算する。',
			'ページは日付だけを載せ、いま何が開催中かは書かない。',
			'このサイトは Smilegate にも Tencent にも属さない。公式のお知らせが優先する。',
			'すべてのページに Markdown 版がある：末尾のスラッシュを取り、`.md` を付ける。',
		],
		community: '評価、編成、デッキ・装備・救出の助言は「コミュニティ攻略」（/ja/community/）だけにあり、どれも名前のあるプレイヤーが攻略動画で、自分のプレイしたシーズンとサーバー（ページに明記）について推奨したもので、ゲームデータではない。ほかのページはこれを引用しない。',
		pages: 'ページ',
		home: 'ホームページ：各セクションの一覧へのリンク',
		full: 'すべてのページを1つのファイルにまとめたもの',
		digest: '各ページの答え、注意点、日付、出典（本文なし）',
		json: 'すべての言語のすべてのページと別名（JSON）',
		otherLanguage: 'この索引の他の言語',
		more: 'その他',
	},
	ko: {
		summary: '《카오스 제로 나이트메어》(Chaos Zero Nightmare)의 비공식 자료 사이트: 전투원, 파트너, 카드, 번뜩임을 게임 자체의 데이터와 공식 업데이트 공지에서 읽어 정리했다.',
		heading: '답하기 전에',
		notes: [
			'중국 본토 서비스는 2026-05-28부터 Tencent가 운영하며, 많은 전투원의 이름이 글로벌 서비스와 다르다(Renoa는 글로벌 클라이언트에서 蕾歐娜, 중국 본토에서 蕾诺娅).',
			'페이지는 글로벌 서비스(전 세계 단일 서버, 클라이언트는 중국어 번체를 포함한 9개 언어이며 간체는 없다)를 따른다. 카드 텍스트와 수치는 각 페이지가 밝힌 클라이언트 데이터 build의 것이다.',
			'카드 수치는 배치된 시점의 값이다. 번뜩임은 각각 텍스트가 있는 다른 카드이며, 잠재력과 신 번뜩임은 카오스 안에서 수치를 더 바꾼다.',
			'전투원의 날짜는 그 전투원을 추가한 공식 업데이트 공지의 날짜이며, 추가한 공지가 없으면 출시 공지의 2025-10-22다. 파트너는 추가한 업데이트 공지가 있을 때만 그 날짜를 적는다. 시즌 전투원과 파트너는 픽업이 끝난 뒤 상시 풀에 들어가지 않는다. 클라이언트 데이터에는 출시되지 않은 전투원과 파트너도 있지만 어느 페이지에도 없다.',
			'한 턴의 흐름과 PC 키는 /ko/systems/controls/에 있다: 숫자 키로 카드, F1~F3으로 에고 스킬, E로 턴 종료(2026-05-05의 PC 클라이언트 화면 기준이며, 이후 업데이트에서 일부 키가 추가되거나 바뀌었다). [단축키 설정] 탭은 PC 클라이언트에만 있으며 2026-04-08에 추가되었다.',
			'피해량 공식은 /ko/systems/combat/에 있다. 플레이어 실측에서 나온 것이며 공식 발표가 아니다. ‘피해량 +X%’는 카드의 %에 더하고 ‘피해량 X% 증가’는 곱한다. 적의 방어 계수는 게임에 표시되지 않으므로 같은 스테이지의 같은 적에게 준 피해량 하나에서 거꾸로 계산한다.',
			'페이지는 날짜만 싣고 지금 무엇이 열려 있는지는 쓰지 않는다.',
			'이 사이트는 Smilegate에도 Tencent에도 속하지 않는다. 공식 공지가 우선한다.',
			'모든 페이지에 Markdown 버전이 있다: 끝의 슬래시를 빼고 `.md`를 붙인다.',
		],
		community: '평가, 파티 구성, 덱·장비·구출 조언은 「커뮤니티 공략」(/ko/community/)에만 있으며, 모두 이름이 밝혀진 플레이어가 공략 영상에서 자신이 플레이한 시즌과 서버(페이지에 명시)를 기준으로 한 추천이고 게임 데이터가 아니다. 다른 페이지는 이를 인용하지 않는다.',
		pages: '페이지',
		home: '홈페이지: 각 섹션 목록으로 연결',
		full: '모든 페이지를 한 파일로 합친 것',
		digest: '각 페이지의 답, 주의 사항, 날짜, 출처(본문 제외)',
		json: '모든 언어의 모든 페이지와 다른 이름(JSON)',
		otherLanguage: '이 색인의 다른 언어',
		more: '더 보기',
	},
};

const LABEL_BASE = {
	appliesTo: ['Applies to', '適用範圍', '适用范围', '対象', '적용 범위'],
	caveat: ['Caveat', '注意事項', '注意事项', '注意点', '주의 사항'],
	effectiveDate: ['Source dated', '來源日期', '来源日期', '出典の日付', '출처 날짜'],
	lastVerified: ['Last verified', '最後查證', '最后查证', '最終確認', '마지막 확인'],
	aliases: ['Also written', '其他寫法', '其他写法', '別表記', '다른 표기'],
	sources: ['Sources', '出處', '出处', '出典', '출처'],
	art: ['Art', '美術', '美术', 'アート', '아트'],
	artBy: ['Smilegate', 'Smilegate', 'Smilegate', 'Smilegate', 'Smilegate'],
	markdown: ['Markdown', 'Markdown', 'Markdown', 'Markdown', 'Markdown'],
	page: ['Page', '頁面', '页面', 'ページ', '페이지'],
	otherLanguage: ['Other language', '其他語言', '其他语言', '他の言語', '다른 언어'],
	allPages: ['All pages', '所有頁面', '所有页面', 'すべてのページ', '모든 페이지'],
	home: ['Home', '首頁', '首页', 'ホーム', '홈'],
	pageList: ['list of all pages', '所有頁面清單', '所有页面清单', 'ページ一覧', '페이지 목록'],
	unofficial: ['unofficial', '非官方', '非官方', '非公式', '비공식'],
	sections: ['Sections', '分類', '分类', 'セクション', '섹션'],
};
/** UI labels for the facts shown on every page, in both outputs. */
export const LABELS = Object.fromEntries(
	['en', 'zh-TW', 'zh-CN', 'ja', 'ko'].map((lang, i) => [lang, Object.fromEntries(Object.entries(LABEL_BASE).map(([k, v]) => [k, v[i]]))]),
);

/** Format a Date (or date string) as YYYY-MM-DD. */
export function isoDate(d) {
	return new Date(d).toISOString().slice(0, 10);
}
