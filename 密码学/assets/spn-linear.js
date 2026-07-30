(function () {
  "use strict";

  const SBOX = [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7];
  const PBOX = [0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15];
  const SBOX_INV = Array(16).fill(0);
  SBOX.forEach((value, index) => {
    SBOX_INV[value] = index;
  });

  const MASTER_KEY = parseInt("00111010100101001101011000111111", 2);

  function parity(x) {
    x ^= x >> 2;
    x ^= x >> 1;
    return x & 1;
  }

  function bits4(x) {
    return x.toString(2).padStart(4, "0");
  }

  function bits16(x) {
    return x.toString(2).padStart(16, "0");
  }

  function nibble(x, n) {
    return (x >> (12 - 4 * n)) & 0xf;
  }

  function bit16(x, pos) {
    return (x >> (15 - pos)) & 1;
  }

  function getRoundKeys(masterKey) {
    const keys = [];
    for (let i = 0; i < 5; i += 1) {
      const shift = 32 - 16 - i * 4;
      keys.push((masterKey >> shift) & 0xffff);
    }
    return keys;
  }

  function applySbox(block) {
    let result = 0;
    for (let i = 0; i < 4; i += 1) {
      result |= SBOX[nibble(block, i)] << (12 - 4 * i);
    }
    return result;
  }

  function applyPbox(block) {
    let result = 0;
    for (let i = 0; i < 16; i += 1) {
      const b = bit16(block, i);
      result |= b << (15 - PBOX[i]);
    }
    return result;
  }

  function encrypt(plaintext, masterKey) {
    const keys = getRoundKeys(masterKey);
    let state = plaintext;
    for (let r = 0; r < 3; r += 1) {
      state ^= keys[r];
      state = applySbox(state);
      state = applyPbox(state);
    }
    state ^= keys[3];
    state = applySbox(state);
    state ^= keys[4];
    return state;
  }

  function buildLat() {
    const lat = Array.from({ length: 16 }, () => Array(16).fill(0));
    for (let alpha = 0; alpha < 16; alpha += 1) {
      for (let beta = 0; beta < 16; beta += 1) {
        let count = 0;
        for (let x = 0; x < 16; x += 1) {
          if (parity(x & alpha) === parity(SBOX[x] & beta)) count += 1;
        }
        lat[alpha][beta] = count - 8;
      }
    }
    return lat;
  }

  function mulberry32(seed) {
    let t = seed >>> 0;
    return function next() {
      t += 0x6d2b79f5;
      let v = t;
      v = Math.imul(v ^ (v >>> 15), v | 1);
      v ^= v + Math.imul(v ^ (v >>> 7), v | 61);
      return ((v ^ (v >>> 14)) >>> 0) / 4294967296;
    };
  }

  function makePairs(count) {
    const rng = mulberry32(50);
    const pairs = [];
    for (let i = 0; i < count; i += 1) {
      const p = Math.floor(rng() * 0x10000);
      pairs.push([p, encrypt(p, MASTER_KEY)]);
    }
    return pairs;
  }

  function phaseOneAttack(pairs) {
    const scores = [];
    for (let k1 = 0; k1 < 16; k1 += 1) {
      for (let k3 = 0; k3 < 16; k3 += 1) {
        let count = 0;
        for (const [p, c] of pairs) {
          const u4n1 = SBOX_INV[nibble(c, 1) ^ k1];
          const u4n3 = SBOX_INV[nibble(c, 3) ^ k3];
          const z = bit16(p, 4) ^ bit16(p, 6) ^ bit16(p, 7)
            ^ ((u4n1 >> 2) & 1) ^ (u4n1 & 1)
            ^ ((u4n3 >> 2) & 1) ^ (u4n3 & 1);
          if (z === 0) count += 1;
        }
        scores.push({
          label: `${k1.toString(16).toUpperCase()}_${k3.toString(16).toUpperCase()}`,
          k1,
          k3,
          count,
          bias: Math.abs(count - pairs.length / 2)
        });
      }
    }
    scores.sort((a, b) => b.bias - a.bias);
    return scores;
  }

  function renderBits(container, value, mask) {
    container.innerHTML = "";
    for (let i = 3; i >= 0; i -= 1) {
      const chip = document.createElement("span");
      chip.className = "bit";
      const b = (value >> i) & 1;
      chip.textContent = b;
      if (((mask >> i) & 1) === 1) chip.classList.add("on");
      container.appendChild(chip);
    }
  }

  function initMaskSandbox() {
    const root = document.querySelector("[data-mask-sandbox]");
    if (!root) return;
    const input = root.querySelector("#sandbox-x");
    const alpha = root.querySelector("#sandbox-alpha");
    const beta = root.querySelector("#sandbox-beta");
    const xBits = root.querySelector("[data-x-bits]");
    const yBits = root.querySelector("[data-y-bits]");
    const result = root.querySelector("[data-sandbox-result]");

    function update() {
      const x = Number(input.value);
      const a = Number(alpha.value);
      const b = Number(beta.value);
      const y = SBOX[x];
      const left = parity(x & a);
      const right = parity(y & b);
      renderBits(xBits, x, a);
      renderBits(yBits, y, b);
      result.innerHTML = [
        `<strong>x=${bits4(x)} → S(x)=${bits4(y)}</strong>`,
        `parity(x & α) = parity(${bits4(x & a)}) = ${left}`,
        `parity(S(x) & β) = parity(${bits4(y & b)}) = ${right}`,
        left === right ? "这一次线性等式成立。" : "这一次线性等式不成立。"
      ].join("<br>");
    }

    [input, alpha, beta].forEach((el) => el.addEventListener("input", update));
    update();
  }

  function heatClass(value) {
    if (value >= 4) return "heat-pos-4";
    if (value > 0) return "heat-pos-2";
    if (value === 0) return "heat-zero";
    if (value <= -4) return "heat-neg-4";
    return "heat-neg-2";
  }

  function initLatTable() {
    const tableHost = document.querySelector("[data-lat-table]");
    if (!tableHost) return;
    const readout = document.querySelector("[data-lat-readout]");
    const lat = buildLat();
    const table = document.createElement("table");
    table.className = "lat";
    const head = document.createElement("thead");
    const headRow = document.createElement("tr");
    headRow.innerHTML = "<th>α\\β</th>" + Array.from({ length: 16 }, (_, i) => `<th>${i.toString(16).toUpperCase()}</th>`).join("");
    head.appendChild(headRow);
    table.appendChild(head);
    const body = document.createElement("tbody");

    function selectCell(cell, a, b) {
      table.querySelectorAll(".selected").forEach((el) => el.classList.remove("selected"));
      cell.classList.add("selected");
      const raw = lat[a][b];
      const count = raw + 8;
      const bias = raw / 16;
      readout.innerHTML = `<strong>α=${a} (${bits4(a)}), β=${b} (${bits4(b)})</strong><br>` +
        `16 个输入里有 ${count} 个满足等式，所以 LAT=${raw >= 0 ? "+" : ""}${raw}，偏差 ε=${bias >= 0 ? "+" : ""}${bias.toFixed(3)}。`;
    }

    for (let a = 0; a < 16; a += 1) {
      const row = document.createElement("tr");
      row.innerHTML = `<th>${a.toString(16).toUpperCase()}</th>`;
      for (let b = 0; b < 16; b += 1) {
        const cell = document.createElement("td");
        cell.className = heatClass(lat[a][b]);
        cell.textContent = lat[a][b] > 0 ? `+${lat[a][b]}` : String(lat[a][b]);
        cell.addEventListener("click", () => selectCell(cell, a, b));
        row.appendChild(cell);
      }
      body.appendChild(row);
    }
    table.appendChild(body);
    tableHost.appendChild(table);
    const defaultCell = table.querySelector("tbody tr:nth-child(7) td:nth-child(13)");
    selectCell(defaultCell, 6, 11);
  }

  function initPathAnimation() {
    const root = document.querySelector("[data-path-animation]");
    if (!root) return;
    const button = root.querySelector("[data-next-path]");
    const caption = root.querySelector("[data-path-caption]");
    const nodes = Array.from(root.querySelectorAll("[data-step-node]"));
    const lines = Array.from(root.querySelectorAll("[data-step-line]"));
    const captions = [
      "第 1 步：选中一个 S 盒线性逼近。它不是永真式，只是比随机更常成立。",
      "第 2 步：P 盒把这些输出比特搬到下一轮的若干 S 盒输入位置。",
      "第 3 步：继续串联 S 盒逼近，偏差会变小，但方向仍然留下统计痕迹。",
      "第 4 步：停在最后一轮 S 盒输入 U4。密文看得到，U4 看不到，所以要猜 K5 做部分解密。",
      "第 5 步：正确 K5 候选会让统计偏差冒出来；错误候选通常接近一半。"
    ];
    let step = 0;

    function paint() {
      nodes.forEach((node, index) => node.classList.toggle("active", index <= step));
      lines.forEach((line, index) => line.classList.toggle("active", index < step));
      caption.textContent = captions[step];
      button.textContent = step === captions.length - 1 ? "重新播放" : "下一步";
    }

    button.addEventListener("click", () => {
      step = (step + 1) % captions.length;
      paint();
    });
    paint();
  }

  function initAttackDemo() {
    const root = document.querySelector("[data-attack-demo]");
    if (!root) return;
    const countInput = root.querySelector("#pair-count");
    const countValue = root.querySelector("[data-pair-count-value]");
    const runButton = root.querySelector("[data-run-attack]");
    const summary = root.querySelector("[data-attack-summary]");
    const bars = root.querySelector("[data-attack-bars]");

    function renderBars(scores, n, expectedLabel) {
      const top = scores.slice(0, 10);
      const expected = scores.find((score) => score.label === expectedLabel);
      if (expected && !top.some((score) => score.label === expectedLabel)) {
        top.push(expected);
      }
      const maxBias = top[0].bias || 1;
      bars.innerHTML = "";
      for (const [index, score] of top.entries()) {
        const row = document.createElement("div");
        row.className = "bar-row";
        if (score.label === expectedLabel) row.classList.add("correct-candidate");
        if (index >= 10) row.classList.add("missed-candidate");
        const pct = Math.max(5, (score.bias / maxBias) * 100);
        const suffix = index >= 10 ? " (真值)" : "";
        row.innerHTML = `<span>K=${score.label}${suffix}</span><span class="bar-track"><span class="bar-fill" style="width:${pct}%"></span></span><span>${score.bias.toFixed(0)}/${n}</span>`;
        bars.appendChild(row);
      }
    }

    function updateCountLabel() {
      if (countValue) countValue.textContent = countInput.value;
    }

    function markAttackResultsStale() {
      updateCountLabel();
      summary.innerHTML = "明密文对数量已改变。点击“跑统计”后，会用新的样本数重新计算候选排名。";
      bars.innerHTML = "";
    }

    runButton.addEventListener("click", () => {
      const n = Number(countInput.value);
      const pairs = makePairs(n);
      const scores = phaseOneAttack(pairs);
      const best = scores[0];
      const trueK5 = getRoundKeys(MASTER_KEY)[4];
      const expectedK1 = nibble(trueK5, 1);
      const expectedK3 = nibble(trueK5, 3);
      const expectedLabel = `${expectedK1.toString(16).toUpperCase()}_${expectedK3.toString(16).toUpperCase()}`;
      const expectedIndex = scores.findIndex((score) => score.label === expectedLabel);
      const recovered = best.label === expectedLabel;
      const status = recovered
        ? `<span class="result-ok">这次统计把正确候选排在第 1。</span>`
        : `<span class="result-warn">这次统计没有把正确候选排在第 1，说明样本量或这批随机样本还不够稳。</span>`;
      summary.innerHTML = `<strong>当前第一名：K=${best.label}</strong><br>` +
        `${status}<br>` +
        `真实 K5=${bits16(trueK5)} = 0x${trueK5.toString(16).toUpperCase().padStart(4, "0")}；目标候选是 K=${expectedLabel}，当前排名第 ${expectedIndex + 1}。<br>` +
        `第一名偏差 ${best.bias.toFixed(0)}/${n}，理论信号量级约 N/32=${(n / 32).toFixed(1)}。`;
      renderBars(scores, n, expectedLabel);
    });

    countInput.addEventListener("input", markAttackResultsStale);
    updateCountLabel();
  }

  function initQuizzes() {
    document.querySelectorAll("[data-quiz]").forEach((quiz) => {
      const feedback = quiz.querySelector("[data-feedback]");
      quiz.querySelectorAll(".choice").forEach((choice) => {
        choice.addEventListener("click", () => {
          quiz.querySelectorAll(".choice").forEach((el) => el.classList.remove("correct", "wrong"));
          const ok = choice.dataset.correct === "true";
          choice.classList.add(ok ? "correct" : "wrong");
          feedback.textContent = ok ? choice.dataset.explain : choice.dataset.explain;
          feedback.style.color = ok ? "var(--good)" : "var(--bad)";
        });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initMaskSandbox();
    initLatTable();
    initPathAnimation();
    initAttackDemo();
    initQuizzes();
  });

  window.SPNLinearLesson = {
    SBOX,
    PBOX,
    MASTER_KEY,
    parity,
    buildLat,
    makePairs,
    phaseOneAttack,
    getRoundKeys
  };
})();
