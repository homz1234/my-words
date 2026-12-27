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
    {"no": 1, "word": "愛情", "meaning": "애정", "example": "子供に深い愛情を注ぐ。", "exampleMeaning": "아이에게 깊은 애정을 쏟다."},
    {"no": 2, "word": "合図", "meaning": "신호", "example": "合図があったら始めてください。", "exampleMeaning": "신호가 있으면 시작해 주세요."},
    {"no": 3, "word": "相次いで", "meaning": "연달아, 잇따라", "example": "事故が相次いで起きている。", "exampleMeaning": "사고가 잇따라 일어나고 있다."},
    {"no": 4, "word": "あいにく", "meaning": "공교롭게도", "example": "あいにく今日は都合が悪いです。", "exampleMeaning": "공교롭게도 오늘은 사정이 안 좋습니다."},
    {"no": 5, "word": "曖昧", "meaning": "애매", "example": "曖昧な返事はしないでほしい。", "exampleMeaning": "애매한 대답은 하지 말아 주었으면 한다."},
    {"no": 6, "word": "遭う", "meaning": "당하다, 겪다", "example": "帰り道で交通事故に遭った。", "exampleMeaning": "돌아오는 길에 교통사고를 당했다."},
    {"no": 7, "word": "青", "meaning": "파란색", "example": "信号が青に変わってから渡る。", "exampleMeaning": "신호가 파란불로 바뀐 뒤에 건너다."},
    {"no": 8, "word": "扇ぐ", "meaning": "부채질하다", "example": "暑いのでうちわで扇ぐ。", "exampleMeaning": "더워서 부채로 부채질하다."},
    {"no": 9, "word": "青空", "meaning": "파랗게 갠 하늘, 푸른 하늘", "example": "今日は美しい青空が広がっている。", "exampleMeaning": "오늘은 아름다운 푸른 하늘이 펼쳐져 있다."},
    {"no": 10, "word": "赤", "meaning": "빨강", "example": "彼女は赤のドレスを着ている。", "exampleMeaning": "그녀는 빨간 드레스를 입고 있다."},
    {"no": 11, "word": "赤字", "meaning": "빨간색 글씨, 적자", "example": "今月は家計が赤字になった。", "exampleMeaning": "이번 달은 가계가 적자가 되었다."},
    {"no": 12, "word": "明かり", "meaning": "환한 빛, 불빛", "example": "遠くに家の明かりが見えた。", "exampleMeaning": "멀리 집의 불빛이 보였다."},
    {"no": 13, "word": "空き", "meaning": "속이 빔, 빈자리", "example": "駐車場に空きがありますか。", "exampleMeaning": "주차장에 빈자리가 있습니까?"},
    {"no": 14, "word": "呆れる", "meaning": "놀라다, 어이가 없다", "example": "彼の言い訳には呆れてしまう。", "exampleMeaning": "그의 변명에는 어이가 없다."},
    {"no": 15, "word": "悪天候", "meaning": "악천후", "example": "悪天候のため試合は中止になった。", "exampleMeaning": "악천후 때문에 경기는 중지되었다."},
    {"no": 16, "word": "悪魔", "meaning": "악마", "example": "天使と悪魔の話を聞いた。", "exampleMeaning": "천사와 악마 이야기를 들었다."},
    {"no": 17, "word": "あくまで", "meaning": "어디까지나, 끝까지", "example": "これはあくまで私の意見です。", "exampleMeaning": "이것은 어디까지나 저의 의견입니다."},
    {"no": 18, "word": "明くる", "meaning": "다음의, 이튿날의", "example": "明くる日に出発した。", "exampleMeaning": "이튿날에 출발했다."},
    {"no": 19, "word": "明け方", "meaning": "새벽", "example": "明け方に強い雨が降った。", "exampleMeaning": "새벽에 강한 비가 내렸다."},
    {"no": 20, "word": "揚げる", "meaning": "높이 올리다, 튀기다", "example": "油で天ぷらを揚げる。", "exampleMeaning": "기름에 튀김을 튀기다."},
    {"no": 21, "word": "焦る", "meaning": "초조해하다", "example": "時間がなくて焦っている。", "exampleMeaning": "시간이 없어서 초조해하고 있다."},
    {"no": 22, "word": "あたり", "meaning": "그곳, 근처", "example": "このあたりは夜になると静かだ。", "exampleMeaning": "이 근처는 밤이 되면 조용하다."},
    {"no": 23, "word": "当たる", "meaning": "맞다, 당첨되다", "example": "天気予報がぴったり当たった。", "exampleMeaning": "일기예보가 딱 맞았다."},
    {"no": 24, "word": "あちこち", "meaning": "여기저기", "example": "旅行であちこち回った。", "exampleMeaning": "여행으로 여기저기 돌아다녔다."},
    {"no": 25, "word": "あちらこちら", "meaning": "여기저기", "example": "あちらこちらから声が聞こえる。", "exampleMeaning": "여기저기서 목소리가 들린다."},
    {"no": 26, "word": "圧縮", "meaning": "압축", "example": "ファイルを圧縮して送る。", "exampleMeaning": "파일을 압축해서 보내다."},
    {"no": 27, "word": "あっち", "meaning": "저기, 저쪽", "example": "あっちの席に座ろう。", "exampleMeaning": "저쪽 자리에 앉자."},
    {"no": 28, "word": "厚かましい", "meaning": "뻔뻔스럽다", "example": "厚かましいお願いで申し訳ありません。", "exampleMeaning": "뻔뻔스러운 부탁이라 죄송합니다."},
    {"no": 29, "word": "宛名", "meaning": "수신인명", "example": "封筒に宛名を大きく書く。", "exampleMeaning": "봉투에 수신인 이름을 크게 쓰다."},
    {"no": 30, "word": "当てはまる", "meaning": "들어맞다, 해당하다", "example": "この条件に当てはまる人を探す。", "exampleMeaning": "이 조건에 해당하는 사람을 찾다."},
    {"no": 31, "word": "当てはめる", "meaning": "꼭 들어맞게 하다, 적용하다", "example": "公式に数字を当てはめる。", "exampleMeaning": "공식에 숫자를 대입하다."},
    {"no": 32, "word": "当てる", "meaning": "맞히다, 대다", "example": "クイズの答えを当てる。", "exampleMeaning": "퀴즈의 정답을 맞히다."},
    {"no": 33, "word": "跡", "meaning": "자국, 흔적", "example": "雪の上に足跡が残っている。", "exampleMeaning": "눈 위에 발자국이 남아 있다."},
    {"no": 34, "word": "穴", "meaning": "구멍", "example": "靴下に穴が開いてしまった。", "exampleMeaning": "양말에 구멍이 나 버렸다."},
    {"no": 35, "word": "暴れる", "meaning": "난폭하게 굴다, 날뛰다", "example": "台風が夜中じゅう暴れた。", "exampleMeaning": "태풍이 밤새도록 몰아쳤다."},
    {"no": 36, "word": "脂", "meaning": "기름, 지방", "example": "肉の余分な脂を落とす。", "exampleMeaning": "고기의 불필요한 기름을 빼다."},
    {"no": 37, "word": "炙る", "meaning": "불에 쬐다, 굽다", "example": "火でのりを軽く炙る。", "exampleMeaning": "불에 김을 살짝 굽다."},
    {"no": 38, "word": "甘やかす", "meaning": "응석을 받아주다, 오냐오냐하다", "example": "子供を甘やかしてはいけない。", "exampleMeaning": "아이의 응석을 지나치게 받아주어서는 안 된다."},
    {"no": 39, "word": "あまりにも", "meaning": "너무나도", "example": "あまりにも美しくて言葉を失った。", "exampleMeaning": "너무나도 아름다워서 말을 잃었다."},
    {"no": 40, "word": "余る", "meaning": "남다", "example": "料理を作りすぎて余ってしまった。", "exampleMeaning": "요리를 너무 많이 만들어서 남아 버렸다."},
    {"no": 41, "word": "編み物", "meaning": "편물, 뜨개질", "example": "冬は趣味で編み物をする。", "exampleMeaning": "겨울에는 취미로 뜨개질을 한다."},
    {"no": 42, "word": "編む", "meaning": "뜨다", "example": "母のためにマフラーを編む。", "exampleMeaning": "어머니를 위해 목도리를 뜨다."},
    {"no": 43, "word": "危うい", "meaning": "위태롭다", "example": "命が危うい状態だった。", "exampleMeaning": "목숨이 위태로운 상태였다."},
    {"no": 44, "word": "過ち", "meaning": "잘못, 과실", "example": "同じ過ちを繰り返さない。", "exampleMeaning": "같은 잘못을 반복하지 않는다."},
    {"no": 45, "word": "誤り", "meaning": "잘못, 오류", "example": "計算に誤りがないか確認する。", "exampleMeaning": "계산에 오류가 없는지 확인하다."},
    {"no": 46, "word": "あら", "meaning": "어머", "example": "あら、もうこんな時間だ。", "exampleMeaning": "어머, 벌써 이런 시간이다."},
    {"no": 47, "word": "粗い", "meaning": "거칠다, 굵다", "example": "この布は目が粗い。", "exampleMeaning": "이 천은 올이 굵다(거칠다)."},
    {"no": 48, "word": "荒い", "meaning": "거칠다, 사납다", "example": "今日は波が荒くて船が出ない。", "exampleMeaning": "오늘은 파도가 거칠어서 배가 뜨지 않는다."},
    {"no": 49, "word": "嵐", "meaning": "폭풍우", "example": "昨夜は激しい嵐だった。", "exampleMeaning": "어젯밤은 거센 폭풍우였다."},
    {"no": 50, "word": "あらすじ", "meaning": "대충의 줄거리", "example": "映画のあらすじを友達に話す。", "exampleMeaning": "영화의 줄거리를 친구에게 말하다."}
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
        print(f"[{no}/50] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())

