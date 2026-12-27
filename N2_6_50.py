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
    {"no": 251, "word": "鬼", "meaning": "귀신, 도깨비", "example": "節分に鬼を追い出す豆まきをする。", "exampleMeaning": "절분에 도깨비를 쫓아내는 콩 뿌리기를 한다."},
    {"no": 252, "word": "各", "meaning": "각각, 각자", "example": "各が自分の意見を述べた。", "exampleMeaning": "각자 자신의 의견을 말했다."},
    {"no": 253, "word": "おはよう", "meaning": "안녕, 아침 인사", "example": "おはよう、今日もいい天気だね。", "exampleMeaning": "안녕, 오늘도 날씨가 좋네."},
    {"no": 254, "word": "お昼", "meaning": "낮, 점심", "example": "そろそろお昼にしましょうか。", "exampleMeaning": "슬슬 점심 먹을까요?"},
    {"no": 255, "word": "帯", "meaning": "띠, 허리띠", "example": "着物の帯をきれいに結ぶ。", "exampleMeaning": "기모노의 띠를 예쁘게 매다."},
    {"no": 256, "word": "脅かす", "meaning": "위협하다", "example": "地球温暖化が人々の生活を脅かす。", "exampleMeaning": "지구 온난화가 사람들의 생활을 위협한다."},
    {"no": 257, "word": "溺れる", "meaning": "빠지다, 익사하다", "example": "川で泳いでいて溺れそうになった。", "exampleMeaning": "강에서 수영하다가 물에 빠질 뻔했다."},
    {"no": 258, "word": "お参り", "meaning": "참배", "example": "正月に神社へお参りに行った。", "exampleMeaning": "설날에 신사로 참배하러 갔다."},
    {"no": 259, "word": "お前", "meaning": "너, 자네", "example": "お前の言う通りだったよ。", "exampleMeaning": "네 말대로였어."},
    {"no": 260, "word": "おまけ", "meaning": "덤, 사은품", "example": "お菓子におまけのシールがついていた。", "exampleMeaning": "과자에 덤으로 스티커가 붙어 있었다."},
    {"no": 261, "word": "お待ちどおさま", "meaning": "오래 기다리셨습니다", "example": "お待ちどおさま、カレーです。", "exampleMeaning": "오래 기다리셨습니다, 카레 나왔습니다."},
    {"no": 262, "word": "おめでたい", "meaning": "경사스럽다, 축하할 만하다", "example": "今日はとてもおめでたい日だ。", "exampleMeaning": "오늘은 매우 경사스러운 날이다."},
    {"no": 263, "word": "おめでとう", "meaning": "축하해, 축하합니다", "example": "合格おめでとう、よかったね。", "exampleMeaning": "합격 축하해, 잘됐네."},
    {"no": 264, "word": "お目にかける", "meaning": "보여드리다", "example": "新しい作品をお目にかけます。", "exampleMeaning": "새로운 작품을 보여드리겠습니다."},
    {"no": 265, "word": "思いがけない", "meaning": "뜻밖이다, 생각지도 못한", "example": "思いがけない場所で友達に会った。", "exampleMeaning": "뜻밖의 장소에서 친구를 만났다."},
    {"no": 266, "word": "思い切り", "meaning": "마음껏, 단념", "example": "休みの日は思い切り遊びたい。", "exampleMeaning": "쉬는 날에는 마음껏 놀고 싶다."},
    {"no": 267, "word": "思い切る", "meaning": "단념하다, 과감히 결단하다", "example": "思い切って新しい車を買った。", "exampleMeaning": "과감하게 새 차를 샀다."},
    {"no": 268, "word": "思える", "meaning": "생각되다, 여겨지다", "example": "今日は昨日より涼しく思える。", "exampleMeaning": "오늘은 어제보다 시원하게 느껴진다."},
    {"no": 269, "word": "主な", "meaning": "주요한, 주된", "example": "会議の主な議題は予算についてだ。", "exampleMeaning": "회의의 주요 의제는 예산에 관한 것이다."},
    {"no": 270, "word": "主に", "meaning": "주로", "example": "平日は主に家で仕事をしている。", "exampleMeaning": "평일에는 주로 집에서 일을 하고 있다."},
    {"no": 271, "word": "親", "meaning": "부모, 어버이", "example": "親に心配をかけてはいけない。", "exampleMeaning": "부모님께 걱정을 끼쳐서는 안 된다."},
    {"no": 272, "word": "お休み", "meaning": "휴식, 휴일, 잘 자", "example": "明日お休みなのでゆっくり寝る。", "exampleMeaning": "내일은 휴일이라 푹 잘 것이다."},
    {"no": 273, "word": "おやつ", "meaning": "간식", "example": "三時におやつを食べた。", "exampleMeaning": "세 시에 간식을 먹었다."},
    {"no": 274, "word": "泳ぎ", "meaning": "수영, 헤엄", "example": "彼は泳ぎがとても得意だ。", "exampleMeaning": "그는 수영을 매우 잘한다."},
    {"no": 275, "word": "及ぼす", "meaning": "미치게 하다", "example": "喫煙は健康に悪影響を及ぼす。", "exampleMeaning": "흡연은 건강에 악영향을 미친다."},
    {"no": 276, "word": "卸す", "meaning": "도매하다", "example": "商品を小売店に卸している。", "exampleMeaning": "상품을 소매점에 도매하고 있다."},
    {"no": 277, "word": "音", "meaning": "음, 소리", "example": "この漢字の音読みを調べる。", "exampleMeaning": "이 한자의 음독을 찾아보다."},
    {"no": 278, "word": "恩", "meaning": "은혜", "example": "先生に受けた恩を忘れない。", "exampleMeaning": "선생님께 받은 은혜를 잊지 않겠다."},
    {"no": 279, "word": "恩恵", "meaning": "은혜, 혜택", "example": "私たちは自然の恩恵を受けている。", "exampleMeaning": "우리는 자연의 혜택을 받고 있다."},
    {"no": 280, "word": "温厚", "meaning": "온후, 온화하고 두터움", "example": "部長は温厚な性格で人気がある。", "exampleMeaning": "부장님은 온후한 성격이라 인기가 있다."},
    {"no": 281, "word": "温帯", "meaning": "온대", "example": "日本は主に温帯に属している。", "exampleMeaning": "일본은 주로 온대에 속해 있다."},
    {"no": 282, "word": "温暖", "meaning": "온난, 따뜻함", "example": "ここは一年中温暖な気候だ。", "exampleMeaning": "여기는 일 년 내내 온난한 기후다."},
    {"no": 283, "word": "御中", "meaning": "귀중", "example": "封筒に株式会社御中と書く。", "exampleMeaning": "봉투에 주식회사 귀중이라고 쓴다."},
    {"no": 284, "word": "音程", "meaning": "음정", "example": "彼は音程が正確で歌がうまい。", "exampleMeaning": "그는 음정이 정확해서 노래를 잘한다."},
    {"no": 285, "word": "課", "meaning": "과, 부서, 단원", "example": "今日から営業課に配属された。", "exampleMeaning": "오늘부터 영업과에 배치되었다."},
    {"no": 286, "word": "科", "meaning": "과, 학과, 진료과", "example": "大学の経済科に通っている。", "exampleMeaning": "대학 경제과에 다니고 있다."},
    {"no": 287, "word": "蚊", "meaning": "모기", "example": "夏は蚊に刺されやすい。", "exampleMeaning": "여름에는 모기에 물리기 쉽다."},
    {"no": 288, "word": "可", "meaning": "가, 좋음, 허가", "example": "この書類は持ち出し可となっている。", "exampleMeaning": "이 서류는 반출 가능으로 되어 있다."},
    {"no": 289, "word": "下", "meaning": "하, 아래의", "example": "厳重な管理下で作業を行う。", "exampleMeaning": "엄중한 관리하에 작업을 진행한다."},
    {"no": 290, "word": "貝", "meaning": "조개", "example": "海岸できれいな貝を拾った。", "exampleMeaning": "해안에서 예쁜 조개를 주웠다."},
    {"no": 291, "word": "開会", "meaning": "개회", "example": "まもなく開会式が始まります。", "exampleMeaning": "곧 개회식이 시작됩니다."},
    {"no": 292, "word": "会計", "meaning": "회계, 계산", "example": "お会計をお願いします。", "exampleMeaning": "계산 부탁드립니다."},
    {"no": 293, "word": "会見", "meaning": "회견", "example": "記者会見で事実を説明する。", "exampleMeaning": "기자회견에서 사실을 설명하다."},
    {"no": 294, "word": "開催", "meaning": "개최", "example": "来月、東京でイベントが開催される。", "exampleMeaning": "다음 달에 도쿄에서 이벤트가 개최된다."},
    {"no": 295, "word": "改札", "meaning": "개찰", "example": "駅の改札で待ち合わせよう。", "exampleMeaning": "역 개찰구에서 만나자."},
    {"no": 296, "word": "解散", "meaning": "해산", "example": "今日の会議はこれで解散します。", "exampleMeaning": "오늘 회의는 이것으로 해산합니다."},
    {"no": 297, "word": "開始", "meaning": "개시, 시작", "example": "九時から試験を開始する。", "exampleMeaning": "아홉 시부터 시험을 개시하다."},
    {"no": 298, "word": "解釈", "meaning": "해석", "example": "その文の解釈は人によって違う。", "exampleMeaning": "그 문장의 해석은 사람마다 다르다."},
    {"no": 299, "word": "海上", "meaning": "해상, 바다 위", "example": "海上を大きなフェリーが走っている。", "exampleMeaning": "해상을 큰 페리가 달리고 있다."},
    {"no": 300, "word": "回数", "meaning": "횟수", "example": "練習の回数を増やすことにした。", "exampleMeaning": "연습 횟수를 늘리기로 했다."}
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
        print(f"[{no}/300] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())