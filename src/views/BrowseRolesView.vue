<template>
  <div class="browse-page">

    <div class="section-label">ON-CHAIN ROLES</div>
    <div class="browse-header">
      <h1 class="browse-title">Open Bounties</h1>
      <span class="pill">{{ roles.length }} ROLE{{ roles.length !== 1 ? 'S' : '' }}</span>
    </div>

    <div v-if="loading" class="empty-state">
      <div class="spinner" />
      <p class="mono">FETCHING FROM BRADBURY…</p>
    </div>

    <div v-else-if="!isConnected" class="empty-state">
      <p>Connect your wallet to browse open roles.</p>
      <button class="btn-primary" @click="connect">Connect Wallet</button>
    </div>

    <div v-else-if="roles.length === 0" class="empty-state">
      <p>No roles posted yet.</p>
      <RouterLink to="/" class="btn-primary">Post the First Role</RouterLink>
    </div>

    <div v-else class="roles-list">
      <RouterLink
        v-for="r in reversedRoles"
        :key="r.id"
        :to="`/role/${r.id}`"
        class="role-row"
      >
        <div class="role-row-left">
          <span class="role-num mono">{{ String(r.id).padStart(3, '0') }}</span>
          <div>
            <h3 class="role-title">{{ r.title }}</h3>
            <span class="role-addr mono">{{ shortAddr(r.employer) }}</span>
          </div>
        </div>

        <div class="role-row-right">
          <span class="bounty-amount mono">{{ weiToGen(r.bounty_amount) }} GEN</span>
          <span class="badge" :class="`badge-${r.status.toLowerCase()}`">{{ r.status }}</span>
          <span class="view-arrow">→</span>
        </div>
      </RouterLink>
    </div>

  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { readContract, isConnected, connectWallet, weiToGen } from '../client'

const roles   = ref<any[]>([])
const loading = ref(false)

const reversedRoles = computed(() => roles.value.slice().reverse())

async function load() {
  if (!isConnected.value) return
  loading.value = true
  try {
    const data = await readContract('get_all_roles') as any[]
    roles.value = data ?? []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function connect() {
  try { await connectWallet(); await load() } catch {}
}

onMounted(async () => {
  if (isConnected.value) await load()
})

const shortAddr = (addr: string) =>
  addr ? `${addr.slice(0, 6)}…${addr.slice(-4)}` : ''
</script>

<style scoped>
.browse-page { display: flex; flex-direction: column; gap: 24px; }

.browse-header {
  display: flex; align-items: baseline; justify-content: space-between;
  gap: 16px; flex-wrap: wrap;
}
.browse-title {
  font-family: var(--font-display);
  font-weight: 300;
  font-size: clamp(48px, 8vw, 80px);
  color: var(--bright);
  letter-spacing: -0.01em;
}

.empty-state {
  text-align: center; padding: 80px 24px;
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

.roles-list { display: flex; flex-direction: column; }

.role-row {
  display: flex; align-items: center; justify-content: space-between;
  gap: 16px;
  padding: 22px 4px;
  border-top: 1px solid var(--border);
  text-decoration: none;
  transition: opacity 0.15s;
}
.role-row:hover { opacity: 0.7; }

.role-row-left { display: flex; align-items: center; gap: 20px; min-width: 0; }
.role-num { font-size: 12px; color: var(--faint); flex-shrink: 0; }

.role-title {
  font-family: var(--font-display);
  font-weight: 600;
  font-size: 17px;
  color: var(--bright);
  margin-bottom: 3px;
}
.role-addr { font-size: 11px; color: var(--faint); }

.role-row-right { display: flex; align-items: center; gap: 16px; flex-shrink: 0; }
.bounty-amount { font-size: 13px; font-weight: 600; color: var(--text); }
.view-arrow { font-size: 16px; color: var(--faint); }

@media (max-width: 560px) {
  .role-row { flex-direction: column; align-items: stretch; gap: 12px; }
  .role-row-right { justify-content: space-between; }
}
</style>
