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
    {"no": 351, "word": "加減", "meaning": "가감, 정도", "example": "塩の加減がちょうどいい。", "exampleMeaning": "소금 간이 딱 좋다."},
    {"no": 352, "word": "過去", "meaning": "과거", "example": "過去の失敗から学ぶことが大切だ。", "exampleMeaning": "과거의 실패로부터 배우는 것이 중요하다."},
    {"no": 353, "word": "下降", "meaning": "하강", "example": "気温が急激に下降している。", "exampleMeaning": "기온이 급격히 하강하고 있다."},
    {"no": 354, "word": "加工", "meaning": "가공", "example": "木材を加工して家具を作る。", "exampleMeaning": "목재를 가공해서 가구를 만들다."},
    {"no": 355, "word": "火口", "meaning": "화구, 분화구", "example": "山の火口から煙が出ている。", "exampleMeaning": "산의 화구에서 연기가 나오고 있다."},
    {"no": 356, "word": "籠", "meaning": "바구니", "example": "洗濯物を籠に入れる。", "exampleMeaning": "빨래를 바구니에 넣다."},
    {"no": 357, "word": "火山", "meaning": "화산", "example": "日本には活火山がたくさんある。", "exampleMeaning": "일본에는 활화산이 많이 있다."},
    {"no": 358, "word": "菓子", "meaning": "과자", "example": "お茶と一緒に和菓子を食べる。", "exampleMeaning": "차와 함께 화과자를 먹다."},
    {"no": 359, "word": "貸し", "meaning": "꾸어 줌, 빌려줌", "example": "彼にはまだ百円の貸しがある。", "exampleMeaning": "그에게 아직 백 엔 빌려준 것이 있다."},
    {"no": 360, "word": "貸し出す", "meaning": "대출하다, 빌려주다", "example": "図書館で本を貸し出している。", "exampleMeaning": "도서관에서 책을 대출해 주고 있다."},
    {"no": 361, "word": "過失", "meaning": "과실, 실수", "example": "運転手の過失による事故だった。", "exampleMeaning": "운전자의 과실로 인한 사고였다."},
    {"no": 362, "word": "かしま", "meaning": "셋방", "example": "駅の近くに安いかしまを見つけた。", "exampleMeaning": "역 근처에 저렴한 셋방을 찾았다."},
    {"no": 363, "word": "貸し家", "meaning": "셋집", "example": "引っ越すために貸し家を探している。", "exampleMeaning": "이사하기 위해 셋집을 찾고 있다."},
    {"no": 364, "word": "箇所", "meaning": "개소, 군데", "example": "間違いが三箇所ありました。", "exampleMeaning": "틀린 곳이 세 군데 있었습니다."},
    {"no": 365, "word": "家事", "meaning": "가사, 집안일", "example": "週末は家族で家事を分担する。", "exampleMeaning": "주말에는 가족이 집안일을 분담한다."},
    {"no": 366, "word": "果実", "meaning": "과실, 열매", "example": "この木は秋に甘い果実をつける。", "exampleMeaning": "이 나무는 가을에 달콤한 열매를 맺는다."},
    {"no": 367, "word": "過剰", "meaning": "과잉, 지나침", "example": "過剰な包装はゴミが増える原因になる。", "exampleMeaning": "과잉 포장은 쓰레기가 늘어나는 원인이 된다."},
    {"no": 368, "word": "かじる", "meaning": "갉다, 베어 물다", "example": "ネズミがチーズをかじっている。", "exampleMeaning": "쥐가 치즈를 갉아먹고 있다."},
    {"no": 369, "word": "数", "meaning": "수, 숫자", "example": "参加者の数を数えてください。", "exampleMeaning": "참가자 수를 세어 주세요."},
    {"no": 370, "word": "下線", "meaning": "밑줄", "example": "重要な部分に赤い下線を引く。", "exampleMeaning": "중요한 부분에 빨간 밑줄을 긋다."},
    {"no": 371, "word": "課税", "meaning": "과세", "example": "輸入品に課税されることになった。", "exampleMeaning": "수입품에 과세되게 되었다."},
    {"no": 372, "word": "加速", "meaning": "가속", "example": "車はスピードを上げて加速した。", "exampleMeaning": "자동차는 속도를 높여 가속했다."},
    {"no": 373, "word": "加速度", "meaning": "가속도", "example": "物理の授業で加速度を習った。", "exampleMeaning": "물리 수업에서 가속도를 배웠다."},
    {"no": 374, "word": "かた", "meaning": "결말, 처리", "example": "ようやく仕事のかたがついた。", "exampleMeaning": "드디어 일이 마무리되었다."},
    {"no": 375, "word": "型", "meaning": "형, 틀, 모델", "example": "この型でケーキを焼く。", "exampleMeaning": "이 틀로 케이크를 굽다."},
    {"no": 376, "word": "硬い", "meaning": "딱딱하다, 굳다", "example": "このパンは少し硬い。", "exampleMeaning": "이 빵은 조금 딱딱하다."},
    {"no": 377, "word": "刀", "meaning": "칼, 일본도", "example": "博物館で古い刀を見た。", "exampleMeaning": "박물관에서 오래된 칼을 보았다."},
    {"no": 378, "word": "片方", "meaning": "한쪽", "example": "靴下の片方が見つからない。", "exampleMeaning": "양말 한 짝이 보이지 않는다."},
    {"no": 379, "word": "塊", "meaning": "덩어리", "example": "大きな氷の塊が浮かんでいる。", "exampleMeaning": "큰 얼음 덩어리가 떠 있다."},
    {"no": 380, "word": "固まる", "meaning": "굳다, 뭉치다", "example": "冷蔵庫に入れるとゼリーが固まる。", "exampleMeaning": "냉장고에 넣으면 젤리가 굳는다."},
    {"no": 381, "word": "傾く", "meaning": "기울다", "example": "古い家が少し傾いている。", "exampleMeaning": "오래된 집이 조금 기울어져 있다."},
    {"no": 382, "word": "偏る", "meaning": "치우치다", "example": "栄養が偏らないように気をつける。", "exampleMeaning": "영양이 치우치지 않도록 조심하다."},
    {"no": 383, "word": "語る", "meaning": "말하다, 이야기하다", "example": "将来の夢について熱く語る。", "exampleMeaning": "장래의 꿈에 대해 뜨겁게 이야기하다."},
    {"no": 384, "word": "過大", "meaning": "과대", "example": "自分の実力を過大に評価してはいけない。", "exampleMeaning": "자신의 실력을 과대평가해서는 안 된다."},
    {"no": 385, "word": "括弧", "meaning": "괄호", "example": "括弧の中に正しい答えを書いてください。", "exampleMeaning": "괄호 안에 올바른 답을 써 주세요."},
    {"no": 386, "word": "各国", "meaning": "각국, 각 나라", "example": "世界各国の料理が楽しめる。", "exampleMeaning": "세계 각국의 요리를 즐길 수 있다."},
    {"no": 387, "word": "勝手", "meaning": "제멋대로, 자기편의", "example": "勝手に人の物を使ってはいけない。", "exampleMeaning": "제멋대로 남의 물건을 써서는 안 된다."},
    {"no": 388, "word": "担ぐ", "meaning": "메다, 짊어지다", "example": "重い荷物を肩に担ぐ。", "exampleMeaning": "무거운 짐을 어깨에 메다."},
    {"no": 389, "word": "活字", "meaning": "활자", "example": "小さい活字が読みにくくなった。", "exampleMeaning": "작은 활자가 읽기 어려워졌다."},
    {"no": 390, "word": "活躍", "meaning": "활약", "example": "彼は海外でも大きく活躍している。", "exampleMeaning": "그는 해외에서도 크게 활약하고 있다."},
    {"no": 391, "word": "活用", "meaning": "활용", "example": "空いた時間を上手に活用する。", "exampleMeaning": "남는 시간을 잘 활용하다."},
    {"no": 392, "word": "活力", "meaning": "활력", "example": "美味しい食事が明日の活力になる。", "exampleMeaning": "맛있는 식사가 내일의 활력이 된다."},
    {"no": 393, "word": "仮定", "meaning": "가정", "example": "もし明日雨だと仮定して計画を立てる。", "exampleMeaning": "만약 내일 비가 온다고 가정하고 계획을 세우다."},
    {"no": 394, "word": "課程", "meaning": "과정, 교과, 학업", "example": "大学の全課程を修了した。", "exampleMeaning": "대학의 전 과정을 수료했다."},
    {"no": 395, "word": "過程", "meaning": "과정, 진행", "example": "結果だけでなく過程も大切だ。", "exampleMeaning": "결과뿐만 아니라 과정도 중요하다."},
    {"no": 396, "word": "稼働", "meaning": "가동", "example": "来月から新しい工場が稼働する。", "exampleMeaning": "다음 달부터 새 공장이 가동된다."},
    {"no": 397, "word": "カナ", "meaning": "가나, 일본 문자", "example": "名前をカタカナで入力してください。", "exampleMeaning": "이름을 가타카나로 입력해 주세요."},
    {"no": 398, "word": "釜", "meaning": "솥, 가마솥", "example": "昔ながらの釜でご飯を炊く。", "exampleMeaning": "옛날 방식의 가마솥으로 밥을 짓다."},
    {"no": 399, "word": "構う", "meaning": "상관하다, 신경 쓰다", "example": "私のことは構わず先に行ってください。", "exampleMeaning": "내 걱정은 하지 말고 먼저 가세요."},
    {"no": 400, "word": "上", "meaning": "위, 상류", "example": "川の上から船が流れてきた。", "exampleMeaning": "강 상류에서 배가 떠내려왔다."}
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
        print(f"[{no}/400] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())
