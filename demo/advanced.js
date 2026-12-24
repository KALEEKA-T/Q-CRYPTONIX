/* Additional self-contained browser research workspaces. */
(() => {
  const q$ = (id) => document.getElementById(id);
  const results = (window.qcAdvancedResults = window.qcAdvancedResults || {});
  const rngFor = (seed) => {
    let x = (Number(seed) || 1) >>> 0;
    return () => {
      x += 0x6D2B79F5;
      let t = x;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };
  const csvLink = (rows, name) => {
    const keys = Object.keys(rows[0] || {});
    const csv = [keys.join(","), ...rows.map((row) => keys.map((key) => JSON.stringify(row[key])).join(","))].join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    return '<a class="linkbtn" download="' + name + '" href="' + url + '">Download CSV ↧</a>';
  };
  const jsonLink = (value, name) => {
    const url = "data:application/json;charset=utf-8," + encodeURIComponent(JSON.stringify(value, null, 2));
    return '<a class="linkbtn" download="' + name + '" href="' + url + '">Download JSON ↧</a>';
  };

  function bellRun(shots, seed) {
    const settings = [["A,B", 0, 45], ["A,B′", 0, -45], ["A′,B", 90, 45], ["A′,B′", 90, -45]];
    const random = rngFor(seed);
    const rows = settings.map(([setting, a, b]) => {
      const expected = -Math.cos((a - b) * Math.PI / 180);
      const sameProbability = (1 + expected) / 2;
      let sum = 0;
      for (let i = 0; i < shots; i++) {
        const alice = random() < .5 ? 1 : -1;
        const bob = random() < sameProbability ? alice : -alice;
        sum += alice * bob;
      }
      return { setting, expected_correlation: expected, observed_correlation: sum / shots, shots };
    });
    const expectedS = rows[0].expected_correlation + rows[1].expected_correlation + rows[2].expected_correlation - rows[3].expected_correlation;
    const observedS = rows[0].observed_correlation + rows[1].observed_correlation + rows[2].observed_correlation - rows[3].observed_correlation;
    return { settings: rows, expected_s: expectedS, observed_s: observedS, absolute_observed_s: Math.abs(observedS), shots_per_setting: shots, seed };
  }

  q$("runBell").onclick = () => {
    const result = bellRun(+q$("blShots").value, +q$("blSeed").value);
    results.bell = result;
    const lines = result.settings.map((row) => '<tr><td>' + row.setting + '</td><td>' + row.expected_correlation.toFixed(3) + '</td><td>' + row.observed_correlation.toFixed(3) + '</td></tr>').join("");
    q$("bellout").innerHTML = '<div class="metricrow"><div class="metric"><label>Observed |S|</label><strong>' + result.absolute_observed_s.toFixed(3) + '</strong></div><div class="metric"><label>Ideal singlet |S|</label><strong>' + Math.abs(result.expected_s).toFixed(3) + '</strong></div><div class="metric"><label>Shots / setting</label><strong>' + result.shots_per_setting + '</strong></div></div><table class="table"><thead><tr><th>Setting</th><th>Expected E</th><th>Observed E</th></tr></thead><tbody>' + lines + '</tbody></table><p class="subtle">Ideal singlet browser model; |S| is compared with the local-bound reference of 2. This is not a loophole-free Bell experiment.</p>' + jsonLink(result, "q-cryptonix-bell-run.json");
  };

  q$("runParity").onclick = () => {
    const n = +q$("prN").value, blockSize = +q$("prBlock").value, probability = Math.min(.5, Math.max(0, +q$("prError").value / 100)), seed = +q$("prSeed").value;
    const random = rngFor(seed), alice = Array.from({ length: n }, () => random() < .5 ? 0 : 1), flips = alice.map(() => random() < probability), bob = alice.map((bit, i) => bit ^ Number(flips[i]));
    const rows = []; let detected = 0, undetected = 0, totalErrors = flips.filter(Boolean).length;
    for (let start = 0; start < n; start += blockSize) {
      const end = Math.min(n, start + blockSize), errs = flips.slice(start, end).filter(Boolean).length;
      const aliceParity = alice.slice(start, end).reduce((sum, bit) => sum ^ bit, 0);
      const bobParity = bob.slice(start, end).reduce((sum, bit) => sum ^ bit, 0);
      const mismatch = aliceParity !== bobParity;
      if (mismatch) detected++; else if (errs) undetected++;
      rows.push({ block: rows.length + 1, bits: end - start, errors_in_simulator: errs, parity_mismatch: mismatch });
    }
    const result = { signals: n, block_size: blockSize, blocks: rows, parity_bits_revealed: rows.length, detected_blocks: detected, undetected_error_blocks: undetected, total_bit_errors: totalErrors, error_probability: probability, seed };
    results.parity = result;
    q$("parityout").innerHTML = '<div class="metricrow"><div class="metric"><label>Bit errors</label><strong>' + totalErrors + '</strong></div><div class="metric"><label>Parity mismatches</label><strong>' + detected + '</strong></div><div class="metric"><label>Even-error misses</label><strong>' + undetected + '</strong></div><div class="metric"><label>Parity bits revealed</label><strong>' + rows.length + '</strong></div></div><table class="table"><thead><tr><th>Block</th><th>Bits</th><th>Errors (simulator only)</th><th>Parity mismatch</th></tr></thead><tbody>' + rows.slice(0, 32).map((row) => '<tr><td>' + row.block + '</td><td>' + row.bits + '</td><td>' + row.errors_in_simulator + '</td><td>' + (row.parity_mismatch ? "Yes" : "No") + '</td></tr>').join("") + '</tbody></table><p class="warning">Parity reveals whether a block has an odd error count but does not locate or correct errors. Even errors can be missed.</p>' + csvLink(rows, "q-cryptonix-parity-reconciliation.csv");
  };

  q$("runNetwork").onclick = () => {
    const relays = Math.max(0, Math.min(8, +q$("npRelays").value)), trust = q$("npTrust").value, nodes = ["Alice", ...Array.from({ length: relays }, (_, i) => "Relay " + (i + 1)), "Bob"];
    const result = { label: "QKD relay path", nodes, segments: nodes.length - 1, relay_count: relays, trust_model: trust, trusted_intermediate_nodes: trust === "trusted relays" ? relays : 0, warning: "Topology sketch only; no distance, throughput, hardware or availability guarantee." };
    results.network = result;
    q$("networkout").innerHTML = '<div class="metricrow"><div class="metric"><label>Link segments</label><strong>' + result.segments + '</strong></div><div class="metric"><label>Intermediate relays</label><strong>' + relays + '</strong></div><div class="metric"><label>Trusted relay nodes</label><strong>' + result.trusted_intermediate_nodes + '</strong></div></div><div class="route">' + nodes.map((node, index) => '<span class="chip">' + node + '</span>' + (index < nodes.length - 1 ? '<span style="color:var(--cyan);font-size:1.3rem">→</span>' : '')).join("") + '</div><p class="' + (result.trusted_intermediate_nodes ? 'warning' : 'status') + '">' + (result.trusted_intermediate_nodes ? result.trusted_intermediate_nodes + ' intermediate relay(s) are trusted with key material under this sketch.' : 'No trusted intermediate key-holding nodes are assigned in this sketch.') + '</p><p class="subtle">' + result.warning + '</p>' + jsonLink(result, "q-cryptonix-network-plan.json");
  };

  q$("runRandomness").onclick = () => {
    const n = +q$("rdN").value, seed = +q$("rdSeed").value, random = rngFor(seed), bits = Array.from({ length: n }, () => random() < .5 ? 0 : 1), ones = bits.reduce((sum, bit) => sum + bit, 0), pairs = { "00": 0, "01": 0, "10": 0, "11": 0 };
    let runs = n ? 1 : 0, longest = n ? 1 : 0, current = n ? 1 : 0;
    for (let i = 1; i < n; i++) { const pair = "" + bits[i - 1] + bits[i]; pairs[pair]++; if (bits[i] === bits[i - 1]) { current++; longest = Math.max(longest, current); } else { runs++; current = 1; } }
    const result = { bits: n, ones, zeros: n - ones, one_fraction: ones / n, runs, longest_run: longest, adjacent_pairs: pairs, seed };
    results.randomness = result;
    q$("randomnessout").innerHTML = '<div class="metricrow"><div class="metric"><label>Bits</label><strong>' + n + '</strong></div><div class="metric"><label>Ones</label><strong>' + ones + ' (' + (100 * ones / n).toFixed(1) + '%)</strong></div><div class="metric"><label>Runs</label><strong>' + runs + '</strong></div><div class="metric"><label>Longest run</label><strong>' + longest + '</strong></div></div><table class="table"><thead><tr><th>Adjacent pair</th><th>Occurrences</th></tr></thead><tbody>' + Object.entries(pairs).map(([pair, count]) => '<tr><td>' + pair + '</td><td>' + count + '</td></tr>').join("") + '</tbody></table><p class="warning">Descriptive seeded-stream diagnostics only. Not an entropy estimate, NIST test suite, or cryptographic randomness proof.</p>' + jsonLink(result, "q-cryptonix-randomness-diagnostics.json");
  };

  function buildShowcase() {
    const bell = bellRun(512, 9001), parityRandom = rngFor(9002), n = 256, block = 8, errorProbability = .05;
    const alice = Array.from({ length: n }, () => parityRandom() < .5 ? 0 : 1), flips = alice.map(() => parityRandom() < errorProbability), bob = alice.map((bit, i) => bit ^ Number(flips[i]));
    let detected = 0, misses = 0;
    for (let start = 0; start < n; start += block) { const end = start + block, errors = flips.slice(start, end).filter(Boolean).length, parityA = alice.slice(start, end).reduce((sum, bit) => sum ^ bit, 0), parityB = bob.slice(start, end).reduce((sum, bit) => sum ^ bit, 0); if (parityA !== parityB) detected++; else if (errors) misses++; }
    const diagnosticsRandom = rngFor(9003), bits = Array.from({ length: 1024 }, () => diagnosticsRandom() < .5 ? 0 : 1);
    return { bell, parity: { signals: n, block_size: block, total_bit_errors: flips.filter(Boolean).length, detected_blocks: detected, undetected_error_blocks: misses, parity_bits_revealed: n / block }, randomness: { bits: bits.length, ones: bits.reduce((s, bit) => s + bit, 0), seed: 9003 }, network: { nodes: ["Alice", "Relay 1", "Relay 2", "Bob"], trust_model: "trusted relays", trusted_intermediate_nodes: 2 } };
  }

  function renderReport(report) {
    const entries = Object.entries(report.results || {});
    const index = entries.map(([workspace, value]) => ({ workspace, record_type: Array.isArray(value) ? "array" : typeof value }));
    q$("reportout").innerHTML = '<div class="metric"><label>Included results</label><strong>' + entries.length + '</strong></div><p class="subtle">' + report.source + ' · ' + report.created_utc + '</p>' + (entries.length ? '<table class="table"><thead><tr><th>Workspace</th><th>Record type</th></tr></thead><tbody>' + index.map((row) => '<tr><td>' + row.workspace + '</td><td>' + row.record_type + '</td></tr>').join("") + '</tbody></table>' + csvLink(index, "q-cryptonix-report-index.csv") + ' ' + jsonLink(report, "q-cryptonix-experiment-report.json") : '<div class="empty">No workspace results are available. Run an experiment or build the sample bundle.</div>');
  }
  q$("buildReport").onclick = () => {
    const report = { schema: "q-cryptonix-browser-report-v1", created_utc: new Date().toISOString(), source: "Current browser session", results: JSON.parse(JSON.stringify(results)) };
    renderReport(report);
  };
  q$("sampleReport").onclick = () => {
    results.showcase = buildShowcase();
    renderReport({ schema: "q-cryptonix-browser-report-v1", created_utc: new Date().toISOString(), source: "Reproducible browser showcase", results: JSON.parse(JSON.stringify(results)) });
  };
})();

