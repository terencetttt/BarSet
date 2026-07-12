<template>
  <div class="post-page">

    <!-- HERO -->
    <div class="hero">
      <div class="orb orb-hero" aria-hidden="true"></div>
      <p class="hero-label">STAKED HIRING · GENLAYER BRADBURY</p>
      <h1 class="hero-title">
        BarSet
      </h1>
      <p class="hero-sub">
        Post a bounty. Let the validators decide who's actually qualified.
        If a candidate proves they're the right fit, they get paid.
        No gatekeeping, no favoritism.
      </p>
      <div class="hero-tags">
        <span class="pill">Real GEN Escrow</span>
        <span class="pill">Substantive Review</span>
        <span class="pill">On-Chain Verdict</span>
      </div>
    </div>

    <!-- FORM -->
    <div v-if="!txHash" class="post-form">
      <div class="section-label">POST A ROLE</div>

      <div class="field">
        <label class="field-label">Role Title</label>
        <input
          v-model="form.title"
          class="field-input"
          placeholder="Senior Backend Engineer"
          maxlength="120"
        />
      </div>

      <div class="field">
        <label class="field-label">Job Description</label>
        <textarea
          v-model="form.jobDescription"
          class="field-input field-textarea"
          placeholder="List the real requirements: years of experience, specific technologies, leadership expectations."
          rows="6"
        />
      </div>

      <div class="field">
        <label class="field-label">Bounty Amount (GEN)</label>
        <input
          v-model="form.bounty"
          class="field-input"
          type="number"
          step="0.01"
          min="0.01"
          placeholder="1.0"
        />
        <p class="field-hint">Locked in escrow. Released only on a confirmed AI-verified fit.</p>
      </div>

      <div class="form-footer">
        <p class="form-note mono">~3–5 MIN CONSENSUS ON BRADBURY</p>
        <button
          class="btn-primary"
          :disabled="!canSubmit || submitting"
          @click="submit"
        >
          {{ submitting ? 'Locking Bounty…' : 'Post Role & Lock Bounty' }}
        </button>
      </div>

      <p v-if="error" class="error-msg">{{ error }}</p>
    </div>

    <!-- TX STATUS -->
    <div v-if="txHash && !posted" class="status-block">
      <div class="section-label">ESCROW IN PROGRESS</div>
      <h2 class="status-title">Locking bounty on-chain</h2>

      <div class="status-track">
        <div
          v-for="(stage, i) in stages"
          :key="stage.key"
          class="stage"
          :class="{
            'stage--done':    stageIndex > i,
            'stage--active':  stageIndex === i,
            'stage--pending': stageIndex < i,
          }"
        >
          <div class="stage-dot">
            <span v-if="stageIndex > i">✓</span>
            <span v-else-if="stageIndex === i" class="pulse" />
          </div>
          <div class="stage-info">
            <span class="stage-name">{{ stage.label }}</span>
            <span class="stage-desc">{{ stage.desc }}</span>
          </div>
          <div v-if="i < stages.length - 1" class="stage-line" />
        </div>
      </div>

      <div class="status-meta mono">
        <span>TX {{ shortHash }}</span>
        <span>{{ elapsed }}</span>
      </div>
    </div>

    <!-- SUCCESS -->
    <div v-if="posted" class="success-block">
      <div class="section-label">ROLE POSTED</div>
      <h2 class="success-title">{{ form.title }}</h2>
      <p class="success-sub">
        {{ form.bounty }} GEN is now locked in escrow. Candidates can submit their fit —
        if consensus confirms a genuine match, the bounty is released.
      </p>
      <div class="success-actions">
        <RouterLink to="/roles" class="btn-primary">View All Roles →</RouterLink>
        <button class="btn-ghost" @click="resetForm">Post Another</button>
      </div>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onUnmounted } from 'vue'
import { RouterLink } from 'vue-router'
import { writeWithRetry, isConnected, connectWallet } from '../client'

const form = ref({ title: '', jobDescription: '', bounty: '1' })
const submitting = ref(false)
const error = ref('')
const txHash = ref('')
const posted = ref(false)

const canSubmit = computed(
  () =>
    form.value.title.trim().length > 3 &&
    form.value.jobDescription.trim().length > 10 &&
    parseFloat(form.value.bounty) > 0,
)

const stages = [
  { key: 'pending',    label: 'Submitted',           desc: 'Transaction broadcast' },
  { key: 'proposing',  label: 'Validators Selected', desc: 'Leader chosen' },
  { key: 'committing', label: 'Committing',          desc: 'Locking bounty in escrow' },
  { key: 'revealing',  label: 'Revealing',           desc: 'Results surfacing' },
  { key: 'accepted',   label: 'Accepted',            desc: 'Role live, bounty secured' },
]

const stageIndex = ref(0)
const secondsElapsed = ref(0)

const elapsed = computed(() => {
  const m = Math.floor(secondsElapsed.value / 60)
  const s = secondsElapsed.value % 60
  return `${m}:${s.toString().padStart(2, '0')}`
})

const shortHash = computed(() =>
  txHash.value ? `${txHash.value.slice(0, 10)}…${txHash.value.slice(-6)}` : '',
)

let timer: ReturnType<typeof setInterval> | null = null

