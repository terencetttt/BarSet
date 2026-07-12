<template>
  <div class="app">
    <!-- FLOATING PILL NAV -->
    <nav class="nav-wrap">
      <div class="nav-pill">
        <RouterLink to="/" class="nav-brand">
          <span class="brand-ring" aria-hidden="true">
            <span class="brand-ring-inner"></span>
          </span>
          <span class="brand-name">BARSET</span>
        </RouterLink>

        <div class="nav-links">
          <RouterLink to="/" class="nav-link" active-class="nav-link--active" exact>Post</RouterLink>
          <RouterLink to="/roles" class="nav-link" active-class="nav-link--active">Roles</RouterLink>
        </div>

        <button v-if="!isConnected" class="btn-connect" @click="connect">Connect</button>
        <div v-else class="wallet-chip">
          <span class="wallet-dot" />
          {{ shortAddr }}
        </div>
      </div>
    </nav>

    <main class="main">
      <RouterView />
    </main>

    <footer class="footer">
      <span class="mono">BARSET · GENLAYER BRADBURY</span>
      <a href="https://explorer-bradbury.genlayer.com" target="_blank" rel="noopener" class="mono">EXPLORER ↗</a>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, RouterView } from 'vue-router'
import { connectWallet, walletAddress, isConnected } from './client'

const shortAddr = computed(() =>
  walletAddress.value
    ? `${walletAddress.value.slice(0, 6)}…${walletAddress.value.slice(-4)}`
    : '',
)

async function connect() {
  try {
    await connectWallet()
  } catch (e) {
    alert(e instanceof Error ? e.message : 'Connection failed')
  }
}
</script>

<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:      #000000;
  --surface: #0A0A0C;
  --card:    #0E0E11;
  --border:  rgba(255, 255, 255, 0.10);
  --border-h: rgba(255, 255, 255, 0.22);

  --text:    #F3F3F1;
  --muted:   #8B8B93;
  --faint:   #4E4E56;
  --bright:  #FFFFFF;

  --accent-a: #6D5DFC;
  --accent-b: #3B2FD1;
  --accent-wash: rgba(109, 93, 252, 0.12);
  --accent-border: rgba(109, 93, 252, 0.4);

  --font-display: 'Space Grotesk', sans-serif;
  --font-body:    'Space Grotesk', sans-serif;
  --font-mono:    'JetBrains Mono', monospace;

  --radius: 14px;
  --radius-sm: 10px;
}

html { scroll-behavior: smooth; }

body {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.65;
  min-height: 100vh;
  font-weight: 600;
}

a { color: inherit; text-decoration: none; }
::selection { background: var(--accent-a); color: #fff; }

/* ── FLOATING NAV PILL ── */
.nav-wrap {
  position: sticky;
  top: 20px;
  z-index: 100;
  display: flex;
  justify-content: center;
  padding: 0 20px;
  margin-bottom: -20px;
}

.nav-pill {
  display: flex;
  align-items: center;
  gap: 28px;
  padding: 10px 12px 10px 20px;
  background: rgba(14, 14, 17, 0.85);
  backdrop-filter: blur(14px);
  border: 1px solid var(--border);
  border-radius: 999px;
}

.nav-brand { display: flex; align-items: center; gap: 10px; }

.brand-ring {
  width: 22px; height: 22px;
  border-radius: 50%;
  border: 1.5px solid var(--text);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.brand-ring-inner {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: var(--text);
}

.brand-name {
  font-family: var(--font-mono);
  font-weight: 500;
  font-size: 13px;
  letter-spacing: 0.12em;
  color: var(--bright);
}

.nav-links { display: flex; gap: 4px; }

.nav-link {
  padding: 7px 16px;
  border-radius: 999px;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--muted);
  transition: color 0.15s, background 0.15s;
}
.nav-link:hover { color: var(--text); }
.nav-link--active { color: var(--bg); background: var(--text); }

.btn-connect {
  padding: 9px 18px;
  background: transparent;
  border: 1px solid var(--border-h);
  border-radius: 999px;
  color: var(--text);
  font-family: var(--font-mono);
  font-size: 12px;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
}
.btn-connect:hover { border-color: var(--text); background: rgba(255,255,255,0.04); }

.wallet-chip {
  display: flex; align-items: center; gap: 8px;
  padding: 8px 16px;
  background: var(--accent-wash);
  border: 1px solid var(--accent-border);
  border-radius: 999px;
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--text);
}
.wallet-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--accent-a); flex-shrink: 0; }

/* ── MAIN + FOOTER ── */
.main {
  max-width: 980px;
  margin: 0 auto;
  padding: 76px 28px 100px;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
}

.footer {
  border-top: 1px solid var(--border);
  padding: 22px 28px;
  display: flex;
  justify-content: center;
  gap: 32px;
  font-size: 10px;
  letter-spacing: 0.1em;
  color: var(--faint);
}
.footer a:hover { color: var(--text); }

/* ── SHARED ── */

.section-label {
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 18px;
}
.section-label::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--border);
}

.card {
  background: transparent;
  border-top: 1px solid var(--border);
  padding: 28px 0;
}

.card-boxed {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 32px;
}

.pill {
  display: inline-flex;
  align-items: center;
  padding: 7px 15px;
  border-radius: 999px;
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
}

.badge {
  display: inline-flex;
  align-items: center;
  padding: 5px 12px;
  border-radius: 999px;
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  border: 1px solid;
}

.badge-open        { color: var(--text);  border-color: var(--border-h); background: rgba(255,255,255,0.03); }
.badge-filled       { color: var(--faint); border-color: var(--border); background: transparent; }
.badge-meets_bar    { color: #C9C3FF; border-color: var(--accent-border); background: var(--accent-wash); }
.badge-does_not_meet_bar { color: var(--faint); border-color: var(--border); background: transparent; }
.badge-high         { color: #C9C3FF; border-color: var(--accent-border); background: var(--accent-wash); }
.badge-medium       { color: var(--muted); border-color: var(--border); background: transparent; }
.badge-low          { color: var(--faint); border-color: var(--border); background: transparent; }

.btn-primary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 15px 30px;
  background: var(--text);
  color: var(--bg);
  border: none;
  border-radius: 999px;
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s, transform 0.1s;
}
.btn-primary:hover:not(:disabled) { opacity: 0.85; transform: translateY(-1px); }
.btn-primary:disabled { opacity: 0.3; cursor: not-allowed; }

.btn-ghost {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 12px 22px;
  background: transparent;
  border: 1px solid var(--border-h);
  border-radius: 999px;
  color: var(--text);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: border-color 0.15s, background 0.15s;
}
.btn-ghost:hover:not(:disabled) { border-color: var(--text); background: rgba(255,255,255,0.04); }
.btn-ghost:disabled { opacity: 0.35; cursor: not-allowed; }

.mono { font-family: var(--font-mono); }

.orb {
  position: absolute;
  border-radius: 50%;
  background: radial-gradient(ellipse at 40% 30%, var(--accent-a), var(--accent-b) 65%, transparent 100%);
  filter: blur(50px);
  opacity: 0.55;
  pointer-events: none;
  z-index: 0;
}
</style>
