<template>
  <div class="detail-page">

    <div v-if="loading" class="empty-state">
      <div class="spinner" />
      <p class="mono">LOADING FROM CHAIN…</p>
    </div>

    <div v-else-if="!role" class="empty-state">
      <p>Role not found on chain.</p>
      <RouterLink to="/roles" class="btn-ghost">← Back to Roles</RouterLink>
    </div>

    <template v-else>

      <div class="breadcrumb mono">
        <RouterLink to="/roles" class="breadcrumb-link">ROLES</RouterLink>
        <span class="breadcrumb-sep">/</span>
        <span>{{ String(role.id).padStart(3, '0') }}</span>
      </div>

      <!-- ROLE HEAD -->
      <div class="role-head">
        <div class="role-badges">
          <span class="badge" :class="`badge-${role.status.toLowerCase()}`">{{ role.status }}</span>
          <span class="pill">{{ weiToGen(role.bounty_amount) }} GEN LOCKED</span>
        </div>
        <h1 class="role-title">{{ role.title }}</h1>
        <p class="role-employer mono">POSTED BY {{ shortAddr(role.employer) }}</p>
        <p class="role-desc">{{ role.job_description }}</p>
      </div>

      <!-- WITHDRAW BANNER -->
      <div v-if="withdrawable > 0" class="withdraw-block">
        <div class="orb orb-withdraw" aria-hidden="true"></div>
        <div class="withdraw-info">
          <div class="section-label" style="margin-bottom:10px">BOUNTY EARNED</div>
          <p class="withdraw-amount">{{ weiToGen(withdrawable) }} GEN</p>
          <p class="withdraw-hint">You met the bar. This bounty is yours to claim.</p>
        </div>
        <button
          class="btn-primary"
          :disabled="actionLoading === 'withdraw'"
          @click="withdraw"
        >
          {{ actionLoading === 'withdraw' ? 'Withdrawing…' : 'Withdraw Bounty' }}
        </button>
      </div>

      <!-- APPLY FORM -->
      <div v-if="role.status === 'OPEN' && !hasApplied" class="apply-block">
        <div class="section-label">SUBMIT YOUR CANDIDACY</div>
        <p class="apply-hint">
          Validators assess whether your real experience substantively meets this role's
          requirements. Keyword-matching alone won't pass.
        </p>
        <textarea
          v-model="cvText"
          class="field-input field-textarea"
          placeholder="Paste your CV or a summary of your relevant experience…"
          rows="7"
        />
        <div class="apply-footer">
          <p class="form-note mono">~3–5 MIN CONSENSUS</p>
          <button
            class="btn-primary"
            :disabled="!cvText.trim() || actionLoading === 'apply'"
            @click="apply"
          >
            {{ actionLoading === 'apply' ? 'Awaiting Verdict…' : 'Submit Candidacy' }}
          </button>
        </div>
        <p v-if="applyHash" class="tx-note mono">TX {{ applyHash.slice(0, 16) }}…</p>
        <p v-if="actionError" class="error-msg">{{ actionError }}</p>
      </div>

      <div v-else-if="role.status === 'FILLED'" class="notice-block">
        <p>This role has already been filled. The bounty has been awarded.</p>
      </div>

      <div v-else-if="hasApplied" class="notice-block">
        <p>You've already submitted a candidacy for this role.</p>
      </div>

      <!-- CANDIDACIES -->
      <div v-if="candidacies.length > 0" class="candidacies-section">
        <div class="section-label">CANDIDACY VERDICTS</div>
        <div v-for="c in candidacies" :key="c.id" class="candidacy-row">
          <div class="candidacy-meta">
            <span class="mono candidacy-addr">{{ shortAddr(c.candidate) }}</span>
            <div class="candidacy-badges">
              <span class="badge" :class="`badge-${c.verdict.toLowerCase()}`">
                {{ c.verdict.replace(/_/g, ' ') }}
              </span>
              <span class="badge" :class="`badge-${c.confidence.toLowerCase()}`">{{ c.confidence }}</span>
            </div>
          </div>
          <p class="candidacy-summary">{{ c.match_summary }}</p>
          <div class="candidacy-detail">
            <p class="detail-label">SKILLS MATCH</p>
            <p class="detail-text">{{ c.skills_match }}</p>
          </div>
          <div class="candidacy-detail">
            <p class="detail-label">GAP ANALYSIS</p>
            <p class="detail-text">{{ c.gap_analysis }}</p>
          </div>
        </div>
      </div>

    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { readContract, writeWithRetry, walletAddress, isConnected, connectWallet, weiToGen } from '../client'

const route   = useRoute()
const loading = ref(true)
const role    = ref<any>(null)
const candidacies = ref<any[]>([])
const cvText  = ref('')
const applyHash = ref('')
const withdrawable = ref(0)
const actionLoading = ref('')
const actionError   = ref('')

const roleId = computed(() => Number(route.params.id))

const hasApplied = computed(() =>
  candidacies.value.some(c => c.candidate?.toLowerCase() === walletAddress.value.toLowerCase())
)

