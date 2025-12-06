from flask import Flask, request, abort
import os
import requests
from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage
from linebot.exceptions import InvalidSignatureError

app = Flask(__name__)

# === 環境変数 ===
LINE_TOKEN = os.getenv("LINE_TOKEN")
LINE_SECRET = os.getenv("LINE_SECRET")
OPENWEATHER_KEY = os.getenv("WEATHER_API_KEY")

# エラー防止：環境変数が無ければ停止（Render のデプロイで気付きやすくする）
if not LINE_TOKEN or not LINE_SECRET or not OPENWEATHER_KEY:
    raise ValueError("環境変数 LINE_TOKEN / LINE_SECRET / WEATHER_API_KEY が設定されていません。")

line_bot_api = LineBotApi(LINE_TOKEN)
handler = WebhookHandler(LINE_SECRET)


@app.route("/callback", methods=['POST'])
def callback():
    # LINE 署名
    signature = request.headers.get('X-Line-Signature')
    if signature is None:
        abort(400, "Missing signature")

    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400, "Invalid signature")

    return 'OK', 200


# === メッセージ受信 ===
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    text = event.message.text.strip()

    if text.endswith("天気"):
        city = text.replace("天気", "")
        weather_text = get_weather(city)
        reply = TextSendMessage(text=weather_text)
    else:
        reply = TextSendMessage(text="「○○天気」と入力してください。\n例：彦根天気")

    line_bot_api.reply_message(event.reply_token, reply)


# === 天気取得関数 ===
def get_weather(city):
    url = (
        f"http://api.openweathermap.org/data/2.5/weather?"
        f"q={city}&appid={OPENWEATHER_KEY}&units=metric&lang=ja"
    )

    try:
        res = requests.get(url).json()
    except Exception:
        return "天気情報の取得に失敗しました。"

    if res.get("cod") != 200:
        return f"{city} の天気情報は見つかりませんでした。"

    weather = res['weather'][0]['description']
    temp = res['main']['temp']

    return f"{city}の天気\n{weather}, 気温 {temp}℃"


# === ローカルテスト用 ===
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
