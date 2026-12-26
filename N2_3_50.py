import asyncio
import json
import os
import urllib.parse
import urllib.request
import edge_tts

OUT_DIR = "audio/japanese/N2/vocab"
VOICEVOX_URL = "http://127.0.0.1:50021"
SPEAKER_ID = 3
JA_SPEED_SCALE = 1.0   # 일본어 기본 속도
KO_VOICE = "ko-KR-SunHiNeural"
KO_RATE = "+0%"        # 한국어 기본 속도

WORDS = [
    {"no": 101, "word": "一流", "meaning": "일류", "example": "一流のホテルに泊まる。", "exampleMeaning": "일류 호텔에 묵다."},
    {"no": 102, "word": "一家", "meaning": "일가, 온 가족", "example": "一家全員で旅行に出かけた。", "exampleMeaning": "온 가족이 다 함께 여행을 떠났다."},
    {"no": 103, "word": "一種", "meaning": "일종", "example": "それも一種の才能だと思う。", "exampleMeaning": "그것도 일종의 재능이라고 생각한다."},
    {"no": 104, "word": "一瞬", "meaning": "일순, 한순간", "example": "一瞬にして景色が変わった。", "exampleMeaning": "한순간에 경치가 바뀌었다."},
    {"no": 105, "word": "一睡", "meaning": "한 잠", "example": "昨夜は一睡もできなかった。", "exampleMeaning": "어젯밤은 한잠도 자지 못했다."},
    {"no": 106, "word": "一石二鳥", "meaning": "일석이조", "example": "運動にも節約にもなって一石二鳥だ。", "exampleMeaning": "운동도 되고 절약도 되어 일석이조다."},
    {"no": 107, "word": "一層", "meaning": "한층, 더욱", "example": "以前より一層寒くなった。", "exampleMeaning": "이전보다 한층 더 추워졌다."},
    {"no": 108, "word": "一旦", "meaning": "일단", "example": "一旦家に戻って着替えます。", "exampleMeaning": "일단 집에 돌아가서 옷을 갈아입겠습니다."},
    {"no": 109, "word": "一致", "meaning": "일치", "example": "二人の意見が完全に一致した。", "exampleMeaning": "두 사람의 의견이 완전히 일치했다."},
    {"no": 110, "word": "一定", "meaning": "일정", "example": "一定の基準を満たす必要がある。", "exampleMeaning": "일정한 기준을 충족할 필요가 있다."},
    {"no": 111, "word": "一般", "meaning": "일반", "example": "一般の人に広く公開する。", "exampleMeaning": "일반 사람들에게 널리 공개하다."},
    {"no": 112, "word": "一方", "meaning": "일방, 한편", "example": "兄は静かだが、一方弟は明るい。", "exampleMeaning": "형은 조용하지만, 한편 남동생은 밝다."},
    {"no": 113, "word": "いつまでも", "meaning": "언제까지나", "example": "いつまでもお元気でいてください。", "exampleMeaning": "언제까지나 건강하세요."},
    {"no": 114, "word": "移転", "meaning": "이전", "example": "来月、本社が駅前に移転する。", "exampleMeaning": "다음 달, 본사가 역 앞으로 이전한다."},
    {"no": 115, "word": "緯度", "meaning": "위도", "example": "二つの都市はほぼ同じ緯度にある。", "exampleMeaning": "두 도시는 거의 같은 위도에 있다."},
    {"no": 116, "word": "井戸", "meaning": "우물", "example": "昔は井戸から水を汲んでいた。", "exampleMeaning": "옛날에는 우물에서 물을 길었다."},
    {"no": 117, "word": "移動", "meaning": "이동", "example": "電車で次の目的地へ移動する。", "exampleMeaning": "전철로 다음 목적지로 이동하다."},
    {"no": 118, "word": "稲", "meaning": "벼", "example": "秋になって稲が黄金色に実った。", "exampleMeaning": "가을이 되어 벼가 황금색으로 익었다."},
    {"no": 119, "word": "威張る", "meaning": "뽐내다, 거들먹거리다", "example": "成功したからといって威張るな。", "exampleMeaning": "성공했다고 해서 뽐내지 마라."},
    {"no": 120, "word": "衣服", "meaning": "의복", "example": "季節に合わせた衣服を選ぶ。", "exampleMeaning": "계절에 맞는 의복을 고르다."},
    {"no": 121, "word": "遺物", "meaning": "유물", "example": "古代の貴重な遺物が発見された。", "exampleMeaning": "고대의 귀중한 유물이 발견되었다."},
    {"no": 122, "word": "今頃", "meaning": "지금쯤", "example": "彼は今頃飛行機の中だろう。", "exampleMeaning": "그는 지금쯤 비행기 안일 것이다."},
    {"no": 123, "word": "今に", "meaning": "이제 곧, 머지않아", "example": "今に雨が降り出しそうだ。", "exampleMeaning": "이제 곧 비가 내릴 것 같다."},
    {"no": 124, "word": "いや", "meaning": "아냐, 아니", "example": "いや、それは少し違うと思う。", "exampleMeaning": "아냐, 그건 조금 다르다고 생각해."},
    {"no": 125, "word": "いよいよ", "meaning": "점점, 드디어", "example": "いよいよ明日は試験の本番だ。", "exampleMeaning": "드디어 내일은 시험 당일이다."},
    {"no": 126, "word": "以来", "meaning": "이래, 이후", "example": "卒業以来、彼とは会っていない。", "exampleMeaning": "졸업 이래 그와는 만나지 않았다."},
    {"no": 127, "word": "いらっしゃい", "meaning": "어서 오세요", "example": "いらっしゃい、どうぞ上がってください。", "exampleMeaning": "어서 오세요, 어서 들어오세요."},
    {"no": 128, "word": "炒る", "meaning": "볶다", "example": "フライパンで胡麻を軽く炒る。", "exampleMeaning": "프라이팬에 깨를 살짝 볶다."},
    {"no": 129, "word": "入れ物", "meaning": "용기, 그릇", "example": "お菓子をきれいな入れ物に入れる。", "exampleMeaning": "과자를 예쁜 용기에 넣다."},
    {"no": 130, "word": "祝い", "meaning": "축하", "example": "結婚の祝いにプレゼントを贈る。", "exampleMeaning": "결혼 축하로 선물을 보내다."},
    {"no": 131, "word": "いわば", "meaning": "말하자면", "example": "彼はいわばチームの心臓部だ。", "exampleMeaning": "그는 말하자면 팀의 심장부다."},
    {"no": 132, "word": "いわゆる", "meaning": "소위, 이른바", "example": "これが所謂プロの技だ。", "exampleMeaning": "이것이 이른바 프로의 기술이다."},
    {"no": 133, "word": "印刷", "meaning": "인쇄", "example": "会議の資料を十部印刷する。", "exampleMeaning": "회의 자료를 10부 인쇄하다."},
    {"no": 134, "word": "引退", "meaning": "은퇴", "example": "有名な選手が現役を引退した。", "exampleMeaning": "유명한 선수가 현역에서 은퇴했다."},
    {"no": 135, "word": "引用", "meaning": "인용", "example": "レポートに論文の一節を引用する。", "exampleMeaning": "레포트에 논문의 한 구절을 인용하다."},
    {"no": 136, "word": "引力", "meaning": "인력", "example": "地球には物を引きつける引力がある。", "exampleMeaning": "지구에는 물체를 끌어당기는 인력이 있다."},
    {"no": 137, "word": "植木", "meaning": "정원수, 화분", "example": "毎朝、庭の植木に水をやる。", "exampleMeaning": "매일 아침 마당의 정원수에 물을 준다."},
    {"no": 138, "word": "飢える", "meaning": "굶주리다", "example": "食べ物がなくて飢えている人々。", "exampleMeaning": "음식이 없어서 굶주리고 있는 사람들."},
    {"no": 139, "word": "魚", "meaning": "물고기", "example": "新鮮な魚を市場で買ってくる。", "exampleMeaning": "신선한 물고기를 시장에서 사 오다."},
    {"no": 140, "word": "うかうか", "meaning": "멍하니, 헛되이", "example": "うかうかしていると締め切りに遅れる。", "exampleMeaning": "멍하니 있다가는 마감 기한에 늦는다."},
    {"no": 141, "word": "浮かぶ", "meaning": "뜨다, 떠오르다", "example": "いいアイデアが頭に浮かんだ。", "exampleMeaning": "좋은 아이디어가 머리에 떠올랐다."},
    {"no": 142, "word": "承る", "meaning": "삼가 듣다, 받다", "example": "ご予約を承りました。", "exampleMeaning": "예약을 접수했습니다."},
    {"no": 143, "word": "受け取り", "meaning": "받음, 영수증", "example": "荷物の受け取りにサインする。", "exampleMeaning": "짐 수령에 서명하다."},
    {"no": 144, "word": "失う", "meaning": "잃다", "example": "大切な機会を失ってしまった。", "exampleMeaning": "소중한 기회를 잃어 버렸다."},
    {"no": 145, "word": "薄める", "meaning": "묽게 하다, 희석하다", "example": "スープが濃いのでお湯で薄める。", "exampleMeaning": "수프가 짜서 뜨거운 물로 희석하다."},
    {"no": 146, "word": "疑う", "meaning": "의심하다", "example": "自分の耳を疑うようなニュースだ。", "exampleMeaning": "자신의 귀를 의심할 만한 뉴스다."},
    {"no": 147, "word": "打ち合わせ", "meaning": "타합, 사전 협의, 미팅", "example": "午前中に会議の打ち合わせをする。", "exampleMeaning": "오전 중에 회의 사전 협의를 하다."},
    {"no": 148, "word": "打ち消す", "meaning": "부정하다, 지우다", "example": "彼はその噂をはっきり打ち消した。", "exampleMeaning": "그는 그 소문을 분명하게 부정했다."},
    {"no": 149, "word": "宇宙", "meaning": "우주", "example": "いつか宇宙を旅してみたい。", "exampleMeaning": "언젠가 우주를 여행해 보고 싶다."},
    {"no": 150, "word": "訴える", "meaning": "소송하다, 호소하다", "example": "頭痛を訴えて早退した。", "exampleMeaning": "두통을 호소하며 조퇴했다."},
    { id: 'ja_N2_vocab_151', no: 151, lang: 'japanese', type: 'vocab', diff: 'N2', word: '撃つ', reading: 'うつ', meaning: '쏘다', example: '的をめがけて銃を撃つ。', exampleReading: 'まとをめがけてじゅうをうつ。', exampleMeaning: '과녁을 겨냥해 총을 쏘다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_152', no: 152, lang: 'japanese', type: 'vocab', diff: 'N2', word: '討つ', reading: 'うつ', meaning: '베다, 치다, 토벌하다', example: '敵の大将を討つ。', exampleReading: 'てきのたいしょうをうつ。', exampleMeaning: '적의 대장을 치다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_153', no: 153, lang: 'japanese', type: 'vocab', diff: 'N2', word: 'うとうと', reading: 'うとうと', meaning: '꾸벅꾸벅', example: '電車の中でうとうと眠ってしまった。', exampleReading: 'でんしゃのなかでうとうとねむってしまった。', exampleMeaning: '전철 안에서 꾸벅꾸벅 졸아 버렸다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_154', no: 154, lang: 'japanese', type: 'vocab', diff: 'N2', word: 'うどん', reading: 'うどん', meaning: '우동', example: '昼ごはんに温かいうどんを食べた。', exampleReading: 'ひるごはんにあたたかいうどんをたべた。', exampleMeaning: '점심으로 따뜻한 우동을 먹었다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_155', no: 155, lang: 'japanese', type: 'vocab', diff: 'N2', word: '頷く', reading: 'うなずく', meaning: '수긍하다, 고개를 끄덕이다', example: '彼は私の話を聞いて大きく頷いた。', exampleReading: 'かれはわたしのはなしをきいておおきくうなずいた。', exampleMeaning: '그는 내 이야기를 듣고 크게 고개를 끄덕였다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_156', no: 156, lang: 'japanese', type: 'vocab', diff: 'N2', word: '唸る', reading: 'うなる', meaning: '끙끙거리다, 신음하다', example: 'あまりの痛さに唸り声をあげた。', exampleReading: 'あまりのいたさにうなりごえをあげた。', exampleMeaning: '너무나 아파서 신음 소리를 냈다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_157', no: 157, lang: 'japanese', type: 'vocab', diff: 'N2', word: '奪う', reading: 'うばう', meaning: '빼앗다', example: '一瞬で心を奪われてしまった。', exampleReading: 'いっしゅんでこころをうばわれてしまった。', exampleMeaning: '한순간에 마음을 빼앗겨 버렸다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_158', no: 158, lang: 'japanese', type: 'vocab', diff: 'N2', word: 'うまい', reading: 'うまい', meaning: '솜씨가 좋다, 맛있다', example: '彼女は歌がとてもうまい。', exampleReading: 'かのじょはうたがとてもうまい。', exampleMeaning: '그녀는 노래를 매우 잘한다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_159', no: 159, lang: 'japanese', type: 'vocab', diff: 'N2', word: '海沿い', reading: 'うみぞい', meaning: '해안, 바닷가', example: '海沿いの道をドライブする。', exampleReading: 'うみぞいのみちをどらいぶする。', exampleMeaning: '바닷가 길을 드라이브하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_160', no: 160, lang: 'japanese', type: 'vocab', diff: 'N2', word: '生み出す', reading: 'うみだす', meaning: '낳다, 만들어 내다', example: '新しいアイデアを生み出す。', exampleReading: 'あたらしいあいであをうみだす。', exampleMeaning: '새로운 아이디어를 만들어 내다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_161', no: 161, lang: 'japanese', type: 'vocab', diff: 'N2', word: '海辺', reading: 'うみべ', meaning: '해변, 바닷가', example: '夏休みは海辺でキャンプをする。', exampleReading: 'なつやすみはうみべできゃんぷをする。', exampleMeaning: '여름휴가에는 해변에서 캠핑을 한다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_162', no: 162, lang: 'japanese', type: 'vocab', diff: 'N2', word: '有無', reading: 'うむ', meaning: '유무', example: '経験の有無は問いません。', exampleReading: 'けいけんのうむはといません。', exampleMeaning: '경험의 유무는 묻지 않습니다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_163', no: 163, lang: 'japanese', type: 'vocab', diff: 'N2', word: '敬う', reading: 'うやまう', meaning: '존경하다, 공경하다', example: '年上の人を敬う気持ちが大切だ。', exampleReading: 'としうえのひとをうやまうきもちがたいせつだ。', exampleMeaning: '윗사람을 공경하는 마음이 중요하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_164', no: 164, lang: 'japanese', type: 'vocab', diff: 'N2', word: '裏返す', reading: 'うらがえす', meaning: '뒤집다', example: '服を裏返して干す。', exampleReading: 'ふくをうらがえしてほす。', exampleMeaning: '옷을 뒤집어서 널다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_165', no: 165, lang: 'japanese', type: 'vocab', diff: 'N2', word: '裏切る', reading: 'うらぎる', meaning: '배반하다, 배신하다', example: '友達の期待を裏切ってしまった。', exampleReading: 'ともだちのきたいをうらぎってしまった。', exampleMeaning: '친구의 기대를 배신해 버렸다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_166', no: 166, lang: 'japanese', type: 'vocab', diff: 'N2', word: '裏口', reading: 'うらぐち', meaning: '뒷문', example: '店の裏口から荷物を入れる。', exampleReading: 'みせのうらぐちからにもつをいれる。', exampleMeaning: '가게 뒷문으로 짐을 들이다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_167', no: 167, lang: 'japanese', type: 'vocab', diff: 'N2', word: '占う', reading: 'うらなう', meaning: '점치다', example: '今日の運勢を占ってみる。', exampleReading: 'きょうのうんせいをうらなってみる。', exampleMeaning: '오늘의 운세를 점쳐 보다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_168', no: 168, lang: 'japanese', type: 'vocab', diff: 'N2', word: '恨み', reading: 'うらみ', meaning: '원한', example: '彼には深い恨みがある。', exampleReading: 'かれにはふかいうらみがある。', exampleMeaning: '그에게는 깊은 원한이 있다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_169', no: 169, lang: 'japanese', type: 'vocab', diff: 'N2', word: '恨む', reading: 'うらむ', meaning: '원망하다', example: '失敗しても他人を恨んではいけない。', exampleReading: 'しっぱいしてもたにんをうらんではいけない。', exampleMeaning: '실패해도 남을 원망해서는 안 된다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_170', no: 170, lang: 'japanese', type: 'vocab', diff: 'N2', word: '羨む', reading: 'うらやむ', meaning: '부러워하다', example: '友達の才能を羨む。', exampleReading: 'ともだちのさいのうをうらやむ。', exampleMeaning: '친구의 재능을 부러워하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_171', no: 171, lang: 'japanese', type: 'vocab', diff: 'N2', word: '売り切れる', reading: 'うりきれる', meaning: '다 팔리다, 품절되다', example: '人気の商品はすぐ売り切れる。', exampleReading: 'にんきのしょうひんはすぐうりきれる。', exampleMeaning: '인기 상품은 금방 품절된다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_172', no: 172, lang: 'japanese', type: 'vocab', diff: 'N2', word: '得る', reading: 'うる', meaning: '얻다', example: '貴重な経験を得ることができた。', exampleReading: 'きちょうなけいけんをうることができた。', exampleMeaning: '귀중한 경험을 얻을 수 있었다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_173', no: 173, lang: 'japanese', type: 'vocab', diff: 'N2', word: '売れ行き', reading: 'うれゆき', meaning: '팔리는 상태, 매상', example: 'この本は売れ行きが好調だ。', exampleReading: 'このほんはうれゆきがこうちょうだ。', exampleMeaning: '이 책은 판매가 호조다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_174', no: 174, lang: 'japanese', type: 'vocab', diff: 'N2', word: '上', reading: 'うわ', meaning: '위, 겉', example: '上着を脱いで椅子にかける。', exampleReading: 'うわぎをぬいでいすにかける。', exampleMeaning: '겉옷을 벗어 의자에 걸다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_175', no: 175, lang: 'japanese', type: 'vocab', diff: 'N2', word: 'うんと', reading: 'うんと', meaning: '엄청, 몹시', example: '今日はうんと楽しもう。', exampleReading: 'きょうはうんとたのしもう。', exampleMeaning: '오늘은 엄청 즐기자.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_176', no: 176, lang: 'japanese', type: 'vocab', diff: 'N2', word: 'え', reading: 'え', meaning: '네, 예, 어', example: 'え、本当ですか。', exampleReading: 'え、ほんとうですか。', exampleMeaning: '네, 정말입니까?', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_177', no: 177, lang: 'japanese', type: 'vocab', diff: 'N2', word: '永久', reading: 'えいきゅう', meaning: '영구', example: '永久に変わらない愛を誓う。', exampleReading: 'えいきゅうにかわらないあいをちかう。', exampleMeaning: '영구히 변하지 않는 사랑을 맹세하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_178', no: 178, lang: 'japanese', type: 'vocab', diff: 'N2', word: '影響', reading: 'えいきょう', meaning: '영향', example: '台風の影響で電車が遅れている。', exampleReading: 'たいふうのえいきょうででんしゃがおくれている。', exampleMeaning: '태풍의 영향으로 전철이 지연되고 있다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_179', no: 179, lang: 'japanese', type: 'vocab', diff: 'N2', word: '衛生', reading: 'えいせい', meaning: '위생', example: '食品の衛生管理を徹底する。', exampleReading: 'しょくひんのえいせいかんりをてっていする。', exampleMeaning: '식품의 위생 관리를 철저히 하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_180', no: 180, lang: 'japanese', type: 'vocab', diff: 'N2', word: '衛星', reading: 'えいせい', meaning: '위성', example: '人工衛星を宇宙へ打ち上げる。', exampleReading: 'じんこうえいせいをうちゅうへうちあげる。', exampleMeaning: '인공위성을 우주로 쏘아 올리다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_181', no: 181, lang: 'japanese', type: 'vocab', diff: 'N2', word: '英和', reading: 'えいわ', meaning: '영일, 영어와 일본어', example: '英和辞典で単語の意味を調べる。', exampleReading: 'えいわじてんでたんごのいみをしらべる。', exampleMeaning: '영일사전으로 단어의 뜻을 찾다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_182', no: 182, lang: 'japanese', type: 'vocab', diff: 'N2', word: 'ええと', reading: 'ええと', meaning: '저, 에', example: 'ええと、名前は何でしたっけ。', exampleReading: 'ええと、なまえはなんでしたっけ。', exampleMeaning: '저, 이름이 뭐였더라.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_183', no: 183, lang: 'japanese', type: 'vocab', diff: 'N2', word: '描く', reading: 'えがく', meaning: '그리다', example: 'キャンバスに風景を描く。', exampleReading: 'きゃんばすにふうけいをえがく。', exampleMeaning: '캔버스에 풍경을 그리다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_184', no: 184, lang: 'japanese', type: 'vocab', diff: 'N2', word: '液体', reading: 'えきたい', meaning: '액체', example: '水が温まって液体に変わる。', exampleReading: 'みずがあたたまってえきたいにかわる。', exampleMeaning: '물이 따뜻해져 액체로 변하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_185', no: 185, lang: 'japanese', type: 'vocab', diff: 'N2', word: '餌', reading: 'えさ', meaning: '모이, 먹이', example: '毎朝、犬に餌をやる。', exampleReading: 'まいあさ、いぬにえさをやる。', exampleMeaning: '매일 아침 개에게 먹이를 주다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_186', no: 186, lang: 'japanese', type: 'vocab', diff: 'N2', word: '得手', reading: 'えて', meaning: '가장 능한 것, 장기', example: '人それぞれ得手不得手がある。', exampleReading: 'ひとそれぞれえてふえてがある。', exampleMeaning: '사람마다 저마다 잘하는 것과 못하는 것이 있다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_187', no: 187, lang: 'japanese', type: 'vocab', diff: 'N2', word: '絵の具', reading: 'えのぐ', meaning: '그림물감', example: '絵の具で画用紙に絵を描く。', exampleReading: 'えのぐでがようしにえをえがく。', exampleMeaning: '그림물감으로 도화지에 그림을 그리다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_188', no: 188, lang: 'japanese', type: 'vocab', diff: 'N2', word: '絵本', reading: 'えほん', meaning: '그림책', example: '寝る前に子供に絵本を読む。', exampleReading: 'ねるまえにこどもにえほんをよむ。', exampleMeaning: '자기 전에 아이에게 그림책을 읽어 주다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_189', no: 189, lang: 'japanese', type: 'vocab', diff: 'N2', word: '偉い', reading: 'えらい', meaning: '훌륭하다, 대단하다', example: '毎日練習を続けるのは偉い。', exampleReading: 'まいにちれんしゅうをつづけるのはえらい。', exampleMeaning: '매일 연습을 계속하는 것은 훌륭하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_190', no: 190, lang: 'japanese', type: 'vocab', diff: 'N2', word: '園', reading: 'えん', meaning: '원, 정원, 동산', example: '近所の植物園を見学する。', exampleReading: 'きんじょのしょくぶつえんをけんがくする。', exampleMeaning: '근처 식물원을 견학하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_191', no: 191, lang: 'japanese', type: 'vocab', diff: 'N2', word: '延期', reading: 'えんき', meaning: '연기', example: '雨のため運動会が延期された。', exampleReading: 'あめのためうんどうかいがえんきされた。', exampleMeaning: '비 때문에 운동회가 연기되었다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_192', no: 192, lang: 'japanese', type: 'vocab', diff: 'N2', word: '演技', reading: 'えんぎ', meaning: '연기', example: 'その俳優の演技に感動した。', exampleReading: 'そのはいゆうのえんぎにかんどうした。', exampleMeaning: '그 배우의 연기에 감동했다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_193', no: 193, lang: 'japanese', type: 'vocab', diff: 'N2', word: '園芸', reading: 'えんげい', meaning: '원예', example: '祖父は園芸が趣味だ。', exampleReading: 'そふはえんげいがしゅみだ。', exampleMeaning: '할아버지는 원예가 취미다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_194', no: 194, lang: 'japanese', type: 'vocab', diff: 'N2', word: '演習', reading: 'えんしゅう', meaning: '연습, 실습', example: '来週、避難演習を行う予定だ。', exampleReading: 'らいしゅう、ひなんえんしゅうをおこなうよていだ。', exampleMeaning: '다음 주에 피난 훈련을 실시할 예정이다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_195', no: 195, lang: 'japanese', type: 'vocab', diff: 'N2', word: '円周', reading: 'えんしゅう', meaning: '원주, 원둘레', example: '円の円周の長さを計算する。', exampleReading: 'えんのえんしゅうのながさをけいさんする。', exampleMeaning: '원의 원주 길이를 계산하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_196', no: 196, lang: 'japanese', type: 'vocab', diff: 'N2', word: '援助', reading: 'えんじょ', meaning: '원조, 지원', example: '被災地へ食料を援助する。', exampleReading: 'ひさいちへしょくりょうをえんじょする。', exampleMeaning: '피해 지역에 식량을 지원하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_197', no: 197, lang: 'japanese', type: 'vocab', diff: 'N2', word: '演じる', reading: 'えんじる', meaning: '연기하다', example: '映画で主役を演じる。', exampleReading: 'えいがでしゅやくをえんじる。', exampleMeaning: '영화에서 주연을 연기하다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_198', no: 198, lang: 'japanese', type: 'vocab', diff: 'N2', word: '演説', reading: 'えんぜつ', meaning: '연설', example: '広場で候補者が演説をしている。', exampleReading: 'ひろばでこうほしゃがえんぜつをしている。', exampleMeaning: '광장에서 후보자가 연설을 하고 있다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_199', no: 199, lang: 'japanese', type: 'vocab', diff: 'N2', word: '円高', reading: 'えんだか', meaning: '엔고, 엔화 상승', example: '円高になって海外旅行に行きやすい。', exampleReading: 'えんだかになってかいがいりょこうにいきやすい。', exampleMeaning: '엔고가 되어 해외여행 가기 좋다.', level: 0, nextReview: getToday(), excluded: false, focus: false },
    { id: 'ja_N2_vocab_200', no: 200, lang: 'japanese', type: 'vocab', diff: 'N2', word: '延長', reading: 'えんちょう', meaning: '연장', example: '営業時間の一時間延長が決まった。', exampleReading: 'えいぎょうじかんのいちじかんえんちょうがきまった。', exampleMeaning: '영업시간 1시간 연장이 결정되었다.', level: 0, nextReview: getToday(), excluded: false, focus: false }
]

def tts_ja(text, out_path):
    if os.path.exists(out_path):
        return
    q_url = f"{VOICEVOX_URL}/audio_query?text={urllib.parse.quote(text)}&speaker={SPEAKER_ID}"
    req = urllib.request.Request(q_url, method="POST")
    with urllib.request.urlopen(req) as res:
        query = json.loads(res.read().decode("utf-8"))
    query["speedScale"] = JA_SPEED_SCALE
    s_url = f"{VOICEVOX_URL}/synthesis?speaker={SPEAKER_ID}"
    data = json.dumps(query).encode("utf-8")
    req2 = urllib.request.Request(s_url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req2) as res2:
        with open(out_path, "wb") as f:
            f.write(res2.read())

async def tts_ko(text, out_path):
    if os.path.exists(out_path):
        return
    comm = edge_tts.Communicate(text, KO_VOICE, rate=KO_RATE)
    await comm.save(out_path)

async def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for item in WORDS:
        no = item["no"]
        print(f"[{no}/150] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())
