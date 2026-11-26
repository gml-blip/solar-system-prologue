import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

root = Path(__file__).resolve().parent
def post(route, data):
    request = Request('http://127.0.0.1:7860'+route, data=json.dumps(data).encode(),
                      headers={'Content-Type':'application/json'})
    try:
        with urlopen(request, timeout=300) as response:
            return response.read()
    except HTTPError as error:
        raise RuntimeError(error.read().decode(errors='replace')) from error
groups=[["此刻，落在窗台上的这束光，","大约八分二十秒前，就离开了太阳。","它是从哪里来的？"],["太阳，是离地球最近的恒星。","它的核心，温度高达约一千五百万摄氏度。","在那里，氢原子核聚变成氦，释放出能量。"],["能量从核心传到表面，要经历漫长的旅程。","前面说的八分多钟，","是从光离开太阳表面的这一刻，才开始计时。"],["飞过大约一亿五千万公里，阳光到了地球。","这片叶子用阳光，把水和二氧化碳变成糖。"],["阳光到地球，要八分多钟。","到水星，平均只要三分多钟。","下一站，水星。"]]
profile = root / 'mandarin-profile.txt'
if not profile.exists():
    result = post('/v1/audio/voices', dict(
        type='prompt', name='太阳系科普旁白·标准普通话男声',
        language='Chinese', model='Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign',
        prompt='一位三十岁的男性科普纪录片旁白，使用标准普通话，接近中央广播电视台的标准字音，但用自然谈话的语气。没有地域口音，不加儿化，不拖长尾音，平翘舌与前后鼻音准确。中等偏从容的语速，短句连贯，数字和科学术语清晰。',
        script_hint='太阳是离地球最近的恒星。落在窗台上的阳光，大约八分二十秒前就离开了太阳。它的核心温度约为一千五百万摄氏度。'))
    profile.write_text(json.loads(result)['id'], encoding='utf-8')
voice = profile.read_text(encoding='utf-8').strip()
for i, group in enumerate(groups):
    for j, line in enumerate(group):
        dest = root / f'mandarin-{i}-{j}.wav'
        if dest.exists():
            continue
        audio = post('/v1/audio/speech', dict(model='Qwen/Qwen3-TTS-12Hz-1.7B-Base',
                     input=line, voice=voice, language='Chinese', response_format='wav', seed=1729))
        if audio[:4] != b'RIFF':
            raise ValueError('Expected WAV')
        dest.write_bytes(audio)
        print(dest.name, len(audio), flush=True)
