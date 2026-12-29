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
    {"no": 1, "word": "愛", "meaning": "사랑", "example": "親の愛を感じる。", "exampleMeaning": "부모님의 사랑을 느끼다."},
    {"no": 2, "word": "相変わらず", "meaning": "변함없이", "example": "彼は相変わらず元気だ。", "exampleMeaning": "그는 변함없이 건강하다."},
    {"no": 3, "word": "愛する", "meaning": "사랑하다", "example": "家族を心から愛している。", "exampleMeaning": "가족을 진심으로 사랑하고 있다."},
    {"no": 4, "word": "相手", "meaning": "상대", "example": "相手の気持ちを考える。", "exampleMeaning": "상대의 기분을 생각하다."},
    {"no": 5, "word": "青白い", "meaning": "희푸르다, 창백하다", "example": "顔が青白いですが、大丈夫ですか。", "exampleMeaning": "얼굴이 창백한데 괜찮으세요?"},
    {"no": 6, "word": "赤ん坊", "meaning": "아기", "example": "赤ん坊がすやすや寝ている。", "exampleMeaning": "아기가 새근새근 자고 있다."},
    {"no": 7, "word": "明地", "meaning": "공지, 빈터", "example": "駅前の明地に新しいビルが建つ。", "exampleMeaning": "역 앞 빈터에 새 빌딩이 들어선다."},
    {"no": 8, "word": "明らか", "meaning": "밝음, 분명함", "example": "間違いは明らかだ。", "exampleMeaning": "잘못은 분명하다."},
    {"no": 9, "word": "諦める", "meaning": "체념하다, 포기하다", "example": "最後まで諦めずに頑張る。", "exampleMeaning": "끝까지 포기하지 않고 열심히 하다."},
    {"no": 10, "word": "飽きる", "meaning": "싫증 나다, 질리다", "example": "毎日同じメニューだと飽きる。", "exampleMeaning": "매일 같은 메뉴면 질린다."},
    {"no": 11, "word": "握手", "meaning": "악수", "example": "試合の後に握手をした。", "exampleMeaning": "경기가 끝난 후에 악수를 했다."},
    {"no": 12, "word": "あくび", "meaning": "하품", "example": "退屈で大きなあくびが出た。", "exampleMeaning": "지루해서 큰 하품이 나왔다."},
    {"no": 13, "word": "明ける", "meaning": "새다, 밝다", "example": "もうすぐ夜が明ける。", "exampleMeaning": "곧 날이 밝는다."},
    {"no": 14, "word": "空ける", "meaning": "비우다", "example": "週末の予定を空けておく。", "exampleMeaning": "주말 일정을 비워 두다."},
    {"no": 15, "word": "挙げる", "meaning": "들다", "example": "具体例をいくつか挙げてください。", "exampleMeaning": "구체적인 예를 몇 가지 들어 주세요."},
    {"no": 16, "word": "憧れる", "meaning": "동경하다", "example": "有名な歌手になりたいと憧れている。", "exampleMeaning": "유명한 가수가 되고 싶다고 동경하고 있다."},
    {"no": 17, "word": "朝寝坊", "meaning": "늦잠꾸러기, 늦잠", "example": "休日はいつも朝寝坊をしてしまう。", "exampleMeaning": "휴일에는 항상 늦잠을 자고 만다."},
    {"no": 18, "word": "朝日", "meaning": "아침 해", "example": "水平線から朝日が昇る。", "exampleMeaning": "수평선에서 아침 해가 떠오르다."},
    {"no": 19, "word": "足跡", "meaning": "발자취, 발자국", "example": "砂浜に足跡が残っている。", "exampleMeaning": "모래사장에 발자국이 남아 있다."},
    {"no": 20, "word": "足元", "meaning": "발밑", "example": "暗いので足元に気をつけてください。", "exampleMeaning": "어두우니 발밑을 조심해 주세요."},
    {"no": 21, "word": "味見", "meaning": "맛을 봄", "example": "料理の味見をする。", "exampleMeaning": "요리의 간을 보다(맛을 보다)."},
    {"no": 22, "word": "味わう", "meaning": "맛보다", "example": "旬の果物をじっくり味わう。", "exampleMeaning": "제철 과일을 천천히 맛보다."},
    {"no": 23, "word": "預かる", "meaning": "맡다", "example": "お客様の荷物を預かる。", "exampleMeaning": "손님의 짐을 맡다."},
    {"no": 24, "word": "預ける", "meaning": "맡기다", "example": "銀行にお金を預ける。", "exampleMeaning": "은행에 돈을 맡기다."},
    {"no": 25, "word": "与える", "meaning": "주다", "example": "子供に良い影響を与える。", "exampleMeaning": "아이에게 좋은 영향을 주다."},
    {"no": 26, "word": "温かい", "meaning": "따뜻하다", "example": "温かいスープを飲んで温まる。", "exampleMeaning": "따뜻한 수프를 마시고 몸을 녹이다."},
    {"no": 27, "word": "温まる", "meaning": "따뜻해지다", "example": "お風呂に入って体が温まった。", "exampleMeaning": "목욕을 해서 몸이 따뜻해졌다."},
    {"no": 28, "word": "温める", "meaning": "따뜻하게 하다, 데우다", "example": "電子レンジで弁当を温める。", "exampleMeaning": "전자레인지로 도시락을 데우다."},
    {"no": 29, "word": "当たり前", "meaning": "당연함", "example": "約束を守るのは当たり前だ。", "exampleMeaning": "약속을 지키는 것은 당연하다."},
    {"no": 30, "word": "悪化", "meaning": "악화", "example": "天候が急に悪化した。", "exampleMeaning": "날씨가 갑자기 악화되었다."},
    {"no": 31, "word": "あっという間に", "meaning": "눈 깜짝할 사이에", "example": "夏休みはあっという間に終わった。", "exampleMeaning": "여름방학은 눈 깜짝할 사이에 끝났다."},
    {"no": 32, "word": "扱う", "meaning": "다루다", "example": "この機械は慎重に扱う必要がある。", "exampleMeaning": "이 기계는 신중하게 다룰 필요가 있다."},
    {"no": 33, "word": "集まり", "meaning": "모임", "example": "同窓会の集まりに参加する。", "exampleMeaning": "동창회 모임에 참가하다."},
    {"no": 34, "word": "宛先", "meaning": "수신인", "example": "封筒に宛先を正確に書く。", "exampleMeaning": "봉투에 수신인을 정확히 쓰다."},
    {"no": 35, "word": "溢れる", "meaning": "넘치다", "example": "コップから水が溢れた。", "exampleMeaning": "컵에서 물이 넘쳤다."},
    {"no": 36, "word": "油", "meaning": "기름", "example": "フライパンに油を引く。", "exampleMeaning": "프라이팬에 기름을 두르다."},
    {"no": 37, "word": "雨戸", "meaning": "빈지문, 덧문", "example": "台風が来るので雨戸を閉める。", "exampleMeaning": "태풍이 오므로 덧문을 닫다."},
    {"no": 38, "word": "網戸", "meaning": "방충망, 철망문", "example": "虫が入らないように網戸にする。", "exampleMeaning": "벌레가 들어오지 않도록 방충망을 치다."},
    {"no": 39, "word": "怪しい", "meaning": "수상하다", "example": "家の前に怪しい人が立っている。", "exampleMeaning": "집 앞에 수상한 사람이 서 있다."},
    {"no": 40, "word": "表す", "meaning": "나타내다", "example": "感謝の気持ちを言葉で表す。", "exampleMeaning": "감사의 마음을 말로 나타내다."},
    {"no": 41, "word": "現れる", "meaning": "나타나다", "example": "森の奥から鹿が現れた。", "exampleMeaning": "숲속에서 사슴이 나타났다."},
    {"no": 42, "word": "ありがたい", "meaning": "감사하다, 고맙다", "example": "親切な助言がとてもありがたい。", "exampleMeaning": "친절한 조언이 매우 고맙다."},
    {"no": 43, "word": "あれこれ", "meaning": "이것저것", "example": "旅行の準備であれこれ悩む。", "exampleMeaning": "여행 준비로 이것저것 고민하다."},
    {"no": 44, "word": "泡", "meaning": "거품", "example": "石鹸をよく泡立てて洗う。", "exampleMeaning": "비누의 거품을 잘 내서 씻다."},
    {"no": 45, "word": "合わせる", "meaning": "맞추다", "example": "時計の針を正確に合わせる。", "exampleMeaning": "시계 바늘을 정확히 맞추다."},
    {"no": 46, "word": "慌てる", "meaning": "당황하다", "example": "寝坊して慌てて家を出た。", "exampleMeaning": "늦잠을 자서 당황하며 집을 나섰다."},
    {"no": 47, "word": "安易", "meaning": "안이", "example": "安易な考えで行動してはいけない。", "exampleMeaning": "안이한 생각으로 행동해서는 안 된다."},
    {"no": 48, "word": "案外", "meaning": "뜻밖임, 의외로", "example": "テストは案外簡単だった。", "exampleMeaning": "시험은 의외로 쉬웠다."},
    {"no": 49, "word": "暗記", "meaning": "암기", "example": "新しい単語をノートに書いて暗記する。", "exampleMeaning": "새 단어를 노트에 쓰며 암기하다."},
    {"no": 50, "word": "いい加減", "meaning": "적당함, 대충함", "example": "いい加減な仕事はしないでください。", "exampleMeaning": "대충대충 하는 일은 하지 말아 주세요."}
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
    for item in WORDS:
        no = item["no"]
        print(f"[{no}/{len(WORDS)}] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())
