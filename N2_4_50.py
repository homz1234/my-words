import asyncio
import json
import os
import urllib.parse
import urllib.request
import edge_tts

OUT_DIR = "audio/japanese/N2/vocab"
VOICEVOX_URL = "http://127.0.0.1:50021"
SPEAKER_ID = 8
JA_SPEED_SCALE = 1.0   # 일본어 기본 속도
KO_VOICE = "ko-KR-SunHiNeural"
KO_RATE = "+0%"        # 한국어 기본 속도

WORDS = [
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
        print(f"[{no}/200] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())