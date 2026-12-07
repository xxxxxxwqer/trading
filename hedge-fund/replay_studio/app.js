/* Automated Hedge Fund — Multi-Asset Replay Studio (Auto Pod + Manual FX Replay)
 * Powered by TradingView Lightweight Charts (local vendor bundle) + real Yahoo OHLCV data.
 */
(function () {
  "use strict";

  const BUNDLE = window.REPLAY_BUNDLE;
  if (!BUNDLE || !BUNDLE.dates || !BUNDLE.bars) {
    document.body.innerHTML = "<div style='padding:32px;color:#f87171;font-family:sans-serif'>Error: data/replay_bundle.js not loaded. Run build_replay_data.py first.</div>";
    return;
  }

  const DATES = BUNDLE.dates;
  const N = DATES.length;
  const ASSETS_MAP = Object.fromEntries(BUNDLE.assets.map((a) => [a.id, a]));

  // Application State
  const state = {
    mode: "auto", // "auto" | "manual"
    assetId: "SPY",
    strategyId: "cio_multi_pod",
    startIdx: 120,
    curIdx: 240,
    playing: false,
    timerId: null,
    showSma: true,
    // Precomputed per-asset arrays
    candles: [],
    sma20: [],
    sma50: [],
    atr14: [],
    // Manual FX Replay account state
    manual: {
      startBalance: 10000,
      balance: 10000,
      peak: 10000,
      mdd: 0,
      openPos: null, // { side: "LONG"|"SHORT", entryDate, entryPx, qty, riskAmt, sl, tp, initialRiskDist }
      trades: [],
      markers: [],
      eqHistory: [], // [{time, value}]
    },
  };

  // DOM References
  const el = {
    btnModeAuto: document.getElementById("btnModeAuto"),
    btnModeManual: document.getElementById("btnModeManual"),
    assetSelect: document.getElementById("assetSelect"),
    strategySelect: document.getElementById("strategySelect"),
    chkSma: document.getElementById("chkSma"),
    btnReset: document.getElementById("btnReset"),
    btnPlay: document.getElementById("btnPlay"),
    btnStep1: document.getElementById("btnStep1"),
    btnStep5: document.getElementById("btnStep5"),
    speedSelect: document.getElementById("speedSelect"),
    dateSlider: document.getElementById("dateSlider"),
    lblDate: document.getElementById("lblDate"),
    lblBarCount: document.getElementById("lblBarCount"),
    hdrAsset: document.getElementById("hdrAsset"),
    hdrO: document.getElementById("hdrO"),
    hdrH: document.getElementById("hdrH"),
    hdrL: document.getElementById("hdrL"),
    hdrC: document.getElementById("hdrC"),
    hdrChg: document.getElementById("hdrChg"),
    hdrAtr: document.getElementById("hdrAtr"),
    eqChartTitle: document.getElementById("eqChartTitle"),
    eqChartLegend: document.getElementById("eqChartLegend"),
    sidebarModeTitle: document.getElementById("sidebarModeTitle"),
    regimePill: document.getElementById("regimePill"),
    kpiEq: document.getElementById("kpiEq"),
    kpiRet: document.getElementById("kpiRet"),
    kpiMdd: document.getElementById("kpiMdd"),
    kpi4Label: document.getElementById("kpi4Label"),
    kpi4Val: document.getElementById("kpi4Val"),
    autoPanel: document.getElementById("autoPanel"),
    manualPanel: document.getElementById("manualPanel"),
    fullStatsLine: document.getElementById("fullStatsLine"),
    allocationBars: document.getElementById("allocationBars"),
    manualCostLbl: document.getElementById("manualCostLbl"),
    manRisk: document.getElementById("manRisk"),
    manSlAtr: document.getElementById("manSlAtr"),
    manTpR: document.getElementById("manTpR"),
    btnBuy: document.getElementById("btnBuy"),
    btnSell: document.getElementById("btnSell"),
    btnClosePos: document.getElementById("btnClosePos"),
    btnMoveBE: document.getElementById("btnMoveBE"),
    openPosBox: document.getElementById("openPosBox"),
    manualAnalytics: document.getElementById("manualAnalytics"),
    btnExportCsv: document.getElementById("btnExportCsv"),
    journalTitle: document.getElementById("journalTitle"),
    journalCount: document.getElementById("journalCount"),
    journalBody: document.getElementById("journalBody"),
  };

  // Chart Instances (TradingView Lightweight Charts)
  let mainChart, candleSeries, sma20Series, sma50Series;
  let eqChart, stratEqSeries, benchEqSeries;
  let priceLines = { entry: null, sl: null, tp: null };

  function initCharts() {
    const commonOpts = {
      layout: {
        background: { color: "#0a0e17" },
        textColor: "#94a3b8",
        fontSize: 11,
      },
      grid: {
        vertLines: { color: "rgba(31, 43, 66, 0.5)" },
        horzLines: { color: "rgba(31, 43, 66, 0.5)" },
      },
      crosshair: { mode: LightweightCharts.CrosshairMode.Normal },
      timeScale: { borderColor: "#1f2b42", timeVisible: false },
      rightPriceScale: { borderColor: "#1f2b42" },
    };

    const cBox = document.getElementById("candleChart");
    mainChart = LightweightCharts.createChart(cBox, {
      ...commonOpts,
      width: cBox.clientWidth,
      height: cBox.clientHeight,
    });
    candleSeries = mainChart.addCandlestickSeries({
      upColor: "#10b981",
      downColor: "#ef4444",
      borderUpColor: "#10b981",
      borderDownColor: "#ef4444",
      wickUpColor: "#10b981",
      wickDownColor: "#ef4444",
    });
    sma20Series = mainChart.addLineSeries({
      color: "#38bdf8",
      lineWidth: 1.5,
      priceLineVisible: false,
      lastValueVisible: false,
    });
    sma50Series = mainChart.addLineSeries({
      color: "#f59e0b",
      lineWidth: 1.5,
      priceLineVisible: false,
      lastValueVisible: false,
    });

    const eBox = document.getElementById("equityChart");
    eqChart = LightweightCharts.createChart(eBox, {
      ...commonOpts,
      width: eBox.clientWidth,
      height: eBox.clientHeight,
    });
    stratEqSeries = eqChart.addAreaSeries({
      lineColor: "#38bdf8",
      topColor: "rgba(56, 189, 248, 0.28)",
      bottomColor: "rgba(56, 189, 248, 0.02)",
      lineWidth: 2,
    });
    benchEqSeries = eqChart.addLineSeries({
      color: "rgba(148, 163, 184, 0.65)",
      lineWidth: 1.5,
      lineStyle: LightweightCharts.LineStyle.Dashed,
      priceLineVisible: false,
    });

    const ro = new ResizeObserver(() => {
      mainChart.applyOptions({ width: cBox.clientWidth, height: cBox.clientHeight });
      eqChart.applyOptions({ width: eBox.clientWidth, height: eBox.clientHeight });
    });
    ro.observe(cBox);
    ro.observe(eBox);
  }

  function populateDropdowns() {
    const groups = { ETF: "US ETF Core", FX: "FX Majors", FUT: "US Futures" };
    el.assetSelect.innerHTML = "";
    for (const [cls, label] of Object.entries(groups)) {
      const og = document.createElement("optgroup");
      og.label = label;
      BUNDLE.assets
        .filter((a) => a.cls === cls)
        .forEach((a) => {
          const opt = document.createElement("option");
          opt.value = a.id;
          opt.textContent = `${a.id} — ${a.name}`;
          og.appendChild(opt);
        });
      el.assetSelect.appendChild(og);
    }
    el.assetSelect.value = state.assetId;

    el.strategySelect.innerHTML = "";
    for (const [sid, sObj] of Object.entries(BUNDLE.strategies)) {
      const opt = document.createElement("option");
      opt.value = sid;
      opt.textContent = sObj.label;
      el.strategySelect.appendChild(opt);
    }
    el.strategySelect.value = state.strategyId;
  }

  function fmtPx(px, assetId) {
    const dig = (ASSETS_MAP[assetId || state.assetId] || { digits: 2 }).digits;
    return Number(px).toFixed(dig);
  }

  function fmtUsd(v) {
    return "$" + Math.round(v).toLocaleString("en-US");
  }

  function computeAssetSeries(assetId) {
    const raw = BUNDLE.bars[assetId];
    const candles = [];
    const sma20 = [];
    const sma50 = [];
    const atr14 = new Array(N).fill(null);

    let sum20 = 0, sum50 = 0;
    const closes = new Array(N).fill(null);
    const trs = new Array(N).fill(null);

    for (let i = 0; i < N; i++) {
      const row = raw[i];
      if (!row) {
        candles.push(null);
        continue;
      }
      const [o, h, l, c] = row;
      closes[i] = c;
      candles.push({ time: DATES[i], open: o, high: h, low: l, close: c });

      if (i > 0 && closes[i - 1] !== null) {
        trs[i] = Math.max(h - l, Math.abs(h - closes[i - 1]), Math.abs(l - closes[i - 1]));
      }
      if (i >= 14 && trs[i - 13] !== null) {
        let s = 0, cnt = 0;
        for (let k = i - 13; k <= i; k++) {
          if (trs[k] !== null) { s += trs[k]; cnt++; }
        }
        if (cnt > 0) atr14[i] = s / cnt;
      }
      // Simple moving averages
      if (i >= 19) {
        let s = 0, ok = true;
        for (let k = i - 19; k <= i; k++) {
          if (closes[k] === null) { ok = false; break; }
          s += closes[k];
        }
        if (ok) sma20.push({ idx: i, time: DATES[i], value: s / 20 });
      }
      if (i >= 49) {
        let s = 0, ok = true;
        for (let k = i - 49; k <= i; k++) {
          if (closes[k] === null) { ok = false; break; }
          s += closes[k];
        }
        if (ok) sma50.push({ idx: i, time: DATES[i], value: s / 50 });
      }
    }

    state.candles = candles;
    state.sma20 = sma20;
    state.sma50 = sma50;
    state.atr14 = atr14;

    // Ensure startIdx has valid bars (e.g., UUP starts 2007)
    const firstValid = candles.findIndex((x) => x !== null);
    el.dateSlider.min = String(Math.max(60, firstValid + 60));
    el.dateSlider.max = String(N - 1);
    if (state.curIdx < Math.max(60, firstValid + 60)) {
      state.startIdx = Math.max(60, firstValid + 60);
      state.curIdx = Math.min(N - 1, state.startIdx + 90);
    }

    // Precision format on main chart
    const dig = ASSETS_MAP[assetId].digits;
    candleSeries.applyOptions({
      priceFormat: { type: "price", precision: dig, minMove: Math.pow(10, -dig) },
    });
  }

  function clearManualPriceLines() {
    for (const k of ["entry", "sl", "tp"]) {
      if (priceLines[k]) {
        candleSeries.removePriceLine(priceLines[k]);
        priceLines[k] = null;
      }
    }
  }

  function syncManualPriceLines() {
    clearManualPriceLines();
    const pos = state.manual.openPos;
    if (state.mode !== "manual" || !pos) return;
    priceLines.entry = candleSeries.createPriceLine({
      price: pos.entryPx,
      color: "#38bdf8",
      lineWidth: 1,
      lineStyle: LightweightCharts.LineStyle.Dashed,
      axisLabelVisible: true,
      title: `${pos.side} ENTRY`,
    });
    if (pos.sl) {
      priceLines.sl = candleSeries.createPriceLine({
        price: pos.sl,
        color: "#ef4444",
        lineWidth: 2,
        lineStyle: LightweightCharts.LineStyle.Solid,
        axisLabelVisible: true,
        title: "SL",
      });
    }
    if (pos.tp) {
      priceLines.tp = candleSeries.createPriceLine({
        price: pos.tp,
        color: "#10b981",
        lineWidth: 2,
        lineStyle: LightweightCharts.LineStyle.Solid,
        axisLabelVisible: true,
        title: "TP",
      });
    }
  }

  function resetManualSession(atIdx) {
    clearManualPriceLines();
    state.manual = {
      startBalance: 10000,
      balance: 10000,
      peak: 10000,
      mdd: 0,
      openPos: null,
      trades: [],
      markers: [],
      eqHistory: [{ time: DATES[atIdx], value: 10000 }],
    };
  }

  function manualCostRate() {
    const a = ASSETS_MAP[state.assetId];
    return ((a.spread_bps || 2) + (a.slip_bps || 2)) * 1e-4;
  }

  function openManualTrade(side) {
    if (state.mode !== "manual" || state.manual.openPos) return;
    const bar = state.candles[state.curIdx];
    const atr = state.atr14[state.curIdx];
    if (!bar || !atr || atr <= 0) return;

    const cost = manualCostRate();
    const entryPx = side === "LONG" ? bar.close * (1 + cost) : bar.close * (1 - cost);
    const riskPct = parseFloat(el.manRisk.value);
    const slMult = parseFloat(el.manSlAtr.value);
    const tpR = parseFloat(el.manTpR.value);

    const riskDist = atr * slMult;
    const sl = side === "LONG" ? entryPx - riskDist : entryPx + riskDist;
    const tp = tpR > 0 ? (side === "LONG" ? entryPx + riskDist * tpR : entryPx - riskDist * tpR) : null;

    const riskAmt = state.manual.balance * riskPct;
    const qty = riskAmt / Math.max(riskDist, 1e-8);

    state.manual.openPos = {
      side,
      entryDate: bar.time,
      entryPx,
      qty,
      riskAmt,
      sl,
      tp,
      initialRiskDist: riskDist,
    };
    state.manual.markers.push({
      time: bar.time,
      position: side === "LONG" ? "belowBar" : "aboveBar",
      color: side === "LONG" ? "#10b981" : "#ef4444",
      shape: side === "LONG" ? "arrowUp" : "arrowDown",
      text: `${side} @${fmtPx(entryPx)}`,
    });
    syncManualPriceLines();
    renderAll(false);
  }

  function closeManualPosition(exitPx, reasonTag, barDate) {
    const pos = state.manual.openPos;
    if (!pos) return;
    const cost = manualCostRate();
    const fillPx = pos.side === "LONG" ? exitPx * (1 - cost) : exitPx * (1 + cost);
    const diff = pos.side === "LONG" ? fillPx - pos.entryPx : pos.entryPx - fillPx;
    const pnl = diff * pos.qty;
    const rMult = diff / Math.max(pos.initialRiskDist, 1e-8);

    state.manual.balance += pnl;
    if (state.manual.balance > state.manual.peak) state.manual.peak = state.manual.balance;
    const dd = (state.manual.balance / state.manual.peak - 1) * 100;
    if (dd < state.manual.mdd) state.manual.mdd = dd;

    state.manual.trades.unshift({
      date: barDate,
      side: pos.side,
      entryPx: pos.entryPx,
      exitPx: fillPx,
      pnl,
      rMult,
      reason: reasonTag,
    });
    state.manual.markers.push({
      time: barDate,
      position: pos.side === "LONG" ? "aboveBar" : "belowBar",
      color: pnl >= 0 ? "#34d399" : "#f87171",
      shape: "circle",
      text: `${reasonTag} (${rMult >= 0 ? "+" : ""}${rMult.toFixed(1)}R)`,
    });
    state.manual.openPos = null;
    clearManualPriceLines();
  }

  function upsertManualEq(barTime, val) {
    const rounded = Math.round(val * 100) / 100;
    const hist = state.manual.eqHistory;
    if (hist.length > 0 && hist[hist.length - 1].time === barTime) {
      hist[hist.length - 1].value = rounded;
    } else {
      hist.push({ time: barTime, value: rounded });
    }
  }

  function processManualBar(idx) {
    const bar = state.candles[idx];
    if (!bar) return;
    const pos = state.manual.openPos;
    if (pos) {
      // Conservative intrabar check: SL checked first if both SL & TP lie inside bar's High-Low range
      if (pos.side === "LONG") {
        if (pos.sl && bar.low <= pos.sl) {
          closeManualPosition(Math.min(bar.open, pos.sl), "SL", bar.time);
        } else if (pos.tp && bar.high >= pos.tp) {
          closeManualPosition(Math.max(bar.open, pos.tp), "TP", bar.time);
        }
      } else {
        if (pos.sl && bar.high >= pos.sl) {
          closeManualPosition(Math.max(bar.open, pos.sl), "SL", bar.time);
        } else if (pos.tp && bar.low <= pos.tp) {
          closeManualPosition(Math.min(bar.open, pos.tp), "TP", bar.time);
        }
      }
    }
    // Mark-to-market equity for bottom chart
    let mtm = state.manual.balance;
    if (state.manual.openPos) {
      const p = state.manual.openPos;
      const u = (p.side === "LONG" ? bar.close - p.entryPx : p.entryPx - bar.close) * p.qty;
      mtm += u;
    }
    if (mtm > state.manual.peak) state.manual.peak = mtm;
    const dd = (mtm / state.manual.peak - 1) * 100;
    if (dd < state.manual.mdd) state.manual.mdd = dd;
    upsertManualEq(bar.time, mtm);
  }

  function stepBars(delta) {
    const target = Math.min(N - 1, state.curIdx + delta);
    if (target <= state.curIdx) {
      stopPlayback();
      return;
    }
    for (let i = state.curIdx + 1; i <= target; i++) {
      state.curIdx = i;
      if (state.mode === "manual") {
        processManualBar(i);
      }
    }
    renderAll(false);
    if (state.curIdx >= N - 1) stopPlayback();
  }

  function startPlayback() {
    if (state.playing) return;
    if (state.curIdx >= N - 1) return;
    state.playing = true;
    el.btnPlay.textContent = "Pause";
    const ms = parseInt(el.speedSelect.value, 10) || 160;
    state.timerId = setInterval(() => stepBars(1), ms);
  }

  function stopPlayback() {
    state.playing = false;
    el.btnPlay.textContent = "Play";
    if (state.timerId) {
      clearInterval(state.timerId);
      state.timerId = null;
    }
  }

  function jumpToDate(dateStr) {
    stopPlayback();
    let idx = DATES.findIndex((d) => d >= dateStr);
    const minIdx = parseInt(el.dateSlider.min, 10) || 60;
    if (idx < minIdx) idx = minIdx;
    if (idx < 0) idx = N - 1;
    state.startIdx = idx;
    state.curIdx = idx;
    if (state.mode === "manual") {
      resetManualSession(idx);
    }
    renderAll(true);
  }

  function renderAll(fitContent) {
    const idx = state.curIdx;
    const curDate = DATES[idx];
    const bar = state.candles[idx];

    el.lblDate.textContent = curDate;
    el.dateSlider.value = String(idx);
    el.lblBarCount.textContent = `${idx + 1} / ${N}`;

    // 1. Update Main Candlestick Chart (STRICTLY <= curIdx -> ZERO FUTURE PEEK!)
    const visibleCandles = [];
    for (let i = 0; i <= idx; i++) {
      if (state.candles[i]) visibleCandles.push(state.candles[i]);
    }
    candleSeries.setData(visibleCandles);

    if (state.showSma) {
      sma20Series.setData(state.sma20.filter((x) => x.idx <= idx).map((x) => ({ time: x.time, value: x.value })));
      sma50Series.setData(state.sma50.filter((x) => x.idx <= idx).map((x) => ({ time: x.time, value: x.value })));
    } else {
      sma20Series.setData([]);
      sma50Series.setData([]);
    }

    // OHLC Header
    el.hdrAsset.textContent = `${state.assetId} (${ASSETS_MAP[state.assetId].cls})`;
    if (bar) {
      el.hdrO.textContent = fmtPx(bar.open);
      el.hdrH.textContent = fmtPx(bar.high);
      el.hdrL.textContent = fmtPx(bar.low);
      el.hdrC.textContent = fmtPx(bar.close);
      const prevBar = idx > 0 ? state.candles[idx - 1] : null;
      const pct = prevBar && prevBar.close > 0 ? ((bar.close / prevBar.close) - 1) * 100 : 0;
      el.hdrChg.textContent = `${pct >= 0 ? "+" : ""}${pct.toFixed(2)}%`;
      el.hdrChg.className = pct >= 0 ? "pos" : "neg";
      el.hdrAtr.textContent = state.atr14[idx] ? fmtPx(state.atr14[idx]) : "-";
    }

    // 2. Mode-Specific Markers, Equity Curve & Sidebar
    const strat = BUNDLE.strategies[state.strategyId];
    const reg = strat.regime[idx] || "MID_NEUTRAL";
    el.regimePill.textContent = reg;
    el.regimePill.className = `regime-pill regime-${reg}`;

    if (state.mode === "auto") {
      renderAutoMode(strat, idx, curDate);
    } else {
      renderManualMode(idx, curDate, bar);
    }

    if (fitContent) {
      // Focus cleanly on the last ~110 bars up to curIdx so candles are readable like FX Replay!
      const fromIdx = Math.max(0, visibleCandles.length - 110);
      if (visibleCandles.length > 5) {
        mainChart.timeScale().setVisibleLogicalRange({ from: fromIdx, to: visibleCandles.length + 6 });
      }
      eqChart.timeScale().fitContent();
    }
  }

  function renderAutoMode(strat, idx, curDate) {
    // Markers on current asset up to curDate
    const rawM = (strat.markers[state.assetId] || []).filter((m) => m.t <= curDate);
    const chartMarkers = rawM.map((m) => {
      const isBuy = m.a === "LONG" || m.a === "ADD";
      const isShort = m.a === "SHORT";
      return {
        time: m.t,
        position: isBuy ? "belowBar" : "aboveBar",
        color: isBuy ? "#10b981" : isShort ? "#ef4444" : "#94a3b8",
        shape: isBuy ? "arrowUp" : isShort ? "arrowDown" : "circle",
        text: `${m.a} ${m.w}%`,
      };
    });
    candleSeries.setMarkers(chartMarkers);

    // Synchronized Equity Curve rebased to $10,000 at startIdx (so jumping to 2008/2020/2022 shows clean PnL from that date!)
    const sIdx = Math.min(state.startIdx, idx);
    const baseEq = strat.eq[sIdx] || 10000;
    const baseSpy = BUNDLE.spy_eq[sIdx] || 10000;
    const eqData = [];
    const spyData = [];
    let localPeak = 10000;
    let localMdd = 0;

    for (let i = sIdx; i <= idx; i++) {
      const v = (strat.eq[i] / baseEq) * 10000;
      const sv = (BUNDLE.spy_eq[i] / baseSpy) * 10000;
      if (v > localPeak) localPeak = v;
      const dd = (v / localPeak - 1) * 100;
      if (dd < localMdd) localMdd = dd;
      eqData.push({ time: DATES[i], value: Math.round(v * 100) / 100 });
      spyData.push({ time: DATES[i], value: Math.round(sv * 100) / 100 });
    }
    stratEqSeries.setData(eqData);
    benchEqSeries.setData(spyData);

    const curEq = eqData[eqData.length - 1].value;
    const curSpy = spyData[spyData.length - 1].value;
    const retPct = (curEq / 10000 - 1) * 100;
    const spyRetPct = (curSpy / 10000 - 1) * 100;

    el.eqChartTitle.textContent = `Rebased From ${DATES[sIdx]} ($10,000) — Strategy vs SPY`;
    el.eqChartLegend.innerHTML = `<span style="color:#38bdf8">Fund ${retPct >= 0 ? "+" : ""}${retPct.toFixed(1)}%</span> | <span style="color:#94a3b8">SPY ${spyRetPct >= 0 ? "+" : ""}${spyRetPct.toFixed(1)}%</span>`;

    // KPIs
    el.kpiEq.textContent = fmtUsd(curEq);
    el.kpiRet.textContent = `${retPct >= 0 ? "+" : ""}${retPct.toFixed(1)}%`;
    el.kpiRet.className = `kpi-val ${retPct >= 0 ? "pos" : "neg"}`;
    el.kpiMdd.textContent = `${localMdd.toFixed(1)}%`;
    el.kpi4Label.textContent = "Gross Exposure";
    el.kpi4Val.textContent = `${strat.gross[idx].toFixed(1)}%`;

    // Full 22-year verified summary
    const st = strat.stats;
    el.fullStatsLine.innerHTML =
      `CAGR: <strong style="color:#e5ecf6">${st.cagr_pct >= 0 ? "+" : ""}${st.cagr_pct}%</strong> | ` +
      `Sharpe: <strong style="color:#38bdf8">${st.sharpe}</strong> | ` +
      `22y MDD: <strong style="color:#f87171">${st.mdd_pct}%</strong><br>` +
      `Vol: ${st.ann_vol_pct}% | Turnover: ${st.turnover_x}x/yr | End: ${fmtUsd(st.end_eq)}`;

    // Current Netted Allocation Bars (nearest snapshot <= curDate)
    const snapDates = Object.keys(strat.weights_snap);
    let activeSnap = {};
    for (let k = snapDates.length - 1; k >= 0; k--) {
      if (snapDates[k] <= curDate) {
        activeSnap = strat.weights_snap[snapDates[k]];
        break;
      }
    }
    const entries = Object.entries(activeSnap);
    if (!entries.length) {
      el.allocationBars.innerHTML = `<div style="color:var(--muted); font-size:11px;">100% Cash / No active weights</div>`;
    } else {
      el.allocationBars.innerHTML = entries
        .map(([sym, w]) => {
          const pct = Math.min(100, Math.abs(w) * 2.4);
          const fillCls = w >= 0 ? "weight-fill-long" : "weight-fill-short";
          return `<div class="weight-row mono">
            <strong style="color:${sym === state.assetId ? "#38bdf8" : "#e5ecf6"}">${sym}</strong>
            <div class="weight-track"><div class="${fillCls}" style="width:${pct}%"></div></div>
            <span style="text-align:right; color:${w >= 0 ? "#34d399" : "#f87171"}">${w >= 0 ? "+" : ""}${w.toFixed(1)}%</span>
          </div>`;
        })
        .join("");
    }

    // Trade Journal (recent 80 events for current asset)
    const recent = rawM.slice(-80).reverse();
    el.journalTitle.textContent = `${state.assetId} Signal Journal`;
    el.journalCount.textContent = String(rawM.length);
    el.journalBody.innerHTML = recent.length
      ? recent
          .map(
            (m) => `<tr>
              <td>${m.t}</td>
              <td><span class="tag tag-${m.a}">${m.a}</span></td>
              <td>${fmtPx(m.p)}</td>
              <td style="color:var(--muted)">${m.w}% · ${m.r}</td>
            </tr>`
          )
          .join("")
      : `<tr><td colspan="4" style="color:var(--muted); text-align:center; padding:12px;">No signals on ${state.assetId} yet</td></tr>`;
  }

  function renderManualMode(idx, curDate, bar) {
    candleSeries.setMarkers(state.manual.markers);
    syncManualPriceLines();

    const a = ASSETS_MAP[state.assetId];
    el.manualCostLbl.textContent = `Cost: ${((a.spread_bps || 2) + (a.slip_bps || 2)).toFixed(1)}bp`;

    // Live equity & unrealized PnL
    const pos = state.manual.openPos;
    let uPnl = 0;
    let uR = 0;
    if (pos && bar) {
      const diff = pos.side === "LONG" ? bar.close - pos.entryPx : pos.entryPx - bar.close;
      uPnl = diff * pos.qty;
      uR = diff / Math.max(pos.initialRiskDist, 1e-8);
    }
    const mtm = state.manual.balance + uPnl;
    const retPct = (mtm / state.manual.startBalance - 1) * 100;

    el.kpiEq.textContent = fmtUsd(mtm);
    el.kpiRet.textContent = `${retPct >= 0 ? "+" : ""}${retPct.toFixed(1)}%`;
    el.kpiRet.className = `kpi-val ${retPct >= 0 ? "pos" : "neg"}`;
    el.kpiMdd.textContent = `${state.manual.mdd.toFixed(1)}%`;
    el.kpi4Label.textContent = "Unrealized PnL";
    el.kpi4Val.textContent = `${uPnl >= 0 ? "+" : ""}${fmtUsd(uPnl)}`;
    el.kpi4Val.className = `kpi-val ${uPnl >= 0 ? "pos" : "neg"}`;

    el.btnBuy.disabled = Boolean(pos);
    el.btnSell.disabled = Boolean(pos);
    el.btnClosePos.disabled = !pos;
    el.btnMoveBE.disabled = !pos;

    if (pos) {
      el.openPosBox.innerHTML =
        `<span class="tag tag-${pos.side}">${pos.side}</span> Entry <strong>${fmtPx(pos.entryPx)}</strong> (${pos.entryDate})<br>` +
        `SL: <span class="neg">${pos.sl ? fmtPx(pos.sl) : "-"}</span> | TP: <span class="pos">${pos.tp ? fmtPx(pos.tp) : "Open"}</span><br>` +
        `Live: <strong class="${uPnl >= 0 ? "pos" : "neg"}">${uPnl >= 0 ? "+" : ""}${fmtUsd(uPnl)} (${uR >= 0 ? "+" : ""}${uR.toFixed(2)}R)</strong>`;
    } else {
      el.openPosBox.innerHTML = `<span style="color:var(--muted)">Flat. Use BUY / SELL to enter at close (${bar ? fmtPx(bar.close) : "-"}).</span>`;
    }

    // Equity chart
    stratEqSeries.setData(state.manual.eqHistory);
    benchEqSeries.setData(
      state.manual.eqHistory.map((pt) => ({ time: pt.time, value: state.manual.startBalance }))
    );
    el.eqChartTitle.textContent = `Manual FX Replay Account — ${state.assetId} ($10,000 Start)`;
    el.eqChartLegend.innerHTML = `<span style="color:#38bdf8">Equity ${fmtUsd(mtm)}</span>`;

    // Session analytics
    const tr = state.manual.trades;
    const wins = tr.filter((t) => t.pnl > 0);
    const losses = tr.filter((t) => t.pnl <= 0);
    const wr = tr.length ? (wins.length / tr.length) * 100 : 0;
    const grossWin = wins.reduce((s, t) => s + t.pnl, 0);
    const grossLoss = Math.abs(losses.reduce((s, t) => s + t.pnl, 0));
    const pf = grossLoss > 0 ? (grossWin / grossLoss).toFixed(2) : wins.length ? "∞" : "-";
    const avgR = tr.length ? (tr.reduce((s, t) => s + t.rMult, 0) / tr.length).toFixed(2) : "-";

    el.manualAnalytics.innerHTML =
      `Trades: <strong style="color:#e5ecf6">${tr.length}</strong> | Win Rate: <strong style="color:#38bdf8">${tr.length ? wr.toFixed(1) + "%" : "-"}</strong><br>` +
      `Profit Factor: <strong style="color:#10b981">${pf}</strong> | Expectancy: <strong>${avgR}R</strong>`;

    // Manual Journal
    el.journalTitle.textContent = `Manual Trade Journal (${state.assetId})`;
    el.journalCount.textContent = String(tr.length);
    el.journalBody.innerHTML = tr.length
      ? tr
          .map(
            (t) => `<tr>
              <td>${t.date}</td>
              <td><span class="tag tag-${t.reason}">${t.side[0]}·${t.reason}</span></td>
              <td>${fmtPx(t.exitPx)}</td>
              <td class="${t.pnl >= 0 ? "pos" : "neg"}">${t.pnl >= 0 ? "+" : ""}${Math.round(t.pnl)}$ (${t.rMult >= 0 ? "+" : ""}${t.rMult.toFixed(1)}R)</td>
            </tr>`
          )
          .join("")
      : `<tr><td colspan="4" style="color:var(--muted); text-align:center; padding:12px;">No closed manual trades yet</td></tr>`;
  }

  function exportManualCsv() {
    const tr = state.manual.trades;
    if (!tr.length) return;
    const rows = [["Date", "Asset", "Side", "Reason", "Entry", "Exit", "PnL_USD", "R_Multiple"]];
    tr.slice()
      .reverse()
      .forEach((t) =>
        rows.push([t.date, state.assetId, t.side, t.reason, t.entryPx, t.exitPx, t.pnl.toFixed(2), t.rMult.toFixed(3)])
      );
    const csv = rows.map((r) => r.join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `fx_replay_${state.assetId}_${DATES[state.curIdx]}.csv`;
    a.click();
  }

  function setMode(mode) {
    stopPlayback();
    state.mode = mode;
    el.btnModeAuto.classList.toggle("active", mode === "auto");
    el.btnModeManual.classList.toggle("active", mode === "manual");
    el.autoPanel.classList.toggle("hidden", mode !== "auto");
    el.manualPanel.classList.toggle("hidden", mode !== "manual");
    el.strategySelect.classList.toggle("hidden", mode !== "auto");
    el.sidebarModeTitle.textContent = mode === "auto" ? "CIO / Pod Live State" : "Manual FX Replay Account";
    if (mode === "manual") {
      resetManualSession(state.curIdx);
    } else {
      clearManualPriceLines();
    }
    renderAll(true);
  }

  function bindEvents() {
    el.btnModeAuto.addEventListener("click", () => setMode("auto"));
    el.btnModeManual.addEventListener("click", () => setMode("manual"));

    el.assetSelect.addEventListener("change", () => {
      stopPlayback();
      state.assetId = el.assetSelect.value;
      computeAssetSeries(state.assetId);
      if (state.mode === "manual") resetManualSession(state.curIdx);
      renderAll(true);
    });

    el.strategySelect.addEventListener("change", () => {
      state.strategyId = el.strategySelect.value;
      renderAll(false);
    });

    el.chkSma.addEventListener("change", () => {
      state.showSma = el.chkSma.checked;
      renderAll(false);
    });

    el.btnPlay.addEventListener("click", () => (state.playing ? stopPlayback() : startPlayback()));
    el.btnStep1.addEventListener("click", () => { stopPlayback(); stepBars(1); });
    el.btnStep5.addEventListener("click", () => { stopPlayback(); stepBars(5); });
    el.btnReset.addEventListener("click", () => {
      stopPlayback();
      state.curIdx = state.startIdx;
      if (state.mode === "manual") resetManualSession(state.curIdx);
      renderAll(true);
    });

    el.speedSelect.addEventListener("change", () => {
      if (state.playing) {
        stopPlayback();
        startPlayback();
      }
    });

    el.dateSlider.addEventListener("input", () => {
      stopPlayback();
      const v = parseInt(el.dateSlider.value, 10);
      if (state.mode === "manual") {
        state.startIdx = v;
        state.curIdx = v;
        resetManualSession(v);
      } else {
        if (v < state.startIdx) state.startIdx = v;
        state.curIdx = v;
      }
      renderAll(true);
    });

    document.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => jumpToDate(btn.getAttribute("data-jump")));
    });

    el.btnBuy.addEventListener("click", () => openManualTrade("LONG"));
    el.btnSell.addEventListener("click", () => openManualTrade("SHORT"));
    el.btnClosePos.addEventListener("click", () => {
      const bar = state.candles[state.curIdx];
      if (bar && state.manual.openPos) {
        closeManualPosition(bar.close, "EXIT", bar.time);
        upsertManualEq(bar.time, state.manual.balance);
        renderAll(false);
      }
    });
    el.btnMoveBE.addEventListener("click", () => {
      if (state.manual.openPos) {
        state.manual.openPos.sl = state.manual.openPos.entryPx;
        syncManualPriceLines();
        renderAll(false);
      }
    });
    el.btnExportCsv.addEventListener("click", exportManualCsv);

    // Keyboard shortcuts (FX Replay feel!)
    window.addEventListener("keydown", (e) => {
      if (["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName)) return;
      if (e.code === "Space") {
        e.preventDefault();
        state.playing ? stopPlayback() : startPlayback();
      } else if (e.code === "ArrowRight") {
        e.preventDefault();
        stopPlayback();
        stepBars(e.shiftKey ? 5 : 1);
      }
    });
  }

  // Boot
  initCharts();
  populateDropdowns();
  computeAssetSeries(state.assetId);
  bindEvents();
  // Default landing scenario: 2022 Rate Shock -> step forward 120 bars so markers & equity curve are immediately alive!
  jumpToDate("2022-01-03");
  stepBars(120);
  renderAll(true);
})();
