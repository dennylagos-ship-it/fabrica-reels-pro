(function () {
  const WORDS = window.WORDS || [];
  const TOTAL_DURATION = window.TOTAL_DURATION || 45;
  const CFG = window.REEL_CONFIG || {};

  const CHUNKS = [];
  let buf = [];
  for (let i = 0; i < WORDS.length; i++) {
    const w = WORDS[i];
    buf.push(w);
    const endsSentence = /[.?!,:]$/.test(w.word);
    if (buf.length >= 5 || (endsSentence && buf.length >= 2) || i === WORDS.length - 1) {
      CHUNKS.push({
        start: buf[0].start,
        end: i === WORDS.length - 1 ? TOTAL_DURATION : WORDS[i + 1].start,
        words: buf
      });
      buf = [];
    }
  }

  const canvas = document.getElementById("particles");
  const ctx = canvas ? canvas.getContext("2d") : null;
  const PARTS = Array.from({ length: 28 }, (_, i) => ({
    x: (i * 193) % 1080,
    y: (i * 317) % 1920,
    r: 1.5 + (i % 4),
    vy: 14 + (i % 5) * 8,
    alpha: 0.12 + (i % 5) * 0.05
  }));

  function clamp(v, min, max) { return Math.max(min, Math.min(max, v)); }
  function seg(t, start, dur) { return clamp((t - start) / dur, 0, 1); }

  function setPoint(id, t, trigger) {
    const el = document.getElementById(id);
    if (!el) return;
    const p = seg(t, trigger, 0.28);
    el.style.opacity = p.toFixed(3);
    el.style.transform = `translateY(${((1 - p) * 14).toFixed(1)}px)`;
  }

  function setCardState(el, active, start, end, t) {
    if (!el) return;
    if (!active) {
      el.style.opacity = "0";
      return;
    }
    const fIn = seg(t, start, 0.30);
    const fOut = t > end - 0.30 ? 1 - clamp((t - (end - 0.30)) / 0.30, 0, 1) : 1;
    el.style.opacity = (fIn * fOut).toFixed(3);
    el.style.transform = `scale(${(0.96 + 0.04 * fIn).toFixed(4)})`;
  }

  function renderFrame(t) {
    if (ctx) {
      ctx.clearRect(0, 0, 1080, 1920);
      for (const p of PARTS) {
        const y = (p.y - t * p.vy) % 1920;
        const py = y < 0 ? y + 1920 : y;
        ctx.fillStyle = `rgba(148, 163, 184, ${p.alpha})`;
        ctx.beginPath();
        ctx.arc(p.x, py, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    const pulse = 0.5 + 0.5 * Math.sin(t * 7.5);
    const redGlow = document.getElementById("red-glow");
    const greenGlow = document.getElementById("green-glow");
    const greenFrom = CFG.greenFrom != null ? CFG.greenFrom : TOTAL_DURATION * 0.7;

    if (redGlow && greenGlow) {
      if (t < greenFrom) {
        redGlow.style.opacity = (0.55 + 0.35 * pulse).toFixed(3);
        greenGlow.style.opacity = "0.08";
      } else {
        redGlow.style.opacity = "0.10";
        greenGlow.style.opacity = (0.48 + 0.25 * pulse).toFixed(3);
      }
    }

    const hookEnd = CFG.hookEnd || 5.5;
    const hookLayer = document.getElementById("hook-layer");
    if (hookLayer) {
      if (t < hookEnd) {
        const fadeOut = t > hookEnd - 0.34 ? 1 - clamp((t - (hookEnd - 0.34)) / 0.34, 0, 1) : 1;
        hookLayer.style.opacity = fadeOut.toFixed(3);
        hookLayer.style.transform = `scale(${(1 + 0.016 * t).toFixed(4)})`;
        const hookSub = document.getElementById("hook-sub");
        if (hookSub && CFG.hookSubAt != null) {
          hookSub.style.opacity = seg(t, CFG.hookSubAt, 0.35).toFixed(3);
        }
      } else {
        hookLayer.style.opacity = "0";
      }
    }

    const topHud = document.getElementById("top-hud");
    if (topHud) {
      if (t >= hookEnd) {
        const hp = seg(t, hookEnd, 0.32);
        topHud.style.opacity = hp.toFixed(3);
        topHud.style.transform = `translateY(${((1 - hp) * -12).toFixed(1)}px)`;
      } else {
        topHud.style.opacity = "0";
      }
    }

    if (CFG.introGate) {
      const gate = document.getElementById(CFG.introGate.id || "intro-gate");
      if (gate) {
        const { start, end } = CFG.introGate;
        if (t >= start && t < end) {
          const gpIn = seg(t, start, 0.30);
          const gpOut = t > end - 0.32 ? 1 - clamp((t - (end - 0.32)) / 0.32, 0, 1) : 1;
          gate.style.opacity = (gpIn * gpOut).toFixed(3);
          gate.style.transform = `scale(${(0.96 + 0.04 * gpIn).toFixed(4)})`;
        } else {
          gate.style.opacity = "0";
        }
      }
    }

    if (Array.isArray(CFG.cards)) {
      for (const card of CFG.cards) {
        if (card.barId) {
          const bar = document.getElementById(card.barId);
          if (bar) {
            bar.style.width = `${(clamp((t - card.start) / (card.end - card.start), 0, 1) * 100).toFixed(1)}%`;
          }
        }
        const el = document.getElementById(card.id);
        const active = t >= card.start && t < card.end;
        setCardState(el, active, card.start, card.end, t);
        if (active && Array.isArray(card.points)) {
          for (const [pid, trigger] of card.points) {
            setPoint(pid, t, trigger);
          }
        }
      }
    }

    if (CFG.summary) {
      const sumEl = document.getElementById(CFG.summary.id || "summary-card");
      if (sumEl) {
        if (t >= CFG.summary.start) {
          const sp = seg(t, CFG.summary.start, 0.35);
          sumEl.style.opacity = sp.toFixed(3);
          sumEl.style.transform = `scale(${(0.95 + 0.05 * sp).toFixed(4)})`;
          for (const [rid, trigger] of (CFG.summary.rows || [])) {
            const rp = seg(t, trigger, 0.30);
            const rEl = document.getElementById(rid);
            if (rEl) {
              rEl.style.opacity = rp.toFixed(3);
              rEl.style.transform = `translateY(${((1 - rp) * 14).toFixed(1)}px)`;
            }
          }
        } else {
          sumEl.style.opacity = "0";
        }
      }
    }

    if (typeof CFG.onFrame === "function") {
      CFG.onFrame(t, { pulse, clamp, seg });
    }

    const subBox = document.getElementById("subtitle-box");
    if (subBox) {
      const activeChunk = CHUNKS.find((c) => t >= c.start && t < c.end);
      if (activeChunk) {
        subBox.style.display = "flex";
        subBox.innerHTML = activeChunk.words
          .map((w) => {
            const isAct = t >= w.start && t <= w.end + 0.08;
            return `<span class="sub-word${isAct ? " active" : ""}">${w.word}</span>`;
          })
          .join("");
      } else {
        subBox.style.display = "none";
        subBox.innerHTML = "";
      }
    }

    const cta = document.getElementById("cta-banner");
    const ctaStart = CFG.ctaStart != null ? CFG.ctaStart : Math.max(0, TOTAL_DURATION - 4.3);
    if (cta) {
      if (t >= ctaStart) {
        const cp = seg(t, ctaStart, 0.35);
        cta.style.opacity = cp.toFixed(3);
        cta.style.transform = `translateY(${((1 - cp) * 14).toFixed(1)}px)`;
      } else {
        cta.style.opacity = "0";
      }
    }
  }

  let currentTime = 0;
  let isPaused = true;

  window.__timelines = window.__timelines || {};
  const api = {
    duration: () => TOTAL_DURATION,
    totalDuration: () => TOTAL_DURATION,
    time: (v) => {
      if (v === undefined) return currentTime;
      currentTime = clamp(v, 0, TOTAL_DURATION);
      renderFrame(currentTime);
      return api;
    },
    totalTime: (v) => {
      if (v === undefined) return currentTime;
      currentTime = clamp(v, 0, TOTAL_DURATION);
      renderFrame(currentTime);
      return api;
    },
    seek: (v) => {
      currentTime = clamp(v, 0, TOTAL_DURATION);
      renderFrame(currentTime);
      return api;
    },
    progress: (p) => {
      if (p === undefined) return currentTime / TOTAL_DURATION;
      currentTime = clamp(p, 0, 1) * TOTAL_DURATION;
      renderFrame(currentTime);
      return api;
    },
    pause: () => { isPaused = true; return api; },
    paused: () => isPaused,
    play: () => { isPaused = false; return api; },
    getChildren: () => [],
    globalTime: (v) => (v !== undefined ? v : currentTime)
  };
  window.__timelines["root"] = api;

  renderFrame(0);
})();
