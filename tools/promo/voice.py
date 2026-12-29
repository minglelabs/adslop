"""The narrator of the promo.  python3 -I tools/promo/voice.py <folder> [voice]   writes <folder>/voice/<voice>/<line>.wav (24 kHz) and times.json
Kokoro-82M (Apache 2.0) runs on this machine; its files lie in data/voice/kokoro: config.json, tokenizer.json, onnx/model.onnx and voices/<voice>.bin from huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX.
Every line is written out in the sounds the model reads (A=ay I=eye O=oh W=ow), so no dictionary has to be installed. Any other narrator works too: put wavs of the same names in the folder."""
import sys, os, json, numpy as np
from scipy.io import wavfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); K = ROOT+'/data/voice/kokoro'
LINES = [  # name, how fast, what is said, how it sounds
 ('seen', .95, "You've seen this ad.", 'juv sˈin ðɪs ˈæd.'),
 ('fails', .95, 'It always fails.', 'ɪt ˈɔlwˌAz fˈAlz.'),
 ('purpose', .92, 'On purpose.', 'ˌɔn pˈɜɹpəs.'),
 ('download', 1, 'So you download the game…', 'sˌO ju dˈWnlˌOd ðə ɡˈAm…'),
 ('different', .97, 'and it’s a completely different game.', 'ænd ɪts ɐ kəmplˈitli dˈɪfɹənt ɡˌAm.'),
 ('built', .97, 'So we built the games from the ads.', 'sˌO wˈi bˈɪlt ðə ɡˈAmz fɹʌm ði ˈædz.'),
 ('real', .92, 'The real ones.', 'ðə ɹˈil wˌʌnz.'),
 ('scroll', .97, 'Scroll real game ads.', 'skɹˈOl ɹˈil ɡˈAm ˈædz.'),
 ('tap', .95, 'Tap one, and you’re playing it.', 'tˈæp wˌʌn, ænd jʊɹ plˈAɪŋ ɪt.'),
 ('install', .97, 'No download. No sign-up.', 'nˌO dˈWnlˌOd. nˌO sˈInˌʌp.'),
 ('king', .97, 'And this time, you save the king.', 'ænd ðˈɪs tˌIm, ju sˈAv ðə kˈɪŋ.'),
 ('times', .97, 'Times ninety-nine is really times ninety-nine.', 'tˈImz nˌInti nˈIn ɪz ɹˈili tˈImz nˌInti nˈIn.'),
 ('fake', .97, 'No fake fails. No pop-ups.', 'nˌO fˈAk fˈAlz. nˌO pˈɑpˌʌps.'),
 ('win', .95, 'You can actually win.', 'ju kæn ˈækʧuəli wˈɪn.'),
 ('all', .97, 'Twenty-eight ads. All playable.', 'twˌɛnti ˈAt ˈædz. ˈɔl plˈAəbᵊl.'),
 ('name', .92, 'AdSlop.', 'ˈæd slˌɑp.'),
 ('play', .97, 'Play the game from the ad.', 'plˈA ðə ɡˈAm fɹʌm ði ˈæd.'),
 ('free', .95, 'It’s free.', 'ɪts fɹˈi.')]
if __name__ == '__main__':
    import onnxruntime as ort
    D, V = sys.argv[1], (sys.argv+['af_heart'])[2]; out = f'{D}/voice/{V}'; os.makedirs(out, exist_ok=True)
    tok = json.load(open(K+'/tokenizer.json'))['model']['vocab']; style = np.fromfile(f'{K}/{V}.bin', np.float32).reshape(-1, 1, 256); s = ort.InferenceSession(K+'/model.onnx', providers=['CPUExecutionProvider']); T = {}
    for name, speed, text, sound in LINES:
        lost = [c for c in sound if c not in tok]; assert not lost, (name, lost)
        ids = [tok[c] for c in sound]; w = s.run(None, {'input_ids': np.array([[0, *ids, 0]], np.int64), 'style': style[len(ids)], 'speed': np.array([speed], np.float32)})[0].ravel()
        loud = np.flatnonzero(np.convolve(np.abs(w), np.ones(240)/240, 'same') > .012*np.abs(w).max()); a, b = max(0, loud[0]-360), min(len(w), loud[-1]+1200); w = w[a:b].copy(); w[:120] *= np.linspace(0, 1, 120); w[-600:] *= np.linspace(1, 0, 600)
        wavfile.write(f'{out}/{name}.wav', 24000, (w/np.abs(w).max()*.9*32767).astype(np.int16)); T[name] = round(len(w)/24000, 2)
    json.dump(T, open(out+'/times.json', 'w')); print(V, sum(T.values()), T)
