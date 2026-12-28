"""Small browser scripts: the spoken welcome, and the voice guide for people who cannot see or tap easily.
Both work on the normal page, with a small bar at the bottom that shows what is happening.
DATA is replaced with JSON. No HTML text inside the scripts: Streamlit silently drops scripts that contain it."""

# Shared: a bar at the bottom, sounds played one after another, and "a touch anywhere" as one action.
_TOOLS = """
  const w = window, d = DATA;
  const make = (kind, name, words, into) => {
    const e = document.createElement(kind);
    e.className = name; e.textContent = words; into.append(e);
    return e;
  };
  const bar = (name, words, stop) => {
    document.querySelectorAll(".bv-bar").forEach(x => x.remove());
    const box = make("div", "bv-bar " + name, "", document.body), all = make("button", "bv-all", "", box);
    make("i", "", "", all); make("b", "", words, all); make("button", "bv-stop", stop, box);
    return box;
  };
  const playAll = (sounds, done) => {
    w.bvPlaying?.pause();
    const list = sounds.map(x => new Audio("data:audio/mpeg;base64," + x)), run = {over: false, now: null};
    run.pause = () => { run.over = true; run.now?.pause(); };
    const next = n => {
      if (run.over) return;
      if (n >= list.length) { run.over = true; done?.(); return; }
      run.now = list[n];
      run.now.onended = run.now.onerror = () => next(n + 1);
      return run.now.play().catch(e => { if (n === 0) { run.over = true; throw e; } next(n + 1); });
    };
    run.started = Promise.resolve(next(0));
    return w.bvPlaying = run;
  };
  // These keep working as usual, whatever else a touch means.
  const OWN = ".bv-bar, .st-key-headbar, .st-key-skips, [role=listbox], [role=dialog], [data-baseweb=popover], [data-testid=stPopoverBody], [data-testid=stHeader]";
"""

WELCOME = """<div class="hear"><button type="button">LABEL</button></div><script>
(() => {""" + _TOOLS + """
  const box = [...document.querySelectorAll(".hear")].pop(), button = box && box.querySelector("button");
  if (!button) return;
  w.bvHeard = w.bvHeard || {};
  let offer = null, timer = null, greeting = null;
  const close = () => { clearTimeout(timer); offer?.remove(); offer = w.bvOffer = null; };
  const guide = () => { close(); w.bvPlaying?.pause(); w.bvAsked = d.greeting; document.querySelector(".st-key-guide button")?.click(); };
  const invite = () => {   // from the first word until 12 seconds after the last: touch anywhere for the voice guide
    close();
    offer = bar("bv-offer", d.touch, d.no);
    offer.querySelector("i").textContent = "🎧";
    offer.querySelector(".bv-all").onclick = guide;
    offer.querySelector(".bv-stop").onclick = () => { w.bvPlaying?.pause(); close(); };
    w.bvOffer = {guide, mic: d.greeting};
  };
  const play = () => {
    const run = greeting = playAll(d.sounds, () => { box.classList.remove("on"); timer = setTimeout(close, 12000); });
    run.started.then(() => { w.bvHeard[d.lang] = true; box.classList.add("on"); invite(); }).catch(() => {});
  };
  button.onclick = () => { if (box.classList.contains("on")) { w.bvPlaying?.pause(); box.classList.remove("on"); close(); } else play(); };
  if (!w.bvHeard[d.lang]) play();
  w.bvWelcome = play;
  const gone = setInterval(() => {  // the person has moved on: be quiet
    if (box.isConnected) return;
    clearInterval(gone);
    greeting?.pause();  // only our own sound: the voice guide may already be speaking
    if (offer) close();
  }, 250);
  if (w.bvFirst) return;
  w.bvFirst = true;
  document.addEventListener("click", e => {
    if (!e.isTrusted || !document.querySelector(".hear") || e.target.closest(OWN)) return;
    const mic = e.target.closest('[data-testid="stAudioInput"]');
    const control = e.target.closest("button, a, input, textarea, summary, label, [role=combobox]");
    // Phones move a touch to the nearest button, so one near the greeting button or the microphone counts too.
    const near = mic || e.target.closest(".hear button");
    if (w.bvOffer && (near ? w.bvOffer.mic : !control)) { e.preventDefault(); e.stopImmediatePropagation(); w.bvOffer.guide(); return; }
    if (mic || control) { w.bvPlaying?.pause(); return; }          // never record our own voice
    if (!Object.keys(w.bvHeard).length) w.bvWelcome();             // sound was blocked until this first touch
  }, true);
})();
</script>"""

