(function () {
  "use strict";
  var replayData = window.rsiReplayData;
  var playButton = document.getElementById("playButton");
  var speedSelect = document.getElementById("speedSelect");
  var yearSelect = document.getElementById("yearSelect");
  var scrubRange = document.getElementById("scrubRange");
  var statusLine = document.getElementById("statusLine");
  var canvas = document.getElementById("replayCanvas");
  var signalList = document.getElementById("signalList");
  if (!replayData || !canvas || !canvas.getContext) {
    statusLine.textContent = "Replay data unavailable. Summary statistics below still apply.";
    return;
  }
  var ctx = canvas.getContext("2d");
  var total = replayData.close.length;
  var cursor = total - 1;
  var rangeStart = 0;
  var rangeEnd = total - 1;
  var playing = false;
  var timer = null;
  var viewWindow = 720;

  function dateText(index) {
    var date = new Date(replayData.epochMinutes[index] * 60000);
    return date.toISOString().slice(0, 10) + " " + date.toISOString().slice(11, 16);
  }
  function yearOf(index) {
    return new Date(replayData.epochMinutes[index] * 60000).getUTCFullYear();
  }
  function signalName(code) {
    return code > 0 ? "SELL_CALL_SPREAD" : "SELL_PUT_SPREAD";
  }
  function visibleSignals() {
    return replayData.signals.filter(function (signal) {
      return signal[0] >= rangeStart && signal[0] <= rangeEnd;
    });
  }
  function renderSignalList() {
    signalList.innerHTML = "";
    visibleSignals().forEach(function (signal) {
      var item = document.createElement("li");
      var button = document.createElement("button");
      button.type = "button";
      button.className = signal[1] > 0 ? "call" : "put";
      button.textContent = dateText(signal[0]) + " " + signalName(signal[1]) +
        " close " + signal[4].toFixed(2) + " RSI " + signal[2].toFixed(2);
      button.addEventListener("click", function () {
        cursor = signal[0];
        scrubRange.value = String(cursor);
        draw();
      });
      item.appendChild(button);
      signalList.appendChild(item);
    });
  }
  function drawPanel(top, height, values, minValue, maxValue, color, start, end) {
    var width = canvas.width - 70;
    ctx.strokeStyle = "#334155";
    ctx.strokeRect(50, top, width, height);
    ctx.beginPath();
    var started = false;
    for (var i = start; i <= end; i += 1) {
      var value = values[i];
      if (value === null || value === undefined) { started = false; continue; }
      var x = 50 + width * (i - start) / Math.max(1, end - start);
      var y = top + height - height * (value - minValue) / (maxValue - minValue);
      if (!started) { ctx.moveTo(x, y); started = true; } else { ctx.lineTo(x, y); }
    }
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.6;
    ctx.stroke();
  }
  function draw() {
    var end = Math.min(cursor, rangeEnd);
    var start = Math.max(rangeStart, end - viewWindow + 1);
    ctx.fillStyle = "#020617";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    var minClose = Infinity;
    var maxClose = -Infinity;
    for (var i = start; i <= end; i += 1) {
      minClose = Math.min(minClose, replayData.close[i]);
      maxClose = Math.max(maxClose, replayData.close[i]);
    }
    var pad = Math.max(10, (maxClose - minClose) * 0.05);
    ctx.fillStyle = "#e2e8f0";
    ctx.font = "14px system-ui, sans-serif";
    ctx.fillText("NIFTY close", 50, 22);
    drawPanel(30, 230, replayData.close, minClose - pad, maxClose + pad, "#38bdf8", start, end);
    ctx.fillStyle = "#e2e8f0";
    ctx.fillText("RSI(35), SMA(35), thresholds 67 and 33", 50, 292);
    drawPanel(300, 220, replayData.rsi, 0, 100, "#facc15", start, end);
    drawPanel(300, 220, replayData.sma, 0, 100, "#c084fc", start, end);
    [67, 33].forEach(function (level) {
      var y = 300 + 220 - 220 * level / 100;
      ctx.strokeStyle = level > 50 ? "#f87171" : "#4ade80";
      ctx.setLineDash([6, 5]);
      ctx.beginPath();
      ctx.moveTo(50, y);
      ctx.lineTo(canvas.width - 20, y);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = "#e2e8f0";
      ctx.fillText(String(level), 24, y + 4);
    });
    replayData.signals.forEach(function (signal) {
      if (signal[0] < start || signal[0] > end) { return; }
      var x = 50 + (canvas.width - 70) * (signal[0] - start) / Math.max(1, end - start);
      var y = 300 + 220 - 220 * signal[2] / 100;
      ctx.fillStyle = signal[1] > 0 ? "#f87171" : "#4ade80";
      ctx.beginPath();
      ctx.arc(x, y, 4, 0, Math.PI * 2);
      ctx.fill();
    });
    var rsiText = replayData.rsi[cursor] === null ? "not defined yet" : replayData.rsi[cursor].toFixed(2);
    var smaText = replayData.sma[cursor] === null ? "not defined yet" : replayData.sma[cursor].toFixed(2);
    var seen = replayData.signals.filter(function (signal) { return signal[0] <= cursor; }).length;
    statusLine.textContent = dateText(cursor) + " candle " + (cursor + 1) + " of " + total +
      ", close " + replayData.close[cursor].toFixed(2) + ", RSI " + rsiText +
      ", SMA " + smaText + ", signals so far " + seen + " of " + replayData.signals.length + ".";
  }
  function stopPlaying() {
    playing = false;
    playButton.textContent = "Play";
    if (timer !== null) { clearInterval(timer); timer = null; }
  }
  function step() {
    cursor += Number(speedSelect.value);
    if (cursor >= rangeEnd) {
      cursor = rangeEnd;
      stopPlaying();
    }
    scrubRange.value = String(cursor);
    draw();
  }
  playButton.addEventListener("click", function () {
    if (playing) { stopPlaying(); return; }
    if (cursor >= rangeEnd) { cursor = rangeStart; }
    playing = true;
    playButton.textContent = "Pause";
    timer = setInterval(step, 50);
  });
  scrubRange.addEventListener("input", function () {
    stopPlaying();
    cursor = Number(scrubRange.value);
    draw();
  });
  speedSelect.addEventListener("change", function () {
    if (playing) { stopPlaying(); playButton.click(); }
  });
  yearSelect.addEventListener("change", function () {
    stopPlaying();
    if (yearSelect.value === "all") {
      rangeStart = 0;
      rangeEnd = total - 1;
    } else {
      var year = Number(yearSelect.value);
      rangeStart = replayData.epochMinutes.findIndex(function (_, index) { return yearOf(index) === year; });
      rangeEnd = rangeStart;
      while (rangeEnd + 1 < total && yearOf(rangeEnd + 1) === year) { rangeEnd += 1; }
    }
    cursor = rangeEnd;
    scrubRange.min = String(rangeStart);
    scrubRange.max = String(rangeEnd);
    scrubRange.value = String(cursor);
    renderSignalList();
    draw();
  });
  var years = [];
  for (var index = 0; index < total; index += 1) {
    var year = yearOf(index);
    if (years.indexOf(year) === -1) { years.push(year); }
  }
  years.forEach(function (year) {
    var option = document.createElement("option");
    option.value = String(year);
    option.textContent = String(year);
    yearSelect.appendChild(option);
  });
  scrubRange.max = String(total - 1);
  scrubRange.value = String(cursor);
  renderSignalList();
  draw();
})();
