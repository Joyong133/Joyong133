"""usage: voice.py <supertonic model dir> <app/audio> <babble.wav>   Korean announcements (Supertonic, OpenRAIL-M), PA-loudspeaker colouring"""
import sys, os, numpy as np, soundfile as sf, sherpa_onnx as so
from numpy.fft import rfft, irfft, rfftfreq
M, O, B = sys.argv[1:4]; m = so.OfflineTtsSupertonicModelConfig(duration_predictor=f'{M}/duration_predictor.int8.onnx', text_encoder=f'{M}/text_encoder.int8.onnx', vector_estimator=f'{M}/vector_estimator.int8.onnx', vocoder=f'{M}/vocoder.int8.onnx', tts_json=f'{M}/tts.json', unicode_indexer=f'{M}/unicode_indexer.bin', voice_style=f'{M}/voice.bin')
T = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=m, num_threads=2)))
def say(t, sid=6, sp=1.0, steps=10): g = so.GenerationConfig(); g.sid = sid; g.speed = sp; g.num_steps = steps; g.extra = {'lang': 'ko'}; a = T.generate(t, g); return np.asarray(a.samples, np.float32), a.sample_rate
def pa(x, r):  # ceiling loudspeakers in a trimmed cabin
    n = len(x) + int(.35 * r); f = np.maximum(rfftfreq(n, 1 / r), 1); h = 1 / (1 + (190 / f) ** 4) / (1 + (f / 6500) ** 6) * (1 + .6 * np.exp(-(np.log2(f / 1800) / .7) ** 2)); L = int(.22 * r); g = np.random.default_rng(3); o = []
    for c in range(2): ir = np.zeros(n); ir[0] = 1; ir[int(.004 * r) * (c + 1)] += .35; ir[:L] += g.normal(0, .045, L) * np.exp(-np.arange(L) / (.05 * r)); o.append(irfft(rfft(x, n) * rfft(ir) * h, n))
    o = np.stack(o, 1); return np.tanh(o / np.abs(o).max() * 1.5) * .72
RT = dict(busan=('부산', '부산종합버스터미널', '네 시간 십구 분', '낙동강의성휴게소', '서울고속버스터미널'), gangneung=('강릉', '강릉고속버스터미널', '두 시간 사십칠 분', '횡성휴게소', '서울고속버스터미널'), gwangju=('광주', '광주종합버스터미널', '세 시간 사십일 분', '정안알밤휴게소', '센트럴시티터미널'), daegu=('대구', '동대구터미널', '세 시간 사십칠 분', '선산휴게소', '서울고속버스터미널'))
L = {}
for k, (d, t, m_, r, o) in RT.items():
    L[f'{k}_depart'] = f'안녕하십니까. 오늘도 고속버스를 이용해 주셔서 감사합니다. 이 버스는 {d}까지 운행하는 우등 고속버스입니다. {t}까지 걸리는 시간은 약 {m_}이며, 중간에 {r}에서 십오 분간 쉬어 가겠습니다. 안전을 위해 좌석 안전벨트를 매어 주시기 바랍니다. 편안한 여행이 되시기 바랍니다. 감사합니다.'
    L[f'{k}_rest'] = f'안내 말씀 드립니다. 잠시 후 {r}에 도착합니다. 이 버스는 십오 분간 정차한 뒤 출발하겠습니다. 내리실 때에는 버스 번호와 주차 위치를 꼭 확인해 주시기 바랍니다. 버스가 완전히 멈춘 뒤에 자리에서 일어나 주십시오.'
    L[f'{k}_arrive'] = f'안내 말씀 드립니다. 잠시 후 이 버스의 종착지인 {t}에 도착합니다. 두고 내리시는 물건이 없는지 다시 한번 확인해 주시기 바랍니다. 오늘도 고속버스를 이용해 주신 고객 여러분께 깊은 감사를 드립니다. 안녕히 가십시오.'
L['belt'] = '고속도로에 진입합니다. 전 좌석 안전벨트 착용은 의무입니다. 안전벨트를 매셨는지 다시 한번 확인해 주시기 바랍니다.'; L['go'] = '잠시 후 버스가 출발하겠습니다. 자리에 앉으셔서 안전벨트를 매어 주시기 바랍니다.'
for k, t in L.items():
    if os.path.exists(f'{O}/v_{k}.ogg'): continue  # delete a file to regenerate it
    x, r = say(t); y = pa(x, r); sf.write(f'{O}/v_{k}.ogg', y.astype(np.float32), r, format='OGG', subtype='VORBIS', compression_level=.5); print(k, '%.1f s' % (len(y) / r), r, os.path.getsize(f'{O}/v_{k}.ogg') // 1024, 'KB', flush=True)
Q = ['아 여기 앉으면 되겠다. 몇 시 차야?', '강릉 가는 버스 어디서 타요? 저쪽이요?', '커피 한 잔 사 올게, 여기서 기다려.', '벌써 시간이 이렇게 됐네. 빨리 가자.', '도착하면 전화할게. 조심히 들어가.', '우동 두 그릇이랑 김밥 한 줄 주세요.', '아니 그게 아니라 어제 말했잖아.', '표 두 장 주세요. 창가 자리 있어요?']
z = []
for i, q in enumerate(Q): x, r = say(q, i % 9, 1.05, 5); z.append(x)
sf.write(B, np.concatenate(z), r); print('babble', len(np.concatenate(z)) / r)