function startTimer() {
  secondsElapsed.value = 0
  stageIndex.value = 0
  timer = setInterval(() => {
    secondsElapsed.value++
    if (secondsElapsed.value === 15) stageIndex.value = 1
    if (secondsElapsed.value === 30) stageIndex.value = 2
    if (secondsElapsed.value === 60) stageIndex.value = 3
  }, 1000)
}

function stopTimer() {
  if (timer) { clearInterval(timer); timer = null }
}

onUnmounted(stopTimer)

async function submit() {
  error.value = ''
  if (!isConnected.value) {
    try { await connectWallet() } catch { error.value = 'Please connect your wallet first.'; return }
  }

  submitting.value = true
  try {
    startTimer()
    await writeWithRetry(
      'post_role',
      [form.value.title, form.value.jobDescription],
      (hash) => { txHash.value = hash },
      10,
      form.value.bounty,
    )
    stopTimer()
    stageIndex.value = 4
    await new Promise(r => setTimeout(r, 800))
    posted.value = true
  } catch (e: unknown) {
    stopTimer()
    const msg = e instanceof Error ? e.message : String(e)
    if (!msg.includes('wallet_getSnaps')) error.value = `Error: ${msg}`
    txHash.value = ''
  } finally {
    submitting.value = false
  }
}

function resetForm() {
  form.value = { title: '', jobDescription: '', bounty: '1' }
  txHash.value = ''
  posted.value = false
  error.value = ''
}
</script>

<style scoped>
.post-page { max-width: 680px; margin: 0 auto; position: relative; }

/* ── Hero ── */
.hero { position: relative; text-align: center; padding: 20px 0 60px; }
.orb-hero {
  width: 380px; height: 220px;
  top: -60px; right: -80px;
  z-index: -1;
}
.hero-label {
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.2em;
  color: var(--muted);
  margin-bottom: 28px;
}
.hero-title {
  font-family: var(--font-display);
  font-weight: 300;
  font-size: clamp(90px, 16vw, 168px);
  color: var(--bright);
  line-height: 0.92;
  letter-spacing: -0.02em;
  margin-bottom: 30px;
}
.hero-sub {
  max-width: 480px;
  margin: 0 auto 30px;
  color: var(--muted);
  font-size: 16px;
  line-height: 1.7;
}
.hero-tags { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; }

/* ── Form ── */
.post-form { display: flex; flex-direction: column; gap: 24px; }

.field { display: flex; flex-direction: column; gap: 8px; }

.field-label {
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}

.field-input {
  background: rgba(255,255,255,0.02);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 14px 16px;
  color: var(--text);
  font-family: var(--font-body);
  font-size: 14px;
  outline: none;
  transition: border-color 0.15s;
  width: 100%;
}
.field-input:focus { border-color: var(--border-h); }
.field-input::placeholder { color: var(--faint); }
.field-textarea { resize: vertical; min-height: 140px; line-height: 1.6; }
.field-hint { font-size: 12px; color: var(--faint); }

.form-footer {
  display: flex; align-items: center; justify-content: space-between;
  gap: 16px; padding-top: 16px; border-top: 1px solid var(--border);
}
.form-note { font-size: 10px; color: var(--faint); letter-spacing: 0.08em; }
.error-msg { color: #C9C3FF; font-size: 13px; }

/* ── Status ── */
.status-block { padding-top: 12px; }
.status-title {
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 28px;
  color: var(--bright);
  margin-bottom: 36px;
}
.status-track { display: flex; flex-direction: column; margin-bottom: 28px; }
.stage {
  display: grid; grid-template-columns: 32px 1fr;
  gap: 0 14px; align-items: start; position: relative;
}
.stage-dot {
  width: 32px; height: 32px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700;
  flex-shrink: 0; position: relative; z-index: 1;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--faint);
  transition: all 0.3s;
}
.stage--done .stage-dot   { background: var(--text); border-color: var(--text); color: var(--bg); }
.stage--active .stage-dot { border-color: var(--accent-a); color: var(--accent-a); }
.pulse {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--accent-a); animation: pulse 1.2s infinite;
}
@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50%       { transform: scale(1.5); opacity: 0.5; }
}
.stage-info { padding: 5px 0 24px; display: flex; flex-direction: column; gap: 2px; }
.stage-name { font-weight: 600; font-size: 14px; color: var(--text); }
.stage--done .stage-name   { color: var(--muted); }
.stage--pending .stage-name{ color: var(--faint); }
.stage-desc { font-size: 12px; color: var(--faint); }
.stage-line {
  position: absolute; left: 15px; top: 32px;
  width: 1px; height: calc(100% - 8px); background: var(--border);
}
.stage--done .stage-line { background: var(--text); }
.status-meta {
  display: flex; justify-content: space-between;
  font-size: 11px; color: var(--faint);
  padding-top: 14px; border-top: 1px solid var(--border);
}

/* ── Success ── */
.success-block { display: flex; flex-direction: column; gap: 14px; align-items: flex-start; padding-top: 12px; }
.success-title {
  font-family: var(--font-display);
  font-weight: 600; font-size: 30px; color: var(--bright);
}
.success-sub { color: var(--muted); line-height: 1.7; font-size: 14px; max-width: 480px; }
.success-actions { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 10px; }

@media (max-width: 600px) {
  .form-footer { flex-direction: column; align-items: stretch; }
}
</style>