LISTEN = """<div class="listening"></div><script>
(() => {
  // speak -> beep -> listen until the person goes quiet -> soft ticks while working -> speak ...""" + _TOOLS + """
  const wait = ms => new Promise(r => setTimeout(r, ms));
  let box = document.querySelector(".bv-live");
  if (w.bvTurn === d.turn && box) return;
  w.bvTurn = d.turn;
  const mine = () => w.bvTurn === d.turn && document.querySelector(".listening");
  const mic = label => document.querySelector(
    `.st-key-bigmic [aria-label="${label}"], .st-key-smallmic [aria-label="${label}"]`);
  const sound = w.bvSound = w.bvSound || new (w.AudioContext || w.webkitAudioContext)();
  const tone = (pitch, seconds, volume) => {
    const o = sound.createOscillator(), v = sound.createGain();
    v.gain.value = volume; o.frequency.value = pitch;
    o.connect(v).connect(sound.destination); o.start(); o.stop(sound.currentTime + seconds);
  };
  if (!box) {
    box = bar("bv-live", "", "");
    document.documentElement.classList.add("bv-on");
    const look = setInterval(() => {  // gone from the page: stop at once
      if (document.querySelector(".listening")) return;
      clearInterval(look);
      w.bvTurn = null; w.bvPlaying?.pause(); box.remove(); document.documentElement.classList.remove("bv-on");
    }, 250);
  }
  const all = box.querySelector(".bv-all"), show = (state, icon) => {
    box.dataset.state = state;
    all.querySelector("i").textContent = icon;
    all.querySelector("b").textContent = d[state];
  };
  box.querySelector(".bv-stop").textContent = d.stop;
  box.querySelector(".bv-stop").onclick = () => { w.bvPlaying?.pause(); document.querySelector(".st-key-guide_off button")?.click(); };

  let finish = false, busy = false;
  async function listen() {
    if (!mine() || busy) return;
    busy = true; finish = false;
    let ears;
    try {
      sound.resume();
      if (mic("Reset")) { mic("Reset").click(); await wait(400); }
      ears = await navigator.mediaDevices.getUserMedia({audio: true});
      const meter = sound.createAnalyser(), data = new Float32Array(2048);
      meter.fftSize = 2048; sound.createMediaStreamSource(ears).connect(meter);
      mic("Record")?.click();
      for (let i = 0; i < 100 && !mic("Stop recording"); i++) await wait(50);
      if (!mic("Stop recording")) { show("idle", "👆"); return; }
      await wait(150);
      tone(880, 0.16, 0.25);      // only now: the first word must not be lost
      show("listening", "🎙️");
      await wait(250);
      const heard = [];
      for (let i = 0; i < 270 && mine() && !finish && mic("Stop recording"); i++) {
        await wait(100);
        meter.getFloatTimeDomainData(data);
        heard.push(Math.sqrt(data.reduce((sum, x) => sum + x * x, 0) / data.length));
        // Speech is what stands out from the quietest moments, so it works in a silent room and in a busy corridor.
        // Look back at everything each time: some people answer the instant they hear the beep.
        const room = [...heard].sort((a, b) => a - b)[Math.floor(heard.length / 10)];
        const last = heard.findLastIndex(x => x > Math.max(0.006, room * 2.2));
        if (last < 0 ? i > 100 : i - last > 18) break;  // 1.8 s of quiet after speaking, or 10 s of nothing
      }
      if (!mine()) return;
      mic("Stop recording")?.click();
      tone(560, 0.12, 0.2);
      show("thinking", "⏳");
      for (let i = 1; i < 450 && mine(); i++) {
        await wait(100);
        if (i % 25 === 0) tone(330, 0.05, 0.08);  // "still working", for someone who cannot see it
        if (mic("Reset")) break;                  // the recording did not arrive
      }
      if (mine()) { mic("Reset")?.click(); show("idle", "👆"); tone(300, 0.3, 0.2); }
    } catch (e) { console.log("Voice guide stopped listening:", e); show("idle", "👆"); }
    finally { ears?.getTracks().forEach(x => x.stop()); busy = false; }
  }

  const touched = w.bvTouched = () => {
    sound.resume();
    if (box.dataset.state === "listening") finish = true;       // "I have finished"
    else if (box.dataset.state !== "thinking") { w.bvPlaying?.pause(); listen(); }
  };
  all.onclick = touched;
  if (!w.bvCatch) {
    w.bvCatch = true;
    // While the guide is on, a touch anywhere on the page is for the guide, so nothing is pressed by accident.
    for (const kind of ["pointerdown", "mousedown", "pointerup", "mouseup", "click"])
      document.addEventListener(kind, e => {
        if (!e.isTrusted || !document.querySelector(".bv-live") || e.target.closest(OWN)) return;
        e.stopImmediatePropagation();
        if (kind === "click") { e.preventDefault(); w.bvTouched(); }
      }, true);
  }
  show("speaking", "🔊");
  const next = () => { if (d.auto) listen(); else show("idle", "👆"); };
  // The greeting has just said "say your language", so listen at once instead of asking again.
  const asked = d.stage === "language" && w.bvAsked;
  w.bvAsked = false;
  if (d.sounds.length && !asked) playAll(d.sounds, next).started.catch(() => show("idle", "👆")); else next();
})();
</script>"""