async function loadRole() {
  loading.value = true
  try {
    if (!isConnected.value) await connectWallet()
    const data = await readContract('get_role', [roleId.value]) as any
    role.value = data

    const list = await readContract('get_all_candidacies_for_role', [roleId.value]) as any[]
    candidacies.value = list ?? []

    if (walletAddress.value) {
      const bal = await readContract('get_withdrawable_balance', [walletAddress.value]) as number
      withdrawable.value = Number(bal ?? 0)
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function apply() {
  actionError.value = ''
  actionLoading.value = 'apply'
  try {
    await writeWithRetry(
      'submit_candidacy',
      [roleId.value, cvText.value],
      (hash) => { applyHash.value = hash },
    )
    cvText.value = ''
    applyHash.value = ''
    await loadRole()
  } catch (e: unknown) {
    const msg = e instanceof Error ? e.message : String(e)
    if (!msg.includes('wallet_getSnaps')) actionError.value = msg
  } finally {
    actionLoading.value = ''
  }
}

async function withdraw() {
  actionError.value = ''
  actionLoading.value = 'withdraw'
  try {
    await writeWithRetry('withdraw_bounty', [])
    await loadRole()
  } catch (e: unknown) {
    const msg = e instanceof Error ? e.message : String(e)
    if (!msg.includes('wallet_getSnaps')) actionError.value = msg
  } finally {
    actionLoading.value = ''
  }
}

const shortAddr = (addr: string) =>
  addr ? `${addr.slice(0, 6)}…${addr.slice(-4)}` : ''

onMounted(loadRole)
</script>

<style scoped>
.detail-page {
  max-width: 680px; margin: 0 auto;
  display: flex; flex-direction: column; gap: 32px;
  position: relative;
}

.empty-state {
  text-align: center; padding: 80px 0;
  display: flex; flex-direction: column; align-items: center; gap: 18px;
  color: var(--muted);
}
.spinner {
  width: 30px; height: 30px;
  border: 2px solid var(--border);
  border-top-color: var(--text);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.breadcrumb { display: flex; align-items: center; gap: 10px; font-size: 11px; color: var(--faint); letter-spacing: 0.08em; }
.breadcrumb-link { color: var(--muted); }
.breadcrumb-link:hover { color: var(--text); }
.breadcrumb-sep { opacity: 0.5; }

/* ── Role head ── */
.role-head { display: flex; flex-direction: column; gap: 16px; }
.role-badges { display: flex; gap: 8px; flex-wrap: wrap; }
.role-title {
  font-family: var(--font-display);
  font-weight: 300;
  font-size: clamp(36px, 6vw, 56px);
  color: var(--bright);
  letter-spacing: -0.01em;
}
.role-employer { font-size: 11px; color: var(--faint); letter-spacing: 0.06em; }
.role-desc { font-size: 14.5px; line-height: 1.8; color: var(--text); white-space: pre-wrap; padding-top: 6px; }

/* ── Withdraw ── */
.withdraw-block {
  position: relative;
  display: flex; align-items: center; justify-content: space-between;
  gap: 16px; flex-wrap: wrap;
  padding: 28px;
  border: 1px solid var(--accent-border);
  border-radius: var(--radius);
  overflow: hidden;
}
.orb-withdraw { width: 260px; height: 160px; top: -50px; right: -60px; opacity: 0.3; }
.withdraw-info { position: relative; z-index: 1; }
.withdraw-amount {
  font-family: var(--font-display);
  font-weight: 600; font-size: 30px; color: var(--bright);
  margin-bottom: 4px;
}
.withdraw-hint { font-size: 13px; color: var(--muted); }

/* ── Apply form ── */
.apply-block { display: flex; flex-direction: column; gap: 16px; }
.apply-hint { font-size: 13px; color: var(--muted); line-height: 1.6; }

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
.field-textarea { resize: vertical; min-height: 150px; line-height: 1.6; }

.apply-footer {
  display: flex; align-items: center; justify-content: space-between;
  gap: 12px; flex-wrap: wrap;
  padding-top: 12px; border-top: 1px solid var(--border);
}
.form-note { font-size: 10px; color: var(--faint); }
.tx-note { font-size: 11px; color: var(--faint); }
.error-msg { font-size: 13px; color: #C9C3FF; }

.notice-block { color: var(--muted); font-size: 14px; padding: 24px 0; border-top: 1px solid var(--border); }

/* ── Candidacies ── */
.candidacies-section { display: flex; flex-direction: column; gap: 4px; }
.candidacy-row {
  display: flex; flex-direction: column; gap: 14px;
  padding: 24px 0; border-top: 1px solid var(--border);
}
.candidacy-meta { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; }
.candidacy-addr { font-size: 12px; color: var(--muted); }
.candidacy-badges { display: flex; gap: 6px; }
.candidacy-summary { font-size: 14px; line-height: 1.7; color: var(--text); }
.candidacy-detail { padding-top: 8px; }
.detail-label {
  font-family: var(--font-mono);
  font-size: 10px; font-weight: 600; letter-spacing: 0.1em;
  color: var(--faint); margin-bottom: 6px;
}
.detail-text { font-size: 13px; line-height: 1.6; color: var(--muted); }

@media (max-width: 600px) {
  .apply-footer { flex-direction: column; align-items: stretch; }
  .withdraw-block { flex-direction: column; align-items: stretch; }
}
</style>
