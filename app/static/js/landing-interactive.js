/**
 * HostelHive AI — Interactive Demonstrations & AI Simulators
 * - AI Complaint Triage Simulator
 * - Smart Staff Assignment Matching Engine
 * - Complaint Lifecycle Status Flow
 * - HiveMate Conversational Companion Demo
 */

(function () {
  'use strict';

  document.addEventListener('DOMContentLoaded', function () {
    initComplaintSimulator();
    initStaffMatcher();
    initHiveMateDemo();
    initHouseFocusBindings();
  });

  // 1. AI Complaint Assistant Simulator
  function initComplaintSimulator() {
    const btn = document.getElementById('hhSimulateTriageBtn');
    const input = document.getElementById('hhComplaintInput');
    const resultBox = document.getElementById('hhTriageResult');
    const scanBar = document.getElementById('hhTriageScanBar');
    const scanText = document.getElementById('hhTriageScanText');

    if (!btn || !input || !resultBox) return;

    btn.addEventListener('click', function () {
      const text = input.value.trim() || 'Water leakage in 3rd floor corridor near Krishna Room 302, floor is getting flooded.';
      btn.disabled = true;
      btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>AI Neural Analysis...';

      if (scanBar) scanBar.style.width = '0%';
      if (scanText) scanText.innerText = 'Scanning text contradictions, category embeddings & hazard keywords...';

      let progress = 0;
      const interval = setInterval(function () {
        progress += 15;
        if (scanBar) scanBar.style.width = Math.min(progress, 100) + '%';
        if (progress >= 100) {
          clearInterval(interval);
          displayResult();
        }
      }, 70);

      function displayResult() {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-play-circle-fill me-1"></i> Re-Run Simulation';
        if (scanText) scanText.innerText = '✓ Analysis complete in 312ms. Triage rule applied.';

        resultBox.innerHTML = `
          <div class="p-3 rounded-3" style="background: rgba(37, 99, 235, 0.12); border: 1px solid rgba(56, 189, 248, 0.4);">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <span class="badge bg-danger text-white px-2 py-1"><i class="bi bi-shield-exclamation me-1"></i>Priority: HIGHEST</span>
              <span class="badge bg-primary text-white font-monospace">SLA: 4 Hours</span>
            </div>
            <div class="fw-bold text-white small mb-1"><i class="bi bi-tools text-info me-1"></i>Category: Plumbing &amp; Sanitation (Hostel Water Line)</div>
            <p class="text-light small mb-2" style="font-size: 0.82rem; opacity: 0.95;">
              <strong>Explainable AI Reasoning:</strong> Water flooding identified in upper floor corridor. Poses structural slipping risk and potential electrical junction hazard.
            </p>
            <div class="d-flex align-items-center gap-2 small text-success fw-semibold">
              <i class="bi bi-check-circle-fill"></i> Auto-dispatched to Krishna Hall on-duty plumber.
            </div>
          </div>
        `;
      }
    });
  }

  // 2. Smart Employee Assignment Matcher
  function initStaffMatcher() {
    const meter = document.getElementById('hhStaffMatchScore');
    if (!meter) return;

    let target = 98;
    let current = 0;
    const interval = setInterval(function () {
      current += 2;
      if (current >= target) {
        current = target;
        clearInterval(interval);
      }
      meter.innerText = current + '%';
    }, 25);
  }

  // 3. HiveMate Conversational Companion Demo
  function initHiveMateDemo() {
    const output = document.getElementById('hhHiveMateAnswer');
    const pills = document.querySelectorAll('.hh-prompt-pill, .hh-hivemate-prompt-pill');

    if (!output || !pills.length) return;

    const answers = {
      menu: "🍽️ Today's Dinner at the Central Mess: Paneer Butter Masala, Phulka, Jeera Rice, Dal Tadka, and Gulab Jamun. Serving hours: 7:30 PM to 9:30 PM.",
      curfew: "⏰ Gate Curfew Policy: Evening gate entry closes at 8:30 PM. All departures recorded with the 1-Tap Outing button trigger automated SMS notifications to your verified parent.",
      complaint: "🔧 Maintenance Help: Tap 'Submit Complaint' on your Student Dashboard. HiveMate AI triages it in under 1 second and immediately routes it to the designated hall technician."
    };

    pills.forEach(function (pill) {
      pill.addEventListener('click', function () {
        pills.forEach(function (p) { p.classList.remove('active'); });
        pill.classList.add('active');

        const key = pill.getAttribute('data-query');
        const text = answers[key] || answers.menu;

        output.innerHTML = '<span class="text-info fw-semibold"><i class="bi bi-three-dots"></i> HiveMate typing...</span>';

        setTimeout(function () {
          output.innerHTML = '';
          let i = 0;
          function typeChar() {
            if (i < text.length) {
              output.innerHTML += text.charAt(i);
              i++;
              setTimeout(typeChar, 14);
            }
          }
          typeChar();
        }, 200);
      });
    });
  }

  // 4. Connect Hostel House Cards to 3D Camera Focus
  function initHouseFocusBindings() {
    const houseCards = document.querySelectorAll('.hh-hostel-house-card');
    houseCards.forEach(function (card) {
      card.addEventListener('mouseenter', function () {
        const code = card.getAttribute('data-hostel-code') || 'KSH';
        if (typeof window.hhFocusHostelWing === 'function') {
          window.hhFocusHostelWing(code);
        }
      });
    });
  }

  // 5. Update Lighting Mode Pill State
  window.hhUpdateLightingPill = function (btn) {
    const pills = document.querySelectorAll('.hh-time-btn');
    pills.forEach(function (p) { p.classList.remove('active'); });
    if (btn) btn.classList.add('active');
  };

  // 6. Highlight Active Wing Focus Button
  document.addEventListener('click', function (e) {
    const wingBtn = e.target.closest('.hh-wing-btn');
    if (wingBtn) {
      document.querySelectorAll('.hh-wing-btn').forEach(function (b) { b.classList.remove('active'); });
      wingBtn.classList.add('active');
    }
  });

})();
