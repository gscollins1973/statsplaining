/* Animated forest plot. Illustrative, simulated data; the pooled estimate is computed here
   (DerSimonian-Laird random effects on the log risk ratio), so the numbers always agree. */
(function () {
  var fig = document.getElementById("forest");
  if (!fig) return;
  var host = fig.querySelector(".plot");
  var summary = fig.querySelector(".summary");
  var data = [
    ["Study A", 2004, 0.62, 0.35, 1.10],
    ["Study B", 2007, 0.81, 0.58, 1.13],
    ["Study C", 2009, 0.55, 0.38, 0.80],
    ["Study D", 2012, 0.92, 0.70, 1.21],
    ["Study E", 2015, 0.70, 0.52, 0.94],
    ["Study F", 2018, 0.48, 0.22, 1.05],
    ["Study G", 2021, 0.77, 0.64, 0.93],
    ["Study H", 2023, 0.66, 0.45, 0.97]
  ];
  var Z = 1.96, ln = Math.log, ex = Math.exp;
  var st = data.map(function (d) {
    var y = ln(d[2]), se = (ln(d[4]) - ln(d[3])) / (2 * Z);
    return { name: d[0], year: d[1], rr: d[2], lo: d[3], hi: d[4], y: y, v: se * se };
  });
  var sw = 0, sw2 = 0, swy = 0;
  st.forEach(function (s) { s.w = 1 / s.v; sw += s.w; sw2 += s.w * s.w; swy += s.w * s.y; });
  var fe = swy / sw, Q = 0;
  st.forEach(function (s) { Q += s.w * Math.pow(s.y - fe, 2); });
  var df = st.length - 1, tau2 = Math.max(0, (Q - df) / (sw - sw2 / sw));
  var rw = 0, rwy = 0;
  st.forEach(function (s) { s.rw = 1 / (s.v + tau2); rw += s.rw; rwy += s.rw * s.y; });
  var mu = rwy / rw, semu = Math.sqrt(1 / rw);
  var pooled = { rr: ex(mu), lo: ex(mu - Z * semu), hi: ex(mu + Z * semu) };
  var I2 = Math.max(0, (Q - df) / Q) * 100;
  st.forEach(function (s) { s.pct = (100 * s.rw) / rw; });
  var wmax = Math.max.apply(null, st.map(function (s) { return s.pct; }));
  function f(x) { return x.toFixed(2); }
  function ci(r) { return f(r.rr) + " [" + f(r.lo) + ", " + f(r.hi) + "]"; }

  var text = "Pooled risk ratio " + f(pooled.rr) + " (95% CI " + f(pooled.lo) + " to " + f(pooled.hi) +
    "), I\u00b2 = " + Math.round(I2) + "%. Simulated data for illustration.";
  if (summary) summary.textContent = text;

  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var lastW = 0;

  function render(animate) {
    var W = Math.max(300, Math.floor(host.clientWidth));
    lastW = W;
    var compact = W < 560;
    var labW = compact ? 62 : 128, numW = compact ? 0 : 138, pad = 10;
    var x0 = labW + pad, x1 = W - numW - pad;
    var lo = ln(0.2), hi = ln(5);
    function X(v) { return x0 + ((ln(v) - lo) / (hi - lo)) * (x1 - x0); }
    var top = 30, rowH = compact ? 32 : 34, n = st.length;
    var yRows = top + 8, ySep = yRows + n * rowH + 6, yPool = ySep + 26, yAxis = yPool + 30;
    var H = yAxis + 46, s = "";
    var ticks = [0.2, 0.5, 1, 2, 5];
    s += '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' + text + '">';
    // grid + headers
    ticks.forEach(function (t) { s += '<line class="grid" x1="' + X(t) + '" x2="' + X(t) + '" y1="' + (yRows - 4) + '" y2="' + yAxis + '"/>'; });
    s += '<text class="head" x="0" y="18">' + (compact ? "Study" : "Study (year)") + "</text>";
    if (!compact) s += '<text class="head" x="' + W + '" y="18" text-anchor="end">Risk ratio [95% CI]</text>';
    s += '<line class="null" x1="' + X(1) + '" x2="' + X(1) + '" y1="' + (yRows - 8) + '" y2="' + yAxis + '"/>';
    // rows
    st.forEach(function (d, i) {
      var cy = yRows + i * rowH + rowH / 2;
      var side = 7 + 11 * Math.sqrt(d.pct / wmax);
      var xl = Math.max(X(d.lo), x0), xh = Math.min(X(d.hi), x1);
      s += '<g class="row" style="--i:' + i + '">';
      s += '<text class="lab" x="0" y="' + (cy + 4.5) + '">' + (compact ? d.name.replace("Study ", "") : d.name + " (" + d.year + ")") + "</text>";
      s += '<line class="ci" x1="' + xl + '" x2="' + xh + '" y1="' + cy + '" y2="' + cy + '"/>';
      s += '<line class="ci" x1="' + xl + '" x2="' + xl + '" y1="' + (cy - 4) + '" y2="' + (cy + 4) + '"/>';
      s += '<line class="ci" x1="' + xh + '" x2="' + xh + '" y1="' + (cy - 4) + '" y2="' + (cy + 4) + '"/>';
      s += '<rect class="sq" x="' + (X(d.rr) - side / 2) + '" y="' + (cy - side / 2) + '" width="' + side + '" height="' + side + '"/>';
      if (!compact) s += '<text class="num" x="' + W + '" y="' + (cy + 4.5) + '" text-anchor="end">' + ci(d) + "</text>";
      s += "</g>";
    });
    // pooled
    var pd = (n * 0.22 + 0.55).toFixed(2) + "s", cyP = yPool, h = 11;
    s += '<line class="sep" x1="0" x2="' + W + '" y1="' + ySep + '" y2="' + ySep + '"/>';
    s += '<g class="pooled" style="--pd:' + pd + '">';
    s += '<line class="pooledline" x1="' + X(pooled.rr) + '" x2="' + X(pooled.rr) + '" y1="' + (yRows - 4) + '" y2="' + (cyP - h) + '"/>';
    s += '<text x="0" y="' + (cyP + 4.5) + '" style="font-weight:600">' + (compact ? "Pooled" : "Pooled (random effects)") + "</text>";
    s += '<polygon class="diamond" points="' + [X(pooled.lo), cyP, X(pooled.rr), cyP - h, X(pooled.hi), cyP, X(pooled.rr), cyP + h].join(" ") + '"/>';
    if (!compact) s += '<text x="' + W + '" y="' + (cyP + 4.5) + '" text-anchor="end" style="font-weight:600">' + ci(pooled) + "</text>";
    s += "</g>";
    // axis
    s += '<g class="axis"><line x1="' + x0 + '" x2="' + x1 + '" y1="' + yAxis + '" y2="' + yAxis + '"/>';
    ticks.forEach(function (t) {
      s += '<line x1="' + X(t) + '" x2="' + X(t) + '" y1="' + yAxis + '" y2="' + (yAxis + 5) + '"/>';
      s += '<text x="' + X(t) + '" y="' + (yAxis + 19) + '" text-anchor="middle">' + t + "</text>";
    });
    s += "</g>";
    s += '<text class="dim" x="' + (X(1) - 8) + '" y="' + (yAxis + 38) + '" text-anchor="end">\u2190 Favours treatment</text>';
    s += '<text class="dim" x="' + (X(1) + 8) + '" y="' + (yAxis + 38) + '" text-anchor="start">Favours control \u2192</text>';
    s += "</svg>";
    fig.classList.remove("play");
    host.innerHTML = s;
    if (animate && !reduce) { void host.offsetWidth; fig.classList.add("play"); }
  }

  render(true);
  var btn = fig.querySelector("button.replay");
  if (btn) {
    if (reduce) btn.hidden = true;
    btn.addEventListener("click", function () { render(true); });
  }
  var t;
  window.addEventListener("resize", function () {
    clearTimeout(t);
    t = setTimeout(function () { if (Math.abs(host.clientWidth - lastW) > 8) render(false); }, 150);
  });
})();
