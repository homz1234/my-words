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
    {"no": 201, "word": "煙突", "meaning": "굴뚝, 연돌", "example": "工場の煙突から煙が出ている。", "exampleMeaning": "공장 굴뚝에서 연기가 나오고 있다."},
    {"no": 202, "word": "円安", "meaning": "엔저(엔화 가치 하락)", "example": "円安の影響で輸入品が高くなった。", "exampleMeaning": "엔저 영향으로 수입품이 비싸졌다."},
    {"no": 203, "word": "遠慮なく", "meaning": "사양하지 않고, 기탄없이", "example": "遠慮なく質問してください。", "exampleMeaning": "사양하지 말고 질문해 주세요."},
    {"no": 204, "word": "追いかける", "meaning": "뒤쫓다, 쫓아가다", "example": "犬がボールを追いかけている。", "exampleMeaning": "개가 공을 쫓아가고 있다."},
    {"no": 205, "word": "追いつく", "meaning": "따라잡다, 따라붙다", "example": "走って前の人に追いついた。", "exampleMeaning": "뛰어서 앞사람을 따라잡았다."},
    {"no": 206, "word": "王", "meaning": "왕, 임금", "example": "彼はサッカーの王と呼ばれている。", "exampleMeaning": "그는 축구의 왕이라고 불린다."},
    {"no": 207, "word": "応援", "meaning": "응원", "example": "友達の試合を応援しに行った。", "exampleMeaning": "친구 시합을 응원하러 갔다."},
    {"no": 208, "word": "王女", "meaning": "왕녀, 공주", "example": "物語の王女はとても優しかった。", "exampleMeaning": "이야기 속 공주는 매우 상냥했다."},
    {"no": 209, "word": "応じる", "meaning": "응하다, 따르다", "example": "相手の要求に応じることにした。", "exampleMeaning": "상대의 요구에 응하기로 했다."},
    {"no": 210, "word": "応ずる", "meaning": "응하다", "example": "時代の変化に応ずる必要がある。", "exampleMeaning": "시대의 변화에 응할 필요가 있다."},
    {"no": 211, "word": "応接", "meaning": "응접, 접대", "example": "お客様を応接室へ案内した。", "exampleMeaning": "손님을 응접실로 안내했다."},
    {"no": 212, "word": "応対", "meaning": "응대", "example": "電話の応対が丁寧な店員だ。", "exampleMeaning": "전화 응대가 정중한 점원이다."},
    {"no": 213, "word": "欧米", "meaning": "구미(유럽과 미국)", "example": "来月、欧米へ出張する予定だ。", "exampleMeaning": "다음 달에 구미로 출장 갈 예정이다."},
    {"no": 214, "word": "応用", "meaning": "응용", "example": "基礎を学んでから応用問題に挑戦する。", "exampleMeaning": "기초를 배운 뒤에 응용 문제에 도전한다."},
    {"no": 215, "word": "往来", "meaning": "왕래, 오감", "example": "この道は車の往来が激しい。", "exampleMeaning": "이 길은 차의 왕래가 많다."},
    {"no": 216, "word": "おお", "meaning": "야, 어, 오", "example": "おお、久しぶりだね。", "exampleMeaning": "오, 오랜만이네."},
    {"no": 217, "word": "大", "meaning": "큰, 대", "example": "大の大人でも驚くニュースだった。", "exampleMeaning": "어른들도 놀랄 만한 뉴스였다."},
    {"no": 218, "word": "おおう", "meaning": "덮다, 가리다", "example": "雪が山全体をおおっている。", "exampleMeaning": "눈이 산 전체를 덮고 있다."},
    {"no": 219, "word": "大型", "meaning": "대형", "example": "大型の台風が近づいている。", "exampleMeaning": "대형 태풍이 다가오고 있다."},
    {"no": 220, "word": "大げさ", "meaning": "과장됨, 호들갑스러움", "example": "少しの傷なのに大げさすぎる。", "exampleMeaning": "조금 다친 것뿐인데 너무 과장됐다."},
    {"no": 221, "word": "大声", "meaning": "큰소리, 고함", "example": "図書館で大声で話してはいけない。", "exampleMeaning": "도서관에서 큰소리로 말하면 안 된다."},
    {"no": 222, "word": "大昔", "meaning": "아주 먼 옛날", "example": "ここは、大昔は海だったらしい。", "exampleMeaning": "여기는 아주 먼 옛날에 바다였다고 한다."},
    {"no": 223, "word": "多め", "meaning": "조금 많은 정도, 넉넉히", "example": "ご飯は多めにお願いします。", "exampleMeaning": "밥은 조금 많이 주세요."},
    {"no": 224, "word": "おおよそ", "meaning": "대강, 대략", "example": "おおよその金額は分かりました。", "exampleMeaning": "대략적인 금액은 알았습니다."},
    {"no": 225, "word": "丘", "meaning": "언덕", "example": "丘の上から町が見える。", "exampleMeaning": "언덕 위에서 마을이 보인다."},
    {"no": 226, "word": "侵す", "meaning": "침범하다", "example": "他人の権利を侵してはいけない。", "exampleMeaning": "타인의 권리를 침범해서는 안 된다."},
    {"no": 227, "word": "おかず", "meaning": "반찬", "example": "今日のおかずは何ですか。", "exampleMeaning": "오늘 반찬은 무엇인가요?"},
    {"no": 228, "word": "おかわり", "meaning": "한 그릇 더(리필)", "example": "すみません、ご飯のおかわりをお願いします。", "exampleMeaning": "죄송하지만 밥 한 그릇 더 주세요."},
    {"no": 229, "word": "悪寒", "meaning": "오한, 한기", "example": "熱が出て悪寒がする。", "exampleMeaning": "열이 나고 오한이 든다."},
    {"no": 230, "word": "拝む", "meaning": "절하다, 배례하다", "example": "お寺で手を合わせて拝んだ。", "exampleMeaning": "절에서 두 손을 모으고 절했다."},
    {"no": 231, "word": "沖", "meaning": "먼바다, 난바다", "example": "沖に大きな船が見える。", "exampleMeaning": "먼바다에 큰 배가 보인다."},
    {"no": 232, "word": "お気に入り", "meaning": "마음에 듦, 애착하는 것", "example": "これはお気に入りのマグカップだ。", "exampleMeaning": "이것은 내가 좋아하는 머그컵이다."},
    {"no": 233, "word": "補う", "meaning": "보충하다, 메우다", "example": "不足している栄養を補う。", "exampleMeaning": "부족한 영양을 보충하다."},
    {"no": 234, "word": "送り仮名", "meaning": "한자 뒤에 붙이는 가나", "example": "送り仮名を間違えないようにする。", "exampleMeaning": "오쿠리가나를 틀리지 않도록 한다."},
    {"no": 235, "word": "贈る", "meaning": "선물하다, 주다", "example": "母の誕生日に花を贈った。", "exampleMeaning": "어머니 생신에 꽃을 선물했다."},
    {"no": 236, "word": "治める", "meaning": "다스리다", "example": "彼は国を上手に治めた。", "exampleMeaning": "그는 나라를 잘 다스렸다."},
    {"no": 237, "word": "収める", "meaning": "넣다, 거두다", "example": "テストで良い結果を収めた。", "exampleMeaning": "시험에서 좋은 결과를 거두었다."},
    {"no": 238, "word": "納める", "meaning": "바치다, 납부하다", "example": "期限内に税金を納める。", "exampleMeaning": "기한 내에 세금을 납부하다."},
    {"no": 239, "word": "惜しい", "meaning": "아깝다, 아쉽다", "example": "あと一点で勝てたのに惜しい。", "exampleMeaning": "한 점만 더 얻으면 이겼을 텐데 아깝다."},
    {"no": 240, "word": "押し通す", "meaning": "억지로 밀고 나가다", "example": "反対があっても自分の意見を押し通した。", "exampleMeaning": "반대가 있어도 자기 의견을 밀고 나갔다."},
    {"no": 241, "word": "おしゃべり", "meaning": "수다, 잘 지껄임", "example": "カフェで友達とおしゃべりした。", "exampleMeaning": "카페에서 친구와 수다를 떨었다."},
    {"no": 242, "word": "お辞儀", "meaning": "인사, 절함", "example": "深くお辞儀をして感謝を伝えた。", "exampleMeaning": "깊이 고개 숙여 인사하며 감사를 전했다."},
    {"no": 243, "word": "汚染", "meaning": "오염", "example": "海の汚染が深刻になっている。", "exampleMeaning": "바다 오염이 심각해지고 있다."},
    {"no": 244, "word": "おそらく", "meaning": "아마, 십중팔구", "example": "おそらく明日は雨だろう。", "exampleMeaning": "아마 내일은 비가 올 것이다."},
    {"no": 245, "word": "恐れ", "meaning": "두려움, 우려", "example": "台風が上陸する恐れがある。", "exampleMeaning": "태풍이 상륙할 우려가 있다."},
    {"no": 246, "word": "恐れる", "meaning": "두려워하다", "example": "失敗を恐れずに挑戦しよう。", "exampleMeaning": "실패를 두려워하지 말고 도전하자."},
    {"no": 247, "word": "穏やか", "meaning": "온화함, 잔잔함", "example": "今日は天気が穏やかだ。", "exampleMeaning": "오늘은 날씨가 온화하다."},
    {"no": 248, "word": "お手伝いさん", "meaning": "가정부", "example": "週に一度、お手伝いさんが来る。", "exampleMeaning": "일주일에 한 번 가정부가 온다."},
    {"no": 249, "word": "劣る", "meaning": "못하다, 뒤떨어지다", "example": "前のモデルより性能が劣る。", "exampleMeaning": "이전 모델보다 성능이 떨어진다."},
    {"no": 250, "word": "脅かす", "meaning": "으르다, 위협하다", "example": "突然後ろから人を脅かした。", "exampleMeaning": "갑자기 뒤에서 사람을 놀라게 했다."}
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
        print(f"[{no}/250] {item['word']}")
        tts_ja(item["word"], os.path.join(OUT_DIR, f"{no}_word.wav"))
        tts_ja(item["example"], os.path.join(OUT_DIR, f"{no}_example.wav"))
        await tts_ko(item["meaning"], os.path.join(OUT_DIR, f"{no}_meaning.mp3"))
        await tts_ko(item["exampleMeaning"], os.path.join(OUT_DIR, f"{no}_exampleMeaning.mp3"))
    print("완료!")

if __name__ == "__main__":
    asyncio.run(main())
