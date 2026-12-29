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
    {"no": 151, "word": "行う", "meaning": "하다, 행하다", "example": "来週、会議を行う予定です。", "exampleMeaning": "다음 주에 회의를 진행할 예정입니다."},
    {"no": 152, "word": "起こる", "meaning": "일어나다, 발생하다", "example": "昨夜、大きな地震が起こった。", "exampleMeaning": "어젯밤에 큰 지진이 일어났다."},
    {"no": 153, "word": "おごる", "meaning": "사치하다, 한턱내다", "example": "今日は私が昼ごはんをおごるよ。", "exampleMeaning": "오늘은 내가 점심을 살게."},
    {"no": 154, "word": "お先に", "meaning": "먼저", "example": "お先に失礼します。", "exampleMeaning": "먼저 실례하겠습니다."},
    {"no": 155, "word": "幼い", "meaning": "어리다", "example": "幼い頃の記憶はほとんどない。", "exampleMeaning": "어릴 적 기억은 거의 없다."},
    {"no": 156, "word": "おしゃれ", "meaning": "멋을 냄, 세련됨", "example": "彼女はとてもおしゃれな人だ。", "exampleMeaning": "그녀는 매우 멋쟁이다."},
    {"no": 157, "word": "お尻", "meaning": "엉덩이", "example": "転んでお尻を強く打った。", "exampleMeaning": "넘어져서 엉덩이를 세게 부딪혔다."},
    {"no": 158, "word": "お勧め", "meaning": "추천", "example": "この店のお勧めメニューは何ですか。", "exampleMeaning": "이 가게의 추천 메뉴는 무엇인가요?"},
    {"no": 159, "word": "恐ろしい", "meaning": "두렵다, 무섭다", "example": "昨夜は恐ろしい夢を見た。", "exampleMeaning": "어젯밤에 무서운 꿈을 꿨다."},
    {"no": 160, "word": "教わる", "meaning": "배우다", "example": "先生に正しい発音を教わる。", "exampleMeaning": "선생님께 올바른 발음을 배우다."},
    {"no": 161, "word": "お互い", "meaning": "서로, 상호", "example": "お互いの意見をよく聞き合おう。", "exampleMeaning": "서로의 의견을 잘 들어 주자."},
    {"no": 162, "word": "落ち着く", "meaning": "진정되다, 안정되다", "example": "深呼吸をして少し落ち着いた。", "exampleMeaning": "심호흡을 하고 조금 진정되었다."},
    {"no": 163, "word": "お茶碗", "meaning": "밥공기", "example": "お茶碗にご飯をよそう。", "exampleMeaning": "밥공기에 밥을 푸다."},
    {"no": 164, "word": "驚かす", "meaning": "놀라게 하다", "example": "後ろから友達を驚かした。", "exampleMeaning": "뒤에서 친구를 놀라게 했다."},
    {"no": 165, "word": "お見合い", "meaning": "맞선", "example": "週末にお見合いをする予定だ。", "exampleMeaning": "주말에 맞선을 볼 예정이다."},
    {"no": 166, "word": "お土産", "meaning": "기념품, 선물", "example": "旅行のお土産を買ってきた。", "exampleMeaning": "여행 기념품을 사 왔다."},
    {"no": 167, "word": "お目にかかる", "meaning": "만나 뵙다", "example": "お目にかかれて光栄です。", "exampleMeaning": "만나 뵙게 되어 영광입니다."},
    {"no": 168, "word": "思い込む", "meaning": "깊이 마음먹다, 굳게 믿다", "example": "すっかり今日が日曜日だと思い込んでいた。", "exampleMeaning": "완전히 오늘이 일요일인 줄 알고 있었다."},
    {"no": 169, "word": "思いつく", "meaning": "생각이 떠오르다", "example": "いいアイデアを思いついた。", "exampleMeaning": "좋은 아이디어가 떠올랐다."},
    {"no": 170, "word": "思い出", "meaning": "추억", "example": "学生時代の楽しい思い出が蘇る。", "exampleMeaning": "학창 시절의 즐거운 추억이 되살아나다."},
    {"no": 171, "word": "重たい", "meaning": "무겁다", "example": "この荷物はとても重たい。", "exampleMeaning": "이 짐은 매우 무겁다."},
    {"no": 172, "word": "思わず", "meaning": "엉겁결에, 무심코", "example": "あまりの面白さに思わず笑ってしまった。", "exampleMeaning": "너무 재미있어서 무심코 웃어 버렸다."},
    {"no": 173, "word": "親指", "meaning": "엄지손가락, 엄지발가락", "example": "料理中に親指を切ってしまった。", "exampleMeaning": "요리하다가 엄지손가락을 베고 말았다."},
    {"no": 174, "word": "およそ", "meaning": "대체적, 약", "example": "駅までおよそ十分かかります。", "exampleMeaning": "역까지 약 10분 걸립니다."},
    {"no": 175, "word": "折る", "meaning": "접다, 꺾다", "example": "紙を半分に折る。", "exampleMeaning": "종이를 반으로 접다."},
    {"no": 176, "word": "お礼", "meaning": "사례, 인사", "example": "手伝ってくれたお礼を言う。", "exampleMeaning": "도와준 것에 대한 감사 인사를 하다."},
    {"no": 177, "word": "降ろす", "meaning": "내리다", "example": "棚から重い箱を降ろす。", "exampleMeaning": "선반에서 무거운 상자를 내리다."},
    {"no": 178, "word": "音楽家", "meaning": "음악가", "example": "彼は有名な音楽家を目指している。", "exampleMeaning": "그는 유명한 음악가를 목표로 하고 있다."},
    {"no": 179, "word": "温室", "meaning": "온실", "example": "温室で珍しい植物を育てる。", "exampleMeaning": "온실에서 진귀한 식물을 키우다."},
    {"no": 180, "word": "温泉", "meaning": "온천", "example": "冬は温泉に入って温まりたい。", "exampleMeaning": "겨울에는 온천에 들어가 몸을 녹이고 싶다."},
    {"no": 181, "word": "温度", "meaning": "온도", "example": "部屋の温度を二十五度に設定する。", "exampleMeaning": "방 온도를 25도로 설정하다."},
    {"no": 182, "word": "おんぶ", "meaning": "어부바, 업기", "example": "眠たくなった子供をおんぶする。", "exampleMeaning": "졸려 하는 아이를 업다."},
    {"no": 183, "word": "会員", "meaning": "회원", "example": "スポーツジムの会員になった。", "exampleMeaning": "헬스장 회원이 되었다."},
    {"no": 184, "word": "会館", "meaning": "회관", "example": "市民会館でコンサートがある。", "exampleMeaning": "시민회관에서 콘서트가 있다."},
    {"no": 185, "word": "絵画", "meaning": "회화, 그림", "example": "美術館で有名な絵画を鑑賞する。", "exampleMeaning": "미술관에서 유명한 회화를 감상하다."},
    {"no": 186, "word": "海外", "meaning": "해외", "example": "夏休みに海外へ旅行に行く。", "exampleMeaning": "여름방학에 해외로 여행을 가다."},
    {"no": 187, "word": "解決", "meaning": "해결", "example": "問題が無事に解決して安心した。", "exampleMeaning": "문제가 무사히 해결되어 안심했다."},
    {"no": 188, "word": "会合", "meaning": "회합, 모임", "example": "来月の会合に出席する。", "exampleMeaning": "다음 달 모임에 참석하다."},
    {"no": 189, "word": "改札口", "meaning": "개찰구", "example": "改札口の前で待ち合わせよう。", "exampleMeaning": "개찰구 앞에서 만나자."},
    {"no": 190, "word": "回収", "meaning": "회수", "example": "アンケート用紙を回収する。", "exampleMeaning": "설문지를 회수하다."},
    {"no": 191, "word": "海水浴", "meaning": "해수욕", "example": "夏は家族で海水浴に行く。", "exampleMeaning": "여름에는 가족들과 해수욕하러 가다."},
    {"no": 192, "word": "回数券", "meaning": "회수권", "example": "お得な電車の回数券を買う。", "exampleMeaning": "알뜰한 전철 회수권을 사다."},
    {"no": 193, "word": "解説", "meaning": "해설", "example": "試合の解説を聞きながら見る。", "exampleMeaning": "경기 해설을 들으면서 보다."},
    {"no": 194, "word": "会長", "meaning": "회장", "example": "新しい会長が挨拶をした。", "exampleMeaning": "새 회장이 인사를 했다."},
    {"no": 195, "word": "返る", "meaning": "되돌아가다, 바뀌다", "example": "借りた本が持ち主の手に返る。", "exampleMeaning": "빌린 책이 주인의 손으로 되돌아가다."},
    {"no": 196, "word": "価格", "meaning": "가격", "example": "商品の価格を比較して買う。", "exampleMeaning": "상품의 가격을 비교해서 사다."},
    {"no": 197, "word": "係", "meaning": "담당", "example": "私は会場の案内係です。", "exampleMeaning": "저는 행사장 안내 담당입니다."},
    {"no": 198, "word": "化学", "meaning": "화학", "example": "高校で化学の実験をした。", "exampleMeaning": "고등학교에서 화학 실험을 했다."},
    {"no": 199, "word": "輝く", "meaning": "빛나다", "example": "夜空に星が美しく輝いている。", "exampleMeaning": "밤하늘에 별이 아름답게 빛나고 있다."},
    {"no": 200, "word": "書留", "meaning": "등기 우편", "example": "大切な書類を書留で送る。", "exampleMeaning": "중요한 서류를 등기 우편으로 보내다."}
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
