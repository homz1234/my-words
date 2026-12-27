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
    {"no": 301, "word": "快晴", "meaning": "쾌청", "example": "今日は雲一つない快晴だ。", "exampleMeaning": "오늘은 구름 한 점 없는 쾌청한 날씨다."},
    {"no": 302, "word": "改正", "meaning": "개정", "example": "来年から法律が改正される。", "exampleMeaning": "내년부터 법률이 개정된다."},
    {"no": 303, "word": "改善", "meaning": "개선", "example": "生活習慣を改善する必要がある。", "exampleMeaning": "생활 습관을 개선할 필요가 있다."},
    {"no": 304, "word": "快速", "meaning": "쾌속", "example": "次の快速電車に乗ろう。", "exampleMeaning": "다음 쾌속 전철을 타자."},
    {"no": 305, "word": "改造", "meaning": "개조", "example": "古い倉庫をカフェに改造した。", "exampleMeaning": "오래된 창고를 카페로 개조했다."},
    {"no": 306, "word": "開通", "meaning": "개통", "example": "新しい地下鉄の路線が開通した。", "exampleMeaning": "새로운 지하철 노선이 개통되었다."},
    {"no": 307, "word": "快適", "meaning": "쾌적", "example": "エアコンのおかげで部屋が快適だ。", "exampleMeaning": "에어컨 덕분에 방이 쾌적하다."},
    {"no": 308, "word": "回転", "meaning": "회전", "example": "扇風機の羽根が勢いよく回転する。", "exampleMeaning": "선풍기 날개가 힘차게 회전한다."},
    {"no": 309, "word": "回答", "meaning": "회답", "example": "アンケートの回答をお願いします。", "exampleMeaning": "설문조사 회답을 부탁드립니다."},
    {"no": 310, "word": "解答", "meaning": "해답", "example": "問題集の解答を確認する。", "exampleMeaning": "문제집의 해답을 확인하다."},
    {"no": 311, "word": "飼い主", "meaning": "사육주, 기르는 사람", "example": "犬は飼い主の帰りを待っている。", "exampleMeaning": "개는 주인의 귀가를 기다리고 있다."},
    {"no": 312, "word": "会費", "meaning": "회비", "example": "毎月の会費は五千円です。", "exampleMeaning": "매달 회비는 오천 엔입니다."},
    {"no": 313, "word": "回復", "meaning": "회복", "example": "少しずつ体力が回復してきた。", "exampleMeaning": "조금씩 체력이 회복되어 왔다."},
    {"no": 314, "word": "開放", "meaning": "개방", "example": "夏休みは学校のプールを開放する。", "exampleMeaning": "여름방학에는 학교 수영장을 개방한다."},
    {"no": 315, "word": "解放", "meaning": "해방", "example": "ようやくテストから解放された。", "exampleMeaning": "드디어 시험에서 해방되었다."},
    {"no": 316, "word": "海面", "meaning": "해면, 해상", "example": "温暖化で海面が上昇している。", "exampleMeaning": "온난화로 해수면이 상승하고 있다."},
    {"no": 317, "word": "海洋", "meaning": "해양", "example": "海洋の汚染問題について調べる。", "exampleMeaning": "해양 오염 문제에 대해 조사하다."},
    {"no": 318, "word": "帰す", "meaning": "돌려보내다", "example": "暗くなる前に子供を家に帰した。", "exampleMeaning": "어두워지기 전에 아이를 집에 돌려보냈다."},
    {"no": 319, "word": "かえって", "meaning": "도리어, 오히려", "example": "急ぐとかえって時間がかかる。", "exampleMeaning": "서두르면 도리어 시간이 걸린다."},
    {"no": 320, "word": "かえる", "meaning": "뒤집히다, 휘다", "example": "板が湿気で反ってしまった。", "exampleMeaning": "판자가 습기 때문에 휘어 버렸다."},
    {"no": 321, "word": "替える", "meaning": "바꾸다, 교체하다", "example": "古いタイヤを新しいものに替える。", "exampleMeaning": "오래된 타이어를 새것으로 교체하다."},
    {"no": 322, "word": "代える", "meaning": "대신하다", "example": "拍手をもって挨拶に代えます。", "exampleMeaning": "박수로 인사를 대신하겠습니다."},
    {"no": 323, "word": "家屋", "meaning": "가옥", "example": "地震で多くの家屋が倒壊した。", "exampleMeaning": "지진으로 많은 가옥이 붕괴했다."},
    {"no": 324, "word": "顔つき", "meaning": "얼굴 생김새, 표정", "example": "彼は真剣な顔つきで話を聞いた。", "exampleMeaning": "그는 진지한 표정으로 이야기를 들었다."},
    {"no": 325, "word": "香り", "meaning": "향기", "example": "部屋にコーヒーの良い香りが広がる。", "exampleMeaning": "방에 커피의 좋은 향기가 퍼진다."},
    {"no": 326, "word": "抱える", "meaning": "안다, 떠안다", "example": "彼は大きな問題を抱えている。", "exampleMeaning": "그는 큰 문제를 떠안고 있다."},
    {"no": 327, "word": "関わる", "meaning": "관계되다, 관여하다", "example": "この事件に彼は関わっていない。", "exampleMeaning": "이 사건에 그는 관여하지 않았다."},
    {"no": 328, "word": "垣根", "meaning": "울타리", "example": "家の周りに木の垣根を作った。", "exampleMeaning": "집 주위에 나무 울타리를 만들었다."},
    {"no": 329, "word": "かき混ぜる", "meaning": "뒤섞다, 휘젓다", "example": "スープをよくかき混ぜてから飲む。", "exampleMeaning": "수프를 잘 저어서 마시다."},
    {"no": 330, "word": "限り", "meaning": "한, 끝", "example": "私の知る限り彼は良い人だ。", "exampleMeaning": "내가 아는 한 그는 좋은 사람이다."},
    {"no": 331, "word": "限る", "meaning": "한정하다, 제한하다", "example": "参加者は会員に限らせていただきます。", "exampleMeaning": "참가자는 회원으로 한정하겠습니다."},
    {"no": 332, "word": "かく", "meaning": "긁다", "example": "蚊に刺されたところをかく。", "exampleMeaning": "모기에 물린 곳을 긁다."},
    {"no": 333, "word": "描く", "meaning": "그리다", "example": "画用紙に花の絵を描く。", "exampleMeaning": "도화지에 꽃 그림을 그리다."},
    {"no": 334, "word": "架空", "meaning": "가공, 허구", "example": "これは架空の物語です。", "exampleMeaning": "이것은 허구의 이야기입니다."},
    {"no": 335, "word": "核心", "meaning": "핵심", "example": "ようやく問題の核心に迫った。", "exampleMeaning": "드디어 문제의 핵심에 다가갔다."},
    {"no": 336, "word": "各自", "meaning": "각자", "example": "昼食は各自で用意してください。", "exampleMeaning": "점심은 각자 준비해 주세요."},
    {"no": 337, "word": "確実", "meaning": "확실", "example": "確実な方法を選んで進める。", "exampleMeaning": "확실한 방법을 골라 진행한다."},
    {"no": 338, "word": "拡充", "meaning": "확충", "example": "図書館の蔵書を拡充する。", "exampleMeaning": "도서관의 장서를 확충하다."},
    {"no": 339, "word": "各人", "meaning": "각인, 각자", "example": "各人が責任を持って行動する。", "exampleMeaning": "각자가 책임을 가지고 행동하다."},
    {"no": 340, "word": "各地", "meaning": "각지", "example": "世界各地から観光客が集まる。", "exampleMeaning": "세계 각지에서 관광객이 모인다."},
    {"no": 341, "word": "拡張", "meaning": "확장", "example": "利用者が増えたので店を拡張した。", "exampleMeaning": "이용객이 늘어 가게를 확장했다."},
    {"no": 342, "word": "角度", "meaning": "각도", "example": '別の角度から問題を見てみよう。', "exampleMeaning": "다른 각도에서 문제를 바라보자."},
    {"no": 343, "word": "確保", "meaning": "확보", "example": "事前に会議室を確保しておいた。", "exampleMeaning": "사전에 회의실을 확보해 두었다."},
    {"no": 344, "word": "確率", "meaning": "확률", "example": "明日の降水確率は八十パーセントだ。", "exampleMeaning": "내일 강수 확률은 80퍼센트다."},
    {"no": 345, "word": "嗅ぐ", "meaning": "냄새 맡다", "example": "犬が地面の匂いを嗅いでいる。", "exampleMeaning": "개가 땅 냄새를 맡고 있다."},
    {"no": 346, "word": "可決", "meaning": "가결", "example": "新しい法案が賛成多数で可決された。", "exampleMeaning": "새 법안이 찬성 다수로 가결되었다."},
    {"no": 347, "word": "欠片", "meaning": "조각, 파편", "example": "割れたガラスの欠片を片付ける。", "exampleMeaning": "깨진 유리 조각을 치우다."},
    {"no": 348, "word": "欠ける", "meaning": "이지러지다, 깨지다, 부족하다", "example": "お皿の端が少し欠けている。", "exampleMeaning": "접시 끝이 조금 깨져 있다."},
    {"no": 349, "word": "陰", "meaning": "그늘, 뒤", "example": "木の陰で少し休もう。", "exampleMeaning": "나무 그늘에서 잠시 쉬자."},
    {"no": 350, "word": "影", "meaning": "그림자", "example": "夕日で地面に長い影が伸びている。", "exampleMeaning": "석양으로 땅에 긴 그림자가 길게 뻗어 있다."}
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
        print(f"[{no}/350] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())
