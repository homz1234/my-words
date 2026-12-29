import asyncio
import json
import os
import urllib.parse
import urllib.request
import edge_tts

OUT_DIR = "audio/japanese/N3/vocab"
VOICEVOX_URL = "http://127.0.0.1:50021"
SPEAKER_ID = 8
JA_SPEED_SCALE = 1.0   # 일본어 기본 속도
KO_VOICE = "ko-KR-SunHiNeural"
KO_RATE = "+0%"        # 한국어 기본 속도

WORDS = [
    {"no": 101, "word": "うち～", "meaning": "조금", "example": "もううち行く時間だよ。", "exampleMeaning": "이제 슬슬 갈 시간이야."},
    {"no": 102, "word": "うっかり", "meaning": "깜빡", "example": "約束をうっかり忘れていた。", "exampleMeaning": "약속을 깜빡 잊고 있었다."},
    {"no": 103, "word": "映す", "meaning": "비추다", "example": "鏡に自分の顔を映す。", "exampleMeaning": "거울에 자신의 얼굴을 비추다."},
    {"no": 104, "word": "移す", "meaning": "옮기다", "example": "本社を別のビルに移す。", "exampleMeaning": "본사를 다른 빌딩으로 옮기다."},
    {"no": 105, "word": "映る", "meaning": "반영하다, 비치다", "example": "水面に青空が映っている。", "exampleMeaning": "수면에 푸른 하늘이 비치고 있다."},
    {"no": 106, "word": "移る", "meaning": "옮기다, 옮겨지다", "example": "次の議題に移りましょう。", "exampleMeaning": "다음 의제로 넘어갑시다."},
    {"no": 107, "word": "写る", "meaning": "사진에 찍히다", "example": "写真に大きく写っている。", "exampleMeaning": "사진에 크게 찍혀 있다."},
    {"no": 108, "word": "馬", "meaning": "말", "example": "牧場で馬に乗る体験をした。", "exampleMeaning": "목장에서 말을 타는 체험을 했다."},
    {"no": 109, "word": "埋まる", "meaning": "묻히다, 채워지다", "example": "スケジュールが予定で埋まっている。", "exampleMeaning": "스케줄이 일정으로 꽉 차 있다."},
    {"no": 110, "word": "生まれ", "meaning": "탄생, 출신", "example": "彼は北海道生まれだ。", "exampleMeaning": "그는 홋카이도 출신이다."},
    {"no": 111, "word": "生む", "meaning": "낳다", "example": "この経験が新しいアイデアを生む。", "exampleMeaning": "이 경험이 새로운 아이디어를 낳다."},
    {"no": 112, "word": "梅", "meaning": "매화나무, 매실", "example": "庭に梅の花が咲いている。", "exampleMeaning": "정원에 매화꽃이 피어 있다."},
    {"no": 113, "word": "埋める", "meaning": "묻다, 메우다", "example": "庭に穴を掘って埋める。", "exampleMeaning": "정원에 구멍을 파서 묻다."},
    {"no": 114, "word": "羨ましい", "meaning": "부럽다", "example": "海外旅行に行く友達が羨ましい。", "exampleMeaning": "해외여행을 가는 친구가 부럽다."},
    {"no": 115, "word": "売り上げ", "meaning": "매상, 매출", "example": "今月の売り上げが伸びた。", "exampleMeaning": "이번 달 매출이 늘었다."},
    {"no": 116, "word": "売り切れ", "meaning": "품절", "example": "人気のパンはもう売り切れだった。", "exampleMeaning": "인기 있는 빵은 벌써 품절이었다."},
    {"no": 117, "word": "売れる", "meaning": "팔리다", "example": "この本はよく売れている。", "exampleMeaning": "이 책은 잘 팔리고 있다."},
    {"no": 118, "word": "うろうろ", "meaning": "어정버정, 서성거림", "example": "駅の前をうろうろする。", "exampleMeaning": "역 앞을 서성거리다."},
    {"no": 119, "word": "噂", "meaning": "소문, 이러쿵저러쿵", "example": "彼の結婚の噂を聞いた。", "exampleMeaning": "그의 결혼 소문을 들었다."},
    {"no": 120, "word": "うん", "meaning": "응", "example": "うん、わかったよ。", "exampleMeaning": "응, 알았어."},
    {"no": 121, "word": "運河", "meaning": "운하", "example": "運河沿いをゆっくり散歩する。", "exampleMeaning": "운하를 따라 천천히 산책하다."},
    {"no": 122, "word": "運賃", "meaning": "운임", "example": "電車の運賃を払って乗る。", "exampleMeaning": "전철 운임을 내고 타다."},
    {"no": 123, "word": "運転席", "meaning": "운전석", "example": "運転席に座ってシートベルトをする。", "exampleMeaning": "운전석에 앉아 안전벨트를 매다."},
    {"no": 124, "word": "運転免許証", "meaning": "운전면허증", "example": "運転免許証の更新に行く。", "exampleMeaning": "운전면허증 갱신을 하러 가다."},
    {"no": 125, "word": "永遠", "meaning": "영원", "example": "永遠の愛を誓う。", "exampleMeaning": "영원한 사랑을 맹세하다."},
    {"no": 126, "word": "英国", "meaning": "영국", "example": "来月から英国に留学する。", "exampleMeaning": "다음 달부터 영국으로 유학 간다."},
    {"no": 127, "word": "英文", "meaning": "영문", "example": "英文のメールを翻訳する。", "exampleMeaning": "영문 이메일을 번역하다."},
    {"no": 128, "word": "栄養", "meaning": "영양", "example": "栄養のバランスを考えて食べる。", "exampleMeaning": "영양 균형을 생각해서 먹다."},
    {"no": 129, "word": "笑顔", "meaning": "웃는 얼굴", "example": "彼女はいつも笑顔が素敵だ。", "exampleMeaning": "그녀는 항상 웃는 얼굴이 멋지다."},
    {"no": 130, "word": "得る", "meaning": "얻다", "example": "多くの人の協力を得た。", "exampleMeaning": "많은 사람의 협력을 얻었다."},
    {"no": 131, "word": "宴会", "meaning": "연회", "example": "ホテルで盛大な宴会が開かれた。", "exampleMeaning": "호텔에서 성대한 연회가 열렸다."},
    {"no": 132, "word": "演劇", "meaning": "연극", "example": "週末に演劇を見に行く。", "exampleMeaning": "주말에 연극을 보러 가다."},
    {"no": 133, "word": "演奏", "meaning": "연주", "example": "ピアノの演奏を聴いて感動した。", "exampleMeaning": "피아노 연주를 듣고 감동했다."},
    {"no": 134, "word": "遠足", "meaning": "소풍", "example": "明日は小学校の遠足だ。", "exampleMeaning": "내일은 초등학교 소풍이다."},
    {"no": 135, "word": "おい", "meaning": "여봐, 어이", "example": "おい、ちょっと待ってくれ。", "exampleMeaning": "어이, 잠깐 기다려 줘."},
    {"no": 136, "word": "追い越す", "meaning": "앞지르다", "example": "前の車を安全に追い越す。", "exampleMeaning": "앞차를 안전하게 앞지르다."},
    {"no": 137, "word": "追う", "meaning": "쫓다", "example": "夢を追って上京した。", "exampleMeaning": "꿈을 쫓아 상경했다."},
    {"no": 138, "word": "王様", "meaning": "왕, 임금", "example": "昔々、優しい王様がいた。", "exampleMeaning": "옛날 옛적에 상냥한 왕이 있었다."},
    {"no": 139, "word": "王子", "meaning": "왕자", "example": "絵本の中で王子が姫を助ける。", "exampleMeaning": "그림책 속에서 왕자가 공주를 구한다."},
    {"no": 140, "word": "応接間", "meaning": "응접실", "example": "お客様を応接間へ案内する。", "exampleMeaning": "손님을 응접실로 안내하다."},
    {"no": 141, "word": "横断", "meaning": "횡단", "example": "道路を横断する時は気をつける。", "exampleMeaning": "도로를 횡단할 때는 조심하다."},
    {"no": 142, "word": "往復", "meaning": "왕복", "example": "駅までの往復で一時間かかる。", "exampleMeaning": "역까지 왕복으로 한 시간이 걸린다."},
    {"no": 143, "word": "応募", "meaning": "응모", "example": "懸賞にはがきで応募する。", "exampleMeaning": "경품 행사에 엽서로 응모하다."},
    {"no": 144, "word": "終える", "meaning": "끝내다", "example": "今日中に仕事を終える。", "exampleMeaning": "오늘 중으로 일을 끝내다."},
    {"no": 145, "word": "大いに", "meaning": "대단히", "example": "今回の発表は大いに役立った。", "exampleMeaning": "이번 발표는 대단히 도움이 되었다."},
    {"no": 146, "word": "大通り", "meaning": "큰길", "example": "大通りに出てタクシーを拾う。", "exampleMeaning": "큰길로 나가서 택시를 잡다."},
    {"no": 147, "word": "大家", "meaning": "셋집 주인", "example": "大家さんに家賃を支払う。", "exampleMeaning": "집주인에게 집세를 지불하다."},
    {"no": 148, "word": "奥", "meaning": "깊숙한 곳, 안쪽", "example": "棚の奥から古い写真が出た。", "exampleMeaning": "선반 안쪽에서 오래된 사진이 나왔다."},
    {"no": 149, "word": "屋外", "meaning": "옥외, 집의 바깥", "example": "屋外でバーベキューを楽しむ。", "exampleMeaning": "야외에서 바비큐를 즐기다."},
    {"no": 150, "word": "屋内", "meaning": "옥내, 집의 안", "example": "雨のため屋内で試合を行う。", "exampleMeaning": "비 때문에 실내에서 경기를 치르다."}
]

def tts_ja(text, out_path):
    # 기존 .wav 파일을 덮어쓰기 위해 주석 처리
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
    for i, item in enumerate(WORDS, 1):
        no = item["no"]
        print(f"[{i}/{len(WORDS)}] (#{no}) {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())
