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
  // For ten or so seconds after the welcome, a touch anywhere starts the voice guide.
  voice.onended = () => { w.bvGuideUntil = Date.now() + 15000; };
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
    if (Date.now() < (w.bvGuideUntil || 0)) document.querySelector(".st-key-guide button")?.click();
    else if (!Object.keys(w.bvHeard).length) w.bvVoice.play().then(() => { w.bvHeard.any = true; }).catch(() => {});
  });
})();
</script>"""

LISTEN = """<div class="listening"></div><script>
(() => {
  // Hands-free: wait for BloodVoice to finish speaking, beep, record, and stop when the person goes quiet.
  const w = window, me = w.bvTurn = "TURN", auto = AUTO, wait = ms => new Promise(r => setTimeout(r, ms));
  const current = () => w.bvTurn === me && document.querySelector(".listening");
  const mic = label => document.querySelector(
    `.st-key-bigmic [aria-label="${label}"], .st-key-smallmic [aria-label="${label}"]`);
  w.bvSound = w.bvSound || new (w.AudioContext || w.webkitAudioContext)();

  async function spoken() {
    for (let i = 0; i < 400 && current(); i++) {
      const a = document.querySelector('audio[data-testid="stAudio"]');
      if (a ? a.ended || a.error : i > 10) return true;
      if (a && a.paused && a.currentTime > 0.3) return false;  // the person stopped it
      if (a && a.paused && i > 30) return true;                // the phone blocked the sound
      await wait(100);
    }
    return false;
  }
  async function listen() {
    if (!current() || !mic("Record") || w.bvBusy) return;
    w.bvBusy = true;
    let stream;
    try {
      await w.bvSound.resume();
      const beep = w.bvSound.createOscillator(), low = w.bvSound.createGain();
      low.gain.value = 0.2; beep.frequency.value = 880;
      beep.connect(low).connect(w.bvSound.destination); beep.start(); beep.stop(w.bvSound.currentTime + 0.18);
      await wait(300);
      stream = await navigator.mediaDevices.getUserMedia({audio: true});
      const ear = w.bvSound.createAnalyser(), data = new Float32Array(1024);
      ear.fftSize = 1024; w.bvSound.createMediaStreamSource(stream).connect(ear);
      mic("Record")?.click();
      for (let i = 0; i < 100 && !mic("Stop recording"); i++) await wait(100);
      let room = 0.004, spoke = false, quiet = 0;
      for (let i = 0; i < 280 && current() && mic("Stop recording"); i++) {
        await wait(100);
        ear.getFloatTimeDomainData(data);
        const loud = Math.sqrt(data.reduce((sum, x) => sum + x * x, 0) / data.length);
        if (i < 4) room = Math.max(room, Math.min(loud, 0.02));
        if (loud > room * 2.5) { spoke = true; quiet = 0; } else quiet++;
        if (spoke ? quiet > 17 : i > 80) break;  // 1.8 s of quiet after speaking, or 8 s of nothing
      }
      mic("Stop recording")?.click();
    } catch (e) { console.log("Hands-free listening stopped:", e); }
    finally { stream?.getTracks().forEach(t => t.stop()); w.bvBusy = false; }
  }
  if (auto) spoken().then(ok => ok && listen());
  w.bvListen = listen;
  if (w.bvTouch) return;
  w.bvTouch = true;
  // Any touch on an empty part of the screen makes it listen (again).
  document.addEventListener("click", e => {
    if (document.querySelector(".listening") && !w.bvBusy
        && !e.target.closest("button, a, input, summary, label, audio, [role=combobox], [data-testid=stAudioInput]")) {
      document.querySelectorAll("audio").forEach(a => a.pause());
      w.bvListen();
    }
  });
})();
</script>"""
