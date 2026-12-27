"""Small browser scripts: the spoken welcome, and hands-free listening for people who cannot see or tap easily."""

WELCOME = """<div class="hear"><button type="button">🔊 LABEL</button></div><script>
(() => {
  const w = window, box = [...document.querySelectorAll(".hear")].pop(), button = box && box.querySelector("button");
  if (!button) return;
  w.bvHeard = w.bvHeard || {};
  if (w.bvVoice) w.bvVoice.pause();
  const voice = w.bvVoice = new Audio("data:audio/mpeg;base64,SOUND");
  const play = () => voice.play().then(() => { w.bvHeard["LANG"] = true; }).catch(() => {});
  button.onclick = () => { if (voice.paused) { voice.currentTime = 0; play(); } else voice.pause(); };
  // After the welcome, the whole screen becomes one button for 12 seconds: touch anywhere for the voice guide.
  voice.onended = () => {
    if (!box.isConnected || document.querySelector(".bv-offer")) return;
    const offer = document.createElement("div");
    offer.className = "bv-guide bv-offer";
    const part = (kind, name, words, into) => {  // no HTML text here: Streamlit drops scripts that contain it
      const e = document.createElement(kind);
      e.className = name; e.textContent = words; into.append(e);
      return e;
    };
    const all = part("button", "bv-all", "", offer);
    part("i", "", "🎧", all); part("b", "", GUIDE, all); part("button", "bv-stop", SCREEN, offer);
    const close = () => offer.remove();
    offer.querySelector(".bv-all").onclick = () => { close(); document.querySelector(".st-key-guide button")?.click(); };
    offer.querySelector(".bv-stop").onclick = close;
    document.body.append(offer);
    offer.querySelector(".bv-all").focus();
    setTimeout(close, 12000);
  };
  voice.onplay = voice.onpause = () => box.classList.toggle("on", !voice.paused);
  if (!w.bvHeard["LANG"]) play();
  // Stop talking when the person moves on.
  const gone = setInterval(() => { if (!box.isConnected) { voice.pause(); clearInterval(gone); } }, 300);
  if (w.bvListening) return;
  w.bvListening = true;
  document.addEventListener("pointerdown", e => {
    // Never record our own voice.
    if (e.target.closest('[data-testid="stAudioInput"]')) {
      w.bvVoice.pause();
      document.querySelectorAll("audio").forEach(a => a.pause());
    }
  }, true);
  // Sound was blocked until a first tap: use a tap on an empty part of the page.
  document.addEventListener("click", e => {
    if (!document.querySelector(".hear")
        || e.target.closest("button, a, input, summary, label, [role=combobox], [data-testid=stAudioInput]")) return;
    if (!Object.keys(w.bvHeard).length) w.bvVoice.play().then(() => { w.bvHeard.any = true; }).catch(() => {});
  });
})();
</script>"""

LISTEN = """<div class="listening"></div><script>
(() => {
  // The voice guide. The whole screen is one button, so nobody has to find anything:
  // speak -> beep -> listen until the person goes quiet -> soft ticks while working -> speak ...
  const w = window, d = DATA, wait = ms => new Promise(r => setTimeout(r, ms));
  if (w.bvTurn === d.turn && document.querySelector(".bv-live")) return;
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

  let box = document.querySelector(".bv-live");
  if (!box) {
    box = document.createElement("div");
    box.className = "bv-guide bv-live";
    const button = document.createElement("button"), stop = document.createElement("button");
    button.className = "bv-all"; stop.className = "bv-stop";  // no HTML text here: Streamlit drops scripts that contain it
    button.append(...["i", "b", "span"].map(x => document.createElement(x)));
    box.append(button, stop);
    document.body.append(box);
    const look = setInterval(() => {  // gone from the page: stop at once
      if (document.querySelector(".listening")) return;
      clearInterval(look); w.bvTurn = null; w.bvSay?.pause(); box.remove();
    }, 250);
  }
  const all = box.querySelector(".bv-all"), show = (state, icon) => {
    box.dataset.state = state;
    all.querySelector("i").textContent = icon;
    all.querySelector("b").textContent = d[state];
    all.setAttribute("aria-label", d[state]);
  };
  all.querySelector("span").textContent = d.words;
  box.querySelector(".bv-stop").textContent = d.stop;
  box.querySelector(".bv-stop").onclick = () => { w.bvSay?.pause(); document.querySelector(".st-key-guide_off button")?.click(); };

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

  w.bvSay?.pause();
  const voice = w.bvSay = d.sound ? new Audio("data:audio/mpeg;base64," + d.sound) : null;
  let said = false;
  const next = () => { if (said) return; said = true; if (d.auto) listen(); else show("idle", "👆"); };
  all.onclick = () => {
    sound.resume();
    if (box.dataset.state === "listening") finish = true;       // "I have finished"
    else if (box.dataset.state !== "thinking") { said = true; voice?.pause(); listen(); }
  };
  show("speaking", "🔊");
  if (voice) { voice.onended = next; voice.onerror = next; voice.play().catch(() => show("idle", "👆")); } else next();
})();
</script>"""
