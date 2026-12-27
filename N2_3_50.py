import asyncio
import json
import os
import urllib.parse
import urllib.request
import edge_tts

OUT_DIR = "audio/japanese/N2/vocab"
VOICEVOX_URL = "http://127.0.0.1:50021"
SPEAKER_ID = 8         # 春日部つむぎ (츠무기)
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
    {"no": 151, "word": "撃つ", "meaning": "쏘다", "example": "的をめがけて銃を撃つ。", "exampleMeaning": "과녁을 겨냥해 총을 쏘다."},
    {"no": 152, "word": "討つ", "meaning": "베다, 치다, 토벌하다", "example": "敵の大将を討つ。", "exampleMeaning": "적의 대장을 치다."},
    {"no": 153, "word": "うとうと", "meaning": "꾸벅꾸벅", "example": "電車の中でうとうと眠ってしまった。", "exampleMeaning": "전철 안에서 꾸벅꾸벅 졸아 버렸다."},
    {"no": 154, "word": "うどん", "meaning": "우동", "example": "昼ごはんに温かいうどんを食べた。", "exampleMeaning": "점심으로 따뜻한 우동을 먹었다."},
    {"no": 155, "word": "頷く", "meaning": "수긍하다, 고개를 끄덕이다", "example": "彼は私の話を聞いて大きく頷いた。", "exampleMeaning": "그는 내 이야기를 듣고 크게 고개를 끄덕였다."},
    {"no": 156, "word": "唸る", "meaning": "끙끙거리다, 신음하다", "example": "あまりの痛さに唸り声をあげた。", "exampleMeaning": "너무나 아파서 신음 소리를 냈다."},
    {"no": 157, "word": "奪う", "meaning": "빼앗다", "example": "一瞬で心を奪われてしまった。", "exampleMeaning": "한순간에 마음을 빼앗겨 버렸다."},
    {"no": 158, "word": "うまい", "meaning": "솜씨가 좋다, 맛있다", "example": "彼女は歌がとてもうまい。", "exampleMeaning": "그녀는 노래를 매우 잘한다."},
    {"no": 159, "word": "海沿い", "meaning": "해안, 바닷가", "example": "海沿いの道をドライブする。", "exampleMeaning": "바닷가 길을 드라이브하다."},
    {"no": 160, "word": "生み出す", "meaning": "낳다, 만들어 내다", "example": "新しいアイデアを生み出す。", "exampleMeaning": "새로운 아이디어를 만들어 내다."},
    {"no": 161, "word": "海辺", "meaning": "해변, 바닷가", "example": "夏休みは海辺でキャンプをする。", "exampleMeaning": "여름휴가에는 해변에서 캠핑을 한다."},
    {"no": 162, "word": "有無", "meaning": "유무", "example": "経験の有無は問いません。", "exampleMeaning": "경험의 유무는 묻지 않습니다."},
    {"no": 163, "word": "敬う", "meaning": "존경하다, 공경하다", "example": "年上の人を敬う気持ちが大切だ。", "exampleMeaning": "윗사람을 공경하는 마음이 중요하다."},
    {"no": 164, "word": "裏返す", "meaning": "뒤집다", "example": "服を裏返して干す。", "exampleMeaning": "옷을 뒤집어서 널다."},
    {"no": 165, "word": "裏切る", "meaning": "배반하다, 배신하다", "example": "友達の期待を裏切ってしまった。", "exampleMeaning": "친구의 기대를 배신해 버렸다."},
    {"no": 166, "word": "裏口", "meaning": "뒷문", "example": "店の裏口から荷物を入れる。", "exampleMeaning": "가게 뒷문으로 짐을 들이다."},
    {"no": 167, "word": "占う", "meaning": "점치다", "example": "今日の運勢を占ってみる。", "exampleMeaning": "오늘의 운세를 점쳐 보다."},
    {"no": 168, "word": "恨み", "meaning": "원한", "example": "彼には深い恨みがある。", "exampleMeaning": "그에게는 깊은 원한이 있다."},
    {"no": 169, "word": "恨む", "meaning": "원망하다", "example": "失敗しても他人を恨んではいけない。", "exampleMeaning": "실패해도 남을 원망해서는 안 된다."},
    {"no": 170, "word": "羨む", "meaning": "부러워하다", "example": "友達の才能を羨む。", "exampleMeaning": "친구의 재능을 부러워하다."},
    {"no": 171, "word": "売り切れる", "meaning": "다 팔리다, 품절되다", "example": "人気の商品はすぐ売り切れる。", "exampleMeaning": "인기 상품은 금방 품절된다."},
    {"no": 172, "word": "得る", "meaning": "얻다", "example": "貴重な経験を得ることができた。", "exampleMeaning": "귀중한 경험을 얻을 수 있었다."},
    {"no": 173, "word": "売れ行き", "meaning": "팔리는 상태, 매상", "example": "この本は売れ行きが好調だ。", "exampleMeaning": "이 책은 판매가 호조다."},
    {"no": 174, "word": "上", "meaning": "위, 겉", "example": "上着を脱いで椅子にかける。", "exampleMeaning": "겉옷을 벗어 의자에 걸다."},
    {"no": 175, "word": "うんと", "meaning": "엄청, 몹시", "example": "今日はうんと楽しもう。", "exampleMeaning": "오늘은 엄청 즐기자."},
    {"no": 176, "word": "え", "meaning": "네, 예, 어", "example": "え、本当ですか。", "exampleMeaning": "네, 정말입니까?"},
    {"no": 177, "word": "永久", "meaning": "영구", "example": "永久に変わらない愛を誓う。", "exampleMeaning": "영구히 변하지 않는 사랑을 맹세하다."},
    {"no": 178, "word": "影響", "meaning": "영향", "example": "台風の影響で電車が遅れている。", "exampleMeaning": "태풍의 영향으로 전철이 지연되고 있다."},
    {"no": 179, "word": "衛生", "meaning": "위생", "example": "食品の衛生管理を徹底する。", "exampleMeaning": "식품의 위생 관리를 철저히 하다."},
    {"no": 180, "word": "衛星", "meaning": "위성", "example": "人工衛星を宇宙へ打ち上げる。", "exampleMeaning": "인공위성을 우주로 쏘아 올리다."},
    {"no": 181, "word": "英和", "meaning": "영일, 영어와 일본어", "example": "英和辞典で単語の意味を調べる。", "exampleMeaning": "영일사전으로 단어의 뜻을 찾다."},
    {"no": 182, "word": "ええと", "meaning": "저, 에", "example": "ええと、名前は何でしたっけ。", "exampleMeaning": "저, 이름이 뭐였더라."},
    {"no": 183, "word": "描く", "meaning": "그리다", "example": "キャンバスに風景を描く。", "exampleMeaning": "캔버스에 풍경을 그리다."},
    {"no": 184, "word": "液体", "meaning": "액체", "example": "水が温まって液体に変わる。", "exampleMeaning": "물이 따뜻해져 액체로 변하다."},
    {"no": 185, "word": "餌", "meaning": "모이, 먹이", "example": "毎朝、犬に餌をやる。", "exampleMeaning": "매일 아침 개에게 먹이를 주다."},
    {"no": 186, "word": "得手", "meaning": "가장 능한 것, 장기", "example": "人それぞれ得手不得手がある。", "exampleMeaning": "사람마다 저마다 잘하는 것과 못하는 것이 있다."},
    {"no": 187, "word": "絵の具", "meaning": "그림물감", "example": "絵の具で画用紙に絵を描く。", "exampleMeaning": "그림물감으로 도화지에 그림을 그리다."},
    {"no": 188, "word": "絵本", "meaning": "그림책", "example": "寝る前に子供に絵本を読む。", "exampleMeaning": "자기 전에 아이에게 그림책을 읽어 주다."},
    {"no": 189, "word": "偉い", "meaning": "훌륭하다, 대단하다", "example": "毎日練習を続けるのは偉い。", "exampleMeaning": "매일 연습을 계속하는 것은 훌륭하다."},
    {"no": 190, "word": "園", "meaning": "원, 정원, 동산", "example": "近所の植物園を見学する。", "exampleMeaning": "근처 식물원을 견학하다."},
    {"no": 191, "word": "延期", "meaning": "연기", "example": "雨のため運動会が延期された。", "exampleMeaning": "비 때문에 운동회가 연기되었다."},
    {"no": 192, "word": "演技", "meaning": "연기", "example": "その俳優の演技に感動した。", "exampleMeaning": "그 배우의 연기에 감동했다."},
    {"no": 193, "word": "園芸", "meaning": "원예", "example": "祖父は園芸が趣味だ。", "exampleMeaning": "할아버지는 원예가 취미다."},
    {"no": 194, "word": "演習", "meaning": "연습, 실습", "example": "来週、避難演習を行う予定だ。", "exampleMeaning": "다음 주에 피난 훈련을 실시할 예정이다."},
    {"no": 195, "word": "円周", "meaning": "원주, 원둘레", "example": "円の円周の長さを計算する。", "exampleMeaning": "원의 원주 길이를 계산하다."},
    {"no": 196, "word": "援助", "meaning": "원조, 지원", "example": "被災地へ食料を援助する。", "exampleMeaning": "피해 지역에 식량을 지원하다."},
    {"no": 197, "word": "演じる", "meaning": "연기하다", "example": "映画で主役を演じる。", "exampleMeaning": "영화에서 주연을 연기하다."},
    {"no": 198, "word": "演説", "meaning": "연설", "example": "広場で候補者が演説をしている。", "exampleMeaning": "광장에서 후보자가 연설을 하고 있다."},
    {"no": 199, "word": "円高", "meaning": "엔고, 엔화 상승", "example": "円高になって海外旅行に行きやすい。", "exampleMeaning": "엔고가 되어 해외여행 가기 좋다."},
    {"no": 200, "word": "延長", "meaning": "연장", "example": "営業時間の一時間延長が決まった。", "exampleMeaning": "영업시간 1시간 연장이 결정되었다."}
]

def tts_ja(text, out_path):
    # 기존 .wav 파일을 히라가나 발음으로 덮어쓰기 위해 주석 처리
    # if os.path.exists(out_path):
    #     return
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