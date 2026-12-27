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
    {"no": 51, "word": "争う", "meaning": "다투다, 경쟁하다", "example": "優勝を争う試合が始まった。", "exampleMeaning": "우승을 다투는 시합이 시작되었다."},
    {"no": 52, "word": "新た", "meaning": "새로움", "example": "新たな気持ちで仕事に取り組む。", "exampleMeaning": "새로운 마음으로 일에 임하다."},
    {"no": 53, "word": "改めて", "meaning": "다시, 재삼", "example": "後日、改めてご連絡いたします。", "exampleMeaning": "추후 다시 연락드리겠습니다."},
    {"no": 54, "word": "改める", "meaning": "고치다, 개선하다", "example": "自分の生活習慣を改める。", "exampleMeaning": "자신의 생활 습관을 고치다."},
    {"no": 55, "word": "あらゆる", "meaning": "모든", "example": "あらゆる方法を試してみた。", "exampleMeaning": "모든 방법을 시도해 보았다."},
    {"no": 56, "word": "著す", "meaning": "쓰다, 저술하다", "example": "彼は多くの小説を著した。", "exampleMeaning": "그는 많은 소설을 저술했다."},
    {"no": 57, "word": "現す", "meaning": "드러내다, 나타내다", "example": "ついに本性を現した。", "exampleMeaning": "마침내 본성을 드러냈다."},
    {"no": 58, "word": "表れ", "meaning": "표현, 나타남", "example": "それは努力の表れだと思う。", "exampleMeaning": "그것은 노력의 표현이라고 생각한다."},
    {"no": 59, "word": "あり", "meaning": "있다, 있음", "example": "駐車場ありの店を探す。", "exampleMeaning": "주차장이 있는 가게를 찾다."},
    {"no": 60, "word": "ありがとう", "meaning": "고맙다", "example": "手伝ってくれてありがとう。", "exampleMeaning": "도와줘서 고마워."},
    {"no": 61, "word": "ある", "meaning": "있다", "example": "机の上に本がある。", "exampleMeaning": "책상 위에 책이 있다."},
    {"no": 62, "word": "或る", "meaning": "어떤, 어느", "example": "ある日、不思議なことが起きた。", "exampleMeaning": "어느 날, 신기한 일이 일어났다."},
    {"no": 63, "word": "あるいは", "meaning": "혹은, 또는", "example": "バスあるいは電車で行きます。", "exampleMeaning": "버스 혹은 전철로 갑니다."},
    {"no": 64, "word": "荒れる", "meaning": "거칠어지다", "example": "冬は手が荒れやすい。", "exampleMeaning": "겨울에는 손이 거칠어지기 쉽다."},
    {"no": 65, "word": "淡い", "meaning": "진하지 않다, 옅다", "example": "淡いピンク色の花が好きだ。", "exampleMeaning": "연한 분홍색 꽃을 좋아한다."},
    {"no": 66, "word": "慌ただしい", "meaning": "분주하다, 바쁘다", "example": "年末は慌ただしい日々が続く。", "exampleMeaning": "연말은 분주한 나날이 계속된다."},
    {"no": 67, "word": "哀れ", "meaning": "불쌍함, 가엾음", "example": "迷子の子犬が哀れに見えた。", "exampleMeaning": "길 잃은 강아지가 불쌍해 보였다."},
    {"no": 68, "word": "案", "meaning": "안, 의견, 방안", "example": "いい案が思いついた。", "exampleMeaning": "좋은 안건이 떠올랐다."},
    {"no": 69, "word": "安定", "meaning": "안정", "example": "生活がようやく安定してきた。", "exampleMeaning": "생활이 겨우 안정되어 왔다."},
    {"no": 70, "word": "あんまり", "meaning": "너무, 그다지", "example": "最近はあんまり忙しくない。", "exampleMeaning": "요즘은 그다지 바쁘지 않다."},
    {"no": 71, "word": "胃", "meaning": "위", "example": "ストレスで胃が痛くなった。", "exampleMeaning": "스트레스로 위가 아파졌다."},
    {"no": 72, "word": "言いつける", "meaning": "분부하다, 일러바치다", "example": "先生に言いつけるぞ。", "exampleMeaning": "선생님께 일러바친다."},
    {"no": 73, "word": "委員", "meaning": "위원", "example": "クラスの実行委員に選ばれた。", "exampleMeaning": "반의 실행위원으로 뽑혔다."},
    {"no": 74, "word": "いえ", "meaning": "아니요", "example": "いえ、とんでもないです。", "exampleMeaning": "아니요, 천만의 말씀입니다."},
    {"no": 75, "word": "意外", "meaning": "의외", "example": "意外な結果にみんな驚いた。", "exampleMeaning": "의외의 결과에 모두 놀랐다."},
    {"no": 76, "word": "息", "meaning": "호흡, 숨", "example": "走って息が切れた。", "exampleMeaning": "뛰어서 숨이 찼다."},
    {"no": 77, "word": "幾", "meaning": "몇", "example": "幾つかの問題が残っている。", "exampleMeaning": "몇 가지 문제가 남아 있다."},
    {"no": 78, "word": "幾分", "meaning": "일부, 다소, 조금", "example": "昨日は幾分涼しかった。", "exampleMeaning": "어제는 다소 시원했다."},
    {"no": 79, "word": "いけない", "meaning": "좋지 않다, 안 된다", "example": "約束を破ってはいけない。", "exampleMeaning": "약속을 어겨서는 안 된다."},
    {"no": 80, "word": "生け花", "meaning": "꽃꽂이", "example": "日本の伝統文化である生け花を学ぶ。", "exampleMeaning": "일본의 전통문화인 꽃꽂이를 배우다."},
    {"no": 81, "word": "以降", "meaning": "이후", "example": "十時以降は静かにしてください。", "exampleMeaning": "10시 이후에는 조용히 해 주세요."},
    {"no": 82, "word": "遺産", "meaning": "유산", "example": "世界遺産に登録された場所を訪れる。", "exampleMeaning": "세계유산으로 등록된 장소를 방문하다."},
    {"no": 83, "word": "居酒屋", "meaning": "선술집", "example": "仕事帰りに居酒屋へ寄る。", "exampleMeaning": "퇴근길에 선술집에 들르다."},
    {"no": 84, "word": "意志", "meaning": "의지", "example": "彼はとても意志が強い人だ。", "exampleMeaning": "그는 매우 의지가 강한 사람이다."},
    {"no": 85, "word": "意思", "meaning": "의사, 생각", "example": "自分の意思をはっきり伝える。", "exampleMeaning": "자신의 의사를 분명하게 전하다."},
    {"no": 86, "word": "意識", "meaning": "의식", "example": "環境問題への意識が高まっている。", "exampleMeaning": "환경 문제에 대한 의식이 높아지고 있다."},
    {"no": 87, "word": "衣食住", "meaning": "의식주", "example": "衣食住は人間の生活の基本だ。", "exampleMeaning": "의식주는 인간 생활의 기본이다."},
    {"no": 88, "word": "維持", "meaning": "유지", "example": "健康を維持するために毎日歩く。", "exampleMeaning": "건강을 유지하기 위해 매일 걷다."},
    {"no": 89, "word": "異常", "meaning": "이상", "example": "機械に異常がないか点検する。", "exampleMeaning": "기계에 이상이 없는지 점검하다."},
    {"no": 90, "word": "泉", "meaning": "샘, 원천", "example": "森の奥にきれいな泉がある。", "exampleMeaning": "숲속 깊은 곳에 깨끗한 샘이 있다."},
    {"no": 91, "word": "いずれ", "meaning": "어느, 조만간", "example": "いずれ結果がわかるだろう。", "exampleMeaning": "조만간 결과를 알게 될 것이다."},
    {"no": 92, "word": "悪戯", "meaning": "장난", "example": "弟がまた悪戯をしている。", "exampleMeaning": "남동생이 또 장난을 치고 있다."},
    {"no": 93, "word": "至る", "meaning": "이르다, 도달하다", "example": "成功に至るまでには時間がかかる。", "exampleMeaning": "성공에 이르기까지는 시간이 걸린다."},
    {"no": 94, "word": "偉大", "meaning": "위대함", "example": "偉大な業績を残した科学者だ。", "exampleMeaning": "위대한 업적을 남긴 과학자다."},
    {"no": 95, "word": "抱く", "meaning": "안다, 품다", "example": "将来に大きな希望を抱く。", "exampleMeaning": "장래에 큰 희망을 품다."},
    {"no": 96, "word": "位置", "meaning": "위치", "example": "地図で店の位置を確認する。", "exampleMeaning": "지도에서 가게의 위치를 확인하다."},
    {"no": 97, "word": "位地", "meaning": "지위, 계급", "example": "社会的な位地が上がった。", "exampleMeaning": "사회적인 지위가 올라갔다."},
    {"no": 98, "word": "一応", "meaning": "우선, 일단", "example": "一応、確認しておきましょう。", "exampleMeaning": "일단 확인해 둡시다."},
    {"no": 99, "word": "一段と", "meaning": "한층, 더욱", "example": "今日は一段と寒くなった。", "exampleMeaning": "오늘은 한층 더 추워졌다."},
    {"no": 100, "word": "いちどに", "meaning": "일시에, 단번에", "example": "いちどに全部食べるのは無理だ。", "exampleMeaning": "한꺼번에 전부 먹는 것은 무리다."}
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
        print(f"[{no}/100] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())