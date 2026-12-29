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
    {"no": 51, "word": "言い出す", "meaning": "말을 꺼내다", "example": "彼が突然辞めると言い出した。", "exampleMeaning": "그가 갑자기 그만두겠다고 말을 꺼냈다."},
    {"no": 52, "word": "怒り", "meaning": "분노", "example": "怒りを抑えて冷静に話す。", "exampleMeaning": "분노를 억누르고 냉정하게 말하다."},
    {"no": 53, "word": "意外に", "meaning": "의외로", "example": "この問題は意外に難しかった。", "exampleMeaning": "이 문제는 의외로 어려웠다."},
    {"no": 54, "word": "いき", "meaning": "감, 행", "example": "東京いきの電車に乗る。", "exampleMeaning": "도쿄행 전철을 타다."},
    {"no": 55, "word": "生き生き", "meaning": "싱싱함, 생생함", "example": "彼女はいつも生き生きしている。", "exampleMeaning": "그녀는 항상 생기 넘친다."},
    {"no": 56, "word": "勢い", "meaning": "기세", "example": "若い頃の勢いはすごい。", "exampleMeaning": "젊은 시절의 기세는 대단하다."},
    {"no": 57, "word": "いきなり", "meaning": "갑자기", "example": "後ろからいきなり声をかけられた。", "exampleMeaning": "뒤에서 갑자기 말을 걸어왔다."},
    {"no": 58, "word": "生き物", "meaning": "생물, 살아 있는 것", "example": "生き物を大切にしなければならない。", "exampleMeaning": "생물을 소중히 여겨야 한다."},
    {"no": 59, "word": "意義", "meaning": "의의", "example": "この活動には大きな意義がある。", "exampleMeaning": "이 활동에는 큰 의의가 있다."},
    {"no": 60, "word": "育児", "meaning": "육아", "example": "夫婦で協力して育児をする。", "exampleMeaning": "부부가 협력해서 육아를 하다."},
    {"no": 61, "word": "以後", "meaning": "이후", "example": "以後、気をつけるようにします。", "exampleMeaning": "이후로 조심하도록 하겠습니다."},
    {"no": 62, "word": "勇ましい", "meaning": "용감하다", "example": "勇ましい姿に感動した。", "exampleMeaning": "용감한 모습에 감동했다."},
    {"no": 63, "word": "医師", "meaning": "의사", "example": "医師の指示に従って薬を飲む。", "exampleMeaning": "의사의 지시에 따라 약을 먹다."},
    {"no": 64, "word": "意地悪", "meaning": "심술궂음", "example": "友達に意地悪をしてはいけない。", "exampleMeaning": "친구에게 심술을 부려서는 안 된다."},
    {"no": 65, "word": "以前", "meaning": "이전", "example": "以前、この町に住んでいた。", "exampleMeaning": "이전에 이 마을에 살고 있었다."},
    {"no": 66, "word": "板", "meaning": "판자", "example": "木の板を切って棚を作る。", "exampleMeaning": "나무 판자를 잘라서 선반을 만들다."},
    {"no": 67, "word": "痛み", "meaning": "아픔, 통증", "example": "腰の痛みがなかなか治らない。", "exampleMeaning": "허리 통증이 좀처럼 낫지 않는다."},
    {"no": 68, "word": "痛む", "meaning": "아프다", "example": "寒くなると古傷が痛む。", "exampleMeaning": "추워지면 옛 상처가 아프다."},
    {"no": 69, "word": "炒める", "meaning": "기름에 볶다", "example": "野菜を強火で炒める。", "exampleMeaning": "채소를 센 불에 볶다."},
    {"no": 70, "word": "市場", "meaning": "시장", "example": "朝早く市場へ魚を買いに行く。", "exampleMeaning": "아침 일찍 시장에 생선을 사러 가다."},
    {"no": 71, "word": "一部", "meaning": "일부", "example": "計画の一部を変更する。", "exampleMeaning": "계획의 일부를 변경하다."},
    {"no": 72, "word": "一ヶ月", "meaning": "일개월, 한 달", "example": "日本に来てから一ヶ月が経った。", "exampleMeaning": "일본에 온 지 한 달이 지났다."},
    {"no": 73, "word": "一気に", "meaning": "단숨에", "example": "冷たい水を一気に飲み干した。", "exampleMeaning": "차가운 물을 단숨에 다 마셨다."},
    {"no": 74, "word": "一生", "meaning": "일생", "example": "一生の思い出に残る旅だった。", "exampleMeaning": "일생의 추억에 남는 여행이었다."},
    {"no": 75, "word": "一斉", "meaning": "일제", "example": "全員が一斉に走り出した。", "exampleMeaning": "전원이 일제히 달리기 시작했다."},
    {"no": 76, "word": "いっぱんに", "meaning": "대체로, 일반적으로", "example": "いっぱんに朝は頭が働く。", "exampleMeaning": "일반적으로 아침에는 머리가 잘 돌아간다."},
    {"no": 77, "word": "一方通行", "meaning": "일방통행", "example": "この道は一方通行なので注意しよう。", "exampleMeaning": "이 길은 일방통행이니 조심하자."},
    {"no": 78, "word": "いつの間にか", "meaning": "어느 새인가", "example": "いつの間にか雨が止んでいた。", "exampleMeaning": "어느새 비가 그쳐 있었다."},
    {"no": 79, "word": "いとこ", "meaning": "사촌", "example": "夏休みにいとこと海へ行った。", "exampleMeaning": "여름방학에 사촌과 바다에 갔다."},
    {"no": 80, "word": "居眠り", "meaning": "앉아서 졸음, 꾸벅꾸벅 졺", "example": "授業中に居眠りをして怒られた。", "exampleMeaning": "수업 중에 졸아서 혼났다."},
    {"no": 81, "word": "違反", "meaning": "위반", "example": "交通ルールに違反した。", "exampleMeaning": "교통 규칙을 위반했다."},
    {"no": 82, "word": "今にも", "meaning": "당장에라도", "example": "今にも雨が降り出しそうだ。", "exampleMeaning": "당장에라도 비가 올 것 같다."},
    {"no": 83, "word": "嫌がる", "meaning": "싫어하다", "example": "犬が風呂に入るのを嫌がる。", "exampleMeaning": "개가 목욕하는 것을 싫어한다."},
    {"no": 84, "word": "イライラ", "meaning": "안달복달, 짜증", "example": "電車が遅れてイライラする。", "exampleMeaning": "전철이 늦어져서 짜증이 난다."},
    {"no": 85, "word": "医療", "meaning": "의료", "example": "地域の医療体制を整える。", "exampleMeaning": "지역의 의료 체제를 정비하다."},
    {"no": 86, "word": "岩", "meaning": "바위", "example": "大きな岩に座って休む。", "exampleMeaning": "큰 바위에 앉아서 쉬다."},
    {"no": 87, "word": "印象", "meaning": "인상", "example": "彼の第一印象はとても良かった。", "exampleMeaning": "그의 첫인상은 매우 좋았다."},
    {"no": 88, "word": "浮かべる", "meaning": "뜨게 하다, 떠올리다", "example": "顔に笑顔を浮かべる。", "exampleMeaning": "얼굴에 미소를 떠올리다."},
    {"no": 89, "word": "受かる", "meaning": "붙다, 합격하다", "example": "無事に入学試験に受かった。", "exampleMeaning": "무사히 입학시험에 합격했다."},
    {"no": 90, "word": "うがい", "meaning": "양치질, 가글", "example": "帰宅したら手洗いとうがいをする。", "exampleMeaning": "귀가하면 손 씻기와 가글을 하다."},
    {"no": 91, "word": "浮く", "meaning": "뜨다", "example": "池に落ち葉が浮いている。", "exampleMeaning": "연못에 낙엽이 떠 있다."},
    {"no": 92, "word": "受取人", "meaning": "받는 사람, 수취인", "example": "小包の受取人の名前を書く。", "exampleMeaning": "소포 수취인의 이름을 쓰다."},
    {"no": 93, "word": "受け取る", "meaning": "수취하다, 받다", "example": "荷物を受け取ってサインする。", "exampleMeaning": "짐을 받고 서명하다."},
    {"no": 94, "word": "動かす", "meaning": "움직이다", "example": "机を窓の近くへ動かす。", "exampleMeaning": "책상을 창문 근처로 움직이다."},
    {"no": 95, "word": "ウサギ", "meaning": "토끼", "example": "公園でウサギにえさをあげる。", "exampleMeaning": "공원에서 토끼에게 먹이를 주다."},
    {"no": 96, "word": "牛", "meaning": "소, 쇠고기", "example": "牧場で牛の乳しぼりを体験する。", "exampleMeaning": "목장에서 소 젖 짜기를 체험하다."},
    {"no": 97, "word": "薄暗い", "meaning": "좀 어둡다, 어둑어둑하다", "example": "夕方になり部屋が薄暗くなった。", "exampleMeaning": "저녁이 되어 방이 어둑어둑해졌다."},
    {"no": 98, "word": "右折", "meaning": "우회전", "example": "次の交差点を右折してください。", "exampleMeaning": "다음 교차로에서 우회전해 주세요."},
    {"no": 99, "word": "うそ～", "meaning": "좀, 어쩐지, 거짓말", "example": "うそ～、本当に行ったの？", "exampleMeaning": "에이 거짓말~, 정말 갔어?"},
    {"no": 100, "word": "うそつき", "meaning": "거짓말쟁이", "example": "うそつきな人は信用できない。", "exampleMeaning": "거짓말쟁이는 신용할 수 없다."}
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
